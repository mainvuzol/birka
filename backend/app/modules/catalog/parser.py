"""Versioned, state-free catalog evidence extraction; never an identity decision.

Version 1.0.0 has a deliberately small frozen vocabulary. Changing its vocabulary
or interpretation requires a new parser version, not learned catalog state.
Spans are Python string offsets into the exact original input.
"""

from __future__ import annotations

import json
import re
from bisect import bisect_left
from dataclasses import asdict, dataclass
from typing import Literal

PARSER_VERSION = "1.0.0"
MAX_INPUT_LENGTH = 2000
Confidence = Literal["EXPLICIT", "AMBIGUOUS"]


@dataclass(frozen=True)
class Evidence:
    start: int
    end: int
    text: str


@dataclass(frozen=True)
class FieldCandidate:
    value: str
    confidence: Confidence
    evidence: tuple[Evidence, ...]


@dataclass(frozen=True)
class OptionGroup:
    start: int
    end: int
    text: str
    candidates: tuple[str, ...]


@dataclass(frozen=True)
class UnknownDescriptor:
    start: int
    end: int
    text: str
    kind: str


@dataclass(frozen=True)
class ParsePreview:
    raw_text: str
    normalized_text: str
    parser_version: str
    fields: dict[str, tuple[FieldCandidate, ...]]
    option_groups: tuple[OptionGroup, ...]
    unclassified_descriptors: tuple[UnknownDescriptor, ...]
    review_reasons: tuple[str, ...]
    quantity_distribution: Literal["NOT_APPLICABLE", "UNKNOWN_DISTRIBUTION"]

    def to_dict(self) -> dict[str, object]:
        # Round-trip converts immutable tuples to JSON lists for an API/fixture.
        result: dict[str, object] = json.loads(self.to_json())
        return result

    def to_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False, sort_keys=True, separators=(",", ":"))


# Explicit lexical evidence only: these are neither product aliases nor brands.
_VOCABULARY: dict[str, dict[str, str]] = {
    "garment_type": {
        "куртка": "jacket",
        "куртки": "jacket",
        "бомбер": "bomber",
        "парка": "parka",
        "пуховик": "down_jacket",
        "пуховики": "down_jacket",
        "дубленка": "shearling_coat",
        "дублёнка": "shearling_coat",
        "дублянка": "shearling_coat",
        "шуба": "fur_coat",
        "жакет": "blazer",
        "пальто": "coat",
        "косуха": "biker_jacket",
    },
    "color": {
        "чёрный": "black",
        "черный": "black",
        "чёрная": "black",
        "черная": "black",
        "чорний": "black",
        "чорна": "black",
        "белый": "white",
        "белая": "white",
        "білий": "white",
        "біла": "white",
        "шоколад": "chocolate",
        "шоколадный": "chocolate",
        "шоколадна": "chocolate",
        "бордо": "burgundy",
        "молочный": "milk",
        "молочний": "milk",
        "молочная": "milk",
        "графит": "graphite",
        "графіт": "graphite",
        "бежевая": "beige",
        "бежевый": "beige",
        "бежева": "beige",
        "бежевий": "beige",
        "персик": "peach",
        "butter": "butter",
        "виски": "whiskey",
        "орех": "walnut",
    },
    "material": {"замш": "suede", "замша": "suede", "шерсть": "wool", "вовна": "wool"},
    "texture": {
        "зернистый": "grained",
        "зернистий": "grained",
        "зернистая": "grained",
        "зерниста": "grained",
        "гладкая": "smooth",
        "гладка": "smooth",
    },
    "concept": {"мышка": "мышка", "мишка": "мишка", "ботега": "ботега", "лоран": "лоран"},
}
_SIZES = {
    "xs": "XS",
    "s": "S",
    "m": "M",
    "l": "L",
    "xl": "XL",
    "xxl": "XXL",
    "хс": "XS",
    "с": "S",
    "м": "M",
    "л": "L",
    "хл": "XL",
}
_TOKEN = re.compile(r"\w+(?:[’'\-]\w+)*", re.UNICODE)
_RUN = re.compile(r"[^\s/]+")
_NEGATION = re.compile(r"(?<!\w)(?:не|not)(\s*)", re.IGNORECASE)


def _negated_ends(raw_text: str) -> set[int]:
    """Every ``end`` at which ``raw_text[:end]`` closes on «не» or «not».

    The same ends as ``(?<!\\w)(?:не|not)\\s*$`` searched in
    ``raw_text[:end]``, found once for the line: searching the text before
    every descriptor read the line again for each, so a line of sizes took
    time growing with the square of its length. «не» and «not» cannot
    begin inside each other, so the matches found left to right are all of
    them, and each closes the text at its word's end and at every
    whitespace after it.
    """
    ends: set[int] = set()
    for match in _NEGATION.finditer(raw_text):
        ends.update(range(match.start(1), match.end(1) + 1))
    return ends


def _slash_spans(raw_text: str) -> list[tuple[int, int]]:
    """Each run of words joined by exactly one slash, as (start, end).

    The same spans as ``[^\\s/]+(?:\\s*/\\s*[^\\s/]+)+`` found left to right,
    in one pass: that pattern retried every letter of a long word without a
    slash after it, so its time grew with the square of the word's length.
    Between two runs there is only whitespace and slashes, so runs are
    joined where that gap holds exactly one slash.
    """
    spans: list[tuple[int, int]] = []
    runs = list(_RUN.finditer(raw_text))
    first = 0
    for index in range(1, len(runs) + 1):
        if (
            index < len(runs)
            and raw_text.count("/", runs[index - 1].end(), runs[index].start()) == 1
        ):
            continue
        if index - first > 1:
            spans.append((runs[first].start(), runs[index - 1].end()))
        first = index
    return spans


def parse_catalog_line(raw_text: str, parser_version: str = PARSER_VERSION) -> ParsePreview:
    """Extract tentative evidence with no database, matching, or stock effects."""
    if parser_version != PARSER_VERSION:
        raise ValueError("Unsupported parser version")
    if not isinstance(raw_text, str):
        raise ValueError("raw_text must be a string")
    if any(0xD800 <= ord(char) <= 0xDFFF for char in raw_text):
        raise ValueError("raw_text must contain valid Unicode scalar values")
    if not raw_text.strip() or "\x00" in raw_text or len(raw_text) > MAX_INPUT_LENGTH:
        raise ValueError("raw_text must contain 1..2000 characters and no NUL")

    covered: set[int] = set()
    extracted: dict[str, list[FieldCandidate]] = {}
    reasons: set[str] = set()
    negated_ends = _negated_ends(raw_text)

    def add(field: str, value: str, start: int, end: int) -> None:
        evidence = Evidence(start, end, raw_text[start:end])
        negated = start in negated_ends
        if negated:
            reasons.add("NEGATED_DESCRIPTOR")
        extracted.setdefault(field, []).append(
            FieldCandidate(value, "AMBIGUOUS" if negated else "EXPLICIT", (evidence,))
        )
        covered.update(range(start, end))

    # Structured numbers require an explicit unit, and never consume bare codes.
    for field, pattern in (
        ("length_cm", r"(?<![\w.,+\-])(\d+(?:[.,]\d+)?)\s*(?:см|cm)(?!\w)"),
        ("quantity", r"(?<![\w.,+\-])(\d+)\s*(?:шт(?:ук(?:и)?)?|од(?:иниц[яіь])?)(?!\w)"),
    ):
        for match in re.finditer(pattern, raw_text, re.IGNORECASE):
            # Reject numeric suffixes of signs, ranges, fractions and decimals;
            # whitespace between the punctuation and number is immaterial.
            prefix = raw_text[: match.start()].rstrip()
            if prefix.endswith(("-", "+", "−", "–", "—", "/", ".", ",")):
                reasons.add("AMBIGUOUS_NUMERIC_EXPRESSION")
                continue
            value = match[1].replace(",", ".")
            if field == "quantity" and int(value) == 0:
                reasons.add("INVALID_QUANTITY")
                continue
            add(field, value, match.start(), match.end())

    for field, value, pattern in (
        ("fur", "fox", r"(?<!\w)(?:с\s+лисой|з\s+лисицею)(?!\w)"),
        ("fur", "mink", r"(?<!\w)(?:с\s+норкой|з\s+норкою)(?!\w)"),
        ("collar", "stand", r"(?<!\w)(?:стойка|стійка)(?!\w)"),
        ("concept", "4 кармана", r"(?<!\w)4\s*(?:кармана|кишені)(?!\w)"),
        ("hood", "present", r"(?<!\w)(?:с\s+капюшоном|з\s+капюшоном)(?!\w)"),
        ("hood", "absent", r"(?<!\w)без\s+капюшона?(?!\w)"),
        ("pockets", "patch", r"(?<!\w)(?:накладной\s+карман|накладні\s+кишені)(?!\w)"),
    ):
        for match in re.finditer(pattern, raw_text, re.IGNORECASE):
            add(field, value, match.start(), match.end())

    tokens = list(_TOKEN.finditer(raw_text))
    for number, token in enumerate(tokens):
        if any(index in covered for index in range(token.start(), token.end())):
            continue
        normalized = token[0].casefold()
        for field, words in _VOCABULARY.items():
            if normalized in words:
                add(field, words[normalized], token.start(), token.end())
                break
        else:
            # Lowercase Cyrillic "с" is a preposition, not a size.
            # Other size aliases are exact token mappings, never transliteration.
            if normalized in _SIZES and (normalized != "с" or token[0].isupper()):
                # A capital «С» is a size only as the line's last word. Two
                # tokens never touch (each is a whole run of letters), so the
                # word after this one, if any, is the next token.
                if normalized == "с" and number + 1 < len(tokens):
                    continue
                add("size", _SIZES[normalized], token.start(), token.end())

    groups: list[OptionGroup] = []
    # Preserve each contiguous slash enumeration literally. No claim that its
    # members are aliases, and no inferred assignment of shared descriptors.
    for start, end in _slash_spans(raw_text):
        text = raw_text[start:end]
        groups.append(
            OptionGroup(start, end, text, tuple(part.strip() for part in text.split("/")))
        )
        reasons.add("SLASH_OPTIONS_REQUIRE_REVIEW")
    if "/" in raw_text and not groups:
        reasons.add("SLASH_OPTIONS_REQUIRE_REVIEW")

    group_starts = [group.start for group in groups]

    def in_a_group(evidence: Evidence) -> bool:
        # Groups are found left to right and never overlap, so only the last
        # one to start before the evidence ends can reach back into it.
        last = bisect_left(group_starts, evidence.end) - 1
        return last >= 0 and groups[last].end > evidence.start

    fields: dict[str, tuple[FieldCandidate, ...]] = {}
    for field in sorted(extracted):
        # Each value's evidence in the order it was found, gathered in one
        # list: joining tuples at every repeat copied all of it again.
        found: dict[str, list[Evidence]] = {}
        ambiguous: set[str] = set()
        for candidate in extracted[field]:
            found.setdefault(candidate.value, []).extend(candidate.evidence)
            if candidate.confidence == "AMBIGUOUS":
                ambiguous.add(candidate.value)
        conflicting = len(found) > 1
        if conflicting:
            reasons.add(f"CONFLICTING_{field.upper()}")
        if field == "concept":
            reasons.add("CONCEPT_REQUIRES_REVIEW")
        fields[field] = tuple(
            FieldCandidate(
                value,
                (
                    "AMBIGUOUS"
                    if conflicting
                    or value in ambiguous
                    or field == "concept"
                    or any(in_a_group(item) for item in evidence)
                    else "EXPLICIT"
                ),
                tuple(evidence),
            )
            for value, evidence in found.items()
        )

    unknown = tuple(
        UnknownDescriptor(
            token.start(),
            token.end(),
            token[0],
            "possible_item_code" if token[0].isdigit() else "unknown",
        )
        for token in tokens
        if not all(index in covered for index in range(token.start(), token.end()))
    )
    if unknown:
        reasons.add("UNCLASSIFIED_DESCRIPTORS")
    if not fields:
        reasons.add("NO_RECOGNIZED_FIELDS")
    distribution: Literal["NOT_APPLICABLE", "UNKNOWN_DISTRIBUTION"] = "NOT_APPLICABLE"
    if groups:
        distribution = "UNKNOWN_DISTRIBUTION"
        reasons.add("UNKNOWN_DISTRIBUTION")
    return ParsePreview(
        raw_text,
        " ".join(raw_text.casefold().split()),
        parser_version,
        fields,
        tuple(groups),
        unknown,
        tuple(sorted(reasons)),
        distribution,
    )

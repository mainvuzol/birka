"""What the edge lets through to each path, against the largest body that path
can legitimately carry (security review 2026-12-14: the API parses a body
before it knows who sent it).

The largest valid body is computed from the API's own schemas, as a browser's
`JSON.stringify` writes it: every array at its `maxItems`, every string at its
`maxLength` and every character at six bytes (a control character's `\\u00XX`,
the widest it writes; Cyrillic takes two). A field with no bound fails here,
rather than being guessed. Money and lengths are a pattern of digits: at most
13 characters as the app writes them, though the pattern lets leading zeros
past that, which no client sends.
"""

from __future__ import annotations

import json
import re
from functools import cache
from pathlib import Path
from typing import Any

from app.api.v1.client_errors import MAX_BODY_BYTES
from app.core.config import Settings
from app.main import create_app

CADDYFILE = Path(__file__).resolve().parents[3] / "infra" / "Caddyfile"
UNBOUNDED = 10**12
# A decimal's pattern (pydantic's, for `max_digits`/`decimal_places`).
DIGITS = "^(?!^[-+.]*$)[+-]?0*"


class UnboundedError(AssertionError):
    pass


@cache
def _openapi() -> dict[str, Any]:
    settings = Settings(app_env="local", session_secret="edge-bodies-secret-at-least-32-bytes")
    return create_app(settings).openapi()


def _largest(node: dict[str, Any], schemas: dict[str, Any], where: str) -> int:
    if "$ref" in node:
        name = node["$ref"].rsplit("/", 1)[1]
        return _largest(schemas[name], schemas, name)
    for key in ("anyOf", "oneOf", "allOf"):
        if key in node:
            return max(_largest(option, schemas, where) for option in node[key])
    if "enum" in node:
        return max(len(json.dumps(v, ensure_ascii=False).encode()) for v in node["enum"])
    if "const" in node:
        return len(json.dumps(node["const"], ensure_ascii=False).encode())
    kind = node.get("type")
    if kind == "object" or "properties" in node:
        properties = node.get("properties", {})
        if node.get("additionalProperties") not in (None, False):
            raise UnboundedError(f"{where}: an open object")
        inner = sum(
            len(json.dumps(name).encode()) + 1 + _largest(value, schemas, f"{where}.{name}")
            for name, value in properties.items()
        )
        return 2 + inner + max(len(properties) - 1, 0)
    if kind == "array":
        if "maxItems" not in node:
            raise UnboundedError(f"{where}: an array with no maxItems")
        items = node["maxItems"]
        return 2 + items * _largest(node.get("items", {}), schemas, where) + max(items - 1, 0)
    if kind == "string":
        if node.get("format") == "uuid":
            return 38
        if node.get("format") == "date-time":
            return 40
        if node.get("format") == "date":
            return 12
        if "maxLength" in node:
            return 2 + 6 * node["maxLength"]
        if node.get("pattern", "").startswith(DIGITS):
            return 24
        raise UnboundedError(f"{where}: a string with no maxLength")
    if kind in ("integer", "number"):
        return 24
    if kind == "boolean":
        return 5
    if kind == "null":
        return 4
    raise UnboundedError(f"{where}: {node or 'any value'}")


def _bodies() -> dict[str, int]:
    """Each path that takes a body (`POST /api/v1/…`), and its largest."""
    spec = _openapi()
    schemas = spec["components"]["schemas"]
    largest: dict[str, int] = {}
    for path, operations in spec["paths"].items():
        for method, operation in operations.items():
            body = operation.get("requestBody")
            if body is None:
                continue
            schema = body["content"]["application/json"]["schema"]
            try:
                largest[f"{method.upper()} {path}"] = _largest(schema, schemas, path)
            except UnboundedError as unbounded:
                largest[f"{method.upper()} {path}"] = UNBOUNDED
                largest[f"{method.upper()} {path} ({unbounded})"] = UNBOUNDED
    return largest


def _bytes(size: str) -> int:
    """Caddy's sizes, as go-humanize reads them: KB and MB are powers of ten."""
    number, unit = re.fullmatch(r"(\d+)(KB|MB)", size).groups()  # type: ignore[union-attr]
    return int(number) * {"KB": 1000, "MB": 1000 * 1000}[unit]


def _edge() -> tuple[list[str], int, int]:
    """The stock file's paths, their limit and every other path's limit."""
    text = CADDYFILE.read_text()
    stock = re.search(r"^\s*@stockFile path (.+)$", text, re.M)
    other = re.search(r"^\s*@otherBody not path (.+)$", text, re.M)
    assert stock and other, "the Caddyfile names the stock file's paths twice"
    assert stock.group(1).split() == other.group(1).split()
    caps = {
        name: _bytes(size)
        for name, size in re.findall(r"request_body @(\w+) \{\s*max_size (\w+)\s*\}", text)
    }
    assert set(caps) == {"stockFile", "otherBody"}, caps
    assert "request_body {" not in text, "a limit for every path would apply on top of both"
    return stock.group(1).split(), caps["stockFile"], caps["otherBody"]


def _matches(pattern: str, path: str) -> bool:
    """Caddy's path matcher: exact, `*` in the middle standing for one
    segment's characters (`path.Match`)."""
    concrete = re.sub(r"\{[^}]+\}", "x", path)
    return re.fullmatch("[^/]*".join(map(re.escape, pattern.split("*"))), concrete) is not None


def test_only_the_stock_file_is_let_through_a_megabyte():
    stock_paths, stock_cap, other_cap = _edge()
    assert stock_cap == 1_000_000
    assert other_cap == 64_000
    carrying_a_file = {
        name.split(" ", 1)[1]
        for name in _bodies()
        if name.startswith("POST ")
        and name.split(" ", 1)[1] in {"/api/v1/snapshots", "/api/v1/snapshots/{snapshot_id}/parts"}
    }
    # The two paths a part of a parser's file is sent to (ADR-0014 §11), and
    # no other.
    assert carrying_a_file == {"/api/v1/snapshots", "/api/v1/snapshots/{snapshot_id}/parts"}
    for path in carrying_a_file:
        assert any(_matches(pattern, path) for pattern in stock_paths), path
    for name in _bodies():
        path = name.split(" ", 2)[1]
        if path not in carrying_a_file:
            assert not any(_matches(pattern, path) for pattern in stock_paths), path


def test_every_other_path_fits_under_the_smaller_limit():
    stock_paths, _, other_cap = _edge()
    over = {
        name: size
        for name, size in _bodies().items()
        if not any(_matches(pattern, name.split(" ", 2)[1]) for pattern in stock_paths)
        and size > other_cap
    }
    assert over == {}, f"bodies past the edge's {other_cap} bytes: {over}"
    # Read outside the schemas, with its own limit.
    assert MAX_BODY_BYTES <= other_cap


def test_the_largest_body_is_measured_as_written():
    """The arithmetic, on what it reads: an array of two strings of three."""
    schema = {
        "type": "object",
        "properties": {
            "a": {"type": "array", "maxItems": 2, "items": {"maxLength": 3, "type": "string"}}
        },
    }
    written = json.dumps({"a": ["\u0001" * 3, "\u0001" * 3]}, separators=(",", ":"))
    assert _largest(schema, {}, "test") == len(written.encode()) == 49
    assert _matches("/api/v1/snapshots/*/parts", "/api/v1/snapshots/{snapshot_id}/parts")
    assert not _matches("/api/v1/snapshots/*/parts", "/api/v1/snapshots/a/b/parts")
    assert not _matches("/api/v1/snapshots", "/api/v1/snapshots/{snapshot_id}/approve")

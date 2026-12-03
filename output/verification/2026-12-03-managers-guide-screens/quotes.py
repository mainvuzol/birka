"""Where each «…» of the managers' guide stands in the screens' code.

Stricter than check_guides.py, which passes a quote any source file holds,
a comment included: here a quote counts only on a line of code (not a
comment), and a quote holding another («Склад «…»») is read up to its
inner one, which check_guides.py skips. Prints each quote with the files
and lines that hold it; exit 1, naming each, if any stands on none.

A quote held only as a component's label (`label=`, `label:`,
`aria-label=`) is marked «label only»: such a label may be drawn (a
keypad's, a segment's) or read aloud alone (a search field's), so each is
looked at by hand. A search field's label is never drawn: its placeholder
is what shows.

Run from the repo root: python -I quotes.py <root>
"""
import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
GUIDE = ROOT / ".ai/project-memory/managers-stock-uk.md"
COMMENT = ("//", "*", "/*", "{/*")


def quotes(text: str) -> list[str]:
    """Each outermost «…», nested ones kept inside it."""
    found, depth, start = [], 0, 0
    for at, char in enumerate(text):
        if char == "«":
            if depth == 0:
                start = at + 1
            depth += 1
        elif char == "»" and depth:
            depth -= 1
            if depth == 0:
                found.append(" ".join(text[start:at].split()))
    return found


code: dict[str, list[tuple[int, str]]] = {}
for path in sorted((ROOT / "frontend/src").rglob("*.ts*")):
    lines = path.read_text().splitlines()
    code[str(path.relative_to(ROOT / "frontend/src"))] = [
        (n, line) for n, line in enumerate(lines, 1)
        if not line.strip().startswith(COMMENT)
    ]

missing = []
seen = set()
all_quotes = quotes(GUIDE.read_text())
for quote in all_quotes:
    probe = quote.split("…")[0].split("«")[0].rstrip(" .")
    if not probe or probe in seen:
        continue
    seen.add(probe)
    hits = [f"{name}:{n}" for name, lines in code.items() for n, line in lines if probe in line]
    lines_hit = [line for lines in code.values() for _, line in lines if probe in line]
    only = bool(lines_hit) and all(re.search(r"(aria-label|label)=|label:", l) for l in lines_hit)
    print(f"«{quote}» — {', '.join(hits[:4]) or 'NONE'}{' …' if len(hits) > 4 else ''}{'  [label only]' if only else ''}")
    if not hits:
        missing.append(quote)
print(f"{len(all_quotes)} quotes, {len(seen)} different, {len(missing)} on no line of code")
for quote in missing:
    print("MISS", quote)
sys.exit(1 if missing else 0)

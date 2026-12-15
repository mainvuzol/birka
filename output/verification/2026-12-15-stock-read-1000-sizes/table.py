"""The stock read's six cases across the readings in this folder: median
and p95 per run, side by side. Usage: python table.py [file …]"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
LINE = re.compile(r"^(GET /catalog/stock-options.*?)\s+n=\s*(\d+)\s+p50=\s*([\d.]+)\s+p95=\s*([\d.]+)\s+p99=\s*([\d.]+)\s+max=\s*([\d.]+)\s+(\w+)")

files = [Path(f) for f in sys.argv[1:]] or sorted(HERE.glob("*-[123].txt"))
rows: dict[str, dict[str, tuple[str, str, str]]] = {}
for f in files:
    for line in f.read_text().splitlines():
        m = LINE.match(line)
        if m:
            rows.setdefault(m[1].strip(), {})[f.stem] = (m[3], m[4], m[7])
names = [f.stem for f in files]
for case, by in rows.items():
    print(case)
    for name in names:
        p50, p95, verdict = by.get(name, ("-", "-", "-"))
        print(f"  {name:<22} p50 {p50:>7}  p95 {p95:>7}  {verdict}")

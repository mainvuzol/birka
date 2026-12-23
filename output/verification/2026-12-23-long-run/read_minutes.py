"""The long run in a table: ten minutes a row. Usage: read_minutes.py <minutes.jsonl>"""

import json
import sys
from pathlib import Path
from statistics import median

rows = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines()]
minutes = [row for row in rows if "minute" in row]
steady, last = [], []
again = next((i for i, row in enumerate(rows) if "the API started again" in row), len(rows))
for i, row in enumerate(rows):
    if "minute" in row:
        (steady if i < again else last).append(row)
print("| Minutes | Requests | p50, ms | p95, ms | p99, ms | Sale p95, ms | Search p95, ms | API memory, MB | Files open |")
print("|---|---|---|---|---|---|---|---|---|")
for at in range(0, len(steady), 10):
    ten = steady[at : at + 10]
    mid = lambda key: f"{median(m[key] for m in ten):.0f}"  # noqa: E731
    kind = lambda name: f"{median(m['kinds'][name][2] for m in ten if name in m['kinds']):.0f}"  # noqa: E731
    memory = [m["memory"]["anon_mb"] for m in ten]
    print(f"| {at + 1}–{at + len(ten)} | {sum(m['n'] for m in ten)} | {mid('p50')} | {mid('p95')} | {mid('p99')} | {kind('sale')} "
          f"| {kind('search')} | {min(memory):.0f}–{max(memory):.0f} | {max(m['memory']['fds'] for m in ten)} |")
for row in last:
    print(f"\nAfter the restart: p50 {row['p50']}, p95 {row['p95']}, p99 {row['p99']} ms, memory {row['memory']['anon_mb']} MB")
print(f"\nThe most memory at any moment: {max(m['anon_most'] for m in minutes)} MB of 768; the slowest request {max(m['max'] for m in minutes):.0f} ms")
for row in rows:
    if "minute" not in row:
        print(json.dumps(row, ensure_ascii=False))

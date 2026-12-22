"""The series' figures: each run's p95 and the median p50, and what the stack used."""
import json, re, statistics, sys
from pathlib import Path
out = Path(sys.argv[1])
def rows(f):
    t = f.read_text(); return {r["case"]: r for r in json.loads(t[t.rindex("\n[\n"):])}
runs = {v: [rows(out / f"{v}-{n}.txt") for n in (1, 2, 3)] for v in ("before", "now")}
print("| Case | Before, p95 | Now, p95 | p50, before / now (median of 3) | Budget |\n|---|---|---|---|---|")
for case in runs["now"][0]:
    p = {v: ", ".join(f"{r[case]['p95']:.1f}" for r in rs) for v, rs in runs.items()}
    m = {v: statistics.median(r[case]["p50"] for r in rs) for v, rs in runs.items()}
    print(f"| {case} | {p['before']} | {p['now']} | {m['before']:.1f} / {m['now']:.1f} | {runs['now'][0][case]['budget']:.0f} ms |")
for v, rs in runs.items():
    print(v, "all pass:", all(r["verdict"] == "pass" and r["gated"] for x in rs for r in x.values()), "cases", [len(x) for x in rs],
          "worst read", max((r["p95"], c) for x in rs for c, r in x.items() if c.startswith("GET")),
          "worst sale", max((r["p95"], c) for x in rs for c, r in x.items() if c.startswith("POST")))
    for n in (1, 2, 3):
        peak = {}
        for line in (out / f"{v}-{n}.txt.stats").read_text().splitlines():
            _, name, cpu, mem = line.split("\t"); s = name.split("-")[-2]
            m = re.match(r"([\d.]+)(\w+)", mem); mib = float(m[1]) * (1024 if m[2] == "GiB" else 1)
            c, k = peak.get(s, (0, 0)); peak[s] = (max(c, float(cpu[:-1])), max(k, mib))
        head = (out / f"{v}-{n}.txt").read_text().splitlines()
        print("  ", n, peak, [l for l in (out / f"{v}-{n}.txt.stack").read_text().splitlines() if "OOM" in l and ("true" in l or "restarts=0" not in l)] or "none killed", next(l for l in head if l.startswith("postgresql"))[:32])

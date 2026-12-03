#!/bin/zsh
# Every case's p95 in CI's hot-path job, over the last 200 CI runs (main and
# pull requests) that finished the job, newest first. Reads each job's log
# once and writes one JSON line per run: when, commit, event, CPUs, and each
# case's p95 and verdict as the job printed them.
# Usage: ci-hot-path-p95.sh <scratch dir> > ci-hot-path-p95-runs.jsonl
# (needs gh, Python 3.10+).
S=${1:?scratch directory}
mkdir -p $S/trend
cd "$(git rev-parse --show-toplevel)"
gh run list --repo mainvuzol/birka --workflow ci.yml --limit 200 \
  --json databaseId,headSha,event,createdAt > $S/trend/runs200.json
${PYTHON:-python3} -I - "$S" <<'EOF'
import json, subprocess, sys, re
S = sys.argv[1]
for r in json.load(open(f"{S}/trend/runs200.json")):
    jobs = json.loads(subprocess.run(
        ["gh", "run", "view", str(r["databaseId"]), "--repo", "mainvuzol/birka", "--json", "jobs"],
        capture_output=True, text=True).stdout or '{"jobs":[]}')["jobs"]
    hot = [j for j in jobs if j["name"].startswith("hot path") and j["conclusion"] in ("success", "failure")]
    if not hot:
        continue
    log = subprocess.run(
        ["gh", "api", "--allow-escape-sequences", f"repos/mainvuzol/birka/actions/jobs/{hot[0]['databaseId']}/logs"],
        capture_output=True, text=True).stdout
    log = re.sub(r"\x1b\[[0-9;]*m", "", log)
    cpus = re.search(r"gate: [^;]+; (\d+) CPUs", log)
    cases = {}
    for line in log.splitlines():
        m = re.search(r"((?:GET|POST) \S.*?)\s+n=\s*\d+\s+p50=\s*([\d.]+)\s+p95=\s*([\d.]+).*?(pass|FAIL)", line)
        if m:
            cases[m.group(1).strip()] = {"p95": float(m.group(3)), "verdict": m.group(4)}
    if cases:
        print(json.dumps({"created": r["createdAt"], "sha": r["headSha"][:8], "event": r["event"],
                          "cpus": int(cpus.group(1)) if cpus else None, "cases": cases}, ensure_ascii=False))
EOF

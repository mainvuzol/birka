#!/bin/zsh
# The `hot-path` job's figures from several CI runs of one commit on main.
# Starts CI by hand, waits for that job alone, keeps its artifact, and stops
# the run it started, so the runner is not held by journeys nobody reads. The
# last run is let through to its end. Usage: collect.sh <how many> <out dir>
set -u
N=$1; OUT=${2:A}; mkdir -p $OUT; cd ${0:A:h}/../../..
latest() { gh run list --workflow ci.yml --branch main --event workflow_dispatch --limit 1 --json databaseId -q '.[0].databaseId'; }
hot() { gh run view $1 --json jobs -q '.jobs[]|select(.name|startswith("hot path"))|.status+" "+.conclusion' 2>/dev/null; }
# A push to main is still being read: starting another would cancel it.
while [ -n "$(gh run list --workflow ci.yml --branch main --json status -q '.[]|select(.status!="completed")|.status')" ]; do sleep 60; done
for i in $(seq $N); do
  before=$(latest); gh workflow run ci.yml --ref main >/dev/null || exit 1
  for w in $(seq 20); do sleep 5; run=$(latest); [ "$run" != "$before" ] && break; done
  [ "$run" = "$before" ] && { echo "$i: no run appeared"; exit 1; }
  sleep 100
  for w in $(seq 40); do s=$(hot $run); [[ $s == completed* ]] && break; sleep 20; done
  gh run download $run -n hot-path -D $OUT/$run && echo "$(date +%T) $i: run $run, hot path $s"
  if [ $i -lt $N ]; then gh run cancel $run >/dev/null; while [ "$(gh run view $run --json status -q .status)" != completed ]; do sleep 10; done; fi
done
echo COLLECTED

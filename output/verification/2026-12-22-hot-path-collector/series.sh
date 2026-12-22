#!/bin/zsh
# main (`5427c94`) and the same with what the API loads at its start set
# aside from the garbage collector, in turns: b n n b b n. The stand, the
# server's own stack on two CPUs, is ../2026-12-22-hot-path-pool/stand.
# Usage: series.sh <a folder with the clones `before` and `now`> <out dir>
export PATH=$HOME/.docker/bin:$PATH PYTHON=${PYTHON:-$HOME/.cache/birka-runtime/python/bin/python}
RUN=${0:A:h}/../2026-12-22-hot-path-pool/stand/run.sh
export STAND_POOL=5 STAND_OVERFLOW=5 BIRKA_BACKUP_DIR=${2:A}/backups; mkdir -p $BIRKA_BACKUP_DIR
for r in before:1 now:1 now:2 before:2 before:3 now:3; do
  echo "$(date +%T) $r; load $(sysctl -n vm.loadavg)"
  BIRKA_STAND_REPO=${1:A}/${r%%:*} $RUN ${2:A}/${r%%:*}-${r##*:}.txt; echo "$(date +%T) $r exit=$?"
done
echo SERIES DONE

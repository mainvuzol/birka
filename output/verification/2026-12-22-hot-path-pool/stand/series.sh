#!/bin/zsh
# The same commit, its ten database connections kept two ways, in turns:
# 5 kept and 5 opened when needed (before), all 10 kept (now).
# Usage: series.sh <a clone at the commit> <out dir>
export PATH=$HOME/.docker/bin:$PATH PYTHON=${PYTHON:-$HOME/.cache/birka-runtime/python/bin/python}
S=${0:A:h}
export BIRKA_STAND_REPO=${1:A} BIRKA_BACKUP_DIR=${2:A}/backups; mkdir -p $BIRKA_BACKUP_DIR
for r in before:1 now:1 now:2 before:2 before:3 now:3; do
  case ${r%%:*} in before) export STAND_POOL=5 STAND_OVERFLOW=5 ;; now) export STAND_POOL=10 STAND_OVERFLOW=0 ;; esac
  echo "$(date +%T) $r pool $STAND_POOL + $STAND_OVERFLOW; load $(sysctl -n vm.loadavg)"
  $S/run.sh ${2:A}/${r%%:*}-${r##*:}.txt; echo "$(date +%T) $r exit=$?"
done
echo SERIES DONE

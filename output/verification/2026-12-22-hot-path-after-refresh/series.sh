#!/bin/zsh
# Before and now on the server's own stack, in turns: b n n b b n.
export PATH=$HOME/.docker/bin:$PATH PYTHON=$HOME/.cache/birka-runtime/python/bin/python
S=${0:A:h}
export BIRKA_BACKUP_DIR=$S/backups; mkdir -p $S/backups
for r in before:1 now:1 now:2 before:2 before:3 now:3; do
  v=${r%%:*}; n=${r##*:}
  echo "$(date +%T) $v-$n start; load $(sysctl -n vm.loadavg)"
  BIRKA_STAND_REPO=$S/$v $S/stand/run.sh $S/out/$v-$n.txt; echo "$(date +%T) $v-$n exit=$?"
done
echo SERIES DONE

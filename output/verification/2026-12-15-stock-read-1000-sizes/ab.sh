#!/bin/zsh
# The till's stock read with 1 000 sizes kept (2026-12-15): main before #291
# (`957ae10`, the order a `CASE` of one branch a size) against main
# (`48f1f46`, one array read by `array_position`), each its own backend
# exported from git, read alternately on the laptop's host, three times for
# each place of the stocked sizes (first, last): twelve readings.
# Usage: ab.sh  (needs the runtime and its unit cluster)
set -u
P=${0:A:h}
R=$(git -C $P rev-parse --show-toplevel)
T=$(mktemp -d)
for rev in 957ae10 48f1f46; do
  mkdir -p $T/$rev
  git -C $R archive $rev backend | tar -x -C $T/$rev
done
for place in first last; do
  for run in 1 2 3; do
    $P/reading.sh $P/before-291-$place-$run.txt $T/957ae10/backend $place; echo "before-291 $place $run: exit $?"
    $P/reading.sh $P/now-$place-$run.txt $T/48f1f46/backend $place; echo "now $place $run: exit $?"
  done
done
rm -rf $T

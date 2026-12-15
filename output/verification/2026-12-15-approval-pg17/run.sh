#!/bin/zsh
# The 5 000-answer approval on the server's own PostgreSQL 17 (2026-12-15):
# the image compose pins, in Docker on this Mac, under the database's compose
# memory limit and on two of Docker's CPUs as on a 2-vCPU server; the app in
# process on the host, as the 2026-10-09 method runs it. Both modes, three
# runs each, then the 2026-10-08 method on the laptop's PostgreSQL 16 the same
# hour, to tell the version from the machine.
# Usage: run.sh  (from anywhere; needs ~/.docker/bin and the runtime Python)
set -u
P=${0:A:h}
R=$(git -C $P rev-parse --show-toplevel)
RT=$HOME/.cache/birka-runtime
PY=$RT/python/bin/python
D=$HOME/.docker/bin/docker
IMAGE=postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24
METHOD=$R/output/verification/2026-10-09-json-import-approval-by-size/measure_by_size.py
NAME=birka-approval-pg17
PASS=$(openssl rand -hex 16)

fresh_pg17() {
  $D rm -f $NAME >/dev/null 2>&1
  $D run -d --name $NAME --cpuset-cpus 0,1 --memory 1g --memory-swap 1g \
    -e POSTGRES_USER=birka -e POSTGRES_PASSWORD=$PASS -e POSTGRES_DB=birka_json_perf \
    -p 127.0.0.1:55450:5432 $IMAGE postgres -c log_error_verbosity=terse >/dev/null
  for i in $(seq 60); do $D exec $NAME pg_isready -q -U birka -d birka_json_perf && break; sleep 1; done
  sleep 2
}

# The method seeds a database already migrated (it does not migrate itself).
migrated() {  # <url>
  (cd $R/backend && BIRKA_DATABASE_URL=$1 $PY -m alembic upgrade head >/dev/null) || { echo "MIGRATE FAILED"; exit 1; }
}

run_pg17() {  # <mode: stated|by-size> <out folder>
  fresh_pg17
  migrated postgresql+asyncpg://birka:$PASS@127.0.0.1:55450/birka_json_perf
  (cd $R/backend && BIRKA_PERF_DATABASE_URL=postgresql+asyncpg://birka:$PASS@127.0.0.1:55450/birka_json_perf \
    BIRKA_PERF_OUTPUT=$2 MODE=${1:#by-size} $PY $METHOD)
  echo "pg17 $1: exit $?"
  $D rm -f $NAME >/dev/null
}

cd $P
run_pg17 by-size $P/pg17-by-size
run_pg17 stated $P/pg17-stated

# The same hour on the laptop's PostgreSQL 16 (the unit cluster), the
# 2026-10-08 method, a disposable database.
PGBIN=$RT/python/lib/python3.12/site-packages/pgserver/pginstall/bin
$RT/helpers/unit-start.sh >/dev/null
$PGBIN/dropdb -h 127.0.0.1 -p 55446 -U birka_review --if-exists birka_json_perf
$PGBIN/createdb -h 127.0.0.1 -p 55446 -U birka_review birka_json_perf
migrated postgresql+asyncpg://birka_review@127.0.0.1:55446/birka_json_perf
(cd $R/backend && BIRKA_PERF_DATABASE_URL=postgresql+asyncpg://birka_review@127.0.0.1:55446/birka_json_perf \
  BIRKA_PERF_OUTPUT=$P/pg16-stated MODE=stated $PY $METHOD)
echo "pg16 stated: exit $?"
$PGBIN/dropdb -h 127.0.0.1 -p 55446 -U birka_review --if-exists birka_json_perf

#!/bin/zsh
# The ledger's ceiling on the server's own PostgreSQL 17 (2026-12-15), and on
# the laptop's PostgreSQL 16 the same hour to tell the version from the
# method: read_ceiling.py on each, twice on 17; then approve_around.py on 17 just
# under and just over what 17 takes. The image compose pins, in Docker on this
# Mac under the database's compose memory limit; the app in process on the
# host. Nothing here is timed against a rule: the refusal is the statement's.
# Usage: run.sh <under> <over>  (needs ~/.docker/bin and the runtime Python)
set -u
P=${0:A:h}
R=$(git -C $P rev-parse --show-toplevel)
RT=$HOME/.cache/birka-runtime
PY=$RT/python/bin/python
D=$HOME/.docker/bin/docker
IMAGE=postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24
NAME=birka-ceiling-pg17
PASS=$(openssl rand -hex 16)
URL17=postgresql+asyncpg://birka:$PASS@127.0.0.1:55451/birka_ceiling

fresh_pg17() {
  $D rm -f $NAME >/dev/null 2>&1
  $D run -d --name $NAME --cpuset-cpus 0,1 --memory 1g --memory-swap 1g \
    -e POSTGRES_USER=birka -e POSTGRES_PASSWORD=$PASS -e POSTGRES_DB=birka_ceiling \
    -p 127.0.0.1:55451:5432 $IMAGE postgres -c log_error_verbosity=terse >/dev/null
  for i in $(seq 60); do $D exec $NAME pg_isready -q -U birka -d birka_ceiling && break; sleep 1; done
  sleep 2
}

migrated() {  # <url>
  (cd $R/backend && BIRKA_DATABASE_URL=$1 $PY -m alembic upgrade head >/dev/null) || { echo "MIGRATE FAILED"; exit 1; }
}

cd $R/backend
fresh_pg17
migrated $URL17
{
  BIRKA_DATABASE_URL=$URL17 $PY $P/read_ceiling.py "pinned PostgreSQL 17 in Docker, first"
  BIRKA_DATABASE_URL=$URL17 $PY $P/read_ceiling.py "pinned PostgreSQL 17 in Docker, again"
} | tee $P/bisect-pg17.txt

PGBIN=$RT/python/lib/python3.12/site-packages/pgserver/pginstall/bin
$RT/helpers/unit-start.sh >/dev/null
$PGBIN/dropdb -h 127.0.0.1 -p 55446 -U birka_review --if-exists birka_ceiling
$PGBIN/createdb -h 127.0.0.1 -p 55446 -U birka_review birka_ceiling
URL16=postgresql+asyncpg://birka_review@127.0.0.1:55446/birka_ceiling
migrated $URL16
BIRKA_DATABASE_URL=$URL16 $PY $P/read_ceiling.py "laptop PostgreSQL 16" | tee $P/bisect-pg16.txt
$PGBIN/dropdb -h 127.0.0.1 -p 55446 -U birka_review --if-exists birka_ceiling

if [ $# -eq 2 ]; then
  fresh_pg17
  migrated $URL17
  BIRKA_PERF_DATABASE_URL=$URL17 BIRKA_PERF_OUTPUT=$P/approvals-pg17 $PY $P/approve_around.py $1 $2 >/dev/null
  echo "approvals: exit $?"
fi
$D rm -f $NAME >/dev/null

#!/bin/zsh
# One hot-path reading in an organization keeping 1 000 sizes (with_sizes.py),
# every case gated (BIRKA_PERF_GATE=all, the release reading), on a fresh
# database in the isolated unit cluster (55446), the API in its `ci`
# environment on 58043: the 2026-12-15 A/B's reading.sh, the harness run
# through with_sizes.py. Usage: reading.sh <out-file> <backend dir> <first|last>
set -u
R=$HOME/.cache/birka-runtime
PGBIN=$R/python/lib/python3.12/site-packages/pgserver/pginstall/bin
OUT=${1:A}; BACKEND=${2:A}; PLACE=$3  # absolute: the script works from backend/
HERE=${0:A:h}
DB=birka_perf  # the harness seeds no other name
$R/helpers/unit-start.sh >/dev/null || exit 1
$PGBIN/dropdb -h 127.0.0.1 -p 55446 -U birka_review --if-exists $DB
$PGBIN/createdb -h 127.0.0.1 -p 55446 -U birka_review $DB || exit 1
URL=postgresql+asyncpg://birka_review@127.0.0.1:55446/$DB
cd $BACKEND
BIRKA_DATABASE_URL=$URL $R/python/bin/python -m alembic upgrade head > $OUT.migrate 2>&1 || { echo MIGRATE FAILED; exit 1; }
TOKEN="123456:TEST-TOKEN-not-a-real-secret"
BIRKA_DATABASE_URL=$URL BIRKA_APP_ENV=ci BIRKA_TELEGRAM_BOT_TOKEN=$TOKEN BIRKA_SESSION_SECRET=ci-perf-session-secret-long-enough-32 BIRKA_LOG_JSON=false BIRKA_SIGN_INS_PER_MINUTE=100000 BIRKA_SIGN_IN_BURST=100000 BIRKA_REQUESTS_PER_MINUTE_PER_PERSON=100000 BIRKA_REQUEST_BURST_PER_PERSON=100000 BIRKA_HEAVY_REQUESTS_PER_MINUTE_PER_PERSON=100000 BIRKA_HEAVY_REQUEST_BURST_PER_PERSON=100000 \
  $R/python/bin/python -m uvicorn app.main:app --app-dir $BACKEND --host 127.0.0.1 --port 58043 > $OUT.api 2>&1 &
API=$!
for i in $(seq 1 30); do curl -sf http://127.0.0.1:58043/api/v1/health >/dev/null && break; sleep 1; done
BIRKA_PERF_DATABASE_URL=$URL BIRKA_PERF_API_URL=http://127.0.0.1:58043 BIRKA_TELEGRAM_BOT_TOKEN=$TOKEN BIRKA_PERF_GATE=all \
  SIZES_PLACE=$PLACE $R/python/bin/python $HERE/with_sizes.py > $OUT 2>&1
STATUS=$?
kill $API; wait $API 2>/dev/null
$PGBIN/dropdb -h 127.0.0.1 -p 55446 -U birka_review --if-exists $DB
rm -f $OUT.migrate
exit $STATUS

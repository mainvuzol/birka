#!/bin/zsh
# The 5 000-answer approval as a server runs it (2026-12-15): the app in a
# container beside PostgreSQL 17 on one Docker network, both on the same two
# of Docker's CPUs, each under its compose memory limit (768 MiB, 1 GiB). The
# first reading reached PostgreSQL from this Mac through Docker's loopback
# port forward, one round trip per statement; a server's API reaches it over
# the compose network. First a round trip timed both ways.
# The image is the server's own `ops` image of main (built by the server-stack
# reading); it has no httpx, which the method calls the app through, so this
# Mac's runtime lends it httpx and httpcore, read-only (pure Python).
# Usage: run-in-docker.sh  (needs ~/.docker/bin and the runtime Python)
set -u
P=${0:A:h}
R=$(git -C $P rev-parse --show-toplevel)
RT=$HOME/.cache/birka-runtime
SP=$RT/python/lib/python3.12/site-packages
D=$HOME/.docker/bin/docker
IMAGE=postgres:17-alpine@sha256:b0f9560a2de083e2cc7382e75f808c7381a32852a7ec49117deedb300e552b24
APP=birka-edge-check-ops
NET=birka-approval-net
NAME=birka-approval-pg17
PASS=$(openssl rand -hex 16)
URL=postgresql+asyncpg://birka:$PASS@$NAME:5432/birka_json_perf

fresh_pg17() {
  $D rm -f $NAME >/dev/null 2>&1
  $D run -d --name $NAME --network $NET --cpuset-cpus 0,1 --memory 1g --memory-swap 1g \
    -e POSTGRES_USER=birka -e POSTGRES_PASSWORD=$PASS -e POSTGRES_DB=birka_json_perf \
    -p 127.0.0.1:55450:5432 $IMAGE postgres -c log_error_verbosity=terse >/dev/null
  for i in $(seq 60); do $D exec $NAME pg_isready -q -U birka -d birka_json_perf && break; sleep 1; done
  sleep 2
}

app() {  # <command…>: in the server's image, on the network, as the API is pinned
  $D run --rm --network $NET --cpuset-cpus 0,1 --memory 768m --memory-swap 768m \
    -v $SP/httpx:/lent/httpx:ro -v $SP/httpcore:/lent/httpcore:ro \
    -v $R/output/verification/2026-10-09-json-import-approval-by-size:/method:ro -v $P:/out \
    -e PYTHONPATH=/lent -e BIRKA_DATABASE_URL=$URL -e BIRKA_PERF_DATABASE_URL=$URL \
    -e MODE=${MODE:-} -e BIRKA_PERF_OUTPUT=/out/${OUTNAME:-unused} \
    --entrypoint "$1" $APP "${@:2}"
}

ROUND_TRIPS='
import asyncio, os, sys, time, asyncpg
async def main(dsn):
    c = await asyncpg.connect(dsn)
    for _ in range(200): await c.fetchval("SELECT 1")
    t = time.perf_counter()
    for _ in range(5000): await c.fetchval("SELECT 1")
    took = time.perf_counter() - t
    await c.close()
    print(f"{sys.argv[2]}: 5 000 round trips in {took:.2f} s, {took / 5:.3f} ms each")
asyncio.run(main(sys.argv[1]))
'

$D network rm $NET >/dev/null 2>&1
$D network create $NET >/dev/null
fresh_pg17
{
  $RT/python/bin/python -c "$ROUND_TRIPS" "postgresql://birka:$PASS@127.0.0.1:55450/birka_json_perf" \
    "this Mac, through Docker's port forward"
  app python -c "$ROUND_TRIPS" "postgresql://birka:$PASS@$NAME:5432/birka_json_perf" \
    "a container on the same Docker network"
} | tee $P/round-trips.txt

for mode in stated by-size; do
  fresh_pg17
  app alembic upgrade head >/dev/null 2>&1 || { echo "MIGRATE FAILED"; exit 1; }
  MODE=${mode:#by-size} OUTNAME=docker-pg17-$mode app python /method/measure_by_size.py > /dev/null 2>&1
  echo "in docker, pg17 $mode: exit $?; $(tail -1 $P/docker-pg17-$mode/run.txt)"
  $D rm -f $NAME >/dev/null
done
$D network rm $NET >/dev/null

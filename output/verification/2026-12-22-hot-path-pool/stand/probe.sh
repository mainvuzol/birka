#!/bin/zsh
# As run.sh, with probe.py in the harness's place: the reads twice over, against the server's own stack in
# Docker, Caddy, API and PostgreSQL pinned to two CPUs; a fresh database each
# run, migrated and given the app's role from `ops` as the runbook does.
# 2026-12-15: the code read is a clone (BIRKA_STAND_REPO), not this checkout,
# and the session secret is made for the run: a `production` API refuses one
# written in the repository since #293.
# Usage: run.sh <out-file> [override-1cpu.yml]; needs docker compose on PATH and
# the backend's Python (PYTHON=…). Writes <out>, <out>.stats (docker stats every
# ~2 s), <out>.stack (ps, versions, OOM flags).
set -u
P=${0:A:h}
R=${BIRKA_STAND_REPO:?a clone at the commit to read}
OUT=${1:A}
OVR=${2:-override.yml}  # override-1cpu.yml: the same stack on one CPU
export COMPOSE_PROJECT_NAME=birka-edge-check \
  COMPOSE_FILE=docker-compose.yml:$P/$OVR \
  BIRKA_BACKUP_DIR=${BIRKA_BACKUP_DIR:-/tmp/birka-perf-backups} \
  POSTGRES_PASSWORD=ci-perf POSTGRES_DB=birka_perf \
  BIRKA_APP_DB_PASSWORD=ci-perf-app-role-password-long-enough-32 \
  BIRKA_TELEGRAM_BOT_TOKEN="123456:TEST-TOKEN-not-a-real-secret" \
  BIRKA_SESSION_SECRET=$(openssl rand -base64 48) \
  BIRKA_DOMAIN=http://127.0.0.1 \
  BIRKA_RELEASE=$(git -C $R rev-parse HEAD)
cd $R/infra
docker compose --profile ops down -v --remove-orphans >/dev/null 2>&1
docker compose up -d --build caddy > $OUT.up 2>&1 || { echo "UP FAILED"; tail -20 $OUT.up; exit 1; }
for i in $(seq 60); do curl -fsS http://127.0.0.1:58080/api/v1/health >/dev/null 2>&1 && break; sleep 2; done
docker compose --profile ops run --rm --no-deps ops alembic upgrade head >> $OUT.up 2>&1 || { echo "MIGRATE FAILED"; exit 1; }
docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role >> $OUT.up 2>&1 || { echo "APP ROLE FAILED"; exit 1; }
for i in $(seq 30); do curl -fsS http://127.0.0.1:58080/api/v1/ready >/dev/null 2>&1 && break; sleep 2; done
curl -fsS http://127.0.0.1:58080/api/v1/ready >/dev/null || { echo "NOT READY"; exit 1; }
{
  echo "docker: $(docker info --format '{{.ServerVersion}}, VM {{.NCPU}} CPUs, {{.MemTotal}} bytes')"
  docker compose ps --format '{{.Name}} {{.Image}} {{.Status}}'
  for s in caddy api db; do
    c=$(docker compose ps -q $s)
    echo "$s: cpuset=$(docker inspect -f '{{.HostConfig.CpusetCpus}}' $c) memory=$(docker inspect -f '{{.HostConfig.Memory}}' $c)"
  done
} > $OUT.stack
( while true; do docker stats --no-stream --format '{{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}' \
    $(docker compose ps -q caddy api db) | sed "s/^/$(date +%s)\t/"; done ) > $OUT.stats 2>/dev/null &
SAMPLER=$!
cd $R/backend
BIRKA_PERF_DATABASE_URL=postgresql+asyncpg://birka:ci-perf@127.0.0.1:55447/birka_perf \
BIRKA_PERF_API_URL=http://127.0.0.1:58080 \
BIRKA_TELEGRAM_BOT_TOKEN="123456:TEST-TOKEN-not-a-real-secret" BIRKA_PERF_GATE=all \
  PYTHONPATH=. ${PYTHON:-python3} $P/probe.py > $OUT 2>&1
STATUS=$?
kill $SAMPLER 2>/dev/null; wait $SAMPLER 2>/dev/null
cd $R/infra
for s in caddy api db; do
  echo "$s: OOMKilled=$(docker inspect -f '{{.State.OOMKilled}}' $(docker compose ps -q $s)) restarts=$(docker inspect -f '{{.RestartCount}}' $(docker compose ps -q $s))"
done >> $OUT.stack
docker compose --profile ops down -v --remove-orphans >/dev/null 2>&1
exit $STATUS

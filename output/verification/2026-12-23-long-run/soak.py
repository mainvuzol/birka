"""The server's own stack kept at work: six sellers at the till for as long as
asked, many of a shop's days in an hour. Read each minute: how long each kind
of request took, and what the API's container holds in memory; every 15 s the
memory again. A night's backup runs beside it at a third and at two thirds.

At the end the same requests are read for a minute, the API is started again,
and they are read once more: what a restart changes is the process's age, and
what it does not is the shop's own data grown.

The stack is `run.sh`'s of ../2026-12-22-hot-path-pool: Caddy, the API and
PostgreSQL on two CPUs. One person stands for the six sellers, the limits per
person raised, as in every reading of the hot path.

Usage: soak.py <clone> <minutes> <out dir>
"""

from __future__ import annotations

import asyncio
import json
import os
import random
import re
import statistics
import subprocess
import sys
import time
import uuid
from collections import defaultdict
from pathlib import Path

REPO, MINUTES, OUT = Path(sys.argv[1]).resolve(), float(sys.argv[2]), Path(sys.argv[3]).resolve()
OUT.mkdir(parents=True, exist_ok=True)
STAND = Path(__file__).resolve().parent.parent / "2026-12-22-hot-path-pool/stand"
DOCKER = str(Path.home() / ".docker/bin/docker")
BOT = "123456:TEST-TOKEN-not-a-real-secret"
DB = "postgresql+asyncpg://birka:ci-perf@127.0.0.1:55447/birka_perf"
API = "http://127.0.0.1:58080"
SELLERS, PER_SELLER = 6, 10.0  # requests a second, each
ENV = {
    **os.environ, "PATH": f"{Path(DOCKER).parent}:{os.environ['PATH']}",
    "COMPOSE_PROJECT_NAME": "birka-edge-check", "COMPOSE_FILE": f"docker-compose.yml:{STAND / 'override.yml'}",
    "STAND_POOL": "5", "STAND_OVERFLOW": "5", "BIRKA_BACKUP_DIR": str(OUT / "nights"),
    "POSTGRES_PASSWORD": "ci-perf", "POSTGRES_DB": "birka_perf",
    "BIRKA_APP_DB_PASSWORD": "ci-perf-app-role-password-long-enough-32", "BIRKA_TELEGRAM_BOT_TOKEN": BOT,
    "BIRKA_SESSION_SECRET": subprocess.run(["openssl", "rand", "-base64", "48"], capture_output=True, text=True).stdout.strip(),
    "BIRKA_DOMAIN": "http://127.0.0.1",
    "BIRKA_RELEASE": subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip(),
}
os.environ.update(BIRKA_DATABASE_URL=DB, BIRKA_TELEGRAM_BOT_TOKEN=BOT, BIRKA_APP_ENV="test",
                  BIRKA_SESSION_SECRET=ENV["BIRKA_SESSION_SECRET"])
sys.path.insert(0, str(REPO / "backend"))
import httpx  # noqa: E402
from scripts import measure_hot_path as hot  # noqa: E402


def compose(*args: str, check: bool = True) -> str:
    done = subprocess.run([DOCKER, "compose", "--profile", "ops", *args], cwd=REPO / "infra", env=ENV,
                          capture_output=True, text=True)
    if check and done.returncode:
        raise RuntimeError(f"compose {args[0]}: {(done.stdout + done.stderr)[-1500:]}")
    return done.stdout


def ready() -> None:
    for _ in range(120):
        try:
            if httpx.get(f"{API}/api/v1/ready", timeout=3).status_code == 200:
                return
        except httpx.HTTPError:
            pass
        time.sleep(1)
    raise RuntimeError("never ready")


def held() -> dict[str, float]:
    """What the API's container holds: `anon` is the process's own memory."""
    said = compose("exec", "-T", "api", "sh", "-c",
                   "grep -E '^(anon|file) ' /sys/fs/cgroup/memory.stat; echo fds $(ls /proc/1/fd | wc -l); "
                   "echo threads $(ls /proc/1/task | wc -l)", check=False)
    got = {k: int(v) for k, v in re.findall(r"^(\w+) (\d+)$", said, re.M)}
    return {"anon_mb": round(got.get("anon", 0) / 2**20, 1), "file_mb": round(got.get("file", 0) / 2**20, 1),
            "fds": got.get("fds", 0), "threads": got.get("threads", 0)}


class Shop:
    def __init__(self, world: hot.World, token: str) -> None:
        self.world, self.headers = world, {"Authorization": f"Bearer {token}"}
        self.took: dict[str, list[float]] = defaultdict(list)
        self.wrong: dict[str, int] = defaultdict(int)
        self.sales: list[dict] = []
        self.debts: list[str] = []
        self.count = self.sold = 0

    async def ask(self, client: httpx.AsyncClient, kind: str, method: str, path: str, *, body: dict | None = None,
                  params: dict | None = None) -> dict | None:
        headers = {**self.headers, "Idempotency-Key": str(uuid.uuid4())} if body is not None else self.headers
        began = time.perf_counter()
        try:
            answer = await client.request(method, f"/api/v1{path}", json=body, params=params, headers=headers)
        except httpx.HTTPError as error:
            self.wrong[f"{kind} {type(error).__name__}"] += 1
            return None
        self.took[kind].append((time.perf_counter() - began) * 1000)
        self.count += 1
        if answer.status_code >= 400:
            self.wrong[f"{kind} {answer.status_code} {answer.text[:120]}"] += 1
            return None
        return answer.json()

    async def customer(self, client: httpx.AsyncClient, number: int):
        """One at the counter: what a till asks for them, one request a yield."""
        w, r = self.world, random.random
        store, place = str(w.store_id), str(w.location_id)
        if number % 40 == 0:
            yield await self.ask(client, "sign-in", "POST", "/auth/telegram",
                                 body={"init_data": hot.init_data_for(w.telegram_user_id, BOT)})
        yield await self.ask(client, "me", "GET", "/me")
        yield await self.ask(client, "stock", "GET", "/catalog/stock-options",
                             params={"store_id": store, "location_id": place, "limit": 100})
        for typed in ("мод", f"модель {random.randrange(hot.VARIANTS)}"):
            yield await self.ask(client, "search", "GET", "/catalog/stock-options",
                                 params={"store_id": store, "limit": 100, "query": typed})
        keys = random.sample(w.keys, 1 if r() < 0.8 else 2)
        body = {"store_id": store, "command_id": str(uuid.uuid4()), "payment_method": "CASH", "lines": [
            {"product_variant_id": str(v), "size_id": str(s), "source_location_id": place, "quantity": 1,
             "unit_price": hot.UNIT_PRICE} for v, s in keys]}
        if r() < 0.15:
            body["credit"] = hot.customer(random.randrange(10**7))
        sale = await self.ask(client, "sale", "POST", "/sales", body=body)
        if sale:
            self.sold += 1
            if sale.get("credit"):
                self.debts.append(sale["credit"]["credit_id"])
            else:
                self.sales.append(sale)
        yield sale
        yield await self.ask(client, "sold today", "GET", "/sales/sold-today", params={"store_id": store})
        if r() < 0.2:
            yield await self.ask(client, "sales list", "GET", "/sales", params={"store_id": store, "limit": 20})
        if r() < 0.1 and self.sales:
            back = self.sales.pop(random.randrange(len(self.sales)))
            yield await self.ask(client, "return", "POST", f"/sales/{back['id']}/refunds", body={
                "command_id": str(uuid.uuid4()), "payment_method": "CASH", "lines": [
                    {"sale_item_id": back["items"][0]["id"], "quantity": 1, "restock": True, "condition": "INTACT"}]})
        if r() < 0.1 and self.debts:
            debt = self.debts.pop(random.randrange(len(self.debts)))
            yield await self.ask(client, "payment", "POST", f"/credits/{debt}/payments", body={
                "command_id": str(uuid.uuid4()), "amount": "100.00", "payment_method": "CASH"})
        if r() < 0.1:
            yield await self.ask(client, "debtors", "GET", "/credits/customers", params={"store_id": store})
            yield await self.ask(client, "drawer", "GET", "/cash/drawer", params={"store_id": store})
        del self.sales[:-2000], self.debts[:-2000]

    async def seller(self, client: httpx.AsyncClient, until: float) -> None:
        number = random.randrange(40)
        due = time.monotonic()
        while time.monotonic() < until:
            number += 1
            async for _ in self.customer(client, number):
                due = max(due + 1 / PER_SELLER, time.monotonic() - 1)
                await asyncio.sleep(max(0.0, due - time.monotonic()))

    def minute(self) -> dict:
        took, self.took = self.took, defaultdict(list)
        every = sorted(t for one in took.values() for t in one)
        cut = lambda xs, q: round(sorted(xs)[min(len(xs) - 1, int(len(xs) * q))], 1)  # noqa: E731
        return {"n": len(every), "p50": round(statistics.median(every), 1), "p95": cut(every, 0.95), "p99": cut(every, 0.99),
                "max": round(every[-1], 1), "sales": self.sold,
                "kinds": {k: [len(v), cut(v, 0.5), cut(v, 0.95), cut(v, 0.99)] for k, v in sorted(took.items())}}


async def work(shop: Shop, minutes: float, say) -> None:
    until = time.monotonic() + minutes * 60
    async with httpx.AsyncClient(base_url=API, timeout=30,
                                 limits=httpx.Limits(max_keepalive_connections=12, keepalive_expiry=1)) as client:
        sellers = [asyncio.create_task(shop.seller(client, until)) for _ in range(SELLERS)]
        number = 0
        nights = {round(minutes / 3), round(minutes * 2 / 3)} if minutes > 5 else set()
        while time.monotonic() < until - 1:
            memory = []
            for _ in range(4):
                await asyncio.sleep(15)
                memory.append(await asyncio.to_thread(held))
            number += 1
            say({"minute": number, **shop.minute(), "memory": memory[-1], "anon_most": max(m["anon_mb"] for m in memory)})
            if number in nights:
                began = time.monotonic()
                asyncio.get_running_loop().run_in_executor(None, lambda: (
                    compose("run", "--rm", "ops", check=False), say({"night": number, "took_s": round(time.monotonic() - began)})))
        await asyncio.gather(*sellers)


async def main() -> int:
    log = (OUT / "minutes.jsonl").open("w")

    def say(row: dict) -> None:
        log.write(json.dumps(row, ensure_ascii=False) + "\n")
        log.flush()
        print(json.dumps({k: v for k, v in row.items() if k != "kinds"}, ensure_ascii=False), flush=True)

    (OUT / "nights").mkdir(exist_ok=True)
    compose("down", "-v", "--remove-orphans", check=False)
    try:
        compose("up", "-d", "--build", "caddy")
        compose("run", "--rm", "--no-deps", "ops", "alembic", "upgrade", "head")
        compose("run", "--rm", "--no-deps", "ops", "python", "-m", "scripts.app_role")
        ready()
        world = await hot.seed(DB)
        async with httpx.AsyncClient(base_url=API, timeout=30) as client:
            token = await hot.token_for(client, world, BOT)
        shop = Shop(world, token)
        say({"started": time.strftime("%H:%M:%S"), "release": ENV["BIRKA_RELEASE"], "memory": held()})
        await work(shop, MINUTES, say)
        say({"at the end, a minute more": True})
        await work(shop, 1, say)
        compose("restart", "api")
        ready()
        say({"the API started again": held()})
        await work(shop, 1, say)
        size = compose("exec", "-T", "db", "sh", "-c",
                       "psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -Atc \"SELECT pg_size_pretty(pg_database_size(current_database()))\"")
        say({"requests": shop.count, "sales": shop.sold, "database": size.strip(), "refused or lost": dict(shop.wrong)})
        said = compose("logs", "--no-color", "api")
        say({"api log: errors": len(re.findall(r'"level": ?"(?:error|critical)"', said)), "lines": len(said.splitlines())})
    finally:
        compose("down", "-v", "--remove-orphans", check=False)
    return 0


sys.exit(asyncio.run(main()))

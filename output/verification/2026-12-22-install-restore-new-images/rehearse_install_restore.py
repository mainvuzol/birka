"""The server's first install and a restore for real, on the images and the
libraries refreshed on 2026-12-22 (PR #324): PostgreSQL 17.12, Caddy 2.11.9,
Python 3.12.16, FastAPI 0.168.1 and the rest of `requirements.lock`.

The rehearsal of 2026-12-03 (`2026-12-03-install-restore-rehearsal/`), run
again. Its steps and checks are the same but for what the runbooks and the
compose file changed since, and one thing it now asks:

- **two networks** (2026-12-14): Caddy on `edge`, the database on `data`;
  the rehearsal closes both and lets Caddy alone publish, on the loopback;
- **the dump never in `infra/backups/`** (2026-12-14): restoring's step 3
  sends it from the owner's computer in one command, a file only its reader
  may read; each server has a home of its own, so `~` is the server's;
- **what runs is what was refreshed**: the database's and Caddy's images are
  the digests of the compose file, their versions are read from inside, and
  the API's and `ops`'s packages are the lock's, none more and none fewer.

The stand-ins are 2026-12-03's: a clone for GitHub's, `BIRKA_DOMAIN=localhost`
with Caddy's own certificate, a directory for the owner's computer, `age` from
the ops image, the app used through its API, and no Telegram. Secrets are made
for the run and kept out of the log. Commands run in /bin/sh from the clone's
infra/, in a shell that has not read `.env`.

Usage: rehearse_install_restore.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import getpass
import hashlib
import hmac
import json
import os
import re
import shutil
import subprocess
import sys
import time
import uuid
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path
from urllib.parse import urlencode
from zoneinfo import ZoneInfo

import httpx

HERE = Path(__file__).resolve().parent
REPO = Path(subprocess.run(["git", "-C", str(HERE), "rev-parse", "--show-toplevel"],
                           capture_output=True, text=True, check=True).stdout.strip())
HOME = Path.home()
WORK = HOME / ".cache/birka-runtime/rehearsal-1222"
DOCKER_BIN = HOME / ".docker/bin"
PY = Path(os.environ.get("PYTHON", sys.executable))
PROJECT = "birka-edge-check"
HTTP, HTTPS = 58080, 58443
BOT_TOKEN = "123456:TEST-TOKEN-not-a-real-secret"
OWNER_TG, SELLER_TG, ADMIN_TG = 700_000_401, 700_000_402, 700_000_901
KYIV = ZoneInfo("Europe/Kyiv")

OVERRIDE = f"""\
# The rehearsal's own, for the two networks of 2026-12-14: no way out of
# them but Caddy's loopback ports.
networks:
  edge:
    internal: true
  data:
    internal: true
  outside: {{}}
services:
  caddy:
    networks: [edge, outside]
    ports: !override
      - "127.0.0.1:{HTTP}:80"
      - "127.0.0.1:{HTTPS}:443"
      - "127.0.0.1:{HTTPS}:443/udp"
"""

# The versions the refresh of 2026-12-22 names (known-risks.md).
EXPECTED = {"db": "postgres (PostgreSQL) 17.12", "caddy": "v2.11.9", "api": "Python 3.12.16", "ops": "Python 3.12.16"}


def stock_file(source: str, lines: list[dict]) -> dict:
    return {"format": "birka.stock-list", "version": 1, "source": source, "counted_on": "21 грудня",
            "price_kind": "purchase", "parser": "rehearsal", "lines": lines}


FILE_1 = stock_file("Зошит 1, куртки", [
    {"text": "Лоран шоколад M 3 шт 1850", "photo": "IMG_0001.jpg", "photo_line": 1, "model": "Лоран",
     "colours": ["шоколад"], "sizes": ["M"], "count": 3, "price": "1850"},
    {"text": "Лоран бежевий S-1 M-2 L-1", "photo": "IMG_0001.jpg", "photo_line": 2, "model": "Лоран",
     "colours": ["бежевий"], "size_counts": [{"size": "S", "count": 1}, {"size": "M", "count": 2},
                                            {"size": "L", "count": 1}]},
    {"text": "Разом 7 шт", "photo": "IMG_0001.jpg", "photo_line": 3, "note": "підсумок сторінки"},
])
FILE_2 = stock_file("Зошит 2, куртки", [
    {"text": "Лоран шоколад L-2", "photo": "IMG_0002.jpg", "photo_line": 1, "model": "Лоран",
     "colours": ["шоколад"], "size_counts": [{"size": "L", "count": 2}]},
])
WRONG_FILE = stock_file("Зошит 9, інший склад", [
    {"text": "Марсель чорний 48 1 шт", "photo": "IMG_0900.jpg", "photo_line": 1, "model": "Марсель",
     "colours": ["чорний"], "sizes": ["48"], "count": 1},
])
TYPED = ["Лоран бежевий XL 1 шт"]


class Log:
    def __init__(self, out: Path) -> None:
        self.out = out
        out.mkdir(parents=True, exist_ok=True)
        self.lines: list[str] = []
        self.findings: list[str] = []
        self.secrets: list[str] = []

    def clean(self, text: str) -> str:
        for value in self.secrets:
            if value:
                text = text.replace(value, "<secret>")
        # This Mac's own names stay out of the evidence: its home, and the
        # owner `ls -l` prints.
        return text.replace(str(HOME), "~").replace(f" {getpass.getuser()} ", " <user> ")

    def write(self, text: str) -> None:
        text = self.clean(text)
        print(text, flush=True)
        self.lines.append(text)
        (self.out / "rehearsal.md").write_text("\n".join(self.lines) + "\n")

    def finding(self, text: str) -> None:
        self.findings.append(self.clean(text))
        self.write(f"\n> **Finding:** {text}\n")

    def check(self, held: bool, what: str) -> bool:
        self.write(f"\n- {'held' if held else 'DID NOT HOLD'}: {what}")
        if not held:
            self.finding(what)
        return held


class Server:
    """One server: a clone standing for /srv/birka, and its shell."""

    def __init__(self, log: Log, srv: Path, override: Path, home: Path) -> None:
        self.log = log
        self.srv = srv
        self.home = home
        home.mkdir(parents=True)
        self.infra = srv / "infra"
        self.shell = {
            "PATH": f"{DOCKER_BIN}:/usr/bin:/bin:/usr/sbin:/sbin",
            "HOME": str(home),
            "COMPOSE_PROJECT_NAME": PROJECT,
            "COMPOSE_FILE": f"docker-compose.yml:{override}",
            "DOCKER_CONFIG": str(HOME / ".docker"),
        }

    @property
    def release(self) -> str:
        # What the administrator's session keeps after step 3's export.
        return f"export BIRKA_RELEASE=$(git -C {self.srv} rev-parse --short HEAD)\n"

    def sh(self, command: str, *, title: str, expect: int | None = 0, timeout: int = 1200,
           tail: int = 30, release: bool = True) -> subprocess.CompletedProcess[str]:
        full = (self.release if release else "") + command
        started = time.monotonic()
        try:
            # -e: a block stops at its first command that fails, so its exit
            # is every command's, not the last one's. Its output and errors
            # in the order they came.
            done = subprocess.run(["/bin/sh", "-e", "-c", full], cwd=self.infra, env=self.shell,
                                  stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, timeout=timeout)
            done.stderr = ""
        except subprocess.TimeoutExpired:
            done = subprocess.CompletedProcess(full, 124, "", f"(still running after {timeout} s: stopped)")
        took = time.monotonic() - started
        held = expect is None or done.returncode == expect
        # tail=0: nothing of the output is logged (a secret being made).
        output = "\n".join((done.stdout + done.stderr).strip().splitlines()[-tail:]) if tail else "(not logged)"
        verdict = "ran" if expect is None else "held" if held else "DID NOT HOLD"
        self.log.write(f"\n**{title}** — {verdict} (exit {done.returncode}, {took:.1f} s)\n\n"
                       f"```sh\n{command}\n```\n\n```\n{output}\n```")
        if not held:
            raise RuntimeError(f"{title} exited {done.returncode}")
        return done

    def held(self) -> bool:
        """Every container as Docker runs it (ADR-0017): not privileged,
        read-only, every privilege dropped but its own, a memory limit and no
        swap beyond it."""
        lines = self.sh("for s in db api backup-watch caddy web; do for id in $(docker compose ps -a -q $s); do "
                        "printf '%s ' $s; docker inspect -f '{{.HostConfig.Privileged}} {{.HostConfig.ReadonlyRootfs}} "
                        "{{.HostConfig.CapDrop}} {{.HostConfig.CapAdd}} {{.HostConfig.Memory}} "
                        "{{.HostConfig.MemorySwap}}' $id; done; done",
                        title="Each container as Docker runs it").stdout.strip().splitlines()
        return len(lines) >= 5 and all(" false true [ALL] " in f" {line} " and line.split()[-1] == line.split()[-2] != "0"
                                       for line in lines)

    def refreshed(self) -> None:
        """What runs is what was refreshed: the compose file's digests, the
        versions said from inside, and the lock's packages alone."""
        compose = (self.infra / "docker-compose.yml").read_text()
        for service, image in (("db", "postgres"), ("caddy", "caddy")):
            named = re.search(rf"image: ({image}:\S+@sha256:[0-9a-f]{{64}})", compose)
            assert named, f"the compose file names no {image}"
            runs = self.sh(f"docker inspect -f '{{{{.Config.Image}}}}' $(docker compose ps -q {service})",
                           title=f"The image {service} runs").stdout.strip()
            self.log.check(runs == named.group(1), f"{service} runs the compose file's own digest: `{runs}`")
        run = "docker compose --profile ops run --rm --no-deps ops"
        for service, command in (("db", "docker compose exec -T db postgres --version"),
                                 ("caddy", "docker compose exec -T caddy caddy version"),
                                 ("api", "docker compose exec -T api python --version"),
                                 ("ops", f"{run} python --version")):
            said = self.sh(command, title=f"{service}'s version").stdout.strip().splitlines()[-1]
            self.log.check(said.startswith(EXPECTED[service]), f"{service}: `{said}`")
        self.sh(f"{run} sh -c '$BIRKA_PG_BIN/pg_dump --version; $BIRKA_PG_BIN/pg_restore --version; age --version'",
                title="The night's own tools")
        # As CI's restore drill asks of the API's image.
        asks = ("import re\nfrom importlib.metadata import distributions\n"
                "n = lambda s: re.sub(r\"[-_.]+\", \"-\", s).lower()\n"
                "got = {n(d.metadata[\"Name\"]): d.version for d in distributions()}\n"
                "[got.pop(t, None) for t in (\"pip\", \"setuptools\", \"wheel\")]\n"
                "pins = {n(a): b for a, b in re.findall(r\"^([A-Za-z0-9][A-Za-z0-9._-]*)==(\\S+)\", "
                "open(\"requirements.lock\").read(), re.M)}\n"
                "print(len(pins), \"locked;\", \"exactly\" if got == pins else sorted(set(got.items()) ^ set(pins.items())))")
        for service, how in (("api", "docker compose exec -T api"), ("ops", run)):
            said = self.sh(f"{how} python -c '{asks}'", title=f"{service}'s packages against requirements.lock").stdout
            self.log.check("locked; exactly" in said, f"{service}'s packages: {said.strip().splitlines()[-1]}")

    def writable(self) -> bool:
        wrote = self.sh("docker compose exec -T api sh -c 'touch /app/probe'", title="A write into the API's image",
                        expect=None)
        return wrote.returncode == 0

    def psql(self, sql: str, *, title: str) -> str:
        return self.sh("docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -At' <<'SQL'\n"
                       f"{sql}\nSQL", title=title).stdout.strip()

    def env_value(self, key: str) -> str:
        for line in (self.infra / ".env").read_text().splitlines():
            if line.startswith(f"{key}="):
                return line.split("=", 1)[1]
        return ""

    def set_env(self, key: str, value: str) -> None:
        path = self.infra / ".env"
        lines = path.read_text().splitlines()
        if any(l.startswith(f"{key}=") for l in lines):
            lines = [f"{key}={value}" if l.startswith(f"{key}=") else l for l in lines]
        else:
            lines.append(f"{key}={value}")
        path.write_text("\n".join(lines) + "\n")

    def wait_ready(self) -> None:
        for _ in range(120):
            try:
                if httpx.get(f"https://localhost:{HTTPS}/api/v1/ready", verify=False, timeout=5).status_code == 200:
                    return
            except httpx.HTTPError:
                pass
            time.sleep(2)
        raise RuntimeError("never ready")

    def who(self, service: str) -> str:
        script = ("import asyncio\nfrom sqlalchemy import text\nfrom app.core.config import get_settings\n"
                  "from app.core.db import create_engine\n"
                  "async def main():\n    engine = create_engine(get_settings())\n"
                  "    async with engine.connect() as c:\n"
                  "        row = (await c.execute(text(\"SELECT current_user, rolsuper FROM pg_roles "
                  "WHERE rolname = current_user\"))).one()\n"
                  "    await engine.dispose()\n    print(*row)\nasyncio.run(main())")
        return self.sh(f"docker compose exec -T {service} python -c '{script}'",
                       title=f"Who {service} is to the database").stdout.strip().splitlines()[-1]


def init_data(telegram_id: int, name: str) -> str:
    fields = {"auth_date": str(int(time.time())),
              "user": json.dumps({"id": telegram_id, "first_name": name}, ensure_ascii=False, separators=(",", ":"))}
    check = "\n".join(f"{k}={v}" for k, v in sorted(fields.items()))
    secret = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
    fields["hash"] = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    return urlencode(fields)


class Phone:
    """Someone's app, through Caddy, as a phone reaches it."""

    def __init__(self, telegram_id: int, name: str) -> None:
        self.client = httpx.Client(base_url=f"https://localhost:{HTTPS}", verify=False, timeout=60)
        signed = self.client.post("/api/v1/auth/telegram", json={"init_data": init_data(telegram_id, name)})
        self.signed_in = signed.status_code
        self.refusal: dict = {}
        if signed.status_code == 200:
            self.client.headers["Authorization"] = f"Bearer {signed.json()['access_token']}"
        else:
            try:
                self.refusal = signed.json()
            except ValueError:
                self.refusal = {"code": None, "text": signed.text[:200]}

    def get(self, path: str):
        response = self.client.get(path)
        if response.status_code != 200:
            raise RuntimeError(f"GET {path}: {response.status_code} {response.text[:300]}")
        return response.json()

    def call(self, method: str, path: str, body: dict | None = None, *, key: bool = False) -> httpx.Response:
        headers = {"Idempotency-Key": str(uuid.uuid4())} if key else {}
        return self.client.request(method, path, json=body, headers=headers)

    def ok(self, method: str, path: str, body: dict | None = None, *, key: bool = False, expect: int = 200) -> dict:
        response = self.call(method, path, body, key=key)
        if response.status_code != expect:
            raise RuntimeError(f"{method} {path}: {response.status_code} {response.text[:400]}")
        return response.json()


class Shop:
    """The owner's and the seller's view of the main store."""

    def __init__(self, owner: Phone) -> None:
        self.owner = owner
        me = owner.get("/api/v1/me")
        self.store = next(s for s in me["stores"] if s["code"] == "MAIN")["id"]
        locations = owner.get(f"/api/v1/stock-locations?store_id={self.store}")
        self.warehouse = next(l for l in locations if l["can_sell"] and not l["damaged_returns"])["id"]

    def on_hand(self) -> dict[str, int]:
        items = self.owner.get(f"/api/v1/catalog/stock-options?store_id={self.store}&location_id={self.warehouse}")["items"]
        return {f"{i['display_name']} {i['size_label']}": i["quantity"] for i in items if i["quantity"]}

    def sales(self) -> int:
        return len(self.owner.get(f"/api/v1/sales?store_id={self.store}&limit=50")["sales"])

    def sale_body(self, variant: str, size: str, *, price: str = "1500.00", credit: dict | None = None,
                  outage: dict | None = None) -> dict:
        body = {"store_id": self.store, "command_id": str(uuid.uuid4()),
                "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": self.warehouse,
                           "quantity": 1, "unit_price": price}], "payment_method": "CASH"}
        if credit:
            body["credit"] = credit
        if outage:
            body["outage"] = outage
        return body

    def receipt(self, variant: str, size: str, quantity: int) -> dict:
        return {"store_id": self.store, "location_id": self.warehouse, "command_id": str(uuid.uuid4()),
                "lines": [{"product_variant_id": variant, "size_id": size, "quantity": quantity,
                           "acquisition_type": "PURCHASE", "unit_cost": None}], "notes": None}


def collect(log: Log, srv: Path, source: Path, dest: Path, title: str) -> subprocess.CompletedProcess[str]:
    done = subprocess.run(["/bin/sh", str(srv / "infra/pull-backups.sh")],
                          env={"PATH": "/usr/bin:/bin", "HOME": str(HOME), "BIRKA_BACKUP_SOURCE": f"{source}/",
                               "BIRKA_BACKUP_DEST": str(dest)}, capture_output=True, text=True)
    log.write(f"\n**{title}** — exit {done.returncode}\n\n```sh\nBIRKA_BACKUP_SOURCE={source}/ "
              f"BIRKA_BACKUP_DEST={dest} sh infra/pull-backups.sh\n```\n\n```\n"
              f"{(done.stdout + done.stderr).strip()}\n```")
    return done


def nights(where: Path) -> list[str]:
    return sorted(p.name.removesuffix(".json") for p in where.rglob("birka-*Z.json"))


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(OVERRIDE)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: the first install and a restore for real\n\nMain at `{commit}`; started "
              f"{time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose project `{PROJECT}`, one server at a time; "
              "test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.")
    old: Server | None = None
    new: Server | None = None
    try:
        # --- the owner's key, on the owner's computer (backup runbook, 1) ----
        keygen = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age-keygen", "birka-edge-check-ops",
                                 "-o", "/owner/birka-backup-key.txt"], capture_output=True, text=True, check=True)
        recipient = next(l.split(": ", 1)[1].strip() for l in (keygen.stderr + keygen.stdout).splitlines()
                         if "public key:" in l.lower())
        log.secrets.append(next(l for l in (owner_pc / "birka-backup-key.txt").read_text().splitlines()
                                if l.startswith("AGE-SECRET-KEY")))
        log.write("\n## The owner's key (backup runbook, step 1)\n\n`age-keygen -o birka-backup-key.txt` on the "
                  "owner's computer: here `age` from the ops image built here, `--network none` (no installs on "
                  "this Mac). Its public key goes into `.env`.")

        # --- step 1: the code -------------------------------------------------
        log.write("\n# Part 1. The first install (server runbook; the same commands in server-setup-uk.md)")
        log.write("\n## Step 1: the code")
        srv_old = WORK / "old-server/srv/birka"
        subprocess.run(["git", "clone", "-q", str(REPO), str(srv_old)], check=True)
        subprocess.run(["git", "-C", str(srv_old), "checkout", "-q", "--detach", commit], check=True)
        old = Server(log, srv_old, override, WORK / "old-server/home")
        log.write(f"\n`git clone` of this checkout stands for the clone from GitHub into /srv/birka; "
                  f"`git checkout {commit}`.")
        mode = old.sh("ls -l Caddyfile", title="1. Caddy's file readable by everyone", release=False).stdout
        log.check(mode.startswith("-rw-r--r--"), f"`infra/Caddyfile` is `{mode.split()[0]}`")

        # --- step 2: the settings ---------------------------------------------
        log.write("\n## Step 2: the settings")
        old.sh("cp .env.example .env && chmod 600 .env", title="2. .env from the example", release=False)
        made = {k: old.sh(f"openssl rand -base64 {n}", title=f"2. {k}: `openssl rand -base64 {n}`",
                          release=False, tail=0).stdout.strip()
                for k, n in (("POSTGRES_PASSWORD", 32), ("BIRKA_APP_DB_PASSWORD", 32), ("BIRKA_SESSION_SECRET", 48))}
        log.secrets.extend(made.values())
        for key, value in {"BIRKA_APP_ENV": "production", "BIRKA_DOMAIN": "localhost", **made,
                           "BIRKA_TELEGRAM_BOT_TOKEN": BOT_TOKEN, "BIRKA_BACKUP_AGE_RECIPIENTS": recipient,
                           "BIRKA_SENTRY_DSN": ""}.items():
            old.set_env(key, value)
        keys = old.sh("grep -o '^[A-Z_]*=' .env | tr '\\n' ' '; echo; ls -l .env", title="2. .env's keys and mode",
                      release=False).stdout
        log.check("-rw-------" in keys, "`.env` is readable by its owner alone (600)")
        log.write("\n`BIRKA_DOMAIN=localhost`: Caddy serves HTTPS with its own local certificate, which `curl -k` "
                  "and this rehearsal accept; a real domain's comes from the internet. `BIRKA_ADMIN_TELEGRAM_IDS` "
                  "and `BIRKA_HEARTBEAT_URL` are left empty until step 8a.")

        # --- step 3: build, and the database ---------------------------------
        log.write("\n## Step 3: build, and the database")
        built = old.sh(
            "docker compose build\n"
            "docker compose --profile ops build ops\n"
            "docker compose up -d --wait db\n"
            "docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
            "docker compose --profile ops run --rm --no-deps ops alembic check\n"
            "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role",
            title="3. Build, database, migration, check, the app's role", timeout=1800, tail=25)
        said = built.stdout + built.stderr
        log.check("No new upgrade operations detected." in said, "`alembic check`: «No new upgrade operations detected.»")
        log.check("birka_app: created" in said, "`scripts.app_role`: «birka_app: created»")
        head = old.psql("SELECT version_num FROM alembic_version;", title="3. The schema's version")
        log.check(head == "0041_first_days_mark", f"migrated to `{head}`")

        # --- step 4: start it -------------------------------------------------
        log.write("\n## Step 4: start it")
        old.sh("docker compose up -d\n"
               f"curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:{HTTPS}/api/v1/health; echo\n"
               f"curl -kfsS https://localhost:{HTTPS}/api/v1/ready; echo",
               title="4. Start; health and readiness through Caddy (-k: the local certificate; the port is the "
                     "rehearsal's)")
        for _ in range(60):
            ps = old.sh("docker compose ps -a --format '{{.Service}} {{.State}} {{.Status}}'",
                        title="4. docker compose ps", expect=None, tail=10).stdout
            if "api running" in ps and "(healthy)" in ps.split("api running", 1)[1].splitlines()[0]:
                break
            time.sleep(5)
        rows = dict(l.split(" ", 1) for l in ps.strip().splitlines())
        log.check(all(rows.get(s, "").startswith("running") for s in ("db", "api", "backup-watch", "caddy"))
                  and rows.get("web", "").startswith("exited") and "(0)" in rows.get("web", ""),
                  f"four running, `web` exited 0 after filling Caddy's volume: {rows}")
        log.check("(healthy)" in rows.get("api", ""), "the API says (healthy)")
        for service in ("api", "backup-watch"):
            log.check(old.who(service) == "birka_app False", f"{service} connects as birka_app, no superuser")
        log.check(old.held(), "every container held: not privileged, read-only, every privilege dropped but its "
                              "own, a memory limit and no swap beyond it")
        log.check(not old.writable(), "a write into the API's image is refused")

        log.write("\n## What runs is what was refreshed")
        old.refreshed()

        # --- step 6: the owner, and the shop's places -----------------------
        log.write("\n## Step 6: the owner, and the shop's places (step 5, the bot's button, needs Telegram)")
        old.sh("docker compose run --rm --no-deps api python -m scripts.seed_organization \\\n"
               f"  --telegram-user-id {OWNER_TG} --owner-name \"Власниця\" --org-name \"Репетиція\" \\\n"
               "  --main-name \"Магазин на Ринку\" --second-name \"Магазин у ТЦ\"",
               title="6. The owner, and the shop's places")
        owner = Phone(OWNER_TG, "Власниця")
        stores = {s["code"]: s["name"] for s in owner.get("/api/v1/me")["stores"]}
        log.check(stores == {"MAIN": "Магазин на Ринку", "SECOND": "Магазин у ТЦ"},
                  f"the owner signs in and sees both stores by their names: {stores}")
        old.sh("docker compose run --rm --no-deps api python -m scripts.stores rename \\\n"
               f"  --approved-by {OWNER_TG} --store MAIN --name \"Магазин на Ринку, ряд 5\"",
               title="6. A name changed on the owner's word")
        renamed = next(s["name"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "MAIN")
        log.check(renamed == "Магазин на Ринку, ряд 5", f"the owner's app shows the new name: «{renamed}»")
        shop = Shop(owner)

        # --- step 7: the people -----------------------------------------------
        log.write("\n## Step 7: the people")
        before = Phone(SELLER_TG, "Оксана")
        # The app shows «Доступу ще немає», with the person's Telegram ID,
        # on this refusal's code (frontend/src/App.tsx, `NO_ACCESS`).
        log.check(before.signed_in == 401 and before.refusal.get("code") == "NO_ACCESS",
                  f"a seller who opens the app before being added is refused as no store's ({before.signed_in}, "
                  f"`{before.refusal.get('code')}`): the app shows «Доступу ще немає»")
        old.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
               f"  --approved-by {OWNER_TG} --telegram-user-id {SELLER_TG} \\\n"
               "  --store MAIN --role SELLER\n"
               "docker compose run --rm --no-deps api python -m scripts.people list",
               title="7. A seller added on the owner's word")
        seller = Phone(SELLER_TG, "Оксана")
        log.check([s["code"] for s in seller.get("/api/v1/me")["stores"]] == ["MAIN"], "the seller works in MAIN alone")
        old.sh("docker compose run --rm --no-deps api python -m scripts.people sign-out \\\n"
               f"  --approved-by {OWNER_TG} --telegram-user-id {SELLER_TG}", title="7. A lost phone: every sign-in ended")
        lost = seller.client.get("/api/v1/me").status_code
        seller = Phone(SELLER_TG, "Оксана")
        log.check(lost == 401 and seller.signed_in == 200,
                  f"the lost phone's sign-in is refused ({lost}); the seller opens the app again ({seller.signed_in})")

        # --- step 8: backups --------------------------------------------------
        log.write("\n## Step 8: backups (backup runbook, setting it up, step 2)")
        old.sh("mkdir -p backups   # `&& sudo chown 10001 backups` on a server; Docker Desktop's sharing needs none\n"
               "docker compose --profile ops build ops\n"
               "docker compose --profile ops run --rm ops\n"
               "cat backups/last-run.json; echo\n"
               "docker compose up -d backup-watch\n"
               "docker compose run --rm backup-watch python -m scripts.backup_watch --status",
               title="8. The first night by hand, and its state", tail=40)
        last = json.loads((old.infra / "backups/last-run.json").read_text())
        log.check(last.get("ok") is True, f"`last-run.json`: \"ok\": {json.dumps(last.get('ok'))}")
        section = owner.get("/api/v1/backups")
        log.check(section["state"] == "OK" and section["last_good"] is not None,
                  f"the owner's «Резервні копії»: state {section['state']}, a good night "
                  f"{(section['last_good'] or {}).get('started_at') or (section['last_good'] or {}).get('name')}")
        first = collect(log, srv_old, old.infra / "backups", collected, "8. The owner's computer collects (step 4)")
        log.check(first.returncode == 0 and len(nights(collected)) == 1, "the owner's computer holds the first night")

        # --- step 8a: being told ----------------------------------------------
        log.write("\n## Step 8a: being told when something fails")
        old.set_env("BIRKA_ADMIN_TELEGRAM_IDS", f"{ADMIN_TG}, not-a-number")
        old.sh("docker compose up -d backup-watch\nsleep 8\n"
               "docker compose logs backup-watch | grep backup_watch.started | tail -1",
               title="8a.1. An administrator in .env, a part of it not a number")
        started = old.sh("docker compose logs backup-watch | grep backup_watch.started | tail -1",
                         title="The watcher's start", expect=None).stdout
        log.check('"administrators": 1' in started, "the watcher has one administrator; the part not a number is dropped")
        old.sh("docker compose stop api", title="8a.3. docker compose stop api   # wait 6 minutes")
        time.sleep(400)
        opened = old.psql("SELECT kind, reason FROM server_incident WHERE ended_at IS NULL;",
                          title="What the watcher recorded while the app did not answer")
        log.check("NOT_ANSWERING|Сервер застосунку не відповідає." in opened.splitlines(),
                  f"an incident is open while the app does not answer: `{opened}`")
        old.sh("docker compose start api", title="8a.3. docker compose start api   # within a minute: it works again")
        old.wait_ready()
        closed_after = None
        for waited in range(0, 181, 10):
            server_part = owner.get("/api/v1/backups")["server"]
            if not server_part["open"]:
                closed_after = waited
                break
            time.sleep(10)
        recent = [(r.get("kind"), r.get("reason")) for r in server_part["recent"]]
        log.check(closed_after is not None and ("NOT_ANSWERING", "Сервер застосунку не відповідає.") in recent,
                  f"once ready, the incident closes within {closed_after} s more, and the owner's section shows it "
                  f"among the recent: {recent}")

        # --- step 9: the shops' existing stock --------------------------------
        log.write("\n## Step 9: the shops' existing stock, before anything moves")
        files = {}
        for name, body in (("zoshyt-1.json", FILE_1), ("zoshyt-2.json", FILE_2), ("zoshyt-9.json", WRONG_FILE)):
            files[name] = owner_pc / name
            files[name].write_text(json.dumps(body, ensure_ascii=False, indent=1))
            checked = subprocess.run([str(PY), "-m", "scripts.check_stock_file", str(files[name])],
                                     cwd=REPO / "backend", capture_output=True, text=True)
            log.write(f"\n**9.2. The validator, from the repository's `backend/`** — exit {checked.returncode}\n\n"
                      f"```sh\npython -m scripts.check_stock_file {name}\n```\n\n"
                      f"```\n{(checked.stdout + checked.stderr).strip()}\n```")
            log.check(checked.returncode == 0 and "OK" in checked.stdout, f"{name} passes the validator")
        models: dict[str, tuple[str, dict[str, str]]] = {}
        for colour, sizes in (("шоколад", ["M", "L"]), ("бежевий", ["S", "M", "L", "XL"])):
            body = owner.ok("POST", "/api/v1/catalog/products", {
                "store_id": shop.store, "concept": f"Лоран {colour}", "variant": {"color": colour},
                "sizes": [{"system": "ALPHA", "code": c} for c in sizes]}, key=True, expect=201)
            models[colour] = (body["product_variant_id"], {s["code"]: s["size_id"] for s in body["sizes"]})
        log.write("\n9.3. «Каталог»: «Лоран шоколад» (M, L) and «Лоран бежевий» (S, M, L, XL), created by the "
                  "owner before the review.")
        choc, choc_sizes = models["шоколад"]
        beige, beige_sizes = models["бежевий"]
        listed = owner.ok("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": shop.store, "location_id": shop.warehouse,
            "file": FILE_1, "file_name": "zoshyt-1.json"}, expect=201)
        snapshot = listed["snapshot_id"]
        log.write(f"\n9.4. «Новий список» → the shared warehouse → «Завантажити файл» zoshyt-1.json: {listed['status']}, "
                  f"{listed['summary']['lines']} lines.")
        for name, body in (("zoshyt-2.json", FILE_2), ("zoshyt-9.json", WRONG_FILE)):
            added = owner.call("POST", f"/api/v1/snapshots/{snapshot}/parts",
                               {"command_id": str(uuid.uuid4()), "file": body, "file_name": name})
            log.check(added.status_code == 201, f"9.4. «Додати файл» {name}: {added.status_code}")
        typed = owner.call("POST", f"/api/v1/snapshots/{snapshot}/parts",
                           {"command_id": str(uuid.uuid4()), "lines": TYPED, "source": "Зошит 2, сторінка 3",
                            "counted_on": "21 грудня"})
        log.check(typed.status_code == 201, f"9.4. «Додати рядки вручну», a page the parser could not read: "
                                            f"{typed.status_code}")
        again = owner.call("POST", f"/api/v1/snapshots/{snapshot}/parts",
                           {"command_id": str(uuid.uuid4()), "file": FILE_1, "file_name": "zoshyt-1-copy.json"})
        log.check(again.status_code >= 400, f"9.4. the same file a second time is refused ({again.status_code}: "
                                            f"{again.text[:200]})")
        parts = owner.get(f"/api/v1/snapshots/{snapshot}/parts")["items"]
        wrong = next(p for p in parts if p.get("file_name") == "zoshyt-9.json")
        removed = owner.call("POST", f"/api/v1/snapshots/{snapshot}/parts/{wrong['part_id']}/remove")
        log.check(removed.status_code == 200, f"9.4. «Прибрати файл» zoshyt-9.json, the wrong notebook: "
                                              f"{removed.status_code}")
        refused = {}
        refused["delivery"] = owner.call("POST", "/api/v1/inventory/receipts",
                                         shop.receipt(choc, choc_sizes["M"], 1), key=True)
        refused["sale"] = seller.call("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["M"]), key=True)
        log.check(all(r.status_code == 409 for r in refused.values()),
                  "while the list waits, the warehouse waits: a delivery and a sale there are refused ("
                  + "; ".join(f"{k} {r.status_code}: {r.text[:160]}" for k, r in refused.items()) + ")")
        lines = owner.get(f"/api/v1/snapshots/{snapshot}/lines?limit=100")["items"]
        answers = {
            "Лоран шоколад M 3 шт 1850": {"allocations": [{"product_variant_id": choc, "size_id": choc_sizes["M"],
                                                           "quantity": 3}], "quantity_basis": "STATED"},
            "Лоран бежевий S-1 M-2 L-1": {"allocations": [{"product_variant_id": beige, "size_id": beige_sizes[c],
                                                           "quantity": n} for c, n in (("S", 1), ("M", 2), ("L", 1))],
                                          "quantity_basis": "STATED_BY_SIZE"},
            "Разом 7 шт": {"skip_reason": "Підсумок сторінки, не товар"},
            "Лоран шоколад L-2": {"allocations": [{"product_variant_id": choc, "size_id": choc_sizes["L"],
                                                   "quantity": 2}], "quantity_basis": "STATED_BY_SIZE"},
            "Лоран бежевий XL 1 шт": {"allocations": [{"product_variant_id": beige, "size_id": beige_sizes["XL"],
                                                       "quantity": 1}], "quantity_basis": "STATED"},
        }
        shown = [(l["line_no"], l["raw_text"], l["status"]) for l in lines]
        log.write(f"\nThe list's lines: {shown}")
        log.check(sorted(l["raw_text"] for l in lines) == sorted(answers),
                  "the list holds the two files' and the typed page's lines, the removed file's gone")
        for line in lines:
            done = owner.call("PUT", f"/api/v1/snapshots/{snapshot}/lines/{line['line_no']}", answers[line["raw_text"]])
            log.check(done.status_code == 200, f"9.5. line {line['line_no']} «{line['raw_text']}» answered "
                                               f"({done.status_code}{'' if done.status_code == 200 else ': ' + done.text[:300]})")
        state = owner.get(f"/api/v1/snapshots/{snapshot}")
        approved = owner.call("POST", f"/api/v1/snapshots/{snapshot}/approve",
                              {"expected_review_revision": state["review_revision"]})
        log.check(approved.status_code == 200, f"9.6. the owner approves the list ({approved.status_code}"
                                               f"{'' if approved.status_code == 200 else ': ' + approved.text[:300]})")
        opening = shop.on_hand()
        log.check(sum(opening.values()) == 10, f"«Залишки» hold what the list said, 10 coats: {opening}")
        yesterday = (datetime.now(KYIV) - timedelta(days=1)).strftime("%Y-%m-%dT15:30")
        paper = seller.call("POST", "/api/v1/sales", shop.sale_body(
            beige, beige_sizes["M"], price="2400.00", outage={"first_days": True, "sold_at": yesterday}), key=True)
        mark = paper.json().get("outage") if paper.status_code == 201 else paper.text[:300]
        log.check(paper.status_code == 201, f"9.7. a paper sale of the first days, «з паперу», {yesterday}, typed "
                                            f"by the seller after the approval ({paper.status_code}; mark {mark})")
        delivered = owner.call("POST", "/api/v1/inventory/receipts", shop.receipt(choc, choc_sizes["M"], 2), key=True)
        log.check(delivered.status_code == 201, f"9.8. then a delivery of 2 is received ({delivered.status_code})")
        second = owner.ok("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": shop.store, "location_id": shop.warehouse,
            "file": FILE_2, "file_name": "zoshyt-2-again.json"}, expect=201)
        held_back = owner.call("POST", "/api/v1/inventory/receipts", shop.receipt(choc, choc_sizes["M"], 1), key=True)
        log.check(held_back.status_code == 201, f"a second list for the opened warehouse starts as a record "
                                                f"({second['status']}) and holds nothing back: a delivery of 1 is "
                                                f"received ({held_back.status_code})")
        for line in owner.get(f"/api/v1/snapshots/{second['snapshot_id']}/lines?limit=100")["items"]:
            owner.call("PUT", f"/api/v1/snapshots/{second['snapshot_id']}/lines/{line['line_no']}",
                       answers[line["raw_text"]])
        revision = owner.get(f"/api/v1/snapshots/{second['snapshot_id']}")["review_revision"]
        refused_approval = owner.call("POST", f"/api/v1/snapshots/{second['snapshot_id']}/approve",
                                      {"expected_review_revision": revision})
        log.check(refused_approval.status_code == 409, f"its approval is refused: the warehouse took its list "
                                                       f"({refused_approval.status_code}: {refused_approval.text[:200]})")
        rejected = owner.call("POST", f"/api/v1/snapshots/{second['snapshot_id']}/reject", {"reason": "Склад уже відкрито"})
        log.check(rejected.status_code == 200, f"and it is rejected ({rejected.status_code})")

        # --- step 10: check it ------------------------------------------------
        log.write("\n## Step 10: check it")
        final = shop.on_hand()
        log.check(sum(final.values()) == 12, f"«Залишки»: the list's 10, less the paper sale, plus deliveries of 2 "
                                             f"and 1: {final}")
        signed = old.sh("docker compose logs api | grep -i 'auth/telegram' | tail -1", title="10. A sign-in's address "
                        "in the API's log", expect=None).stdout
        caddy_ip = old.sh("docker compose exec -T caddy hostname -i", title="Caddy's own address", expect=None).stdout.split()
        log.check(bool(signed) and bool(caddy_ip) and caddy_ip[0] not in signed,
                  f"the API logs the address Caddy forwards, not Caddy's own ({caddy_ip[:1]}); on Docker Desktop "
                  "that is the VM's gateway, on a server the phone's")

        # --- part 2: used, backed up, lost ----------------------------------
        log.write("\n# Part 2. Used, backed up, and lost")
        sold = []
        sold.append(owner.ok("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["M"]), key=True, expect=201))
        people = {}
        for name, phone in (("Ганна Давня", "0671110001"), ("Марія Пізня", "0671110002"), ("Ірина Винна", "0671110003")):
            sale = owner.ok("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["M"] if name != "Ірина Винна"
                                                                   else choc_sizes["L"],
                                                                   credit={"customer_name": name, "customer_phone": phone,
                                                                           "paid_now": "500.00"}), key=True, expect=201)
            people[name] = sale["credit"]["credit_id"]
            sold.append(sale)
        for name in ("Ганна Давня", "Марія Пізня"):
            owed = owner.get(f"/api/v1/credits/{people[name]}")["owed"]
            owner.ok("POST", f"/api/v1/credits/{people[name]}/payments",
                     {"command_id": str(uuid.uuid4()), "amount": owed, "payment_method": "CASH"}, expect=201)
        owing = {name: owner.get(f"/api/v1/credits/{people[name]}")["owed"] for name in people}
        log.check({k: Decimal(v) for k, v in owing.items()} == {"Ганна Давня": 0, "Марія Пізня": 0, "Ірина Винна": 1000},
                  f"through the API: four sales, three in parts; Ганна and Марія paid off, Ірина owes 1000: {owing}")
        old.psql(f"UPDATE customer_credit SET closed_at = now() - interval '2 years' WHERE id = '{people['Ганна Давня']}';",
                 title="Ганна's debt closed two years ago (SQL, for the rehearsal only: past her term)")
        old.sh("docker compose --profile ops run --rm ops\ncat backups/last-run.json; echo",
               title="The night (cron's command, by hand)")
        kept = old.psql(f"SELECT customer_name FROM customer_credit WHERE id = '{people['Ганна Давня']}';",
                        title="Ганна is still named when the night is taken")
        if kept != "Ганна Давня":
            log.write("\n**The premise broke:** the watcher erased Ганна before the night; step 7's term check "
                      "proves nothing.")
        at_night = {"on_hand": shop.on_hand(), "sales": shop.sales()}
        log.write(f"\nAt the night: {at_night}.")
        after = owner.ok("POST", "/api/v1/sales", shop.sale_body(beige, beige_sizes["S"]), key=True, expect=201)
        erased = owner.ok("POST", f"/api/v1/credits/{people['Марія Пізня']}/erase-customer", {})
        log.write(f"\nAfter the night: a sale ({after['id'][:8]}), and Марія asked to be erased: {erased}.")
        pulled = collect(log, srv_old, old.infra / "backups", collected, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and len(nights(collected)) == 2, f"the owner's computer holds both nights: "
                                                                          f"{nights(collected)}")
        night = nights(collected)[-1]
        stamp = night.removeprefix("birka-")
        taken = f"{stamp[0:4]}-{stamp[4:6]}-{stamp[6:8]} {stamp[9:11]}:{stamp[11:13]}:{stamp[13:15]}+00"
        asked = old.psql("SELECT entity_id AS credit_id, created_at FROM audit_log\n"
                         "WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'\n"
                         f"  AND created_at > '{taken}'\nORDER BY created_at;",
                         title="Restoring, step 7, on the old database before it goes")
        asked_ids = [l.split("|")[0] for l in asked.splitlines() if l]
        log.check(asked_ids == [people["Марія Пізня"]], f"the query lists Марія's debt alone: {asked_ids}")
        old.sh("docker compose --profile ops down -v --remove-orphans", title="The old server is lost, its volumes too")
        old = None

        # --- part 3: restoring for real --------------------------------------
        log.write("\n# Part 3. Restoring for real (backup runbook), on a new server")
        drilled = [p.name.removesuffix(".drill.json") for p in sorted(collected.rglob("birka-*.drill.json"))
                   if json.loads(p.read_text()).get("ok") is True]
        log.check(bool(drilled) and drilled[-1] == night, f"1. the newest night whose drill held: `{drilled[-1:]}`")
        archive = next(collected.rglob(f"{night}.dump.age"))
        opened = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age", "birka-edge-check-ops", "--decrypt",
                                 "-i", "/owner/birka-backup-key.txt", "-o", "/owner/birka.dump",
                                 f"/owner/{archive.relative_to(owner_pc)}"], capture_output=True, text=True)
        digest = subprocess.run(["shasum", "-a", "256", str(owner_pc / "birka.dump")], capture_output=True,
                                text=True).stdout.split()[0]
        manifest = json.loads(next(collected.rglob(f"{night}.json")).read_text())
        log.write(f"\n**2.** `age --decrypt -i birka-backup-key.txt -o birka.dump {night}.dump.age` (age from the ops "
                  f"image, `--network none`) — exit {opened.returncode}; `shasum -a 256 birka.dump`: {digest[:16]}…")
        log.check(opened.returncode == 0 and digest == manifest["archive_sha256"],
                  "2. opened with the owner's key; its SHA-256 equals `archive_sha256`")
        srv_new = WORK / "new-server/srv/birka"
        subprocess.run(["git", "clone", "-q", str(REPO), str(srv_new)], check=True)
        subprocess.run(["git", "-C", str(srv_new), "checkout", "-q", "--detach", commit], check=True)
        new = Server(log, srv_new, override, WORK / "new-server/home")
        shutil.copy(srv_old / "infra/.env", srv_new / "infra/.env")
        os.chmod(srv_new / "infra/.env", 0o600)
        log.write("\nThe new server: a fresh clone at the same commit, the old `.env` (from the password manager).")
        remote = "umask 077 && cat > ~/birka.dump"
        assert f"ssh <you>@<server> '{remote}' < birka.dump" in (
            REPO / ".ai/project-memory/backup-restore-runbook.md").read_text(), "the runbook prints another copy line"
        with (owner_pc / "birka.dump").open("rb") as dump:
            sent = subprocess.run(["/bin/sh", "-c", remote], env=new.shell, stdin=dump, capture_output=True, text=True)
        arrived = new.home / "birka.dump"
        same = sent.returncode == 0 and hashlib.sha256(arrived.read_bytes()).hexdigest() == digest
        log.write(f"\n**3. The copy, from the owner's computer** — exit {sent.returncode}. The remote half of "
                  f"`ssh <you>@<server> '{remote}' < birka.dump`, run on the server with its own home.")
        log.check(same and oct(arrived.stat().st_mode & 0o777) == "0o600",
                  f"3. the server's copy is whole and its owner's alone ({oct(arrived.stat().st_mode & 0o777)[2:]})")
        new.sh("docker compose build\ndocker compose --profile ops build ops", title="Install step 3's build",
               timeout=1800, tail=5)
        new.sh("docker compose up -d --wait db", title="3. The database alone")
        new.sh("docker compose exec -T db sh -c 'pg_restore --username=\"$POSTGRES_USER\" --dbname=\"$POSTGRES_DB\" "
               "--exit-on-error --single-transaction --no-owner --no-privileges' < ~/birka.dump",
               title="4. The restore, through the database's own container")
        new.sh("docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
               "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role",
               title="5. The schema (nothing to do: the code is the night's) and the app's role")
        new.sh("docker compose up -d\n"
               f"curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:{HTTPS}/api/v1/ready; echo",
               title="6. Start")
        owner = Phone(OWNER_TG, "Власниця")
        shop = Shop(owner)
        restored = {"on_hand": shop.on_hand(), "sales": shop.sales()}
        log.check(restored == at_night, f"6. signed in, a stock view: the night's stock and sales are back, the "
                                        f"sale after it is not: {restored}")
        log.check(new.who("api") == "birka_app False", "the new server's API connects as birka_app")
        log.check(new.held(), "the new server's containers are held")
        log.check(Decimal(owner.get(f"/api/v1/credits/{people['Ірина Винна']}")["owed"]) == 1000,
                  "Ірина still owes 1000 on the new server")
        new.refreshed()
        new.sh("rm ~/birka.dump", title="6. The plaintext dump deleted once the shop runs")
        (owner_pc / "birka.dump").unlink()
        log.check(not arrived.exists() and not list(new.infra.rglob("birka.dump")),
                  "6. no plaintext dump is left, on the server or on the owner's computer")
        gone = None
        for _ in range(30):
            gone = new.psql(f"SELECT customer_name IS NULL FROM customer_credit WHERE id = '{people['Ганна Давня']}';",
                            title="7. Ганна, past her term") == "t"
            if gone:
                break
            time.sleep(5)
        log.check(bool(gone), "7. the watcher erased Ганна, past her term, soon after it started")
        named = new.psql(f"SELECT id, customer_name FROM customer_credit WHERE id IN ('{people['Марія Пізня']}');",
                         title="7. On the restored server, the names of those asked since the night")
        log.check(named.endswith("|Марія Пізня"), f"Марія's name is back: `{named.split('|')[-1]}`")
        again_erased = owner.ok("POST", f"/api/v1/credits/{people['Марія Пізня']}/erase-customer", {})
        log.check(owner.get(f"/api/v1/credits/{people['Марія Пізня']}")["customer_name"] is None,
                  f"7. the owner finds her in «Покупці» and erases her again: {again_erased}")
        new.sh("mkdir -p backups\n"
               "docker compose --profile ops run --rm ops\n"
               "docker compose run --rm backup-watch python -m scripts.backup_watch --status",
               title="8. Backups on the new server: its first night, its state")
        recollected = collect(log, srv_new, new.infra / "backups", collected,
                              "8. The owner's computer pointed at the new server")
        log.check(recollected.returncode == 0 and len(nights(collected)) == 3,
                  f"8. the new server's first night beside the old server's two: {nights(collected)}")
        sold_new = owner.call("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["L"]), key=True)
        log.check(sold_new.status_code == 201, f"a sale on the new server ({sold_new.status_code})")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        for server in (old, new):
            if server is None:
                continue
            try:
                server.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None)
            except Exception as error:  # noqa: BLE001
                log.write(f"\nCould not remove: {error!r}")
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

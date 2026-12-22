"""An update that moves PostgreSQL's and Caddy's images under a shop's data,
and going back, on 2026-12-22.

PR #324 moved both images (PostgreSQL 17.11 to 17.12, Caddy 2.11.6 to 2.11.9)
and the libraries under the app; the schema stayed at `0041`. Every update
rehearsed before kept the images it began with, pinned on 2026-10-10. A real
server takes its first moved image with the first monthly refresh.

Two pairs, a run each:

- `update`: a shop installed and used on the release before the refresh
  (`ae19a2e`), then "a new version"'s block whole, PostgreSQL's new files
  started on the old ones' data; then **going back, 1**, the code alone, and
  fixed forward. The images the block needs are not on this Mac when it asks
  for them, as on a server: they come from Docker Hub.
- `trouble`: the same shop, and an image that cannot be fetched when the
  block reaches `up -d`; then the database's sorting rules changed under it,
  as another build of ICU would (here by its catalogue row: both images
  carry the same rules).

The log, the server's shell, the signed sign-in and the shop are the install
rehearsal's of the same day (the folder beside this one); its stand-ins too.

`fetch-first` runs the block as the runbook has it since: the two images
fetched before anything changes.

Usage: rehearse_update_across_images.py update|trouble|fetch-first <evidence file>
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import shutil
import ssl
import subprocess
import sys
import threading
import time
from decimal import Decimal
from pathlib import Path

import httpx

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "install_rehearsal", HERE.parent / "2026-12-22-install-restore-new-images/rehearse_install_restore.py")
install = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(install)
Log, Phone, Shop = install.Log, install.Phone, install.Shop
REPO, HOME, DOCKER, HTTPS = install.REPO, install.HOME, str(install.DOCKER_BIN / "docker"), install.HTTPS
OWNER_TG, SELLER_TG = install.OWNER_TG, install.SELLER_TG

WORK = HOME / ".cache/birka-runtime/rehearsal-images-1222"
OLD, NEW = "ae19a2e", "5a07375"
HEAD = "0041_first_days_mark"
VERSIONS = {OLD: ("17.11", "v2.11.6", "3.12.14"), NEW: ("17.12", "v2.11.9", "3.12.16")}
READY = f"curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:{HTTPS}/api/v1/ready; echo"
SORTING = ("SELECT datcollversion, pg_database_collation_actual_version(oid) FROM pg_database "
           "WHERE datname = current_database();")
GIN = "ix_product_variant_attributes_gin"


def images(commit: str) -> dict[str, str]:
    """The images a release's compose file names, by service."""
    compose = subprocess.run(["git", "-C", str(REPO), "show", f"{commit}:infra/docker-compose.yml"],
                             capture_output=True, text=True, check=True).stdout
    return {service: re.search(rf"image: ({name}:\S+@sha256:[0-9a-f]{{64}})", compose).group(1)
            for service, name in (("db", "postgres"), ("caddy", "caddy"))}


def here(image: str) -> bool:
    return subprocess.run([DOCKER, "image", "inspect", image], capture_output=True).returncode == 0


def forget(log: Log, commit: str, why: str) -> None:
    for image in images(commit).values():
        if here(image):
            subprocess.run([DOCKER, "rmi", image], capture_output=True, text=True)
        log.check(not here(image), f"{why}: `{image[:46]}…` is not on this machine")


class Outage(threading.Thread):
    """A phone asking every quarter of a second whether the app is ready."""

    def __init__(self) -> None:
        super().__init__(daemon=True)
        self.done = threading.Event()
        self.failed: list[float] = []
        self.asked = 0

    def run(self) -> None:
        with httpx.Client(verify=False, timeout=2) as phone:
            while not self.done.is_set():
                self.asked += 1
                try:
                    ok = phone.get(f"https://localhost:{HTTPS}/api/v1/ready").status_code == 200
                except httpx.HTTPError:
                    ok = False
                if not ok:
                    self.failed.append(time.monotonic())
                self.done.wait(0.25)

    def seconds(self) -> float:
        self.done.set()
        self.join(5)
        return round(self.failed[-1] - self.failed[0], 1) if self.failed else 0.0


class Rehearsal:
    def __init__(self, log: Log, server: install.Server) -> None:
        self.log, self.server = log, server
        self.debt = ""

    # --- what runs, and what it holds ------------------------------------
    def runs(self, commit: str) -> None:
        for service, image in images(commit).items():
            said = self.server.sh(f"docker inspect -f '{{{{.Config.Image}}}}' $(docker compose ps -q {service})",
                                  title=f"The image {service} runs").stdout.strip()
            self.log.check(said == image, f"{service} runs `{commit}`'s image: `{said[:46]}…`")
        said = self.server.sh("docker compose exec -T db postgres --version\n"
                              "docker compose exec -T caddy caddy version\n"
                              "docker compose exec -T api python --version\n"
                              "docker compose exec -T api printenv BIRKA_RELEASE",
                              title="The versions, said from inside").stdout.strip().splitlines()
        database, caddy, python = VERSIONS[commit]
        self.log.check(said[0].endswith(f" {database}") and said[1].startswith(caddy) and said[2].endswith(python)
                       and said[3] == commit, f"PostgreSQL {database}, Caddy {caddy}, Python {python}, release `{commit}`")

    def database_started(self) -> None:
        said = self.server.sh("docker compose logs --no-log-prefix db | grep -E 'shut down|recover|FATAL|PANIC|"
                              "collation|starting PostgreSQL' | tail -5", title="How the database started").stdout
        self.log.check("database system was shut down at" in said and "not properly" not in said
                       and "recovery" not in said and "collation" not in said,
                       "it started on files closed properly: no recovery, no word of the sorting rules")

    def sorting(self) -> tuple[str, str]:
        kept, has = self.server.psql(SORTING, title="The sorting rules the indexes were built by, and the image's"
                                     ).splitlines()[-1].split("|")
        return kept, has

    def indexes_hold(self) -> None:
        """Every btree read against its table, by PostgreSQL's own tool, and
        the one GIN index asked beside a full read."""
        said = self.server.sh("docker compose exec -T db sh -c 'pg_amcheck --username=\"$POSTGRES_USER\" "
                              "--install-missing --heapallindexed --parent-check \"$POSTGRES_DB\" "
                              "&& echo every index holds'\n"
                              "docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -qc "
                              "\"DROP EXTENSION amcheck\"'", title="Every index against its table (`pg_amcheck`)")
        self.log.check("every index holds" in said.stdout, "every btree index agrees with its table")
        # The app fills `attributes` nowhere, so each of the six rows holds
        # `{}` and the index is asked for all of them.
        ask = "SELECT count(*) FROM product_variant WHERE attributes @> '{}';"
        plan = self.server.psql(f"SET enable_seqscan = off; EXPLAIN (COSTS OFF) {ask}", title="How it is asked")
        self.log.check(f"Bitmap Index Scan on {GIN}" in plan, "asked through the GIN index")
        by = [self.server.psql(f"SET enable_seqscan = {seq}; SET enable_bitmapscan = {bit}; {ask}",
                               title=f"The product attributes, {how}").splitlines()[-1]
              for seq, bit, how in (("off", "on", "by the GIN index"), ("on", "off", "by reading the table"))]
        self.log.check(by == ["6", "6"], f"the GIN index finds what the table holds, six products: {by}")

    def state(self) -> dict:
        owner = Phone(OWNER_TG, "Власниця")
        shop = Shop(owner)
        credit = owner.get(f"/api/v1/credits/{self.debt}")
        found = owner.get(f"/api/v1/catalog/stock-options?store_id={shop.store}&location_id={shop.warehouse}"
                          "&query=" + "лоран")["items"]
        return {"on_hand": shop.on_hand(), "sales": shop.sales(), "owed": Decimal(credit["owed"]),
                "customer": credit["customer_name"], "found": [i["display_name"] for i in found]}

    def sell(self, where: str) -> None:
        seller = Phone(SELLER_TG, "Оксана")
        shop = Shop(Phone(OWNER_TG, "Власниця"))
        sold = seller.call("POST", "/api/v1/sales", shop.sale_body(self.choc, self.size), key=True)
        self.log.check(sold.status_code == 201, f"a sale {where} ({sold.status_code})")

    def certificate(self) -> str:
        return hashlib.sha256(ssl.get_server_certificate(("localhost", HTTPS)).encode()).hexdigest()[:16]

    # --- the shop ---------------------------------------------------------
    def installed(self, commit: str) -> None:
        server, log = self.server, self.log
        log.write(f"\n# The shop, installed and used on `{commit}`")
        subprocess.run(["git", "clone", "-q", str(REPO), str(server.srv)], check=True)
        subprocess.run(["git", "-C", str(server.srv), "checkout", "-q", "--detach", commit], check=True)
        server.sh("cp .env.example .env && chmod 600 .env", title="Install step 2", release=False)
        made = {k: server.sh(f"openssl rand -base64 {n}", title=f"{k}: `openssl rand -base64 {n}`", release=False,
                             tail=0).stdout.strip()
                for k, n in (("POSTGRES_PASSWORD", 32), ("BIRKA_APP_DB_PASSWORD", 32), ("BIRKA_SESSION_SECRET", 48))}
        log.secrets.extend(made.values())
        keygen = subprocess.run([DOCKER, "run", "--rm", "--network", "none", "--entrypoint", "age-keygen",
                                 "birka-edge-check-ops"], capture_output=True, text=True, check=True)
        recipient = re.search(r"age1[0-9a-z]+", keygen.stdout + keygen.stderr).group(0)
        for key, value in {"BIRKA_APP_ENV": "production", "BIRKA_DOMAIN": "localhost", **made,
                           "BIRKA_TELEGRAM_BOT_TOKEN": install.BOT_TOKEN, "BIRKA_BACKUP_AGE_RECIPIENTS": recipient,
                           "BIRKA_SENTRY_DSN": ""}.items():
            server.set_env(key, value)
        server.sh("docker compose build\ndocker compose --profile ops build ops\ndocker compose up -d --wait db\n"
                  "docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
                  "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role\n"
                  f"mkdir -p backups\ndocker compose up -d\n{READY}",
                  title="Install steps 3, 4 and 8's directory", timeout=2400, tail=12)
        server.sh("docker compose run --rm --no-deps api python -m scripts.seed_organization \\\n"
                  f"  --telegram-user-id {OWNER_TG} --owner-name \"Власниця\" --org-name \"Репетиція\" \\\n"
                  "  --main-name \"Магазин на Ринку\" --second-name \"Магазин у ТЦ\"\n"
                  "docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {SELLER_TG} --store MAIN --role SELLER",
                  title="Install steps 6 and 7", tail=6)
        owner = Phone(OWNER_TG, "Власниця")
        shop = Shop(owner)
        # Names the Ukrainian rules sort unlike a byte order would.
        for colour in ("шоколад", "бежевий", "ґранатовий", "їжаковий", "єдвабний", "індиго"):
            body = owner.ok("POST", "/api/v1/catalog/products", {
                "store_id": shop.store, "concept": f"Лоран {colour}", "variant": {"color": colour},
                "sizes": [{"system": "ALPHA", "code": "M"}]}, key=True, expect=201)
            size = body["sizes"][0]["size_id"]
            owner.ok("POST", "/api/v1/inventory/receipts", shop.receipt(body["product_variant_id"], size, 9), key=True,
                     expect=201)
            if colour == "шоколад":
                self.choc, self.size = body["product_variant_id"], size
        self.debt = owner.ok("POST", "/api/v1/sales", shop.sale_body(self.choc, self.size, credit={
            "customer_name": "Ірина Винна", "customer_phone": "0671110003", "paid_now": "500.00"}), key=True,
            expect=201)["credit"]["credit_id"]
        self.sell("before anything moves")

    # --- the runbook's blocks ---------------------------------------------
    def block(self, commit: str, title: str, *, update: bool, expect: int | None = 0,
              fetch_first: bool = False) -> tuple[float, str]:
        """"A new version" whole, or going back, 1. The prune is asked, not run
        (this Mac holds other projects' images): `forget` does its part."""
        srv = self.server.srv
        lines = [f"git -C {srv} fetch && git -C {srv} checkout {commit}",
                 f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)",
                 "docker compose build && docker compose --profile ops build ops"]
        if fetch_first:
            lines.insert(2, "docker compose pull db caddy")
        if update:
            lines = ["docker compose --profile ops run --rm ops                 # a backup now", *lines,
                     "docker compose --profile ops run --rm --no-deps ops alembic upgrade head",
                     "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role"]
        lines += ["docker compose up -d", READY]
        outage = Outage()
        outage.start()
        done = self.server.sh("\n".join(lines), title=title, timeout=2400, tail=45, expect=expect)
        seconds = outage.seconds()
        self.log.write(f"\nA phone asking every quarter of a second was refused or unanswered for {seconds} s "
                       f"({len(outage.failed)} of {outage.asked} times).")
        return seconds, done.stdout

    def night(self, where: str) -> None:
        self.server.sh("docker compose --profile ops run --rm ops\n"
                       "docker compose run --rm backup-watch python -m scripts.backup_watch --status",
                       title=f"A night {where}, its drill and its state", tail=14)
        last = json.loads((self.server.infra / "backups/last-run.json").read_text())
        self.log.check(last.get("ok") is True, f"the night {where} is good, its drill held")


def update(r: Rehearsal) -> None:
    log = r.log
    forget(log, OLD, "before the install")
    r.installed(OLD)
    r.runs(OLD)
    before, kept, shown = r.state(), r.sorting(), r.certificate()
    log.write(f"\nState: {before}. Caddy's certificate: `{shown}…`.")
    forget(log, NEW, "before the update, as on a server")

    log.write(f"\n# The update, `{OLD}` to `{NEW}`: both images move, the schema does not")
    seconds, said = r.block(NEW, "A new version (server runbook), the block whole", update=True)
    log.check(all(here(i) for i in images(NEW).values()), "the block fetched both new images, at its `up -d`")
    log.write("\nThe lines that fetched: " + "; ".join(sorted({l.strip() for l in said.splitlines()
                                                              if re.search(r"Image .*(Pull|Building)", l)})[:6]))
    r.runs(NEW)
    r.database_started()
    log.check(r.server.psql("SELECT version_num FROM alembic_version;", title="The schema") == HEAD, "the schema is `0041`")
    log.check(r.state() == before, "stock, sales, the debt and the catalogue's order are as they were")
    now = r.sorting()
    log.check(now == kept and now[0] == now[1], f"the sorting rules did not move: {kept} before, {now} now")
    r.indexes_hold()
    log.check(r.certificate() == shown, "Caddy serves the certificate it had: its volume was read, none asked for again")
    log.check(r.server.held(), "every container held")
    r.server.sh(f"docker compose exec -T db sh -c 'time psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -c "
                f"\"REINDEX INDEX CONCURRENTLY {GIN}\"'", title="17.12's notes: the GIN index built again")
    r.sell("on the new version")
    r.night("on the new version")
    after = r.state()
    log.write(f"\nThe app was away for {seconds} s.")

    log.write("\n# Going back, 1: the code alone, after the prune took the old images")
    forget(log, OLD, "as the update's `docker image prune` leaves it")
    seconds, _ = r.block(OLD, "Going back, 1 (server runbook)", update=False)
    r.runs(OLD)
    r.database_started()
    log.check(r.state() == after, "PostgreSQL 17.11 reads what 17.12 wrote: nothing recorded since is lost")
    r.indexes_hold()
    log.check(r.certificate() == shown, "the certificate is still the same")
    r.sell("on the old version again")
    last = r.state()
    log.write(f"\nThe app was away for {seconds} s.")

    log.write("\n# Fixed forward")
    r.block(NEW, "A new version again, the block whole", update=True)
    r.runs(NEW)
    r.database_started()
    log.check(r.state() == last, "and nothing is lost on the way forward")
    r.indexes_hold()
    r.night("after going back and forward")


def trouble(r: Rehearsal) -> None:
    log, server = r.log, r.server
    r.installed(OLD)
    before = r.state()
    ids = "for s in db api caddy backup-watch; do echo $s $(docker compose ps -q $s); done"
    running = server.sh(ids, title="What runs before the update").stdout

    log.write("\n# An image that cannot be fetched")
    # A registry nobody answers at, in place of Docker Hub, for the database's
    # image alone. The digest is the release's own.
    gone = WORK / "gone.yml"
    digest = images(NEW)["db"].split("@")[1]
    gone.write_text(f"services:\n  db:\n    image: 127.0.0.1:9/postgres:17-alpine@{digest}\n")
    files = server.shell["COMPOSE_FILE"]
    backup = "docker compose --profile ops run --rm ops"
    server.sh(backup, title="The update's first line: a backup now", tail=3)
    server.shell["COMPOSE_FILE"] = f"{files}:{gone}"
    srv = server.srv
    outage = Outage()
    outage.start()
    failed = server.sh(f"git -C {srv} fetch && git -C {srv} checkout {NEW}\n"
                       f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
                       "docker compose build && docker compose --profile ops build ops\n"
                       "docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
                       "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role\n"
                       f"docker compose up -d\n{READY}",
                       title="The rest of the block, the registry not answering", expect=None, timeout=1200, tail=14)
    seconds = outage.seconds()
    server.shell["COMPOSE_FILE"] = files
    log.check(failed.returncode != 0, f"the block stops at `up -d` (exit {failed.returncode})")
    still = server.sh(ids, title="What runs after it").stdout
    log.check(still == running, "not one container was touched: the old version runs on")
    log.check(seconds == 0, f"the shops noticed nothing: away for {seconds} s")
    log.check(r.state() == before, "stock, sales and the debt are as they were")
    r.sell("meanwhile, on the old version")
    before = r.state()
    fetched = server.sh("docker compose pull db caddy", title="The same images asked for alone, the registry back",
                        tail=6)
    log.check(fetched.returncode == 0, "`docker compose pull db caddy` fetches exactly the release's two")
    r.block(NEW, "The block again, the registry back", update=True)
    r.runs(NEW)
    log.check(r.state() == before, "updated, nothing lost")

    log.write("\n# The database's sorting rules changed under it")
    server.psql("UPDATE pg_database SET datcollversion = '153.120' WHERE datname = current_database();",
                title="As another build of ICU would leave it (the catalogue's row, for the rehearsal only)")
    server.sh(f"docker compose restart db api backup-watch\n{READY}", title="Started again on it", tail=4)
    kept, has = r.sorting()
    log.check(kept != has, f"the query names it: built by `{kept}`, the image has `{has}`")
    warned = server.sh("docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -c \"SELECT 1\"' 2>&1",
                       title="What the database itself says").stdout
    log.check("collation version mismatch" in warned, "PostgreSQL warns on every connection: «collation version mismatch»")
    ready = httpx.get(f"https://localhost:{HTTPS}/api/v1/ready", verify=False, timeout=5)
    log.check(ready.status_code == 200, f"and the app says it is ready ({ready.status_code}): nobody is told")
    server.sh("docker compose stop api backup-watch\n"
              "docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -v ON_ERROR_STOP=1 "
              "-c \"REINDEX DATABASE\" -c \"ALTER DATABASE \\\"$POSTGRES_DB\\\" REFRESH COLLATION VERSION\"'\n"
              f"docker compose up -d\n{READY}", title="The remedy: the indexes built again, then the version", tail=12)
    kept, has = r.sorting()
    log.check(kept == has, f"they agree again: `{kept}`, `{has}`")
    r.indexes_hold()
    log.check(r.state() == before, "nothing else changed")
    r.sell("after it")


def fetch_first(r: Rehearsal) -> None:
    log, server = r.log, r.server
    r.installed(OLD)
    before = r.state()
    ids = "for s in db api caddy backup-watch; do echo $s $(docker compose ps -q $s); done"
    running = server.sh(ids, title="What runs before the update").stdout
    forget(log, NEW, "before the update, as on a server")

    log.write("\n# The block as the runbook has it now, the registry not answering")
    gone = WORK / "gone.yml"
    digest = images(NEW)["db"].split("@")[1]
    gone.write_text(f"services:\n  db:\n    image: 127.0.0.1:9/postgres:17-alpine@{digest}\n")
    # The backup, the first line, starts the database it is given: by the
    # release that runs, so with its own image.
    server.sh("docker compose --profile ops run --rm ops", title="Its first line: a backup now", tail=3)
    files = server.shell["COMPOSE_FILE"]
    server.shell["COMPOSE_FILE"] = f"{files}:{gone}"
    srv = server.srv
    outage = Outage()
    outage.start()
    failed = server.sh(f"git -C {srv} fetch && git -C {srv} checkout {NEW}\n"
                       f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
                       "docker compose pull db caddy\n"
                       "docker compose build && docker compose --profile ops build ops\n"
                       "docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
                       "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role\n"
                       f"docker compose up -d\n{READY}",
                       title="The rest of it", expect=None, timeout=1200, tail=14)
    seconds = outage.seconds()
    server.shell["COMPOSE_FILE"] = files
    log.check(failed.returncode != 0, f"it stops (exit {failed.returncode})")
    log.check("alembic" not in failed.stdout and "birka_app" not in failed.stdout and "Built" not in failed.stdout,
              "at the fetch: nothing was built, no migration and no change of the role ran")
    log.check(server.sh(ids, title="What runs after it").stdout == running, "not one container was touched")
    log.check(seconds == 0, f"the shops noticed nothing: away for {seconds} s")
    log.check(r.state() == before, "stock, sales and the debt are as they were")
    r.sell("meanwhile, on the old version")
    before = r.state()

    log.write("\n# The same block again, the registry back; then back by code alone")
    away, said = r.block(NEW, "A new version (server runbook), whole", update=True, fetch_first=True)
    log.check(all(here(i) for i in images(NEW).values()), "both new images were fetched")
    r.runs(NEW)
    log.check(r.state() == before, "updated, nothing lost")
    r.sell("on the new version")
    before = r.state()
    forget(log, OLD, "as the update's `docker image prune` leaves it")
    back, _ = r.block(OLD, "Going back, 1 (server runbook)", update=False, fetch_first=True)
    r.runs(OLD)
    log.check(r.state() == before, "back, nothing lost")
    r.sell("on the old version again")
    log.write(f"\nThe app was away for {away} s for the update and {back} s for going back.")


def main() -> int:
    which, out = sys.argv[1], Path(sys.argv[2]).resolve()

    class OneFile(Log):
        def write(self, text: str) -> None:
            text = self.clean(text)
            print(text, flush=True)
            self.lines.append(text)
            out.write_text("\n".join(self.lines) + "\n")

    log = OneFile(out.parent)
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(install.OVERRIDE)
    log.write(f"# Rehearsal: images moved under a shop's data — {which}\n\nStarted "
              f"{time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Test secrets, the tests' fake bot token; no way out of the "
              "compose network but Caddy's loopback.")
    server = install.Server(log, WORK / "server/srv/birka", override, WORK / "server/home")
    try:
        {"update": update, "trouble": trouble, "fetch-first": fetch_first}[which](Rehearsal(log, server))
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        if server.srv.exists():
            server.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None, tail=3)
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

"""Three cases of going back and restoring that the reports of 2026-12-05
listed as not rehearsed, rehearsed on 2026-12-06 with the runbooks as they
stand at main:

1. **Going back whole on the same server** (server runbook, going back 3),
   the block read from the runbook as it prints it and run in its three
   parts, with what its two `# here` lines ask done between them: steps 7's
   and 8's queries while the database can be read, then step 8's people,
   the sign-out first, before `up -d`. From `7d6835db` (main on 2026-10-16,
   schema `0040`) to main, and back to the backup the update took.
2. **A customer erased on request after that backup whose debts were then
   paid.** Ірина owes on two debts at the backup. Since: one paid off and
   her data erased from it (the other, still open, keeps her), then the
   other paid off and erased too. Going back brings both debts back open,
   with her name, and restoring's step 7 asks the owner to erase them
   again.
3. **Restoring for real with the old database gone.** Forward to main
   again, a night, then changes since it; the server lost without its
   database read. On a new server the owner repeats only what they
   remember (the lost phone, before step 6's start); then what the
   restored server shows of the rest is read: `scripts.people list`,
   «Магазини», «Покупці».

Compose project `birka-restore-check`, Caddy on this Mac's loopback
(58180/58543), nothing else published. Another rehearsal waits overnight in
`birka-edge-check` (58080/58443): this one stays out of its project, ports
and volumes, and refuses to start between 05:00 and 07:30 Kyiv, when that
one runs. The owner's backup key is made with the ops image already on this
Mac (`birka-edge-check-ops`, `--network none`), as the earlier rehearsals
made it. The phones are the API through Caddy, signed in as Telegram signs
them, with the tests' fake bot token. Test secrets are made for the run and
kept out of the log. This project's images are removed at the end; the
build cache stays.

Usage: rehearse_restore_deeper.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import textwrap
import time
import uuid
from datetime import datetime
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# One copy of the earlier rehearsals' helpers, given this rehearsal's own
# project and ports: they read these names when called.
second = _load("second_store", HERE.parent / "2026-12-03-second-store-rehearsal/rehearse_second_store.py")
install = second.install
PROJECT, HTTP, HTTPS = "birka-restore-check", 58180, 58543
install.PROJECT, install.HTTP, install.HTTPS = PROJECT, HTTP, HTTPS
second.PROJECT, second.HTTPS = PROJECT, HTTPS
READY = f"curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:{HTTPS}/api/v1/ready; echo"
second.READY = READY
OVERRIDE = (install.OVERRIDE.replace("127.0.0.1:58080:", f"127.0.0.1:{HTTP}:")
            .replace("127.0.0.1:58443:", f"127.0.0.1:{HTTPS}:"))
VOLUME = f"{PROJECT}_db_data"   # birka_db_data on a server (`name: birka`)
OPS_IMAGE = f"{PROJECT}-ops"

Log, Server, Phone, Shop, collect, nights = (install.Log, install.Server, install.Phone, install.Shop,
                                             install.collect, install.nights)
REPO, HOME, DOCKER_BIN, KYIV, BOT_TOKEN = install.REPO, install.HOME, install.DOCKER_BIN, install.KYIV, install.BOT_TOKEN
OWNER_TG, SELLER_TG, FILE_1 = install.OWNER_TG, install.SELLER_TG, install.FILE_1
SEED, grant, said = second.SEED, second.grant, second.said
DARYNA_TG, NINA_TG, VIRA_TG, LARYSA_TG = 700_000_406, 700_000_407, 700_000_431, 700_000_432
OLD, OLD_HEAD, NEW_HEAD = "7d6835db", "0040", "0041"
WORK = HOME / ".cache/birka-runtime/rehearsal-restore-deeper-1206"
RUNBOOK = REPO / ".ai/project-memory/server-runbook.md"
ERASED = ("SELECT entity_id AS credit_id, created_at FROM audit_log\n"
          "WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'\n"
          "  AND created_at > '{taken}'\nORDER BY created_at;")
ACCESS = ("SELECT a.created_at, a.action, s.name AS store_changed, a.after\n"
          "FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id\n"
          "WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '{taken}'\n"
          "ORDER BY a.created_at;")
LIST = "docker compose run --rm --no-deps api python -m scripts.people list"


def people(command: str, person: int, where: str = "") -> str:
    return ("docker compose run --rm --no-deps api python -m scripts.people " + command + " \\\n"
            f"  --approved-by {OWNER_TG} --telegram-user-id {person}" + (f" \\\n  {where}" if where else ""))


# Part 1's access changes since the backup, as made, and as step 8 makes them
# again: the sign-out first.
PEOPLE_1 = "\n".join((
    people("sign-out", SELLER_TG),
    people("remove", DARYNA_TG, "--store MAIN"),
    grant(NINA_TG, "--store SECOND", "SELLER"),
    grant(LARYSA_TG, "--store MAIN", "SELLER"),
    LIST,
))


# --- reading the server -----------------------------------------------------
def running(server: Server) -> tuple[str, str]:
    """What the API runs: its release, its code's newest migration, and the schema."""
    seen = server.sh("docker compose exec -T api printenv BIRKA_RELEASE\n"
                     "docker compose exec -T api sh -c 'ls migrations/versions | grep -E \"^[0-9]{4}_\" | sort | tail -1'\n"
                     "docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -At "
                     "-c \"SELECT version_num FROM alembic_version\"'",
                     title="What the API runs (its release, its code's newest migration), and the schema",
                     release=False).stdout.split()
    return seen[0], seen[1].removesuffix(".py").split("_", 1)[0] + "/" + seen[2].split("_", 1)[0]


def customers(phone: Phone, store: str) -> tuple[int, list[str]]:
    """«Покупці»: the store's customers, as a phone reads them; the names
    alone, for the log (never their phones)."""
    answer = phone.call("GET", f"/api/v1/credits/customers?store_id={store}&limit=50")
    if answer.status_code != 200:
        return answer.status_code, []
    return 200, sorted(c["customer_name"] or "—" for c in answer.json()["items"])


def debt(owner: Phone, credit: str) -> tuple[str, str]:
    """A debt's customer (or «—» once erased) and what is owed."""
    body = owner.get(f"/api/v1/credits/{credit}")
    return body.get("customer_name") or "—", body["owed"]


def pay_off(owner: Phone, credit: str) -> None:
    owed = owner.get(f"/api/v1/credits/{credit}")["owed"]
    owner.ok("POST", f"/api/v1/credits/{credit}/payments",
             {"command_id": str(uuid.uuid4()), "amount": owed, "payment_method": "CASH"}, expect=201)


def erase(owner: Phone, credit: str) -> str:
    """«Стерти дані покупця» on a debt, through its request: what it did, or its refusal."""
    answer = owner.call("POST", f"/api/v1/credits/{credit}/erase-customer", {})
    if answer.status_code == 200:
        body = answer.json()
        return f"erased {body['erased']}, still open {body['still_open']}"
    return said(answer)


def store_state(owner: Phone, code: str) -> str:
    return next(s["state"] for s in owner.get("/api/v1/stores") if s["code"] == code)


def set_state(owner: Phone, store_id: str, state: str, reason: str) -> str:
    answer = owner.call("POST", f"/api/v1/stores/{store_id}/state",
                        {"command_id": str(uuid.uuid4()), "state": state, "reason": reason})
    return answer.json().get("state", said(answer)) if answer.status_code == 200 else said(answer)


def stores_of(person: int, name: str) -> list[str] | int:
    phone = Phone(person, name)
    if phone.signed_in != 200:
        return phone.signed_in
    return sorted(s["code"] for s in phone.get("/api/v1/me")["stores"])


def roles_in(listing: str) -> dict[str, list[str]]:
    """`scripts.people list` as the owner reads it: each person's name, then
    a line per store with its role («every store» for the owner)."""
    people_seen: dict[str, list[str]] = {}
    who = None
    for line in listing.splitlines():
        if line[:1].isdigit():
            who = line.split()[1]
            people_seen[who] = []
        elif who and line.startswith("    "):
            people_seen[who].append(" ".join(line.split()))
    return people_seen


def taken_at(night: str) -> str:
    stamp = night.removeprefix("birka-")
    return f"{stamp[0:4]}-{stamp[4:6]}-{stamp[6:8]} {stamp[9:11]}:{stamp[11:13]}:{stamp[13:15]}+00"


def open_night(log: Log, owner_pc: Path, collected: Path, night: str) -> Path:
    """Restoring for real's steps 1-2 on the owner's computer: the night
    opened with the key, its SHA-256 checked against its manifest."""
    archive = next(collected.rglob(f"{night}.dump.age"))
    dump = owner_pc / "birka.dump"
    dump.unlink(missing_ok=True)
    opened = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                             f"{owner_pc}:/owner", "--entrypoint", "age", OPS_IMAGE, "--decrypt",
                             "-i", "/owner/birka-backup-key.txt", "-o", "/owner/birka.dump",
                             f"/owner/{archive.relative_to(owner_pc)}"], capture_output=True, text=True)
    digest = subprocess.run(["shasum", "-a", "256", str(dump)], capture_output=True, text=True).stdout.split()[0]
    manifest = json.loads(next(collected.rglob(f"{night}.json")).read_text())
    log.check(opened.returncode == 0 and digest == manifest["archive_sha256"],
              f"restoring for real's steps 1-2: `{night}` opened with the owner's key; its SHA-256 equals "
              "`archive_sha256`")
    return dump


# --- the runbook's blocks ---------------------------------------------------
def update(server: Server, new: str, title: str) -> None:
    """"A new version", the block whole. The image prune is not run: on this
    Mac it reaches other projects' images and the build cache."""
    srv = server.srv
    server.sh(
        "docker compose --profile ops run --rm ops                 # a backup now, before anything changes\n"
        f"git -C {srv} fetch && git -C {srv} checkout {new}\n"
        f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
        "docker compose build && docker compose --profile ops build ops\n"
        "docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here\n"
        "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too\n"
        "docker compose up -d\n"
        f"{READY}\n"
        "# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images "
        "on this Mac)",
        title=title, timeout=2400, tail=12)


def way_three(srv: Path) -> list[str]:
    """Going back 3, on the same server: the block as the runbook prints it,
    for this server (its path, its volume, Caddy's loopback port), cut at
    its two `# here` lines."""
    text = RUNBOOK.read_text()
    bullet = text.split("**On the same server**", 1)[1]
    block = textwrap.dedent(bullet.split("```sh\n", 1)[1].split("```", 1)[0])
    block = (block.replace("/srv/birka", str(srv))
             .replace("<the previous release commit>", OLD)
             .replace("birka_db_data", VOLUME)
             .replace("curl -fsS ", "curl -kfsS ")
             .replace("https://<domain>/", f"https://localhost:{HTTPS}/"))
    parts, current = [], []
    for line in block.splitlines():
        if line.startswith("# here"):
            parts.append("\n".join(current))
            current = []
        else:
            current.append(line)
    parts.append("\n".join(current))
    return parts


def new_server(log: Log, where: Path, override: Path, commit: str, env: Path, dump: Path) -> Server:
    """Restoring for real's steps 3-5: the code at the release, the `.env`
    from the password manager, the build, the copy in `backups/`, the
    database alone, the restore, the schema and the app's role."""
    subprocess.run(["git", "clone", "-q", str(REPO), str(where)], check=True)
    subprocess.run(["git", "-C", str(where), "checkout", "-q", "--detach", commit], check=True)
    server = Server(log, where, override)
    shutil.copy(env, server.infra / ".env")
    os.chmod(server.infra / ".env", 0o600)
    (server.infra / "backups").mkdir()
    shutil.copy(dump, server.infra / "backups/birka.dump")
    server.sh("docker compose build\ndocker compose --profile ops build ops\ndocker compose up -d --wait db",
              title="3. Install step 3's build; `birka.dump` in `backups/`; the database alone", timeout=2400, tail=5)
    server.sh("docker compose exec -T db sh -c 'pg_restore --username=\"$POSTGRES_USER\" --dbname=\"$POSTGRES_DB\" "
              "--exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump",
              title="4. The restore, through the database's own container")
    server.sh("docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
              "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role",
              title="5. The schema (nothing to do: the code is the night's) and the app's role")
    return server


def not_now() -> str | None:
    now = datetime.now(KYIV)
    minutes = now.hour * 60 + now.minute
    if 5 * 60 <= minutes < 7 * 60 + 30:
        return f"{now:%H:%M} Kyiv: the drawer rehearsal runs in `birka-edge-check` until 07:30"
    return None


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    if (why := not_now()) is not None:
        print(f"Not started: {why}.", file=sys.stderr)
        return 2
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    srv = WORK / "server/srv/birka"
    server: Server | None = Server(log, srv, override)
    assert server.shell["COMPOSE_PROJECT_NAME"] == PROJECT and f":{HTTPS}:" in OVERRIDE and "58443" not in OVERRIDE
    log.write(f"# Rehearsal: going back whole with the people first, a customer erased whose debts were then paid, "
              f"and restoring with the old database gone\n\nFrom `{OLD}` (main on 2026-10-16, schema `{OLD_HEAD}`) to "
              f"main at `{new}` (`{NEW_HEAD}`), back, forward, and onto a new server; started "
              f"{time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose project `{PROJECT}`, Caddy on loopback "
              f"{HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of the compose network but "
              "Caddy's loopback.")
    try:
        # --- part 1: the old release, installed and used ---------------------
        log.write(f"\n# Part 1. The old release, `{OLD}`, installed and used")
        keygen = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age-keygen", "birka-edge-check-ops",
                                 "-o", "/owner/birka-backup-key.txt"], capture_output=True, text=True, check=True)
        recipient = next(l.split(": ", 1)[1].strip() for l in (keygen.stderr + keygen.stdout).splitlines()
                         if "public key:" in l.lower())
        log.secrets.append(next(l for l in (owner_pc / "birka-backup-key.txt").read_text().splitlines()
                                if l.startswith("AGE-SECRET-KEY")))
        subprocess.run(["git", "clone", "-q", str(REPO), str(srv)], check=True)
        subprocess.run(["git", "-C", str(srv), "checkout", "-q", "--detach", OLD], check=True)
        server.sh("cp .env.example .env && chmod 600 .env", title="Install step 2: .env from the example", release=False)
        made = {k: server.sh(f"openssl rand -base64 {n}", title=f"{k}: `openssl rand -base64 {n}`", release=False,
                             tail=0).stdout.strip()
                for k, n in (("POSTGRES_PASSWORD", 32), ("BIRKA_APP_DB_PASSWORD", 32), ("BIRKA_SESSION_SECRET", 48))}
        log.secrets.extend(made.values())
        for key, value in {"BIRKA_APP_ENV": "production", "BIRKA_DOMAIN": "localhost", **made,
                           "BIRKA_TELEGRAM_BOT_TOKEN": BOT_TOKEN, "BIRKA_BACKUP_AGE_RECIPIENTS": recipient,
                           "BIRKA_SENTRY_DSN": ""}.items():
            server.set_env(key, value)
        server.sh("docker compose build\n"
                  "docker compose --profile ops build ops\n"
                  "docker compose up -d --wait db\n"
                  "docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
                  "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role\n"
                  "mkdir -p backups\n"
                  "docker compose up -d\n"
                  f"{READY}",
                  title=f"Install steps 3, 4 and 8's directory, at `{OLD}`", timeout=2400, tail=12)
        log.check(running(server) == (OLD, f"{OLD_HEAD}/{OLD_HEAD}"), f"the API runs `{OLD}` on schema `{OLD_HEAD}`")
        server.sh(SEED + "\n"
                  + grant(SELLER_TG, "--store MAIN", "SELLER", "Оксана") + "\n"
                  + grant(DARYNA_TG, "--store MAIN", "SELLER", "Дарина") + "\n"
                  + grant(NINA_TG, "--store MAIN", "SELLER", "Ніна") + "\n"
                  + grant(LARYSA_TG, "--store MAIN", "MANAGER", "Лариса") + "\n"
                  + LIST,
                  title="Install steps 6 and 7: the owner and the places; Оксана, Дарина and Ніна, sellers of MAIN; "
                        "Лариса, its manager")
        owner = Phone(OWNER_TG, "Власниця")
        shop = Shop(owner)
        second_id = next(s["id"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "SECOND")
        models = {}
        for colour, sizes in (("шоколад", ["M", "L"]), ("бежевий", ["S", "M", "L", "XL"])):
            body = owner.ok("POST", "/api/v1/catalog/products", {
                "store_id": shop.store, "concept": f"Лоран {colour}", "variant": {"color": colour},
                "sizes": [{"system": "ALPHA", "code": c} for c in sizes]}, key=True, expect=201)
            models[colour] = (body["product_variant_id"], {s["code"]: s["size_id"] for s in body["sizes"]})
        choc, choc_sizes = models["шоколад"]
        beige, beige_sizes = models["бежевий"]
        listed = owner.ok("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": shop.store, "location_id": shop.warehouse,
            "file": FILE_1, "file_name": "zoshyt-1.json"}, expect=201)
        answers = {
            "Лоран шоколад M 3 шт 1850": {"allocations": [{"product_variant_id": choc, "size_id": choc_sizes["M"],
                                                           "quantity": 3}], "quantity_basis": "STATED"},
            "Лоран бежевий S-1 M-2 L-1": {"allocations": [{"product_variant_id": beige, "size_id": beige_sizes[c],
                                                           "quantity": n} for c, n in (("S", 1), ("M", 2), ("L", 1))],
                                          "quantity_basis": "STATED_BY_SIZE"},
            "Разом 7 шт": {"skip_reason": "Підсумок сторінки, не товар"},
        }
        for line in owner.get(f"/api/v1/snapshots/{listed['snapshot_id']}/lines?limit=100")["items"]:
            owner.ok("PUT", f"/api/v1/snapshots/{listed['snapshot_id']}/lines/{line['line_no']}",
                     answers[line["raw_text"]])
        revision = owner.get(f"/api/v1/snapshots/{listed['snapshot_id']}")["review_revision"]
        owner.ok("POST", f"/api/v1/snapshots/{listed['snapshot_id']}/approve", {"expected_review_revision": revision})
        for variant, size, n in ((choc, choc_sizes["M"], 10), (choc, choc_sizes["L"], 10),
                                 (beige, beige_sizes["M"], 10), (beige, beige_sizes["L"], 10)):
            owner.ok("POST", "/api/v1/inventory/receipts", shop.receipt(variant, size, n), key=True, expect=201)
        debts = {}
        for key, name, phone, variant, size in (
                ("maria", "Марія Пізня", "0671110002", choc, choc_sizes["M"]),
                ("irina_1", "Ірина Винна", "0671110003", beige, beige_sizes["L"]),
                ("irina_2", "Ірина Винна", "0671110003", beige, beige_sizes["M"])):
            debts[key] = owner.ok("POST", "/api/v1/sales", shop.sale_body(variant, size, price="2000.00", credit={
                "customer_name": name, "customer_phone": phone, "paid_now": "500.00"}), key=True,
                expect=201)["credit"]["credit_id"]
        pay_off(owner, debts["maria"])
        oksana = Phone(SELLER_TG, "Оксана")
        at_start = {k: debt(owner, c) for k, c in debts.items()}
        log.write(f"\nUsed at the old release, through the API: an opening list of 7 approved; deliveries; three sales "
                  f"in parts, of 2 000 with 500 paid. Марія Пізня then paid off; Ірина Винна (one phone) owes on both "
                  f"of hers. The debts: {at_start}")
        log.check(at_start == {"maria": ("Марія Пізня", "0.00"), "irina_1": ("Ірина Винна", "1500.00"),
                               "irina_2": ("Ірина Винна", "1500.00")} and oksana.signed_in == 200,
                  "Марія's debt closed; Ірина's two open, 1 500 each; Оксана's phone signed in")

        # --- part 2: a new version --------------------------------------------
        log.write("\n# Part 2. A new version (server runbook), the block whole: its first line takes the backup")
        update(server, new, f"A new version: `{OLD}` to `{new}`, the block whole")
        log.check(running(server) == (new, f"{NEW_HEAD}/{NEW_HEAD}"), f"the API runs `{new}` on schema `{NEW_HEAD}`")
        before_update = nights(server.infra / "backups")
        log.check(len(before_update) == 1, f"the backup the update took: {before_update}")
        night_0 = before_update[0]

        # --- part 3: since that backup ----------------------------------------
        log.write("\n# Part 3. Since that backup: Ірина's debts paid and her data erased; Марія erased; access "
                  "changed; one more sale")
        time.sleep(2)
        pay_off(owner, debts["irina_1"])
        first = erase(owner, debts["irina_1"])
        kept_name = debt(owner, debts["irina_2"])
        pay_off(owner, debts["irina_2"])
        second_press = erase(owner, debts["irina_2"])
        maria = erase(owner, debts["maria"])
        log.check(first == "erased 1, still open 1" and kept_name == ("Ірина Винна", "1500.00")
                  and second_press == "erased 1, still open 0" and maria == "erased 1, still open 0",
                  f"Ірина's first debt paid off and erased ({first}); her second, still open, keeps her name "
                  f"({kept_name}); paid off, erased too ({second_press}); Марія erased ({maria})")
        server.sh(PEOPLE_1, title="On the owner's word: Оксана's phone lost (sign-out); Дарина taken out of MAIN, "
                                  "the last store Дарина had; Ніна given SECOND; Лариса made a seller")
        blocked = set_state(owner, second_id, "BLOCKED", "Репетиція: після копії")
        owner.ok("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["L"]), key=True, expect=201)
        left = {"debts": {k: debt(owner, c) for k, c in debts.items()}, "sales": shop.sales(),
                "on_hand": shop.on_hand()}
        log.check(oksana.call("GET", "/api/v1/me").status_code == 401 and Phone(DARYNA_TG, "Дарина").signed_in != 200
                  and stores_of(NINA_TG, "Ніна") == ["MAIN", "SECOND"] and blocked == "BLOCKED"
                  and all(v == ("—", "0.00") for v in left["debts"].values()),
                  f"on the server being left: the lost phone refused (401); Дарина cannot sign in; Ніна has SECOND; "
                  f"SECOND blocked; all three debts closed, no name on any: {left}")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the nights")
        log.check(pulled.returncode == 0 and night_0 in nights(collected),
                  f"the owner's computer holds the backup the update took: {night_0}")
        dump = open_night(log, owner_pc, collected, night_0)
        shutil.copy(dump, server.infra / "backups/birka.dump")

        # --- part 4: going back 3, on the same server, the block as printed --
        log.write("\n# Part 4. Going back, 3, on the same server: the block as the runbook prints it, in its three "
                  "parts")
        parts = way_three(srv)
        log.check(len(parts) == 3, f"the block has its two `# here` lines ({len(parts)} parts)")
        server.sh(parts[0], title="Going back 3, the block to its first `# here`", timeout=2400, tail=12)
        taken = taken_at(night_0)
        erased_rows = server.psql(ERASED.format(taken=taken), title="Here, while the database can still be read: "
                                                                    "restoring for real's step 7, its first query")
        access_rows = server.psql(ACCESS.format(taken=taken), title="And step 8's query")
        erased_ids = [l.split("|")[0] for l in erased_rows.splitlines() if l]
        actions = [l.split("|")[1] for l in access_rows.splitlines() if l]
        log.check(sorted(erased_ids) == sorted(debts.values()),
                  f"step 7 lists the three erasures, Ірина's two among them ({len(erased_ids)})")
        log.check(actions[:1] == ["people.signed_out"] and "store.blocked" in actions
                  and sum(a.startswith("people.") for a in actions) >= 4,
                  f"step 8 lists the sign-out, the removal, the two grants and the block: {actions}")
        server.sh(parts[1], title="The block, to its second `# here`: the database removed, restored, its rights",
                  timeout=1200, tail=12)
        server.sh(PEOPLE_1, title="Here, before the API starts: step 8's people, the sign-out first (restoring for "
                                  f"real's step 6), with `{OLD}`'s `scripts.people`")
        server.sh(parts[2], title="The block's end: start, readiness", timeout=600, tail=6)
        log.check(running(server) == (OLD, f"{OLD_HEAD}/{OLD_HEAD}"), f"the API runs `{OLD}` on schema `{OLD_HEAD}`")
        owner = Phone(OWNER_TG, "Власниця")
        first_answers = {
            "the lost phone": oksana.call("GET", "/api/v1/me").status_code,
            "its «Покупці»": customers(oksana, shop.store)[0],
            "Дарина signs in": Phone(DARYNA_TG, "Дарина").signed_in,
            "Ніна's stores": stores_of(NINA_TG, "Ніна"),
            "SECOND": store_state(owner, "SECOND"),
        }
        log.check(first_answers["the lost phone"] == 401 and first_answers["its «Покупці»"] == 401
                  and first_answers["Дарина signs in"] != 200 and first_answers["Ніна's stores"] == ["MAIN", "SECOND"],
                  f"from the first answer the lost phone is refused and the people are as the owner left them; "
                  f"SECOND as the backup had it: {first_answers}")
        back = {k: debt(owner, c) for k, c in debts.items()}
        log.check(back == at_start and shop.sales() == left["sales"] - 1,
                  f"the backup's ledger: Ірина's two debts open again, 1 500 each, with her name; the sale since is "
                  f"gone: {back}")

        # --- part 4b: restoring's step 7, the rest -----------------------------
        log.write("\n## Step 7, the rest: the names read, each erased again")
        named = server.psql("SELECT id, customer_name FROM customer_credit WHERE id IN ("
                            + ", ".join(f"'{i}'" for i in erased_ids) + ");",
                            title="7. On the restored database, the names of those listed")
        log.check(sorted(l.split("|")[1] for l in named.splitlines() if l)
                  == ["Ірина Винна", "Ірина Винна", "Марія Пізня"], "7. three debts, two names, read for the owner")
        pressed = {k: erase(owner, debts[k]) for k in ("maria", "irina_1", "irina_2")}
        log.write(f"\n«Стерти дані покупця» pressed on each listed, as step 7 says: {pressed}")
        refused = all(pressed[k].startswith("422") and "STILL_OWED" in pressed[k] for k in ("irina_1", "irina_2"))
        log.check(pressed["maria"] == "erased 1, still open 0" and refused,
                  "Марія erased again; Ірина's two refused, each open again (STILL_OWED: «Борг ще не закрито: дані "
                  "покупця з нього не стирають. Коли його закриють, стерти можна так само.»)")
        log.write(f"\nUntil then «Покупці» reads, for the owner: {customers(owner, shop.store)}; and for Ніна, a seller "
                  f"of MAIN: {customers(Phone(NINA_TG, 'Ніна'), shop.store)}")
        for key in ("irina_1", "irina_2"):
            pay_off(owner, debts[key])
        again = erase(owner, debts["irina_1"])
        repeat = erase(owner, debts["irina_2"])
        log.check(again == "erased 2, still open 0" and repeat == "erased 0, still open 0"
                  and customers(owner, shop.store)[1] == ["—", "—", "—"],
                  f"the two payments since the backup recorded again (the owner, through the API); then one press "
                  f"erases both of Ірина's debts ({again}), the second press nothing more ({repeat}); «Покупці» "
                  "names nobody")
        log.check(set_state(owner, second_id, "BLOCKED", "Репетиція: після копії") == "BLOCKED",
                  "step 8's store: SECOND blocked again on «Магазини» (through its request)")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- part 5: forward again; a night; changes since it -------------------
        log.write("\n# Part 5. Forward to main again; a night; changes since it; the server lost unread")
        update(server, new, f"Fixed forward: `{OLD}` to `{new}`, the block whole")
        log.check(running(server) == (new, f"{NEW_HEAD}/{NEW_HEAD}"), f"the API runs `{new}` on schema `{NEW_HEAD}`")
        olena = owner.ok("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["M"], price="2000.00", credit={
            "customer_name": "Олена Нова", "customer_phone": "0671110004", "paid_now": "500.00"}), key=True,
            expect=201)["credit"]["credit_id"]
        pay_off(owner, olena)
        server.sh("docker compose --profile ops run --rm ops\ncat backups/last-run.json; echo",
                  title="The night (cron's command, by hand)")
        night_1 = nights(server.infra / "backups")[-1]
        at_night = {"sales": shop.sales(), "on_hand": shop.on_hand()}
        time.sleep(2)
        nina_phone = Phone(NINA_TG, "Ніна")
        since = "\n".join((
            people("sign-out", NINA_TG),
            people("remove", NINA_TG, "--store SECOND"),
            grant(VIRA_TG, "--store MAIN", "SELLER", "Віра"),
            grant(LARYSA_TG, "--store MAIN", "MANAGER"),
            LIST,
        ))
        server.sh(since, title="Since the night, on the owner's word: Ніна's phone lost (sign-out), Ніна taken out of "
                               "SECOND; Віра given MAIN; Лариса a manager again")
        opened_again = set_state(owner, second_id, "ACTIVE", "Репетиція: знову працює")
        olena_erased = erase(owner, olena)
        owner.ok("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["L"]), key=True, expect=201)
        log.check(opened_again == "ACTIVE" and olena_erased == "erased 1, still open 0"
                  and nina_phone.call("GET", "/api/v1/me").status_code == 401
                  and stores_of(VIRA_TG, "Віра") == ["MAIN"],
                  f"SECOND trades again; Олена Нова erased on request ({olena_erased}); Ніна's phone refused; Віра "
                  "in MAIN; one more sale")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night_1 in nights(collected), f"the owner's computer holds {night_1}")
        env_kept = WORK / "password-manager.env"
        shutil.copy(server.infra / ".env", env_kept)
        server.sh("docker compose --profile ops down -v --remove-orphans",
                  title="The server is lost with its database: nothing listed on it")
        server = None

        # --- part 6: restoring for real, the old database gone ------------------
        log.write("\n# Part 6. Restoring for real on a new server, the old database gone: the owner repeats what "
                  "they remember")
        dump = open_night(log, owner_pc, collected, night_1)
        server = new_server(log, WORK / "new-server/srv/birka", override, new, env_kept, dump)
        server.sh(people("sign-out", NINA_TG) + "\n" + LIST,
                  title="6. Step 8's people the owner remembers, before the start: Ніна's lost phone (sign-out)")
        listed_people = server.sh(LIST, title="The people's list, read to the owner line by line").stdout
        server.sh(f"docker compose up -d\n{READY}", title="6. Start")
        owner = Phone(OWNER_TG, "Власниця")
        restored = {"sales": shop.sales(), "on_hand": shop.on_hand()}
        log.check(restored == at_night, f"the night's stock and sales are back, the sale since is not: {restored}")
        shown = {
            "Ніна's lost phone": nina_phone.call("GET", "/api/v1/me").status_code,
            "Ніна's stores, signing in again": stores_of(NINA_TG, "Ніна"),
            "Віра signs in": Phone(VIRA_TG, "Віра").signed_in,
            "«Магазини»: SECOND": store_state(owner, "SECOND"),
            "«Покупці» of MAIN, for the owner": customers(owner, shop.store)[1],
        }
        log.write(f"\nWhat the restored server shows of what the owner did not remember: {shown}")
        roles = roles_in(listed_people)
        log.write(f"\nThe people's list, as read: {json.dumps(roles, ensure_ascii=False)}. A sign-out has no line "
                  "in it.")
        log.check(shown["Ніна's lost phone"] == 401 and shown["Ніна's stores, signing in again"] == ["MAIN", "SECOND"]
                  and roles.get("Ніна") == ["SELLER MAIN", "SELLER SECOND"] and roles.get("Лариса") == ["SELLER MAIN"]
                  and "Віра" not in roles and shown["Віра signs in"] != 200
                  and shown["«Магазини»: SECOND"] == "BLOCKED"
                  and "Олена Нова" in shown["«Покупці» of MAIN, for the owner"],
                  "what was remembered is made again; each forgotten change shows: in the people's list, read before "
                  "the start, Ніна a seller of SECOND, Лариса a seller, Віра nowhere (and refused at sign-in); after "
                  "it, SECOND blocked on «Магазини» and Олена Нова's name in «Покупці»")
        server.sh("\n".join((people("remove", NINA_TG, "--store SECOND"), grant(VIRA_TG, "--store MAIN", "SELLER", "Віра"),
                             grant(LARYSA_TG, "--store MAIN", "MANAGER"), LIST)),
                  title="The rest, once the owner has read the list: Ніна out of SECOND, Віра given MAIN, Лариса a "
                        "manager")
        reopened = set_state(owner, second_id, "ACTIVE", "Репетиція: знову працює")
        olena_again = erase(owner, olena)
        log.check(reopened == "ACTIVE" and olena_again == "erased 1, still open 0"
                  and stores_of(NINA_TG, "Ніна") == ["MAIN"] and stores_of(VIRA_TG, "Віра") == ["MAIN"]
                  and "Олена Нова" not in customers(owner, shop.store)[1],
                  f"and the rest made again: SECOND trades; Олена erased ({olena_again}); Ніна in MAIN alone; Віра in "
                  "MAIN")
        sold = owner.call("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["L"]), key=True)
        log.check(sold.status_code == 201, f"a sale on the restored server ({sold.status_code})")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        if server is not None:
            try:
                server.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None)
            except Exception as error:  # noqa: BLE001
                log.write(f"\nCould not remove: {error!r}")
        images = subprocess.run([str(DOCKER_BIN / "docker"), "image", "ls", "--format", "{{.Repository}}",
                                 "--filter", f"reference={PROJECT}-*"], capture_output=True, text=True).stdout.split()
        if images:
            subprocess.run([str(DOCKER_BIN / "docker"), "image", "rm", *images], capture_output=True, text=True)
        log.write(f"\nThis project's images removed: {sorted(images)}")
        shutil.rmtree(WORK, ignore_errors=True)
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

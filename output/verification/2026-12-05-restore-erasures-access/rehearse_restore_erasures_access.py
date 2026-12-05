"""One restore for real whose night is before both customers erased on
request and access changed, rehearsed on 2026-12-05 with the backup runbook
as it stands at main.

The amd64 rehearsal of 2026-12-04 added restoring's step 8 (access changed
since the night) beside step 7 (customers erased since); its restore had an
access change and no erasure. This runs both steps on one restore, in the
runbook's order:

1. **The old server**, installed from main (steps 1-4, 6, 7 of the server
   runbook): the owner, three sellers and a manager of the main store;
   debts in parts, two of them paid off.
2. **The night**, then, after it: two customers erased on request; a lost
   phone signed out; a seller taken out of the last store they had; a
   seller given the second store; the manager made a seller; the second
   store blocked. Steps 7 and 8 list them on the old database; then the old
   server is lost.
3. **Restoring for real**, steps 1-9 as written, on a new server. Between
   step 6's start and step 8's sign-out, what the lost phone can read is
   noted.
4. **Restoring again, the people first**: on another new server, the same
   copy, with step 8's people (the sign-out first) done by `scripts.people`
   before step 6's start, which needs only the database; then step 7 and
   the store's state in the app.

Everything runs in the Compose project `birka-edge-check`, one server at a
time, Caddy on this Mac's loopback (58080/58443) and nothing else
published. The phones are the API through Caddy, signed in as Telegram
signs them, with the tests' fake bot token. Test secrets are made for the
run and kept out of the log.

Usage: rehearse_restore_erasures_access.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time
import uuid
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


second = _load("second_store", HERE.parent / "2026-12-03-second-store-rehearsal/rehearse_second_store.py")
install = second.install
Log, Server, Phone, Shop, collect, nights = (install.Log, install.Server, install.Phone, install.Shop,
                                             install.collect, install.nights)
REPO, HOME, DOCKER_BIN, PROJECT, HTTPS = install.REPO, install.HOME, install.DOCKER_BIN, install.PROJECT, install.HTTPS
OWNER_TG, SELLER_TG, FILE_1 = install.OWNER_TG, install.SELLER_TG, install.FILE_1
SEED, grant, said = second.SEED, second.grant, second.said
DARYNA_TG, NINA_TG, LARYSA_TG = 700_000_406, 700_000_407, 700_000_432
WORK = HOME / ".cache/birka-runtime/rehearsal-restore-erasures-access-1205"
THREE = sorted(["Ганна Давня", "Ірина Винна", "Марія Пізня"])
ERASED_TWO = sorted(["Ірина Винна", "—", "—"])
READY = f"curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:{HTTPS}/api/v1/ready; echo"
ERASED = ("SELECT entity_id AS credit_id, created_at FROM audit_log\n"
          "WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'\n"
          "  AND created_at > '{taken}'\nORDER BY created_at;")
ACCESS = ("SELECT a.created_at, a.action, s.name AS store_changed, a.after\n"
          "FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id\n"
          "WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '{taken}'\n"
          "ORDER BY a.created_at;")


def people(command: str, person: int, where: str = "") -> str:
    return ("docker compose run --rm --no-deps api python -m scripts.people " + command + " \\\n"
            f"  --approved-by {OWNER_TG} --telegram-user-id {person}" + (f" \\\n  {where}" if where else ""))


# Step 8's people, as made since the night: the sign-out first.
PEOPLE_AGAIN = "\n".join((
    people("sign-out", SELLER_TG),
    people("remove", DARYNA_TG, "--store MAIN"),
    grant(NINA_TG, "--store SECOND", "SELLER"),
    grant(LARYSA_TG, "--store MAIN", "SELLER"),
    "docker compose run --rm --no-deps api python -m scripts.people list",
))


def store_state(owner: Phone, code: str) -> str:
    return next(s["state"] for s in owner.get("/api/v1/stores") if s["code"] == code)


def block(owner: Phone, store_id: str) -> str:
    answer = owner.call("POST", f"/api/v1/stores/{store_id}/state",
                        {"command_id": str(uuid.uuid4()), "state": "BLOCKED", "reason": "Репетиція: після копії"})
    return answer.json().get("state", said(answer)) if answer.status_code == 200 else said(answer)


def customers(phone: Phone, store: str) -> tuple[int, list[str]]:
    """«Покупці»: every customer of the store, as a phone reads them; the
    names alone, for the log (never their phones)."""
    answer = phone.call("GET", f"/api/v1/credits/customers?store_id={store}&limit=50")
    if answer.status_code != 200:
        return answer.status_code, []
    return 200, sorted(c["customer_name"] or "—" for c in answer.json()["items"])


def phones_read(phone: Phone, store: str) -> int:
    """How many of the store's customers this phone reads with a phone number."""
    answer = phone.call("GET", f"/api/v1/credits/customers?store_id={store}&limit=50")
    return sum(1 for c in answer.json()["items"] if c["customer_phone"]) if answer.status_code == 200 else 0


def roles(server: Server) -> str:
    return server.sh("docker compose run --rm --no-deps api python -m scripts.people list",
                     title="`scripts.people list`").stdout


def new_server(log: Log, where: Path, override: Path, commit: str, env: Path, dump: Path) -> Server:
    """Restoring's step 3: the code at the release, the `.env` from the
    password manager, the build, the copy in `backups/`, the database alone."""
    subprocess.run(["git", "clone", "-q", str(REPO), str(where)], check=True)
    subprocess.run(["git", "-C", str(where), "checkout", "-q", "--detach", commit], check=True)
    server = Server(log, where, override)
    shutil.copy(env, server.infra / ".env")
    os.chmod(server.infra / ".env", 0o600)
    (server.infra / "backups").mkdir()
    shutil.copy(dump, server.infra / "backups/birka.dump")
    server.sh("docker compose build\ndocker compose --profile ops build ops\ndocker compose up -d --wait db",
              title="3. Install step 3's build; `birka.dump` in `backups/`; the database alone", timeout=1800, tail=5)
    server.sh("docker compose exec -T db sh -c 'pg_restore --username=\"$POSTGRES_USER\" --dbname=\"$POSTGRES_DB\" "
              "--exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump",
              title="4. The restore, through the database's own container")
    server.sh("docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
              "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role",
              title="5. The schema (nothing to do: the code is the night's) and the app's role")
    return server


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(install.OVERRIDE)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: one restore for real, with customers erased and access changed since its night\n\n"
              f"Main at `{commit}`; started {time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose project `{PROJECT}`, one "
              "server at a time; test secrets, the tests' fake bot token; no way out of the compose network but "
              "Caddy's loopback.")
    server: Server | None = None
    try:
        # --- part 1: the old server -----------------------------------------
        log.write("\n# Part 1. The old server, installed from main and used")
        srv_old = WORK / "old-server/srv/birka"
        server = second.install_server(log, srv_old, override, commit, owner_pc)
        server.sh(SEED + "\n"
                  + grant(SELLER_TG, "--store MAIN", "SELLER", "Оксана") + "\n"
                  + grant(DARYNA_TG, "--store MAIN", "SELLER", "Дарина") + "\n"
                  + grant(NINA_TG, "--store MAIN", "SELLER", "Ніна") + "\n"
                  + grant(LARYSA_TG, "--store MAIN", "MANAGER", "Лариса") + "\n"
                  "docker compose run --rm --no-deps api python -m scripts.people list\n"
                  "mkdir -p backups",
                  title="6-7. The owner and the places; Оксана, Дарина and Ніна, sellers of MAIN; Лариса, its manager; "
                        "8's directory")
        owner = Phone(OWNER_TG, "Власниця")
        shop = Shop(owner)
        second_id = next(s["id"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "SECOND")
        body = owner.ok("POST", "/api/v1/catalog/products", {
            "store_id": shop.store, "concept": "Лоран шоколад", "variant": {"color": "шоколад"},
            "sizes": [{"system": "ALPHA", "code": c} for c in ("M", "L")]}, key=True, expect=201)
        choc, sizes = body["product_variant_id"], {s["code"]: s["size_id"] for s in body["sizes"]}
        for size in ("M", "L"):
            owner.ok("POST", "/api/v1/inventory/receipts", shop.receipt(choc, sizes[size], 10), key=True, expect=201)
        debts = {}
        for name, phone, size in (("Марія Пізня", "0671110002", "M"), ("Ганна Давня", "0671110001", "M"),
                                  ("Ірина Винна", "0671110003", "L")):
            debts[name] = owner.ok("POST", "/api/v1/sales", shop.sale_body(choc, sizes[size], credit={
                "customer_name": name, "customer_phone": phone, "paid_now": "500.00"}), key=True,
                expect=201)["credit"]["credit_id"]
        for name in ("Марія Пізня", "Ганна Давня"):
            owed = owner.get(f"/api/v1/credits/{debts[name]}")["owed"]
            owner.ok("POST", f"/api/v1/credits/{debts[name]}/payments",
                     {"command_id": str(uuid.uuid4()), "amount": owed, "payment_method": "CASH"}, expect=201)
        log.write("\nThrough the API: Лоран шоколад M and L delivered; three sales in parts, of 1 500 with 500 paid; "
                  "Марія and Ганна then paid off, Ірина owes 1 000.")
        oksana, daryna = Phone(SELLER_TG, "Оксана"), Phone(DARYNA_TG, "Дарина")
        log.check(oksana.signed_in == 200 and daryna.signed_in == 200
                  and customers(oksana, shop.store) == (200, THREE),
                  "Оксана's and Дарина's phones signed in; a seller's «Покупці» names the three customers")

        # --- part 2: the night, and what came after it -----------------------
        log.write("\n# Part 2. The night, then customers erased and access changed")
        server.sh("docker compose --profile ops run --rm ops\ncat backups/last-run.json; echo",
                  title="The night (cron's command, by hand)")
        at_night = {"sales": shop.sales(), "on_hand": shop.on_hand()}
        time.sleep(2)
        for name in ("Марія Пізня", "Ганна Давня"):
            owner.ok("POST", f"/api/v1/credits/{debts[name]}/erase-customer", {})
        server.sh(PEOPLE_AGAIN, title="After the night, on the owner's word: Оксана's phone lost (sign-out); Дарина "
                                      "taken out of MAIN, the last store Дарина had; Ніна given SECOND; Лариса made a "
                                      "seller")
        blocked = block(owner, second_id)
        owner.ok("POST", "/api/v1/sales", shop.sale_body(choc, sizes["L"]), key=True, expect=201)
        nina = Phone(NINA_TG, "Ніна")
        log.check(customers(owner, shop.store)[1] == ERASED_TWO
                  and oksana.call("GET", "/api/v1/me").status_code == 401
                  and Phone(DARYNA_TG, "Дарина").signed_in != 200
                  and {s["code"] for s in nina.get("/api/v1/me")["stores"]} == {"MAIN", "SECOND"}
                  and blocked == "BLOCKED",
                  "on the old server: the two names erased (the owner, on request); the lost phone refused (401); "
                  "Дарина cannot sign in; Ніна has SECOND; SECOND blocked; one more sale")
        pulled = collect(log, srv_old, server.infra / "backups", collected, "The owner's computer collects the night")
        night = nights(collected)[-1]
        log.check(pulled.returncode == 0 and len(nights(collected)) == 1, f"the owner's computer holds it: {night}")
        stamp = night.removeprefix("birka-")
        taken = f"{stamp[0:4]}-{stamp[4:6]}-{stamp[6:8]} {stamp[9:11]}:{stamp[11:13]}:{stamp[13:15]}+00"
        erased_rows = server.psql(ERASED.format(taken=taken),
                                  title="Restoring's step 7, its first query, on the old database before it goes")
        access_rows = server.psql(ACCESS.format(taken=taken),
                                  title="Restoring's step 8, its query, the same")
        erased_ids = [l.split("|")[0] for l in erased_rows.splitlines() if l]
        actions = [l.split("|")[1] for l in access_rows.splitlines() if l]
        log.check(sorted(erased_ids) == sorted([debts["Марія Пізня"], debts["Ганна Давня"]]),
                  "step 7 lists both erasures")
        log.check(actions[0] == "people.signed_out" and "store.blocked" in actions
                  and sum(a.startswith("people.") for a in actions) >= 4,
                  f"step 8 lists the sign-out, the removal, the two grants and the block: {actions}")
        server.sh("docker compose --profile ops down -v --remove-orphans", title="The old server is lost, its volumes too")
        server = None

        # --- part 3: restoring for real, as written ---------------------------
        log.write("\n# Part 3. Restoring for real (backup runbook), steps 1-9 as written, on a new server")
        archive = next(collected.rglob(f"{night}.dump.age"))
        opened = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age", "birka-edge-check-ops", "--decrypt",
                                 "-i", "/owner/birka-backup-key.txt", "-o", "/owner/birka.dump",
                                 f"/owner/{archive.relative_to(owner_pc)}"], capture_output=True, text=True)
        digest = subprocess.run(["shasum", "-a", "256", str(owner_pc / "birka.dump")], capture_output=True,
                                text=True).stdout.split()[0]
        manifest = json.loads(next(collected.rglob(f"{night}.json")).read_text())
        log.check(opened.returncode == 0 and digest == manifest["archive_sha256"],
                  "1-2. the newest night, opened with the owner's key; its SHA-256 equals `archive_sha256`")
        server = new_server(log, WORK / "new-server/srv/birka", override, commit, srv_old / "infra/.env",
                            owner_pc / "birka.dump")
        server.sh(f"docker compose up -d\n{READY}", title="6. Start")
        started = time.monotonic()
        owner = Phone(OWNER_TG, "Власниця")
        restored = {"sales": shop.sales(), "on_hand": shop.on_hand()}
        log.check(restored == at_night, f"6. the night's stock and sales are back, the sale after it is not: {restored}")
        window = {
            "the lost phone": oksana.call("GET", "/api/v1/me").status_code,
            "its «Покупці»": customers(oksana, shop.store),
            "with phone numbers": phones_read(oksana, shop.store),
            "Дарина signs in": Phone(DARYNA_TG, "Дарина").signed_in,
            "Ніна's stores": sorted(s["code"] for s in Phone(NINA_TG, "Ніна").get("/api/v1/me")["stores"]),
            "SECOND": store_state(owner, "SECOND"),
        }
        log.write(f"\nRight after step 6, before steps 7 and 8: {window}")
        log.check(window["the lost phone"] == 200 and window["its «Покупці»"][1] == THREE,
                  "the restore brought back both erased names and the lost phone's sign-in: from step 6's start the "
                  "lost phone reads «Покупці», the two names erased on request among them, with their phone numbers")
        named = server.psql("SELECT id, customer_name FROM customer_credit WHERE id IN ("
                            + ", ".join(f"'{i}'" for i in erased_ids) + ");",
                            title="7. On the restored server, the names of those listed")
        log.check(sorted(l.split("|")[1] for l in named.splitlines() if l) == ["Ганна Давня", "Марія Пізня"],
                  "7. both names read for the owner")
        for credit in erased_ids:
            owner.ok("POST", f"/api/v1/credits/{credit}/erase-customer", {})
        log.check(customers(owner, shop.store)[1] == ERASED_TWO,
                  "7. the owner erases both again («Стерти дані покупця», through the API)")
        read_meanwhile = customers(oksana, shop.store)
        server.sh(PEOPLE_AGAIN, title="8. The people made again on the owner's word, the sign-out first")
        signed_out_after = time.monotonic() - started
        blocked = block(owner, second_id)
        after8 = {
            "the lost phone": oksana.call("GET", "/api/v1/me").status_code,
            "Дарина signs in": Phone(DARYNA_TG, "Дарина").signed_in,
            "Ніна's stores": sorted(s["code"] for s in Phone(NINA_TG, "Ніна").get("/api/v1/me")["stores"]),
            "SECOND": blocked,
        }
        log.check(after8 == {"the lost phone": 401, "Дарина signs in": after8["Дарина signs in"],
                             "Ніна's stores": ["MAIN", "SECOND"], "SECOND": "BLOCKED"}
                  and after8["Дарина signs in"] != 200,
                  f"8. made again: the lost phone refused, Дарина out, Ніна in SECOND, SECOND blocked on «Магазини» "
                  f"(through its request): {after8}")
        log.write(f"\nThe lost phone worked for {signed_out_after:.0f} s of this script, from step 6's start to step "
                  f"8's sign-out: steps 7 and 8 by hand take longer. Its «Покупці» after step 7 and before the "
                  f"sign-out: {read_meanwhile}.")
        lists = roles(server)
        log.check("Лариса" in lists, "the people's list after step 8 (Лариса a seller again)")
        server.sh("rm backups/birka.dump\n"
                  "docker compose --profile ops run --rm ops\n"
                  "docker compose run --rm backup-watch python -m scripts.backup_watch --status",
                  title="6's plaintext dump deleted; 9. the new server's first night, its state")
        server.sh("docker compose --profile ops down -v --remove-orphans", title="This new server goes too, for part 4")
        server = None

        # --- part 4: restoring again, the people first -----------------------
        log.write("\n# Part 4. Restoring again from the same copy: step 8's people before step 6's start")
        server = new_server(log, WORK / "another-server/srv/birka", override, commit, srv_old / "infra/.env",
                            owner_pc / "birka.dump")
        server.sh(PEOPLE_AGAIN, title="Step 8's people, on the owner's word, the sign-out first: `scripts.people` needs "
                                      "only the database")
        server.sh(f"docker compose up -d\n{READY}", title="6. Start")
        owner = Phone(OWNER_TG, "Власниця")
        first = {
            "the lost phone": oksana.call("GET", "/api/v1/me").status_code,
            "its «Покупці»": customers(oksana, shop.store),
            "Дарина signs in": Phone(DARYNA_TG, "Дарина").signed_in,
            "Ніна's stores": sorted(s["code"] for s in Phone(NINA_TG, "Ніна").get("/api/v1/me")["stores"]),
        }
        log.check(first["the lost phone"] == 401 and first["its «Покупці»"][0] == 401
                  and first["Дарина signs in"] != 200 and first["Ніна's stores"] == ["MAIN", "SECOND"],
                  f"from step 6's first answer the lost phone is refused and the people are as the owner left them: "
                  f"{first}")
        for credit in erased_ids:
            owner.ok("POST", f"/api/v1/credits/{credit}/erase-customer", {})
        blocked = block(owner, second_id)
        log.check(customers(owner, shop.store)[1] == ERASED_TWO and blocked == "BLOCKED",
                  "then step 7 in the app (both erased again) and the store's state on «Магазини» (SECOND blocked)")
        sold = owner.call("POST", "/api/v1/sales", shop.sale_body(choc, sizes["M"]), key=True)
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
        shutil.rmtree(WORK, ignore_errors=True)
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

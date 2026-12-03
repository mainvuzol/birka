"""A new version, and each way of going back, rehearsed again on 2026-12-03
with the server runbook as it stands at main.

The October rehearsal (2026-10-09) updated `0037 → 0038`. What the runbook
says since of `0039` (the outage mark on returns and payments), `0040` (a
whole warehouse's stocktake) and `0041` (the first days' paper, «з паперу»)
was written from the code. This takes one server from main as it was on
2026-10-10 (`50dbac4d`, #84, schema `0038`) across all three:

1. **Installed at the old release** with the first install's commands; the
   owner, a seller, an opening list, a delivery, sales (one typed from paper
   during an outage), two debts in parts, one paid off.
2. **A new version**, to main: "a new version"'s block whole. An old page's
   outage sale, as a page left open sends it.
3. **Going back, 2:** the downgrade to the old head while it is lossless,
   the old code; then updated again.
4. **The new things:** a stocktake, a debt payment typed from paper during an
   outage; the downgrade asked, refused by `0040`; a first days' paper sale;
   a customer erased on request.
5. **Going back, 1:** the old code alone; what it reads and refuses; a sale on
   it; then fixed forward.
6. **Going back, 2 again:** the downgrade asked, refused by `0041`.
7. **Going back, 3:** everything, from the backup the update took first, on
   the same server; restoring for real's step 7.

Everything runs in the Compose project `birka-edge-check`, Caddy on this
Mac's loopback (58080/58443) and nothing else published; the containers
sit on an internal network. Test secrets are made for the run and kept out
of the log. Commands run in /bin/sh -e from the clone's infra/, in a shell
that has not read `.env`. The install rehearsal's script, beside this one's
folder, gives the log, the server's shell, the signed sign-in and the shop.

Usage: rehearse_update_goback.py <evidence dir>   (Python 3.10+, httpx)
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
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "install_rehearsal", HERE.parent / "2026-12-03-install-restore-rehearsal/rehearse_install_restore.py")
install = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(install)

Log, Server, Phone, Shop, collect, nights = (install.Log, install.Server, install.Phone, install.Shop,
                                             install.collect, install.nights)
REPO, HOME, DOCKER_BIN, PROJECT, HTTPS = install.REPO, install.HOME, install.DOCKER_BIN, install.PROJECT, install.HTTPS
OWNER_TG, SELLER_TG, KYIV, FILE_1, BOT_TOKEN = (install.OWNER_TG, install.SELLER_TG, install.KYIV, install.FILE_1,
                                                install.BOT_TOKEN)
WORK = HOME / ".cache/birka-runtime/rehearsal-update-1203"
OLD = "50dbac4d"            # main on 2026-10-10 (#84): schema 0038
OLD_HEAD = "0038_customer_erasure"
NEW_HEAD = "0041_first_days_mark"
# Compose names it birka_db_data on a server (`name: birka`); here the
# project is the rehearsal's.
VOLUME = f"{PROJECT}_db_data"
READY = f"curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:{HTTPS}/api/v1/ready; echo"


def paper(days_back: int, hour: str) -> str:
    return (datetime.now(KYIV) - timedelta(days=days_back)).strftime(f"%Y-%m-%dT{hour}")


class Rehearsal:
    def __init__(self, log: Log, server: Server, new: str) -> None:
        self.log = log
        self.server = server
        self.new = new
        self.people: dict[str, str] = {}
        self.models: dict[str, tuple[str, dict[str, str]]] = {}

    # --- what the server runs, and holds ---------------------------------
    def schema(self) -> str:
        return self.server.psql("SELECT version_num FROM alembic_version;", title="The schema's version")

    def marks_column(self) -> bool:
        return self.server.psql("SELECT count(*) FROM information_schema.columns "
                                "WHERE table_name = 'sale' AND column_name = 'outage_first_days';",
                                title="Is sale.outage_first_days there (0041)?") == "1"

    def stocktake_tables(self) -> int:
        return int(self.server.psql("SELECT count(*) FROM information_schema.tables "
                                    "WHERE table_schema = 'public' AND table_name LIKE 'stocktake%';",
                                    title="The stocktake's tables (0040)"))

    def running(self) -> tuple[str, str]:
        said = self.server.sh("docker compose exec -T api printenv BIRKA_RELEASE\n"
                              "docker compose exec -T api sh -c 'ls migrations/versions | grep -E \"^[0-9]{4}_\" "
                              "| sort | tail -1'",
                              title="What the API runs: its release, and its code's newest migration",
                              release=False).stdout.split()
        return said[0], said[1].removesuffix(".py")

    def phones(self) -> tuple[Phone, Phone, Shop]:
        owner = Phone(OWNER_TG, "Власниця")
        seller = Phone(SELLER_TG, "Оксана")
        if owner.signed_in != 200 or seller.signed_in != 200:
            raise RuntimeError(f"sign-in: owner {owner.signed_in}, seller {seller.signed_in}")
        return owner, seller, Shop(owner)

    def state(self, owner: Phone, shop: Shop) -> dict:
        credits = {name: owner.get(f"/api/v1/credits/{credit}") for name, credit in self.people.items()}
        return {"on_hand": shop.on_hand(), "sales": shop.sales(),
                "owed": {name: Decimal(c["owed"]) for name, c in credits.items()},
                "names": {name: c["customer_name"] for name, c in credits.items()}}

    def night_names(self) -> set[str]:
        return {p.name.removesuffix(".json") for p in (self.server.infra / "backups").glob("birka-*Z.json")}

    # --- the runbook's blocks --------------------------------------------
    def update(self, title: str) -> None:
        """"A new version", the block whole. The image prune is not run: on
        this Mac it reaches other projects' images and the build cache."""
        srv = self.server.srv
        self.server.sh(
            "docker compose --profile ops run --rm ops                 # a backup now, before anything changes\n"
            f"git -C {srv} fetch && git -C {srv} checkout {self.new}\n"
            f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
            "docker compose build && docker compose --profile ops build ops\n"
            "docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here\n"
            "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables "
            "too\n"
            "docker compose up -d\n"
            f"{READY}\n"
            "# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' "
            "images on this Mac)",
            title=title, timeout=2400, tail=25)

    def downgrade(self, title: str, *, refused: bool) -> subprocess.CompletedProcess[str]:
        """Going back, 2: the downgrade by the new code, then the old code.
        A refusal stops the block (`sh -e`) before the checkout."""
        srv = self.server.srv
        return self.server.sh(
            "docker compose --profile ops run --rm ops       # a backup first\n"
            f"docker compose --profile ops run --rm --no-deps ops alembic downgrade {OLD_HEAD}\n"
            f"git -C {srv} checkout {OLD}\n"
            f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
            "docker compose build && docker compose --profile ops build ops\n"
            "docker compose up -d\n"
            f"{READY}",
            title=title, timeout=2400, tail=25, expect=None if refused else 0)

    def code_alone(self, title: str) -> None:
        srv = self.server.srv
        self.server.sh(
            f"git -C {srv} checkout {OLD}\n"
            f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
            "docker compose build && docker compose --profile ops build ops\n"
            "docker compose up -d\n"
            f"{READY}",
            title=title, timeout=2400, tail=25)


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(install.OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: a new version, and going back\n\nFrom `{OLD}` (main on 2026-10-10, schema `{OLD_HEAD}`) "
              f"to main at `{new}` (`{NEW_HEAD}`); started {time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose project "
              f"`{PROJECT}`; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's "
              "loopback.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    r = Rehearsal(log, server, new)
    try:
        # --- the owner's key --------------------------------------------------
        keygen = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age-keygen", "birka-edge-check-ops",
                                 "-o", "/owner/birka-backup-key.txt"], capture_output=True, text=True, check=True)
        recipient = next(l.split(": ", 1)[1].strip() for l in (keygen.stderr + keygen.stdout).splitlines()
                         if "public key:" in l.lower())
        log.secrets.append(next(l for l in (owner_pc / "birka-backup-key.txt").read_text().splitlines()
                                if l.startswith("AGE-SECRET-KEY")))

        # --- part 1: the old release, installed and used ---------------------
        log.write(f"\n# Part 1. The old release, `{OLD}`, installed and used")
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
                  title=f"Install steps 3, 4 and 8's directory, at `{OLD}`", timeout=2400, tail=25)
        log.check(r.schema() == OLD_HEAD, f"the old release's schema is `{OLD_HEAD}`")
        server.sh("docker compose run --rm --no-deps api python -m scripts.seed_organization \\\n"
                  f"  --telegram-user-id {OWNER_TG} --owner-name \"Власниця\" --org-name \"Репетиція\" \\\n"
                  "  --main-name \"Магазин на Ринку\" --second-name \"Магазин у ТЦ\"\n"
                  "docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {SELLER_TG} --store MAIN --role SELLER",
                  title="Install steps 6 and 7: the owner, the places, a seller")
        owner, seller, shop = r.phones()
        for colour, sizes in (("шоколад", ["M", "L"]), ("бежевий", ["S", "M", "L", "XL"])):
            body = owner.ok("POST", "/api/v1/catalog/products", {
                "store_id": shop.store, "concept": f"Лоран {colour}", "variant": {"color": colour},
                "sizes": [{"system": "ALPHA", "code": c} for c in sizes]}, key=True, expect=201)
            r.models[colour] = (body["product_variant_id"], {s["code"]: s["size_id"] for s in body["sizes"]})
        choc, choc_sizes = r.models["шоколад"]
        beige, beige_sizes = r.models["бежевий"]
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
        owner.ok("POST", "/api/v1/inventory/receipts", shop.receipt(choc, choc_sizes["L"], 4), key=True, expect=201)
        seller.ok("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["M"]), key=True, expect=201)
        outage_sale = seller.ok("POST", "/api/v1/sales", shop.sale_body(
            beige, beige_sizes["S"], outage={"sold_at": paper(1, "18:00")}), key=True, expect=201)
        for name, phone, size in (("Марія Пізня", "0671110002", beige_sizes["M"]),
                                  ("Ірина Винна", "0671110003", beige_sizes["L"])):
            sale = owner.ok("POST", "/api/v1/sales", shop.sale_body(
                beige, size, credit={"customer_name": name, "customer_phone": phone, "paid_now": "500.00"}),
                key=True, expect=201)
            r.people[name] = sale["credit"]["credit_id"]
        owed = owner.get(f"/api/v1/credits/{r.people['Марія Пізня']}")["owed"]
        owner.ok("POST", f"/api/v1/credits/{r.people['Марія Пізня']}/payments",
                 {"command_id": str(uuid.uuid4()), "amount": owed, "payment_method": "CASH"}, expect=201)
        before = r.state(owner, shop)
        log.write(f"\nUsed at the old release: an opening list of 7 approved, a delivery of 4, four sales (one typed "
                  f"from paper during an outage, «продано під час збою», yesterday 18:00; two in parts), Марія paid "
                  f"off. State: {before}")
        log.check(before["owed"] == {"Марія Пізня": 0, "Ірина Винна": 1000} and before["sales"] == 4,
                  "four sales; Марія paid off, Ірина owes 1000")
        log.check(outage_sale.get("outage") is not None, f"the old release's paper sale carries its mark: "
                                                         f"{outage_sale.get('outage')}")

        # --- part 2: a new version -------------------------------------------
        log.write(f"\n# Part 2. A new version: `{OLD}` → `{new}`")
        nights_before = r.night_names()
        r.update("A new version (server runbook), the block whole")
        taken_first = sorted(r.night_names() - nights_before)
        log.check(len(taken_first) == 1, f"the update's first line took a backup: {taken_first}")
        night_before_update = taken_first[0]
        manifest = json.loads((server.infra / f"backups/{night_before_update}.json").read_text())
        log.check(manifest.get("alembic_revision") == OLD_HEAD,
                  f"its manifest names the previous release's head: `alembic_revision` "
                  f"`{manifest.get('alembic_revision')}`")
        log.check(r.schema() == NEW_HEAD, f"migrated to `{NEW_HEAD}`")
        log.check(r.running() == (new, NEW_HEAD), f"the API runs `{new}`, its code's newest migration `{NEW_HEAD}`")
        log.check(server.who("api") == "birka_app False", "the API connects as birka_app, no superuser")
        log.check(server.held(), "every container held")
        owner, seller, shop = r.phones()
        updated = r.state(owner, shop)
        log.check(updated == before, f"stock, sales and debts as they were: {updated}")
        read = owner.get(f"/api/v1/sales/{outage_sale['id']}").get("outage") or {}
        log.check(read.get("first_days") is False, f"the old release's paper sale reads as an outage's, not «з паперу»: "
                                                   f"{read}")
        left_open = seller.call("POST", "/api/v1/sales", shop.sale_body(
            choc, choc_sizes["L"], outage={"sold_at": paper(1, "19:00")}), key=True)
        mark = left_open.json().get("outage") if left_open.status_code == 201 else left_open.text[:300]
        log.check(left_open.status_code == 201 and mark.get("first_days") is False,
                  f"a page left open sends an outage's mark as it always did (no `first_days`): taken "
                  f"({left_open.status_code}), an outage's ({mark})")
        after_update = r.state(owner, shop)

        # --- part 3: going back, 2, while lossless ----------------------------
        log.write("\n# Part 3. Going back, 2: the downgrade, while it is lossless")
        named_head = server.sh(f"grep alembic_revision backups/{night_before_update}.json",
                               title="The previous release's head revision, in the manifest of the backup the update "
                                     "took first", release=False).stdout
        log.check(f'"alembic_revision": "{OLD_HEAD}"' in named_head,
                  f"the runbook's `grep` prints the head the downgrade takes: `{named_head.strip()}`")
        r.downgrade("Going back, 2 (server runbook), the block", refused=False)
        server.wait_ready()
        log.check(r.schema() == OLD_HEAD and not r.marks_column() and r.stocktake_tables() == 0,
                  f"the schema is `{OLD_HEAD}` again: no first days' column, no stocktake tables")
        log.check(r.running() == (OLD, OLD_HEAD), f"the API runs `{OLD}`")
        owner, seller, shop = r.phones()
        down = r.state(owner, shop)
        log.check(down == after_update, f"stock, sales and debts as before going back: {down}")
        r.update("Updated again: the block whole")
        log.check(r.schema() == NEW_HEAD and r.running() == (new, NEW_HEAD), "migrated again; the API runs main")
        owner, seller, shop = r.phones()
        log.check(r.state(owner, shop) == after_update, "and nothing changed")

        # --- part 4: what the new version records -----------------------------
        log.write("\n# Part 4. What only the new version records")
        listed_stocktakes = owner.call("GET", f"/api/v1/stocktakes?store_id={shop.store}&location_id={shop.warehouse}")
        log.check(listed_stocktakes.status_code == 200, f"the stocktake's tables, made again by the migration, are "
                                                        f"the app's to read: `scripts.app_role` gave their rights "
                                                        f"({listed_stocktakes.status_code})")
        started = owner.ok("POST", "/api/v1/stocktakes", {"store_id": shop.store, "location_id": shop.warehouse},
                           expect=201)
        positions = owner.get(f"/api/v1/stocktakes/{started['id']}/positions?store_id={shop.store}&limit=100")["items"]
        coat = next(p for p in positions if p["product_variant_id"] == choc and p["size_id"] == choc_sizes["L"])
        owner.ok("POST", f"/api/v1/stocktakes/{started['id']}/counts", {
            "store_id": shop.store, "command_id": str(uuid.uuid4()), "product_variant_id": choc,
            "size_id": choc_sizes["L"], "counted_quantity": coat["quantity"] - 1,
            "expected_quantity": coat["quantity"]}, key=True, expect=201)
        finished = owner.ok("POST", f"/api/v1/stocktakes/{started['id']}/finish", {"store_id": shop.store})
        log.write(f"\nA stocktake of the warehouse: «Лоран шоколад L» counted {coat['quantity'] - 1} of "
                  f"{coat['quantity']}; finished, sums {finished['sums']}.")
        paid = owner.call("POST", f"/api/v1/credits/{r.people['Ірина Винна']}/payments", {
            "command_id": str(uuid.uuid4()), "amount": "100.00", "payment_method": "CASH",
            "outage": {"at": paper(1, "12:00")}})
        log.check(paid.status_code == 201, f"Ірина pays 100, typed from paper during an outage ({paid.status_code}"
                                           f"{'' if paid.status_code == 201 else ': ' + paid.text[:300]})")
        refused = r.downgrade("Going back, 2, asked once a stocktake exists", refused=True)
        log.check(refused.returncode != 0 and "0039 cannot hold a stocktake of a whole warehouse: 1 exist"
                  in refused.stdout, "the downgrade is refused by `0040`: «0039 cannot hold a stocktake of a whole "
                                     "warehouse: 1 exist. Keep this revision.»")
        log.check(r.schema() == NEW_HEAD and r.marks_column() and r.stocktake_tables() == 3,
                  "and changes nothing: the schema is still `0041`, its column too, though `0041`'s own downgrade had "
                  "run before `0040` refused: one transaction")
        server.wait_ready()
        log.check(r.running() == (new, NEW_HEAD), "the new code still runs")
        first_days = seller.call("POST", "/api/v1/sales", shop.sale_body(
            choc, choc_sizes["L"], price="2400.00", outage={"first_days": True, "sold_at": paper(3, "15:30")}),
            key=True)
        first_mark = first_days.json().get("outage") if first_days.status_code == 201 else first_days.text[:300]
        log.check(first_days.status_code == 201 and first_mark.get("first_days") is True,
                  f"a first days' paper sale, «з паперу», three days back ({first_days.status_code}; {first_mark})")
        if first_days.status_code != 201:
            raise RuntimeError("no first days' sale")
        first_days_sale = first_days.json()["id"]
        erased = owner.ok("POST", f"/api/v1/credits/{r.people['Марія Пізня']}/erase-customer", {})
        log.write(f"\nМарія asked to be erased, after the update: {erased}.")
        recorded = r.state(owner, shop)
        log.write(f"\nState: {recorded}")

        # --- part 5: going back, 1: the code alone -----------------------------
        log.write("\n# Part 5. Going back, 1: the code alone")
        r.code_alone("Going back, 1 (server runbook): the previous commit, the release, the build, `up -d`")
        log.check(r.schema() == NEW_HEAD and r.running() == (OLD, OLD_HEAD),
                  f"the old code runs (`{OLD}`) on the schema left at `{NEW_HEAD}`")
        owner, seller, shop = r.phones()
        old_reads = r.state(owner, shop)
        log.check(old_reads == recorded, f"nothing recorded is lost: the stocktake's count is in the stock, Ірина owes "
                                         f"900, Марія erased: {old_reads}")
        as_outage = owner.get(f"/api/v1/sales/{first_days_sale}").get("outage")
        log.check(as_outage is not None and "first_days" not in as_outage,
                  f"the old code reads the first days' paper sale as an outage's, «продано під час збою»: {as_outage}")
        refusals = {
            "a first days' paper sale": seller.call("POST", "/api/v1/sales", shop.sale_body(
                beige, beige_sizes["M"], outage={"first_days": True, "sold_at": paper(2, "11:00")}), key=True),
            "a payment typed from paper": owner.call("POST", f"/api/v1/credits/{r.people['Ірина Винна']}/payments", {
                "command_id": str(uuid.uuid4()), "amount": "100.00", "payment_method": "CASH",
                "outage": {"at": paper(0, "09:00")}}),
            "a stocktake": owner.call("POST", "/api/v1/stocktakes", {"store_id": shop.store,
                                                                     "location_id": shop.warehouse}),
        }
        log.check(all(resp.status_code in (404, 405, 422) for resp in refusals.values()) and r.state(owner, shop)
                  == recorded, "from a page of the new version, the old code refuses, and nothing is recorded: "
                               + "; ".join(f"{k} {v.status_code}" for k, v in refusals.items()))
        plain = seller.call("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["M"]), key=True)
        log.check(plain.status_code == 201, f"an ordinary sale on the old code ({plain.status_code})")
        r.update("Fixed forward: the block whole")
        log.check(r.schema() == NEW_HEAD and r.running() == (new, NEW_HEAD), "main runs again; nothing to migrate")
        owner, seller, shop = r.phones()
        made_old = owner.get(f"/api/v1/sales/{plain.json()['id']}")
        log.check(made_old.get("outage") is None, "the old code's sale reads without a mark on the new")
        log.check(owner.get(f"/api/v1/sales/{first_days_sale}")["outage"]["first_days"] is True,
                  "the first days' sale is «з паперу» again")

        # --- part 6: the downgrade, refused by 0041 ----------------------------
        log.write("\n# Part 6. Going back, 2, asked once a first days' sale exists")
        refused = r.downgrade("Going back, 2, asked again", refused=True)
        log.check(refused.returncode != 0 and "0040 cannot hold the mark «з паперу»: 1 rows carry it" in refused.stdout,
                  "refused by `0041`: «0040 cannot hold the mark «з паперу»: 1 rows carry it. Keep this revision.»")
        server.wait_ready()
        log.check(r.schema() == NEW_HEAD and r.running() == (new, NEW_HEAD), "nothing changed; the new code runs")
        owner, seller, shop = r.phones()
        left = r.state(owner, shop)

        # --- part 7: going back, 3: everything, on the same server -------------
        log.write("\n# Part 7. Going back, 3: everything, from the backup the update took first")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the nights")
        log.check(pulled.returncode == 0 and night_before_update in nights(collected),
                  f"the owner's computer holds the night taken before the update: {night_before_update}")
        archive = next(collected.rglob(f"{night_before_update}.dump.age"))
        opened = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age", "birka-edge-check-ops", "--decrypt",
                                 "-i", "/owner/birka-backup-key.txt", "-o", "/owner/birka.dump",
                                 f"/owner/{archive.relative_to(owner_pc)}"], capture_output=True, text=True)
        digest = subprocess.run(["shasum", "-a", "256", str(owner_pc / "birka.dump")], capture_output=True,
                                text=True).stdout.split()[0]
        log.check(opened.returncode == 0 and digest == manifest["archive_sha256"],
                  "restoring for real's steps 1-2: opened with the owner's key; its SHA-256 equals `archive_sha256`")
        shutil.copy(owner_pc / "birka.dump", server.infra / "backups/birka.dump")
        stamp = night_before_update.removeprefix("birka-")
        taken = f"{stamp[0:4]}-{stamp[4:6]}-{stamp[6:8]} {stamp[9:11]}:{stamp[11:13]}:{stamp[13:15]}+00"
        step7 = ("SELECT entity_id AS credit_id, created_at FROM audit_log\n"
                 "WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'\n"
                 f"  AND created_at > '{taken}'\nORDER BY created_at;")
        asked_before = server.psql(step7, title="Restoring's step 7, its first query, while the database being left "
                                                "can be read (where going back whole now puts it)")
        log.check([l.split("|")[0] for l in asked_before.splitlines() if l] == [r.people["Марія Пізня"]],
                  f"before it goes, the query lists Марія's debt: `{asked_before}`")
        server.sh(
            "docker compose --profile ops run --rm ops       # the state being left, kept too\n"
            f"git -C {srv} checkout {OLD}   # the code the backup was taken with\n"
            f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
            "docker compose build && docker compose --profile ops build ops\n"
            "docker compose stop api backup-watch            # nothing writes while the database goes back\n"
            f"docker compose rm -sf db && docker volume rm {VOLUME}   # birka_db_data on a server\n"
            "docker compose up -d --wait db\n"
            "docker compose exec -T db sh -c 'pg_restore --username=\"$POSTGRES_USER\" --dbname=\"$POSTGRES_DB\" "
            "--exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump\n"
            "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no "
            "rights\n"
            "docker compose up -d\n"
            f"{READY}",
            title="Going back, 3, on the same server (server runbook), the block", timeout=2400, tail=25)
        log.check(r.schema() == OLD_HEAD and r.running() == (OLD, OLD_HEAD),
                  f"the schema is `{OLD_HEAD}`, the API runs `{OLD}`")
        owner, seller, shop = r.phones()
        back = r.state(owner, shop)
        log.check(back == before, f"the state before the update is back exactly: {back}")
        asked_after = server.psql(step7, title="The same query where going back whole had put it before this "
                                               "rehearsal: after the restore")
        log.check(asked_after == "", f"there, the query finds nothing: the audit log is the night's "
                                     f"(`{asked_after}`); the database being left was removed with its volume")
        named = server.psql(f"SELECT id, customer_name FROM customer_credit WHERE id IN ('{r.people['Марія Пізня']}');",
                            title="Step 7, on the restored database: the names of those asked since the night")
        log.check(named.endswith("|Марія Пізня"), f"Марія's name is back: `{named.split('|')[-1]}`")
        owner.ok("POST", f"/api/v1/credits/{r.people['Марія Пізня']}/erase-customer", {})
        log.check(owner.get(f"/api/v1/credits/{r.people['Марія Пізня']}")["customer_name"] is None,
                  "the owner erases her again, on the old code")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")
        log.write(f"\nLeft on the new version before going back whole: {left}.")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        try:
            server.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None)
            if srv.exists():
                # The release after the checkout: it is baked into the images.
                server.sh(f"git -C {srv} checkout -q {new}\n"
                          f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
                          "docker compose build && docker compose --profile ops build ops",
                          title="The kept images built at main again", expect=None, timeout=2400, tail=3,
                          release=False)
        except Exception as error:  # noqa: BLE001
            log.write(f"\nCould not remove: {error!r}")
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

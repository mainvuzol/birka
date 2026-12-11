"""An archived store's money: the pair the run of 2026-12-10 left
(archive-mid-work-rehearsal-2026-12-10-report.md, «Not rehearsed»):

G. **Goods under consignment sold, not yet marked sold.** A jacket taken
   «Під реалізацію» into the second store's own warehouse is sold at its
   till; nobody marks it sold. The store is archived. Then its «Позичене»
   is read and «Позначити проданими» tried, as for the borrowed goods on
   2026-12-10 (refused there: 403 `STORE_NOT_TRADING`).
H. **The archived store's open invoice.** Two borrowed jackets sold and
   marked sold before the archive leave an invoice of 4 000 owed. While a
   store does not trade, any store of the network that trades pays its
   invoices (owner decision 2026-10-01; `supplier_invoices._paying_store`):
   paid where it is owed, it should be refused; the main store should see
   it among the invoices it pays for others (`elsewhere=true`) and pay it,
   in part by its manager and the rest by the owner, until nothing is owed.

Setting an invoice off against goods returned to the supplier is not
tried: a store that does not trade returns nothing.

The archive's rule today: «Only an empty store is archived» (units in its
own warehouses or its «Брак», and open orders; `stores.service._leftovers`).
What the app does is recorded, as it is; whether the archive should wait
for unsettled consignment is owner pack № 103's question.

One server at main, through the API (no pages). Compose project
`birka-restore-check`, Caddy on this Mac's loopback (58180/58543), nothing
else published. Test secrets are made for the run and kept out of the log.
This project's images are removed at the end; the build cache stays.

Usage: rehearse_archived_store_money.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import importlib.util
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


amw = _load("archive_mid_work", HERE.parent / "2026-12-10-archive-mid-work/rehearse_archive_mid_work.py")
gaps, deeper, install, second = amw.gaps, amw.deeper, amw.install, amw.second
PROJECT, HTTP, HTTPS, OVERRIDE, READY = gaps.PROJECT, gaps.HTTP, gaps.HTTPS, gaps.OVERRIDE, gaps.READY
assert PROJECT == "birka-restore-check" and HTTPS == 58543
Log, Server, Phone = gaps.Log, gaps.Server, gaps.Phone
REPO, DOCKER_BIN, BOT_TOKEN, OWNER_TG, LARYSA_TG = gaps.REPO, gaps.DOCKER_BIN, gaps.BOT_TOKEN, gaps.OWNER_TG, gaps.LARYSA_TG
TETIANA_TG, LINA_TG = second.TETIANA_TG, second.LINA_TG
SEED, grant, LIST, running, HEAD = gaps.SEED, gaps.grant, gaps.LIST, gaps.running, gaps.HEAD
Place, warehouses = second.Place, second.warehouses
set_state, store_state, answer = deeper.set_state, deeper.store_state, amw.answer
WORK = gaps.HOME / ".cache/birka-runtime/rehearsal-archived-store-money-1211"
deeper.WORK = gaps.WORK = amw.WORK = WORK


def pay(phone: Phone, invoice: str, amount: str, at: str | None = None):
    body = {"command_id": str(uuid.uuid4()), "amount": amount} | ({"store_id": at} if at else {})
    return phone.call("POST", f"/api/v1/supplier-invoices/{invoice}/payments", body)


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    srv = WORK / "server/srv/birka"
    server: Server | None = Server(log, srv, override)
    log.write(f"# Rehearsal: an archived store's money: goods under consignment sold and not marked sold, and its "
              f"open invoice\n\nOne server at main, `{new}`; started {time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose "
              f"project `{PROJECT}`, Caddy on loopback {HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way "
              "out of the compose network but Caddy's loopback. Through the API, as the phones send it.")
    try:
        log.write(f"\n# Part 1. Installed at main, `{new}`")
        keygen = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age-keygen", "birka-edge-check-ops",
                                 "-o", "/owner/birka-backup-key.txt"], capture_output=True, text=True, check=True)
        recipient = next(l.split(": ", 1)[1].strip() for l in (keygen.stderr + keygen.stdout).splitlines()
                         if "public key:" in l.lower())
        subprocess.run(["git", "clone", "-q", str(REPO), str(srv)], check=True)
        subprocess.run(["git", "-C", str(srv), "checkout", "-q", "--detach", new], check=True)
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
                  title=f"Install steps 3, 4 and 8's directory, at `{new}`", timeout=2400, tail=12)
        log.check(running(server) == (new, f"{HEAD}/{HEAD}"), f"the API runs `{new}` on schema `{HEAD}`")
        server.sh(SEED + " \\\n  --with-child-warehouse\n"
                  + grant(LARYSA_TG, "--store MAIN", "MANAGER", "Лариса") + "\n"
                  + grant(LINA_TG, "--store SECOND", "MANAGER", "Ліна") + "\n"
                  + grant(TETIANA_TG, "--store SECOND", "SELLER", "Тетяна") + "\n" + LIST,
                  title="Install steps 6 and 7: the owner and the places, the second store's own warehouse; "
                        "Лариса, a manager of MAIN; Ліна, a manager of SECOND; Тетяна, a seller of SECOND")
        owner, lina, larysa, tetiana = (Phone(OWNER_TG, "Власниця"), Phone(LINA_TG, "Ліна"),
                                        Phone(LARYSA_TG, "Лариса"), Phone(TETIANA_TG, "Тетяна"))
        stores = {s["code"]: s["id"] for s in owner.get("/api/v1/me")["stores"]}
        main_id, second_id = stores["MAIN"], stores["SECOND"]
        child_id = warehouses(lina, second_id)["BOOTSTRAP-CHILD"]["id"]
        marcel = lina.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m, sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        child = Place(second_id, child_id)
        lender = owner.ok("POST", "/api/v1/suppliers", {"store_id": second_id, "name": "Сусідня крамниця",
                                                        "phone": "0671234569"}, expect=201)["id"]
        maker = owner.ok("POST", "/api/v1/suppliers", {"store_id": second_id, "name": "Ательє на Подолі",
                                                       "phone": "0671234570"}, expect=201)["id"]

        # --- the borrowed jackets, marked sold: the invoice of case H ---------------
        log.write("\n# Part 2. Borrowed goods sold and marked sold; goods under consignment sold, not marked")
        borrowed_in = child.receipt(m, sizes["52"], 2)
        borrowed_in["lines"][0] |= {"acquisition_type": "BORROWED", "unit_cost": "2000.00"}
        borrowed_in["supplier_id"] = lender
        consigned_in = child.receipt(m, sizes["50"], 1)
        consigned_in["lines"][0] |= {"acquisition_type": "CONSIGNMENT", "unit_cost": "1800.00"}
        consigned_in["supplier_id"] = maker
        got = [lina.call("POST", "/api/v1/inventory/receipts", body, key=True) for body in (borrowed_in, consigned_in)]
        sales = [tetiana.call("POST", "/api/v1/sales", child.sale(m, sizes[s], price=p), key=True)
                 for s, p in (("52", "2600.00"), ("52", "2600.00"), ("50", "2400.00"))]
        lots = owner.get(f"/api/v1/borrowed?store_id={second_id}")["items"]
        log.write(f"\n«Позичене» of SECOND, as the owner reads it: "
                  f"{[(l['acquisition_type'], l['supplier']['name'], l['size'], l['unit_cost']) for l in lots]}")
        lent = next((l for l in lots if l["acquisition_type"] == "BORROWED"), None)
        consigned = next((l for l in lots if l["acquisition_type"] == "CONSIGNMENT"), None)
        marked = lina.call("POST", "/api/v1/supplier-invoices/sold", {
            "command_id": str(uuid.uuid4()), "store_id": second_id,
            "stock_lot_id": lent and lent["stock_lot_id"], "quantity": 2})
        invoice = marked.json().get("id") if marked.status_code == 201 else None
        log.write(f"\nЛіна marks the two borrowed sold: {answer(marked)}")
        log.check([g.status_code for g in got] == [201, 201] and [s.status_code for s in sales] == [201] * 3
                  and child.on_hand(lina) == {} and lent is not None and consigned is not None
                  and invoice is not None and Decimal(marked.json()["owed"]) == 4000,
                  "Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, and one Марсель 50 «Під "
                  "реалізацію» from «Ательє на Подолі», 1 800, into SECOND's own warehouse; Тетяна sells all three; "
                  "Ліна marks the two borrowed sold: an invoice of 4 000 owed; the consigned one nobody marks")

        # --- the archive ---------------------------------------------------------------
        log.write("\n# Part 3. The owner archives SECOND")
        archived = set_state(owner, second_id, "ARCHIVED", "Закрили магазин у ТЦ")
        log.write(f"\nThe archive's answer: {archived}")
        log.check(archived == "ARCHIVED" and store_state(owner, "SECOND") == "ARCHIVED",
                  "SECOND is archived: its own warehouse is empty and no order is open; neither the consigned jacket "
                  "sold and not marked sold nor the open invoice keeps it")

        # --- case G ------------------------------------------------------------------------
        log.write("\n# Case G. The consigned jacket sold, not marked sold, after the archive")
        listed = owner.call("GET", f"/api/v1/borrowed?store_id={second_id}")
        still = [l for l in (listed.json().get("items", []) if listed.status_code == 200 else [])
                 if l["acquisition_type"] == "CONSIGNMENT"]
        tried = owner.call("POST", "/api/v1/supplier-invoices/sold", {
            "command_id": str(uuid.uuid4()), "store_id": second_id,
            "stock_lot_id": consigned and consigned["stock_lot_id"], "quantity": 1})
        log.write(f"\n«Позичене» of SECOND: {listed.status_code}, its consigned lots "
                  f"{[(l['supplier']['name'], l['size'], l['unit_cost']) for l in still]}\n\n«Позначити проданими», "
                  f"one: {answer(tried)}")
        log.check(listed.status_code == 200 and len(still) == 1 and tried.status_code == 403
                  and tried.json().get("code") == "STORE_NOT_TRADING",
                  "case G: archived, SECOND's «Позичене» still shows the consigned lot to the owner, and marking it "
                  "sold is refused (403 `STORE_NOT_TRADING`), as for borrowed goods: «Ательє на Подолі»'s invoice is "
                  "not written")

        # --- case H ------------------------------------------------------------------------
        log.write("\n# Case H. SECOND's open invoice, 4 000, after the archive")
        where_owed = pay(owner, invoice, "1000.00")
        others = owner.call("GET", f"/api/v1/supplier-invoices?store_id={main_id}&elsewhere=true")
        seen_at_main = [(i["id"] == invoice, i["store_name"], i["store_state"], i["owed"])
                        for i in (others.json().get("items", []) if others.status_code == 200 else [])]
        part = pay(larysa, invoice, "1500.00", main_id)
        rest = pay(owner, invoice, "2500.00", main_id)
        owed = owner.call("GET", f"/api/v1/supplier-invoices/summary?store_id={second_id}")
        log.write(f"\nPaid where it is owed (SECOND): {answer(where_owed)}\n\nThe invoices MAIN pays for the stores "
                  f"that do not trade: {others.status_code} {seen_at_main}\n\nЛариса pays 1 500 through MAIN: "
                  f"{answer(part)}\n\nThe owner pays the 2 500 left through MAIN: {answer(rest)}\n\nWhat SECOND owes "
                  f"its suppliers now: {answer(owed)}")
        log.check(where_owed.status_code == 403 and where_owed.json().get("code") == "STORE_NOT_TRADING"
                  and (True, "Магазин у ТЦ", "ARCHIVED", "4000.00") in seen_at_main
                  and part.status_code == 201 and Decimal(part.json()["owed"]) == 2500
                  and rest.status_code == 201 and Decimal(rest.json()["owed"]) == 0
                  and rest.json()["status"] == "SETTLED" and owed.status_code == 200
                  and Decimal(owed.json()["owed"]) == 0,
                  "case H: paid where it is owed, refused (403 `STORE_NOT_TRADING`); MAIN lists it among the invoices "
                  "it pays for stores that do not trade; Лариса pays 1 500 through MAIN, the owner the 2 500 left: "
                  "settled, SECOND owes nothing")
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

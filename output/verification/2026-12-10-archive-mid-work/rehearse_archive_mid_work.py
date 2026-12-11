"""The second store archived mid-work: two cases the run of 2026-12-07 left
(kept-work-rest-rehearsal-2026-12-07-report.md, «Not rehearsed»: «a store
archived with a stocktake open, borrowed goods, a transfer on its way or
open debts»), as a pair. A transfer is never on its way in this release:
it is sent and received in one step (`TransferStatus`, assumption A8).

E. **A stocktake open.** Ліна, the second store's manager, starts a
   stocktake of the shared warehouse through `SECOND` and counts one
   position. The store is archived. Лариса, the main store's manager, then
   starts one of the same warehouse: one is open per warehouse, so she
   joins Ліна's, counts and finishes it. What the owner is to be told is
   read from the database (`stocktake_message`): no Telegram here.
F. **Borrowed goods sold, not yet marked sold.** Two jackets borrowed from
   a supplier arrive in the second store's own warehouse and are sold at
   its till; nobody marks them sold, so the supplier's invoice is not
   written. The store is archived (its warehouse is empty, no order open).
   Then «Позичене» and «Позначити проданими» for it are tried, and once
   the store is opened again.

The archive's rule today: «Only an empty store is archived»: units in its
own warehouses or its «Брак», and open orders, refuse it
(`stores.service._leftovers`). Whether an open stocktake or unsettled
borrowed goods should is not written anywhere: what the app does is
recorded, as it is.

One server at main, through the API (no pages). Compose project
`birka-restore-check`, Caddy on this Mac's loopback (58180/58543), nothing
else published. Test secrets are made for the run and kept out of the log.
This project's images are removed at the end; the build cache stays.

Usage: rehearse_archive_mid_work.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gaps = _load("restore_gaps", HERE.parent / "2026-12-07-restore-gaps/rehearse_restore_gaps.py")
deeper, install, second = gaps.deeper, gaps.install, gaps.second
PROJECT, HTTP, HTTPS, OVERRIDE, READY = gaps.PROJECT, gaps.HTTP, gaps.HTTPS, gaps.OVERRIDE, gaps.READY
assert PROJECT == "birka-restore-check" and HTTPS == 58543
Log, Server, Phone = gaps.Log, gaps.Server, gaps.Phone
REPO, DOCKER_BIN, BOT_TOKEN, OWNER_TG, LARYSA_TG = gaps.REPO, gaps.DOCKER_BIN, gaps.BOT_TOKEN, gaps.OWNER_TG, gaps.LARYSA_TG
TETIANA_TG, LINA_TG = second.TETIANA_TG, second.LINA_TG
SEED, grant, LIST, said, running, HEAD = gaps.SEED, gaps.grant, gaps.LIST, gaps.said, gaps.running, gaps.HEAD
Place, warehouses = second.Place, second.warehouses
set_state, store_state = deeper.set_state, deeper.store_state
WORK = gaps.HOME / ".cache/birka-runtime/rehearsal-archive-mid-work-1210"
deeper.WORK = gaps.WORK = WORK


def answer(response) -> str:
    return f"{response.status_code} {response.text[:400]}"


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
    log.write(f"# Rehearsal: the second store archived with a stocktake open and borrowed goods sold, not marked "
              f"sold\n\nOne server at main, `{new}`; started {time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose project "
              f"`{PROJECT}`, Caddy on loopback {HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of "
              "the compose network but Caddy's loopback. Through the API, as the phones send it.")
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
        offered = warehouses(lina, second_id)
        shared_id, child_id = offered["BOOTSTRAP-SHARED"]["id"], offered["BOOTSTRAP-CHILD"]["id"]
        marcel = lina.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m, sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        shared = Place(second_id, shared_id)
        for size in ("48", "50"):
            lina.ok("POST", "/api/v1/inventory/receipts", shared.receipt(m, sizes[size], 4), key=True, expect=201)
        supplier = owner.ok("POST", "/api/v1/suppliers", {"store_id": second_id, "name": "Сусідня крамниця",
                                                          "phone": "0671234569"}, expect=201)["id"]
        child = Place(second_id, child_id)
        borrowed_in = child.receipt(m, sizes["52"], 2)
        borrowed_in["lines"][0] |= {"acquisition_type": "BORROWED", "unit_cost": "2000.00"}
        borrowed_in["supplier_id"] = supplier
        got = lina.call("POST", "/api/v1/inventory/receipts", borrowed_in, key=True)
        log.check(got.status_code == 201, f"Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, "
                                          f"into SECOND's own warehouse ({got.status_code})")
        sales = [tetiana.call("POST", "/api/v1/sales", child.sale(m, sizes["52"], price="2600.00"), key=True)
                 for _ in range(2)]
        lot = owner.get(f"/api/v1/borrowed?store_id={second_id}")["items"]
        log.write(f"\n«Позичене» of SECOND, as the owner reads it: {lot}")
        log.check([s.status_code for s in sales] == [201, 201] and child.on_hand(lina) == {} and len(lot) == 1,
                  "Тетяна sells both at the till, 2 600 each; SECOND's own warehouse is empty; «Позичене» holds the "
                  "lot, nobody has marked them sold")
        log.write(f"\nOn hand in the shared warehouse: {shared.on_hand(lina)}")

        # --- case E, before: a stocktake open ---------------------------------------
        log.write("\n# Part 2. Ліна starts a stocktake of the shared warehouse through SECOND, counts one position")
        begun = lina.call("POST", "/api/v1/stocktakes", {"store_id": second_id, "location_id": shared_id})
        stocktake = begun.json().get("id") if begun.status_code == 201 else None
        counted = lina.call("POST", f"/api/v1/stocktakes/{stocktake}/counts", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "product_variant_id": m, "size_id": sizes["48"],
            "counted_quantity": 4, "expected_quantity": 4}, key=True)
        log.check(begun.status_code == 201 and counted.status_code == 201,
                  f"the stocktake started ({begun.status_code}), Марсель 48 counted, 4 as on hand "
                  f"({counted.status_code}); open")

        # --- the archive ------------------------------------------------------------
        log.write("\n# Part 3. The owner archives SECOND")
        archived = set_state(owner, second_id, "ARCHIVED", "Закрили магазин у ТЦ")
        log.write(f"\nThe archive's answer: {archived}")
        log.check(archived == "ARCHIVED" and store_state(owner, "SECOND") == "ARCHIVED",
                  "SECOND is archived: its own warehouse is empty and no order is open; neither the open stocktake "
                  "nor the borrowed goods sold and not marked sold keep it (`_leftovers` names neither)")

        # --- case E, after -------------------------------------------------------------
        log.write("\n# Case E. The stocktake left open, from MAIN")
        read = owner.call("GET", f"/api/v1/stocktakes?store_id={main_id}&location_id={shared_id}")
        log.write(f"\nThe shared warehouse's stocktakes through MAIN, as the owner reads them: {answer(read)}")
        joined = larysa.call("POST", "/api/v1/stocktakes", {"store_id": main_id, "location_id": shared_id})
        log.write(f"\nЛариса starts a stocktake of the shared warehouse through MAIN: {answer(joined)}")
        same = joined.status_code in (200, 201) and joined.json().get("id") == stocktake
        hers = larysa.call("POST", f"/api/v1/stocktakes/{stocktake}/counts", {
            "store_id": main_id, "command_id": str(uuid.uuid4()), "product_variant_id": m, "size_id": sizes["50"],
            "counted_quantity": 3, "expected_quantity": 4}, key=True)
        done = larysa.call("POST", f"/api/v1/stocktakes/{stocktake}/finish", {"store_id": main_id})
        log.write(f"\nЛариса counts Марсель 50, 3 against 4: {answer(hers)}\n\nand finishes it: {answer(done)}")
        told = gaps.maybe(server, "SELECT m.status, s.store_id = '" + second_id + "' AS seconds, m.text "
                          "FROM stocktake_message m JOIN stocktake s ON s.id = m.stocktake_id;",
                          title="What the owner is to be told of it (`stocktake_message`), and whether the "
                                "stocktake is SECOND's").stdout.strip()
        again = larysa.call("POST", "/api/v1/stocktakes", {"store_id": main_id, "location_id": shared_id})
        log.check(same and hers.status_code == 201 and done.status_code == 200
                  and again.status_code == 201 and again.json().get("id") != stocktake,
                  "Лариса joins the stocktake Ліна started, counts and finishes it through MAIN; the shared warehouse "
                  "can be counted again after it")
        log.write(f"\nThe owner's message of it: `{told}`. On hand in the shared warehouse now: "
                  f"{Place(main_id, shared_id).on_hand(larysa)}")
        larysa.call("POST", f"/api/v1/stocktakes/{again.json().get('id')}/finish", {"store_id": main_id})

        # --- case F, after ---------------------------------------------------------------
        log.write("\n# Case F. The borrowed goods sold, not marked sold, after the archive")
        listed = owner.call("GET", f"/api/v1/borrowed?store_id={second_id}")
        lot_id = lot[0]["stock_lot_id"] if lot else None
        marked = owner.call("POST", "/api/v1/supplier-invoices/sold", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "stock_lot_id": lot_id, "quantity": 2})
        log.write(f"\n«Позичене» of SECOND: {answer(listed)}\n\n«Позначити проданими», two: {answer(marked)}")
        log.check(listed.status_code != 200 and marked.status_code != 201,
                  "while SECOND is archived, nobody reads its «Позичене» or marks the jackets sold: the supplier's "
                  "invoice for the two sold is not written")
        reopened = set_state(owner, second_id, "ACTIVE", "Відкрили, щоб розрахуватися з постачальником")
        marked = owner.call("POST", "/api/v1/supplier-invoices/sold", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "stock_lot_id": lot_id, "quantity": 2})
        owed = owner.call("GET", f"/api/v1/supplier-invoices/summary?store_id={second_id}")
        log.write(f"\nOpened again: {reopened}. «Позначити проданими», two: {answer(marked)}\n\nWhat SECOND owes its "
                  f"suppliers: {answer(owed)}")
        log.check(reopened == "ACTIVE" and marked.status_code == 201,
                  "opened again, the two are marked sold: the invoice to «Сусідня крамниця» is written, 4 000")
        archived = set_state(owner, second_id, "ARCHIVED", "Розрахувалися, закрили")
        log.write(f"\nArchived again: {archived}")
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

"""An archived store's invoice: a payment cancelled and the rest written off,
the pair the run of 2026-12-11 left (archived-store-money-rehearsal-
2026-12-11-report.md, «Not rehearsed»):

I. **A payment cancelled while the store that owes is archived.** Ліна pays
   1 000 of SECOND's invoice of 4 000 at SECOND before the archive; after
   it, Лариса pays 1 500 through MAIN. Ліна's payment turns out a mistake.
   A payment is cancelled where it may be made now
   (`supplier_invoices.cancel_entry`, `EntryCancelRequest.store_id`): at
   SECOND it should be refused; by Ліна, a manager of SECOND alone, through
   MAIN too; by Лариса through MAIN it should be cancelled, and the invoice
   owe it again.
J. **The rest written off.** What SECOND still owes is the owner's to write
   off, saying why (owner decision 2026-10-01): Лариса and Ліна should be
   refused, the owner should write it off, and a payment on it should no
   longer be cancelled.

One server at main, through the API (no pages). Compose project
`birka-restore-check`, Caddy on this Mac's loopback (58180/58543), nothing
else published. Test secrets are made for the run and kept out of the log.
This project's images are removed at the end; the build cache stays.

Usage: rehearse_archived_store_cancel_write_off.py <evidence dir>   (Python 3.10+, httpx)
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


# The 2026-12-11 archived store's money pair, and through it the 2026-12-10
# archive one: the project (`birka-restore-check`), its install and people.
asm = _load("archived_store_money", HERE.parent / "2026-12-11-archived-store-money/rehearse_archived_store_money.py")
amw, gaps, second = asm.amw, asm.gaps, asm.second
PROJECT, HTTP, HTTPS, OVERRIDE, READY = gaps.PROJECT, gaps.HTTP, gaps.HTTPS, gaps.OVERRIDE, gaps.READY
assert PROJECT == "birka-restore-check" and HTTPS == 58543
Log, Server, Phone = gaps.Log, gaps.Server, gaps.Phone
REPO, DOCKER_BIN, BOT_TOKEN, OWNER_TG, LARYSA_TG = gaps.REPO, gaps.DOCKER_BIN, gaps.BOT_TOKEN, gaps.OWNER_TG, gaps.LARYSA_TG
TETIANA_TG, LINA_TG = second.TETIANA_TG, second.LINA_TG
SEED, grant, LIST, running, HEAD = gaps.SEED, gaps.grant, gaps.LIST, gaps.running, gaps.HEAD
Place, warehouses = second.Place, second.warehouses
set_state, store_state, answer, pay = asm.set_state, asm.store_state, asm.answer, asm.pay
WORK = gaps.HOME / ".cache/birka-runtime/rehearsal-archived-store-cancel-write-off-1212"
asm.deeper.WORK = gaps.WORK = amw.WORK = asm.WORK = WORK
FORGIVEN = "Сусідня крамниця простила решту"


def cancel(phone: Phone, invoice: str, entry: str, reason: str, at: str | None = None):
    body = {"reason": reason} | ({"store_id": at} if at else {})
    return phone.call("POST", f"/api/v1/supplier-invoices/{invoice}/entries/{entry}/cancel", body)


def write_off(phone: Phone, invoice: str, reason: str):
    return phone.call("POST", f"/api/v1/supplier-invoices/{invoice}/write-off",
                      {"command_id": str(uuid.uuid4()), "reason": reason})


def code(response) -> str | None:
    try:
        return response.json().get("code")
    except ValueError:
        return None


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
    log.write(f"# Rehearsal: an archived store's invoice — a payment cancelled, the rest written off\n\n"
              f"One server at main, `{new}`; started {time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose project "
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
        child_id = warehouses(lina, second_id)["BOOTSTRAP-CHILD"]["id"]
        marcel = lina.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m, sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        child = Place(second_id, child_id)
        lender = owner.ok("POST", "/api/v1/suppliers", {"store_id": second_id, "name": "Сусідня крамниця",
                                                        "phone": "0671234569"}, expect=201)["id"]

        # --- the invoice, part paid at SECOND; the archive ----------------------------
        log.write("\n# Part 2. Borrowed goods sold and marked sold: an invoice of 4 000; Ліна pays 1 000 at SECOND; "
                  "the owner archives SECOND")
        borrowed_in = child.receipt(m, sizes["52"], 2)
        borrowed_in["lines"][0] |= {"acquisition_type": "BORROWED", "unit_cost": "2000.00"}
        borrowed_in["supplier_id"] = lender
        got = lina.call("POST", "/api/v1/inventory/receipts", borrowed_in, key=True)
        sales = [tetiana.call("POST", "/api/v1/sales", child.sale(m, sizes["52"], price="2600.00"), key=True)
                 for _ in range(2)]
        lent = next((l for l in owner.get(f"/api/v1/borrowed?store_id={second_id}")["items"]
                     if l["acquisition_type"] == "BORROWED"), None)
        marked = lina.call("POST", "/api/v1/supplier-invoices/sold", {
            "command_id": str(uuid.uuid4()), "store_id": second_id,
            "stock_lot_id": lent and lent["stock_lot_id"], "quantity": 2})
        invoice = marked.json().get("id") if marked.status_code == 201 else None
        before = pay(lina, invoice, "1000.00")
        lina_entry = next((e["id"] for e in before.json().get("entries", []) if e["kind"] == "PAYMENT"), None) \
            if before.status_code == 201 else None
        log.write(f"\nЛіна marks the two borrowed sold: {answer(marked)}\n\nЛіна pays 1 000 at SECOND: {answer(before)}")
        archived = set_state(owner, second_id, "ARCHIVED", "Закрили магазин у ТЦ")
        log.write(f"\nThe archive's answer: {archived}")
        log.check(got.status_code == 201 and [s.status_code for s in sales] == [201, 201] and invoice is not None
                  and Decimal(marked.json()["owed"]) == 4000 and before.status_code == 201
                  and Decimal(before.json()["owed"]) == 3000 and lina_entry is not None
                  and archived == "ARCHIVED" and store_state(owner, "SECOND") == "ARCHIVED",
                  "Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, into SECOND's own "
                  "warehouse; Тетяна sells both; Ліна marks them sold: an invoice of 4 000; she pays 1 000 of it at "
                  "SECOND: 3 000 owed; the owner archives SECOND")

        # --- case I ------------------------------------------------------------------------
        log.write("\n# Case I. Лариса pays 1 500 through MAIN; Ліна's 1 000 cancelled, as a mistake")
        part = pay(larysa, invoice, "1500.00", main_id)
        at_second = cancel(owner, invoice, lina_entry, "Оплату внесли помилково")
        by_lina = cancel(lina, invoice, lina_entry, "Оплату внесли помилково", main_id)
        by_larysa = cancel(larysa, invoice, lina_entry, "Оплату внесли помилково", main_id)
        again = cancel(larysa, invoice, lina_entry, "Оплату внесли помилково", main_id)
        log.write(f"\nЛариса pays 1 500 through MAIN: {answer(part)}\n\nThe owner cancels Ліна's 1 000 where it is "
                  f"owed (SECOND): {answer(at_second)}\n\nЛіна cancels it through MAIN: {answer(by_lina)}\n\nЛариса "
                  f"cancels it through MAIN: {answer(by_larysa)}\n\nЛариса cancels it again: {answer(again)}")
        cancelled = next((e for e in (by_larysa.json().get("entries", []) if by_larysa.status_code == 200 else [])
                          if e["id"] == lina_entry), None)
        larysa_entry = next((e["id"] for e in (by_larysa.json().get("entries", []) if by_larysa.status_code == 200
                                               else []) if e["kind"] == "PAYMENT" and e["id"] != lina_entry), None)
        log.check(part.status_code == 201 and Decimal(part.json()["owed"]) == 1500
                  and at_second.status_code == 403 and code(at_second) == "STORE_NOT_TRADING"
                  and by_lina.status_code == 403
                  and by_larysa.status_code == 200 and Decimal(by_larysa.json()["owed"]) == 2500
                  and by_larysa.json()["status"] == "OPEN"
                  and cancelled is not None and cancelled["cancelled"] is not None
                  and cancelled["cancelled"]["reason"] == "Оплату внесли помилково"
                  and again.status_code == 200 and Decimal(again.json()["owed"]) == 2500,
                  "case I: after Лариса's 1 500 through MAIN, 1 500 owed; Ліна's 1 000, paid at SECOND before the "
                  f"archive, is refused cancelled at SECOND (403 `STORE_NOT_TRADING`) and by Ліна through MAIN "
                  f"(403 `{code(by_lina)}`); Лариса cancels it through MAIN with its reason: 2 500 owed again; "
                  "cancelled again, the invoice as it is")

        # --- case J ------------------------------------------------------------------------
        log.write("\n# Case J. The 2 500 left written off")
        by_manager = write_off(larysa, invoice, FORGIVEN)
        by_seconds = write_off(lina, invoice, FORGIVEN)
        off = write_off(owner, invoice, FORGIVEN)
        late = cancel(larysa, invoice, larysa_entry, "Оплату внесли помилково", main_id)
        owed = owner.call("GET", f"/api/v1/supplier-invoices/summary?store_id={second_id}")
        log.write(f"\nЛариса writes it off: {answer(by_manager)}\n\nЛіна writes it off: {answer(by_seconds)}\n\nThe "
                  f"owner writes it off: {answer(off)}\n\nЛариса's 1 500 cancelled after: {answer(late)}\n\nWhat SECOND "
                  f"owes its suppliers now: {answer(owed)}")
        written = next((e for e in (off.json().get("entries", []) if off.status_code == 200 else [])
                        if e["kind"] == "WRITE_OFF"), None)
        log.check(by_manager.status_code == 403 and by_seconds.status_code == 403
                  and off.status_code == 200 and off.json()["status"] == "WRITTEN_OFF"
                  and Decimal(off.json()["owed"]) == 0 and Decimal(off.json()["written_off"]) == 2500
                  and written is not None and written["note"] == FORGIVEN
                  and late.status_code == 422 and late.json().get("details", {}).get("reason") == "WRITTEN_OFF"
                  and owed.status_code == 200 and Decimal(owed.json()["owed"]) == 0,
                  f"case J: Лариса and Ліна may not write it off (403 `{code(by_manager)}`, `{code(by_seconds)}`); the "
                  f"owner writes off the 2 500 left, «{FORGIVEN}»; Лариса's 1 500 is no longer cancelled (422 "
                  "`WRITTEN_OFF`); SECOND owes nothing")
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

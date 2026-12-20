"""A set-off kept on a store manager's own phone, then the store blocked
rather than archived (the 2026-12-19 rehearsal of a set-off kept for a store
then archived, «Not rehearsed»: «A store blocked rather than archived» and
«A seller's or manager's phone»), the 2026-12-20 pick «Two more
rehearsals»:

B1. **A set-off kept while the store traded, checked after it was
    blocked.** Ліна, SECOND's manager and SECOND's alone, sets a return off
    against SECOND's invoice with no network; then the owner blocks SECOND.
    A store that does not trade, blocked or archived, is refused before the
    lookup, and the phone keeps the command until the store trades again
    (owner decision 2026-10-08; `StoreNotTradingError`: «blocked or
    archived»). What her phone shows of it — her own store is the one
    blocked — is read, not assumed: the page left open, and the app opened
    again.
B2. **The block lifted.** The owner lets SECOND trade again; the set-off at
    its button, once.

A supplier's kept operations are checked by their button alone (G11).

One server at main, compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992; a headless
Chromium page, a Pixel 7's screen in Kyiv's time. Test secrets.

Usage: rehearse_blocked_set_off_manager.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The set-off kept for a store then archived, 2026-12-19: its card's way,
# SECOND's door, Ліна; through it the kept set-off's kinds, the project,
# install, people and phones.
nts = _load("non_trading_set_off_kept", HERE.parent / "2026-12-19-non-trading-set-off-kept/"
            "rehearse_non_trading_set_off_kept.py")
kso, kp, kr, kw, pages = nts.kso, nts.kp, nts.kr, nts.kw, nts.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG
role, label, starts = kr.role, kr.label, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-blocked-set-off-1220"
for module in (nts, kso, kp, kp.ki, kp.kce, kp.kcp, kp.ksc, kr, kr.gbp, kw, pages):
    module.WORK = WORK
SUPPLIER = kso.SET_OFF_AT
SECOND_DOOR, LINA_TG = nts.SECOND_DOOR, nts.LINA_TG
plain, to_second, invoice_of = nts.plain, nts.to_second, nts.invoice_of
# The phone's words for a store blocked (`shared/api.ts`).
BLOCKED_WORDS = "Магазин заблоковано власником: операції в ньому зупинено."


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(kr.OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: a set-off kept on a store manager's phone, then the store blocked\n\n"
              f"One server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, "
              f"Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets. The phone: a headless Chromium page "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, opened without "
              "a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: SECOND's return and its invoice ---------------------------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; SECOND returns a coat to «{SUPPLIER}» and owes it an "
                  "invoice")
        kr.install_at(log, server, srv, owner_pc, new)
        kr.seed(server)
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {LINA_TG} --store SECOND --role MANAGER --name \"Ліна\"",
                  title="Install step 7 again: Ліна, a manager of SECOND")
        owner, lina = Phone(OWNER_TG, "Власниця"), Phone(LINA_TG, "Ліна")
        stores = {s["code"]: s["id"] for s in owner.get("/api/v1/me")["stores"]}
        main_id, second_id = stores["MAIN"], stores["SECOND"]
        hers = [s["code"] for s in lina.get("/api/v1/me")["stores"]]
        child = server.psql("SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';",
                            title="The second store's own warehouse")
        coat = owner.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        variant, size = coat["product_variant_id"], {s["code"]: s["size_id"] for s in coat["sizes"]}["52"]
        supplier = owner.ok("POST", "/api/v1/suppliers", {"store_id": second_id, "name": SUPPLIER,
                                                          "phone": "0671234569"}, expect=201)["id"]
        lina.ok("POST", "/api/v1/inventory/receipts", {
            "store_id": second_id, "location_id": child, "command_id": str(uuid.uuid4()), "notes": None,
            "lines": [{"product_variant_id": variant, "size_id": size, "quantity": 2, "acquisition_type": "PURCHASE",
                       "unit_cost": None}]}, key=True, expect=201)
        lina.ok("POST", "/api/v1/supplier-returns", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "location_id": child,
            "supplier_id": supplier, "lines": [{"product_variant_id": variant, "size_id": size, "quantity": 1}],
            "note": "брак шва"}, key=True, expect=201)
        invoice = lina.ok("POST", "/api/v1/supplier-invoices", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "supplier_id": supplier, "amount": "3000.00",
            "paid_now": "0.00", "note": "накладна № 1"}, expect=201)["id"]
        log.check(running(server)[0] == new and hers == ["SECOND"],
                  f"the API runs `{new}`; Ліна manages SECOND alone; SECOND received two coats into its own warehouse, "
                  f"returned one to «{SUPPLIER}» and owes it 3 000")

        phones = Phones(log)
        phones.do("new", phone="lina", tg=LINA_TG, name="Ліна", version=None)
        her = hands["lina"] = Hand(phones, "lina")

        # --- part 2 (B1): the set-off kept, then the block ---------------------------------------------------------
        log.write(f"\n# Part 2 (B1). Ліна's set-off on SECOND's invoice to «{SUPPLIER}», kept; the owner blocks SECOND")
        kw.opened(her, SECOND_DOOR)
        to_second(her, SUPPLIER)
        her.tap(role("button", "Зарахувати повернення"))
        sheet = kw.sheet(her, "Зарахувати повернення")
        her.tap(sheet, role("radiogroup", "Повернення"), role("radio"), ["first"])
        her.type_in("1000.00", sheet, label("Скільки зарахував постачальник, грн"))
        her.offline(on=True)
        her.tap(sheet, role("button", starts("Зарахувати 1")))
        held = kr.keeping(her, "set-off") and kr.shown_kept(her, "set-off")
        blocked = owner.call("POST", f"/api/v1/stores/{second_id}/state", {
            "command_id": str(uuid.uuid4()), "state": "BLOCKED", "reason": "Перевірка каси"})
        log.write(f"\nKept: {held}, {kw.keeps(her)}. The block: {blocked.status_code} "
                  f"{blocked.json().get('state') if blocked.status_code == 200 else blocked.text[:300]}")
        try:
            sent, told, _ = kr.back_on(her, "Ліна", "set-off", log)
        except Exception as error:  # noqa: BLE001
            # Her own store blocked, her page may no longer hold the button:
            # what it does hold is read below.
            sent, told = [], [f"(no button: {error!r}"[:200] + ")"]
        words_now = plain(kw.words(her))
        log.write(f"\nLeft open, back on the network: sent {sent}; it says {told[:6]}; keeps {kw.keeps(her)}.\n\n"
                  f"Ліна's page: `{words_now[:900]}`")
        checks = kr.pressed(her, "set-off", 2)
        log.write(f"\n«{kr.CHECKS['set-off']}» pressed twice more: {checks}")
        her.open()
        time.sleep(4)
        opened_words = plain(kw.words(her))
        shown = kr.shown_kept(her, "set-off", timeout=10000)
        reopened_kept = kr.keeping(her, "set-off")
        first = invoice_of(owner, main_id, invoice)
        log.write(f"\nThe app opened again: `{opened_words[:900]}`.\n\nThe stub shown {shown}; it keeps "
                  f"{kw.keeps(her)}. «{SUPPLIER}»'s invoice as the server has it: {first.get('status')}, owed "
                  f"{first.get('owed')}, entries {[e.get('kind') for e in first.get('entries', [])]}")
        refused = [c for c in sent + [c for s, _ in checks for c in s] if "/set-offs" in c]
        log.check(held and blocked.status_code == 200 and reopened_kept
                  and all(c.endswith(" 403") for c in refused)
                  and Decimal(str(first.get("owed"))) == 3000 and not first.get("entries"),
                  f"kept while SECOND traded; SECOND blocked; back on the network it sends nothing by itself; "
                  f"{len(refused)} presses at its button, each refused (403); the phone holds it, also opened again "
                  f"(the stub shown: {shown}; «{BLOCKED_WORDS}» on the page left open: {BLOCKED_WORDS in words_now}); "
                  "nothing recorded, the invoice owes 3 000")

        # --- part 3 (B2): the block lifted; the held set-off at its button -----------------------------------------
        log.write("\n# Part 3 (B2). SECOND lets trade again; the held set-off at its button")
        lifted = owner.call("POST", f"/api/v1/stores/{second_id}/state", {
            "command_id": str(uuid.uuid4()), "state": "ACTIVE", "reason": "Перевірку закінчено"})
        log.write(f"\nSECOND trading again: {lifted.status_code} "
                  f"{lifted.json().get('state') if lifted.status_code == 200 else lifted.text[:300]}")
        her.open()
        kw.opened(her, SECOND_DOOR)
        last = kr.pressed(her, "set-off", 1)
        time.sleep(2)
        first = invoice_of(owner, main_id, invoice, trading=second_id)
        log.write(f"\nPressed: {last}; it keeps {kw.keeps(her)}. «{SUPPLIER}»'s invoice: {first.get('status')}, "
                  f"owed {first.get('owed')}, entries {[e.get('kind') for e in first.get('entries', [])]}")
        log.check(lifted.status_code == 200 and last
                  and sum(1 for c in last[0][0] if "/set-offs" in c and c.endswith((" 200", " 201"))) == 1
                  and "supplier-invoice-pending" not in kw.keeps(her)
                  and Decimal(str(first.get("owed"))) == 2000
                  and [e.get("kind") for e in first.get("entries", [])] == ["SET_OFF"],
                  "with SECOND trading again the held set-off lands at its button, once: the invoice owes 2 000; "
                  "the phone keeps nothing")
        log.write(f"\nThe page's console errors: {her.errors()}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        if phones:
            try:
                phones.quit()
            except Exception:  # noqa: BLE001
                pass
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

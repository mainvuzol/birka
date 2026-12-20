"""A set-off kept on a store manager's phone, then her store blocked and
archived for good (the 2026-12-19 rehearsal of a set-off kept for a store
then archived, «Not rehearsed»: «A store that never trades again: the
set-off stays kept on the phone. Nothing tells the owner to cancel it»; the
2026-12-20 blocked-store manager rehearsal, «Not rehearsed»: «A store
blocked and then archived with the set-off still kept: the same refusal,
read from the code, not run»), the 2026-12-20 pick «Store gone for good,
kept set-off»:

G1. **Blocked, then archived.** Ліна, SECOND's manager and SECOND's
    alone, sets a return off against SECOND's invoice with no network; the
    owner blocks SECOND, then archives it. Her phone back on the network,
    its button pressed, the app opened again: what it shows her and what it
    keeps. A set-off kept on a phone has its check button alone
    (`shared/Kept.tsx`, `workspace/journals/suppliers.tsx`): read whether
    anything else is offered.
G2. **The debt settled another way while the set-off waits.** The owner
    writes SECOND's invoice off from MAIN, as a store that does not trade
    has its invoices settled. Should SECOND ever be opened again, Ліна's
    set-off, still kept, is pressed: it must not record against an invoice
    already written off.

A supplier's kept operations are checked by their button alone (G11).

One server at main, compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992; a headless
Chromium page, a Pixel 7's screen in Kyiv's time. Test secrets.

Usage: rehearse_gone_store_set_off.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The blocked-store manager's set-off, 2026-12-20: its words; through it
# the set-off kept for a store then archived, 2026-12-19, its card's way,
# SECOND's door, Ліна; through it the kept set-off's kinds, the project,
# install, people and phones.
bsm = _load("blocked_set_off_manager", HERE.parent / "2026-12-20-blocked-set-off-manager/"
            "rehearse_blocked_set_off_manager.py")
nts = bsm.nts
kso, kp, kr, kw, pages = nts.kso, nts.kp, nts.kr, nts.kw, nts.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG
role, label, starts, css = kr.role, kr.label, kr.starts, kr.css
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-gone-store-set-off-1220"
for module in (bsm, nts, kso, kp, kp.ki, kp.kce, kp.kcp, kp.ksc, kr, kr.gbp, kw, pages):
    module.WORK = WORK
SUPPLIER = kso.SET_OFF_AT
SECOND_DOOR, LINA_TG = nts.SECOND_DOOR, nts.LINA_TG
plain, to_second, invoice_of = nts.plain, nts.to_second, nts.invoice_of
BLOCKED_WORDS = bsm.BLOCKED_WORDS
# The phone's words for a store archived (`shared/api.ts`).
ARCHIVED_WORDS = "Магазин закрито, він в архіві: операції в ньому не проводяться."
WHY = "Магазин закрито назавжди"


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
    log.write(f"# Rehearsal: a set-off kept on a store manager's phone, then the store blocked and archived for good\n\n"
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
                  "invoice; it then holds nothing, as a store archived must")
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
            "lines": [{"product_variant_id": variant, "size_id": size, "quantity": 1, "acquisition_type": "PURCHASE",
                       "unit_cost": None}]}, key=True, expect=201)
        lina.ok("POST", "/api/v1/supplier-returns", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "location_id": child,
            "supplier_id": supplier, "lines": [{"product_variant_id": variant, "size_id": size, "quantity": 1}],
            "note": "брак шва"}, key=True, expect=201)
        invoice = lina.ok("POST", "/api/v1/supplier-invoices", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "supplier_id": supplier, "amount": "3000.00",
            "paid_now": "0.00", "note": "накладна № 1"}, expect=201)["id"]
        log.check(running(server)[0] == new and hers == ["SECOND"],
                  f"the API runs `{new}`; Ліна manages SECOND alone; SECOND received a coat into its own warehouse, "
                  f"returned it to «{SUPPLIER}», holds nothing and owes it 3 000")

        phones = Phones(log)
        phones.do("new", phone="lina", tg=LINA_TG, name="Ліна", version=None)
        her = hands["lina"] = Hand(phones, "lina")

        # --- part 2 (G1): the set-off kept; SECOND blocked, then archived -----------------------------------------
        log.write(f"\n# Part 2 (G1). Ліна's set-off on SECOND's invoice to «{SUPPLIER}», kept; the owner blocks "
                  "SECOND, then archives it")
        kw.opened(her, SECOND_DOOR)
        to_second(her, SUPPLIER)
        her.tap(role("button", "Зарахувати повернення"))
        sheet = kw.sheet(her, "Зарахувати повернення")
        her.tap(sheet, role("radiogroup", "Повернення"), role("radio"), ["first"])
        her.type_in("1000.00", sheet, label("Скільки зарахував постачальник, грн"))
        her.offline(on=True)
        her.tap(sheet, role("button", starts("Зарахувати 1")))
        held = kr.keeping(her, "set-off") and kr.shown_kept(her, "set-off")
        states = []
        for state, why in (("BLOCKED", "Перевірка каси"), ("ARCHIVED", WHY)):
            done = owner.call("POST", f"/api/v1/stores/{second_id}/state", {
                "command_id": str(uuid.uuid4()), "state": state, "reason": why})
            states.append((state, done.status_code, done.json().get("state") if done.status_code == 200
                           else done.text[:300]))
        log.write(f"\nKept: {held}, {kw.keeps(her)}. The owner: {states}")
        try:
            sent, told, _ = kr.back_on(her, "Ліна", "set-off", log)
        except Exception as error:  # noqa: BLE001
            # Her own store gone, her page may no longer hold the button:
            # what it does hold is read below.
            sent, told = [], [f"(no button: {error!r}"[:200] + ")"]
        words_now = plain(kw.words(her))
        log.write(f"\nLeft open, back on the network: sent {sent}; it says {told[:6]}; keeps {kw.keeps(her)}.\n\n"
                  f"Ліна's page: `{words_now[:900]}`")
        try:
            checks = kr.pressed(her, "set-off", 2)
        except Exception as error:  # noqa: BLE001
            checks = []
            log.write(f"\nIts button could not be pressed twice more: {error!r}"[:400])
        log.write(f"\n«{kr.CHECKS['set-off']}» pressed twice more: {checks}")
        her.open()
        time.sleep(4)
        opened_words = plain(kw.words(her))
        shown = kr.shown_kept(her, "set-off", timeout=10000)
        reopened_kept = kr.keeping(her, "set-off")
        her_stores = [(s["code"], s.get("state"), s.get("permissions")) for s in lina.get("/api/v1/me")["stores"]]
        offered = [b for b in her.screen(css("body")).splitlines()
                   if "button" in b][:20]
        first = invoice_of(owner, main_id, invoice)
        log.write(f"\nThe app opened again: `{opened_words[:900]}`.\n\nHer stores as the server tells her: "
                  f"{her_stores}. The stub shown {shown}; it keeps {kw.keeps(her)}. The buttons on her page: "
                  f"{offered}. «{SUPPLIER}»'s invoice as the server has it: {first.get('status')}, owed "
                  f"{first.get('owed')}, entries {[e.get('kind') for e in first.get('entries', [])]}")
        refused = [c for c in sent + [c for s, _ in checks for c in s] if "/set-offs" in c]
        log.check(held and [s[1] for s in states] == [200, 200] and reopened_kept
                  and all(c.endswith(" 403") for c in refused)
                  and Decimal(str(first.get("owed"))) == 3000 and not first.get("entries"),
                  f"kept while SECOND traded; SECOND blocked, then archived ({states}); back on the network it sends "
                  f"nothing by itself; {len(refused)} presses at its button, each refused (403); the phone holds it, "
                  f"also opened again (the stub shown: {shown}; «{ARCHIVED_WORDS}» on the page left open: "
                  f"{ARCHIVED_WORDS in words_now}); nothing recorded, the invoice owes 3 000")

        # --- part 3 (G2): written off from MAIN; SECOND opened again; the set-off pressed ------------------------
        log.write("\n# Part 3 (G2). The owner writes the invoice off from MAIN; SECOND opened again; Ліна's set-off "
                  "at its button")
        written = owner.call("POST", f"/api/v1/supplier-invoices/{invoice}/write-off",
                             {"command_id": str(uuid.uuid4()), "reason": WHY})
        first = invoice_of(owner, main_id, invoice)
        log.write(f"\nWritten off: {written.status_code}; the invoice: {first.get('status')}, owed {first.get('owed')}, "
                  f"entries {[e.get('kind') for e in first.get('entries', [])]}; Ліна's phone keeps {kw.keeps(her)}")
        opened = owner.call("POST", f"/api/v1/stores/{second_id}/state", {
            "command_id": str(uuid.uuid4()), "state": "ACTIVE", "reason": "Відкрили знову"})
        log.write(f"\nSECOND opened again: {opened.status_code} "
                  f"{opened.json().get('state') if opened.status_code == 200 else opened.text[:300]}")
        her.open()
        kw.opened(her, SECOND_DOOR)
        shown_again = kr.shown_kept(her, "set-off", timeout=10000)
        try:
            last = kr.pressed(her, "set-off", 1)
        except Exception as error:  # noqa: BLE001
            last = []
            log.write(f"\nIts button could not be pressed: {error!r}"[:400])
        time.sleep(2)
        said_after = plain(kw.words(her))
        after = invoice_of(owner, main_id, invoice, trading=second_id)
        pressed_calls = [c for s, _ in last for c in s if "/set-offs" in c]
        log.write(f"\nThe stub shown {shown_again}; pressed: {last}; it keeps {kw.keeps(her)}.\n\nHer page: "
                  f"`{said_after[:900]}`\n\n«{SUPPLIER}»'s invoice: {after.get('status')}, owed {after.get('owed')}, "
                  f"entries {[e.get('kind') for e in after.get('entries', [])]}")
        log.check(written.status_code == 200 and opened.status_code == 200 and pressed_calls
                  and not any(c.endswith((" 200", " 201")) for c in pressed_calls)
                  and Decimal(str(after.get("owed"))) == 0
                  and [e.get("kind") for e in after.get("entries", [])] == ["WRITE_OFF"],
                  f"written off from MAIN while SECOND was archived; SECOND opened again, Ліна's set-off, still kept, "
                  f"is refused at its button ({pressed_calls}): nothing recorded against the invoice written off, "
                  f"owed 0; the phone then keeps: {kw.keeps(her)}")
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

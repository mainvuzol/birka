"""A set-off and a write-off kept on the owner's phone for a store that does
not trade (the 2026-12-19 rehearsal of a set-off and a write-off before
going back, «Not rehearsed»: «A set-off or write-off of a store that does
not trade, kept: the same journal, not run»), the 2026-12-19 pick
«Non-trading store set-off»:

N1. **A set-off kept while the store traded, checked after it was
    archived.** The owner, through MAIN, sets a return of SECOND's off
    against SECOND's invoice with no network; then SECOND is archived. A
    set-off is refused in a store that does not trade, before its lookup
    (`suppliers/invoices.py`, `set_off`: «A store not theirs, or not
    trading, is raised before the lock»; `_right_refused`: «that phone
    keeps the command», owner decision 2026-10-08). So the phone should
    hold it at its button, in the archive's words, recording nothing. Then
    the one way out the code has: the store opened to trade again
    (`stores/service.py`, ARCHIVED → ACTIVE), and the button once more.
N2. **A write-off kept on «Накладні магазинів, що не працюють».** What a
    store that does not trade owes is still the owner's to write off
    (`write_off`). The owner writes off SECOND's other invoice from there
    with no network, then checks it at its button. Whether the held
    set-off, in the same journal or not, stands in its way is read, not
    assumed: if it does, the write-off is made on the owner's second phone.

A supplier's kept operations are checked by their button alone (G11).

One server at main, compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992; headless
Chromium pages, a Pixel 7's screen in Kyiv's time, each with its own
storage. Test secrets.

Usage: rehearse_non_trading_set_off_kept.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The kept set-off and write-off of 2026-12-12: its kinds registered with
# the kept-work script (headings, checks, journals, the button alone), its
# card's actions; through it the project, install, people and phones.
kso = _load("kept_set_off_write_off", HERE.parent / "2026-12-12-kept-set-off-write-off/"
            "rehearse_kept_set_off_write_off.py")
kp, kr, kw, pages = kso.kp, kso.kr, kso.kw, kso.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-non-trading-set-off-1219"
for module in (kso, kp, kp.ki, kp.kce, kp.kcp, kp.ksc, kr, kr.gbp, kw, pages):
    module.WORK = WORK
SET_OFF_AT, WRITE_OFF_AT = kso.SET_OFF_AT, kso.WRITE_OFF_AT
SECOND_ROW = "Накладні магазину «Магазин у ТЦ»"
# «Гроші» leads to the open store's «Накладні» alone (`Money.tsx`): SECOND's
# through its own door (the second run's).
SECOND_DOOR = "Магазин у ТЦ SECOND"
ELSEWHERE = "Накладні магазинів, що не працюють"
ARCHIVED_WORDS = "Магазин закрито, він в архіві: операції в ньому не проводяться."
WHY = "Постачальник пробачив борг"
# SECOND's manager of the 2026-12-03 rehearsals: SECOND's own warehouse is
# received into and returned from by its store's people alone, not the
# network's owner (the first run's 403, `PRIVATE_WAREHOUSE`).
LINA_TG = 700_000_405


def plain(value: str) -> str:
    return " ".join(value.replace(chr(0xA0), " ").replace(chr(0x202F), " ").split())


def actions(hand: Hand, supplier: str) -> None:
    """The supplier's invoice card, «Дії з накладною», the sheet settled."""
    hand.see(role("article", supplier), timeout=30000)
    hand.tap(role("article", supplier), css(".order-row"))
    hand.see(role("heading", supplier))
    hand.tap(role("button", "Дії з накладною"))
    kw.sheet(hand, None)


def to_second(hand: Hand, supplier: str) -> None:
    """«Гроші» › «Ви винні постачальникам» › SECOND's «Накладні»."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("article", "Ви винні постачальникам"), role("button", starts(SECOND_ROW)))
    hand.see(role("heading", "Накладні"))
    actions(hand, supplier)


def to_elsewhere(hand: Hand, supplier: str) -> None:
    """«Гроші» › «Ви винні постачальникам» › MAIN's «Накладні» › «Накладні
    магазинів, що не працюють» (as on 2026-12-19, archived-store-phones)."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("article", "Ви винні постачальникам"), role("button", starts("Накладні магазину «Магазин на Ринку»")))
    hand.see(role("heading", "Накладні"))
    hand.tap(role("button", starts(ELSEWHERE)))
    hand.see(role("heading", ELSEWHERE))
    kw.pause()
    actions(hand, supplier)


def into_second(hand: Hand) -> str:
    """The app opened again, SECOND's door tapped whatever its state says:
    the doors as shown."""
    hand.open()
    door = role("button", starts("Магазин у ТЦ"))
    for _ in range(40):
        if kw.count(hand, door):
            break
        time.sleep(0.5)
    doors = plain(kw.words(hand))[:500]
    if kw.count(hand, door):
        hand.tap(door, ["first"])
    time.sleep(2)
    return doors


def invoice_of(owner: Phone, main_id: str, invoice: str, *, trading: str | None = None) -> dict:
    """The invoice as the server lists it: among MAIN's «elsewhere» while
    its store does not trade, in its own store's list once it trades
    again (`trading`, its id; the third run's)."""
    path = (f"/api/v1/supplier-invoices?store_id={trading}&limit=50" if trading
            else f"/api/v1/supplier-invoices?store_id={main_id}&elsewhere=true&limit=50")
    return next((i for i in owner.get(path)["items"] if i["id"] == invoice), {})


def kept_at(hand: Hand, store_id: str) -> bool:
    """An invoice's operation kept under that store's key: the journal is
    one per store whose door is open (`workspace/journals/suppliers.tsx`),
    so a write-off kept at MAIN's door and a set-off at SECOND's are kept
    apart (the third run's)."""
    return any(k.startswith("birka:supplier-invoice-pending:") and k.endswith(f":{store_id}")
               for k in hand.storage())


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
    log.write(f"# Rehearsal: a set-off and a write-off kept on the owner's phone for a store that does not trade\n\n"
              f"One server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, "
              f"Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets. The phones: headless Chromium pages "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its "
              "own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: SECOND's return and two invoices -------------------------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; SECOND returns a coat to «{SET_OFF_AT}» and owes "
                  f"«{SET_OFF_AT}» and «{WRITE_OFF_AT}» an invoice each")
        kr.install_at(log, server, srv, owner_pc, new)
        kr.seed(server)
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {LINA_TG} --store SECOND --role MANAGER --name \"Ліна\"",
                  title="Install step 7 again: Ліна, a manager of SECOND")
        owner, lina = Phone(OWNER_TG, "Власниця"), Phone(LINA_TG, "Ліна")
        stores = {s["code"]: s["id"] for s in owner.get("/api/v1/me")["stores"]}
        main_id, second_id = stores["MAIN"], stores["SECOND"]
        child = server.psql("SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';",
                            title="The second store's own warehouse")
        coat = owner.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        variant, size = coat["product_variant_id"], {s["code"]: s["size_id"] for s in coat["sizes"]}["52"]
        suppliers = {name: owner.ok("POST", "/api/v1/suppliers", {"store_id": second_id, "name": name,
                                                                   "phone": phone}, expect=201)["id"]
                     for name, phone in ((SET_OFF_AT, "0671234569"), (WRITE_OFF_AT, "0671234568"))}
        lina.ok("POST", "/api/v1/inventory/receipts", {
            "store_id": second_id, "location_id": child, "command_id": str(uuid.uuid4()), "notes": None,
            "lines": [{"product_variant_id": variant, "size_id": size, "quantity": 1, "acquisition_type": "PURCHASE",
                       "unit_cost": None}]}, key=True, expect=201)
        lina.ok("POST", "/api/v1/supplier-returns", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "location_id": child,
            "supplier_id": suppliers[SET_OFF_AT], "lines": [{"product_variant_id": variant, "size_id": size,
                                                             "quantity": 1}], "note": "брак шва"}, key=True, expect=201)
        invoices = {name: owner.ok("POST", "/api/v1/supplier-invoices", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "supplier_id": suppliers[name], "amount": amount,
            "paid_now": "0.00", "note": note}, expect=201)["id"]
            for name, amount, note in ((SET_OFF_AT, "3000.00", "накладна № 1"), (WRITE_OFF_AT, "2000.00",
                                                                                 "накладна № 2"))}
        log.check(running(server)[0] == new and len(invoices) == 2,
                  f"the API runs `{new}`; SECOND received a coat into its own warehouse and returned it to "
                  f"«{SET_OFF_AT}»; it owes «{SET_OFF_AT}» 3 000 and «{WRITE_OFF_AT}» 2 000")

        phones = Phones(log)
        for key in ("owner", "owner-laptop"):
            phones.do("new", phone=key, tg=OWNER_TG, name="Власниця", version=None)
            hands[key] = Hand(phones, key)
        her = hands["owner"]

        # --- part 2 (N1): the set-off kept, then the archive -----------------------------------------------------
        log.write(f"\n# Part 2 (N1). The owner's set-off on SECOND's invoice to «{SET_OFF_AT}», kept; SECOND archived")
        kw.opened(her, SECOND_DOOR)
        to_second(her, SET_OFF_AT)
        her.tap(role("button", "Зарахувати повернення"))
        sheet = kw.sheet(her, "Зарахувати повернення")
        her.tap(sheet, role("radiogroup", "Повернення"), role("radio"), ["first"])
        her.type_in("1000.00", sheet, label("Скільки зарахував постачальник, грн"))
        her.offline(on=True)
        her.tap(sheet, role("button", starts("Зарахувати 1")))
        held = kr.keeping(her, "set-off") and kr.shown_kept(her, "set-off")
        archived = owner.call("POST", f"/api/v1/stores/{second_id}/state", {
            "command_id": str(uuid.uuid4()), "state": "ARCHIVED", "reason": "Закрили магазин у ТЦ"})
        log.write(f"\nKept: {held}, {kw.keeps(her)}. The archive: {archived.status_code} "
                  f"{archived.json().get('state') if archived.status_code == 200 else archived.text[:300]}")
        sent, told, kept_now = kr.back_on(her, "Власниця", "set-off", log)
        words_now = plain(kw.words(her))
        log.write(f"\nThe owner's page: `{words_now[:900]}`")
        checks = kr.pressed(her, "set-off", 2)
        log.write(f"\n«{kr.CHECKS['set-off']}» pressed twice more: {checks}")
        doors = into_second(her)
        shown = kr.shown_kept(her, "set-off", timeout=10000)
        reopened_kept = kr.keeping(her, "set-off") and shown
        first = invoice_of(owner, main_id, invoices[SET_OFF_AT])
        log.write(f"\nThe app opened again, its doors: `{doors}`. SECOND's door tapped: the stub shown {shown}; it "
                  f"keeps {kw.keeps(her)}; it says {kw.said(her)[:6]}. "
                  f"«{SET_OFF_AT}»'s invoice as the server has it: {first.get('status')}, owed {first.get('owed')}, "
                  f"entries {[e.get('kind') for e in first.get('entries', [])]}")
        log.check(held and archived.status_code == 200
                  and sum(1 for c in sent if "/set-offs" in c and c.endswith(" 403")) == 1
                  and ARCHIVED_WORDS in words_now and all(any("/set-offs" in c for c in s) for s, _ in checks)
                  and reopened_kept and Decimal(str(first.get("owed"))) == 3000 and not first.get("entries"),
                  f"kept while SECOND traded; SECOND archived; back on the network it sends nothing by itself, and at "
                  f"its button it is refused (403) in the archive's words «{ARCHIVED_WORDS}»; each press asks again; "
                  "the phone holds it, its stub shown at SECOND's door, also opened again; nothing recorded, the "
                  "invoice owes 3 000")

        # --- part 3 (N2): the write-off kept on «Накладні магазинів, що не працюють» --------------------------------
        log.write(f"\n# Part 3 (N2). The owner's write-off of SECOND's invoice to «{WRITE_OFF_AT}», kept, from "
                  f"«{ELSEWHERE}»")
        where, blocked = her, ""
        try:
            kw.opened(her, kw.MAIN_DOOR)
            to_elsewhere(her, WRITE_OFF_AT)
            offered = plain(her.phones.do("text", phone=her.phone, loc=[role("dialog")]))
            log.write(f"\nOn the phone that holds the set-off, the actions offered: `{offered[:500]}`")
            her.tap(role("button", "Списати залишок"))
            sheet = kw.sheet(her, starts("Списати залишок"))
            her.type_in(WHY, sheet, label("Чому списуємо"))
            her.offline(on=True)
            her.tap(sheet, role("button", starts("Так, списати")))
            if not (kr.keeping(her, "write-off") or kr.shown_kept(her, "write-off", timeout=8000)):
                raise RuntimeError("the write-off was not kept beside the held set-off")
        except Exception as error:  # noqa: BLE001
            blocked = f"{error!r}"[:300]
            her.offline(on=False)
            log.write(f"\nOn the phone that holds the set-off the write-off could not be kept: {blocked}; it says "
                      f"{kw.said(her)[:6]}. Made on the owner's second phone.")
            where = hands["owner-laptop"]
            kw.opened(where, kw.MAIN_DOOR)
            to_elsewhere(where, WRITE_OFF_AT)
            where.tap(role("button", "Списати залишок"))
            sheet = kw.sheet(where, starts("Списати залишок"))
            where.type_in(WHY, sheet, label("Чому списуємо"))
            where.offline(on=True)
            where.tap(sheet, role("button", starts("Так, списати")))
        kept_w = kr.keeping(where, "write-off") and kr.shown_kept(where, "write-off")
        sent_w, told_w, kept_after = kr.back_on(where, "Власниця", "write-off", log)
        second = invoice_of(owner, main_id, invoices[WRITE_OFF_AT])
        entry = next((e for e in second.get("entries", []) if e["kind"] == "WRITE_OFF"), {})
        log.write(f"\n«{WRITE_OFF_AT}»'s invoice as the server has it: {second.get('status')}, owed "
                  f"{second.get('owed')}, its write-off's note «{entry.get('note')}»")
        set_off_still = kept_at(her, second_id)
        log.write(f"\nAfter it, kept under MAIN's key: {kept_at(where, main_id)}; the set-off still kept under "
                  f"SECOND's: {set_off_still}")
        log.check(kept_w and sum(1 for c in sent_w if "/write-off" in c and c.endswith(" 200")) == 1
                  and not kept_at(where, main_id) and set_off_still and second.get("status") == "WRITTEN_OFF"
                  and Decimal(str(second.get("owed"))) == 0 and entry.get("note") == WHY,
                  f"kept on «{ELSEWHERE}» ({'beside the held set-off' if not blocked else 'on her second phone'}), "
                  "sent nothing by itself, and at its button written off once; nothing owed; the phone keeps nothing "
                  f"of it, the set-off still kept; it says {told_w[:3]}")

        # --- part 4: SECOND opened to trade again; the held set-off at its button ------------------------------------
        log.write("\n# Part 4. SECOND opened to trade again; the held set-off at its button")
        her.offline(on=False)
        opened_again = owner.call("POST", f"/api/v1/stores/{second_id}/state", {
            "command_id": str(uuid.uuid4()), "state": "ACTIVE", "reason": "Відкрили знову"})
        log.write(f"\nSECOND opened again: {opened_again.status_code} "
                  f"{opened_again.json().get('state') if opened_again.status_code == 200 else opened_again.text[:300]}")
        kw.opened(her, SECOND_DOOR)
        last = kr.pressed(her, "set-off", 1)
        time.sleep(2)
        first = invoice_of(owner, main_id, invoices[SET_OFF_AT], trading=second_id)
        log.write(f"\nPressed: {last}; it keeps {kw.keeps(her)}. «{SET_OFF_AT}»'s invoice: {first.get('status')}, "
                  f"owed {first.get('owed')}, entries {[e.get('kind') for e in first.get('entries', [])]}")
        log.check(opened_again.status_code == 200 and last and any("/set-offs" in c and c.endswith((" 200", " 201"))
                                                                   for c in last[0][0])
                  and "supplier-invoice-pending" not in kw.keeps(her)
                  and Decimal(str(first.get("owed"))) == 2000,
                  "with SECOND trading again the held set-off lands at its button, once: the invoice owes 2 000; "
                  "the phone keeps nothing")
        log.write(f"\nThe pages' console errors: {({k: h.errors() for k, h in hands.items()})}")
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

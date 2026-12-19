"""An archived store on phones: two pieces earlier runs did through the API
alone (the sweep of 2026-12-19, its item 7):

D2. **The archived store's open stocktake finished by the other store's
    manager, on her page** (archive-mid-work, 2026-12-10, case E, through
    the API). Ліна, a manager of SECOND, starts a stocktake of the shared
    warehouse through SECOND and counts Марсель 48, 4 as on hand; the owner
    archives SECOND. On her page Лариса, a manager of MAIN alone, opens «Ще»
    › «Інвентаризація»: is Ліна's stocktake offered («Продовжити»)? She
    counts Марсель 50, 3 against 4, and finishes it.
D1. **The owner's write-off of the archived store's invoice, on her page**
    (archived-store-cancel-write-off, 2026-12-12, case J, through the API).
    SECOND owes «Сусідня крамниця» 3 000 of an invoice of 4 000 (1 000 paid
    at SECOND before the archive). Through MAIN, on «Гроші» › «Накладні
    магазинів, що не працюють», Лариса's card should offer no write-off
    (the network's owner writes off for a store that does not trade, owner
    decision 2026-10-01); the owner's should, and she writes off the 3 000
    saying why. On the way, MAIN's «Постачальникам», which no run had
    opened with a store archived (archived-store-pages, 2026-12-12), is read
    as it is.

A payment on that invoice cancelled through MAIN stays as the API ran it
on 2026-12-12: not this pair.

One server at main. Compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The phones are headless
Chromium pages, a Pixel 7's screen in Kyiv's time, each with its own
storage, opened without a Telegram version. Test secrets are made for the
run and kept out of the log. This project's images are removed at the end;
the build cache stays.

Usage: rehearse_archived_store_phones.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The archived store's pages of 2026-12-12, and through it the 2026-12-07
# kept-work script: the project, install, people and phones.
asp = _load("archived_store_pages", HERE.parent / "2026-12-12-archived-store-pages/rehearse_archived_store_pages.py")
ksc, kr, kw, pages = asp.ksc, asp.kr, asp.kw, asp.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, LARYSA_TG, TETIANA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.LARYSA_TG, kr.TETIANA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-archived-store-phones-1219"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = asp.WORK = WORK
LINA_TG, SECOND, MAIN, PLATE, body = asp.LINA_TG, asp.SECOND, asp.MAIN, asp.PLATE, asp.body
SHARED, MARCEL = kr.SHARED, "Марсель чорний чорний"
LENDER = "Сусідня крамниця"
FORGIVEN = "Сусідня крамниця простила решту"


def plain(value: str) -> str:
    return " ".join(value.replace(chr(0xA0), " ").replace(chr(0x202F), " ").split())


def to_stocktake(hand: Hand) -> str:
    """«Ще» › «Інвентаризація», the shared warehouse: its words."""
    kw.more_row(hand, "Інвентаризація")
    hand.see(role("heading", "Інвентаризація"))
    for _ in range(20):
        if kw.count(hand, role("group", "Склад")) or kw.count(hand, css(".stocktaking-place")):
            break
        time.sleep(0.5)
    if kw.count(hand, role("group", "Склад")):
        hand.tap(role("group", "Склад"), role("button", SHARED))
    time.sleep(2)
    kw.pause()
    return plain(kw.words(hand))


def to_elsewhere_invoice(hand: Hand) -> tuple[str, bool, str]:
    """«Гроші» › «Ви винні постачальникам» › «Накладні магазину …» ›
    «Накладні магазинів, що не працюють»; SECOND's invoice opened (as
    Лариса's on 2026-12-12): the list, whether its plate shows, its card."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("article", "Ви винні постачальникам"), role("button", starts("Накладні магазину")))
    hand.see(role("heading", "Накладні"))
    hand.tap(role("button", starts("Накладні магазинів, що не працюють")))
    hand.see(role("heading", "Накладні магазинів, що не працюють"))
    hand.see(role("list", "Накладні"), role("article"), ["filter", {"hasText": LENDER}])
    listed = body(hand, role("main"))
    kw.pause()
    plate = False
    for _ in range(3):
        hand.tap(role("list", "Накладні"), role("article"), ["filter", {"hasText": LENDER}], css(".order-row"),
                 ["first"])
        plate = hand.see(css(".banner-blocked"), text(PLATE), timeout=6000)
        if plate:
            break
    time.sleep(1)
    return listed, plate, body(hand, role("main"))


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
    log.write(f"# Rehearsal: an archived store on phones — its open stocktake finished by the other store's manager, "
              f"its invoice written off by the owner\n\nOne server at main, `{new}`; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; "
              "test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The "
              f"phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen "
              "in Kyiv's time, each with its own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: through the API -------------------------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; Ліна, SECOND's manager; the shared warehouse's Марсель; "
                  f"SECOND's invoice to «{LENDER}», 1 000 paid; Ліна's stocktake of the shared warehouse; SECOND "
                  "archived")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {LINA_TG} --store SECOND --role MANAGER --name \"Ліна\"",
                  title="Install step 7 again: Ліна, a manager of SECOND")
        owner, lina, tetiana = Phone(OWNER_TG, "Власниця"), Phone(LINA_TG, "Ліна"), Phone(TETIANA_TG, "Тетяна")
        stores = {s["code"]: s["id"] for s in owner.get("/api/v1/me")["stores"]}
        main_id, second_id = stores["MAIN"], stores["SECOND"]
        shared = kr.Shop(owner).warehouse
        child = server.psql("SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';",
                            title="The second store's own warehouse")
        marcel = lina.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m, sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        stocked = owner.call("POST", "/api/v1/inventory/receipts", {
            "store_id": main_id, "location_id": shared, "command_id": str(uuid.uuid4()), "notes": None,
            "lines": [{"product_variant_id": m, "size_id": sizes[s], "quantity": 4, "acquisition_type": "PURCHASE",
                       "unit_cost": None} for s in ("48", "50")]}, key=True)
        lender = owner.ok("POST", "/api/v1/suppliers", {"store_id": second_id, "name": LENDER,
                                                        "phone": "0671234569"}, expect=201)["id"]
        borrowed = lina.call("POST", "/api/v1/inventory/receipts", {
            "store_id": second_id, "location_id": child, "command_id": str(uuid.uuid4()), "supplier_id": lender,
            "notes": None, "lines": [{"product_variant_id": m, "size_id": sizes["52"], "quantity": 2,
                                      "acquisition_type": "BORROWED", "unit_cost": "2000.00"}]}, key=True)
        sold = [tetiana.call("POST", "/api/v1/sales", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "payment_method": "CASH",
            "lines": [{"product_variant_id": m, "size_id": sizes["52"], "source_location_id": child, "quantity": 1,
                       "unit_price": "2600.00"}]}, key=True) for _ in range(2)]
        lent = next((l for l in owner.get(f"/api/v1/borrowed?store_id={second_id}")["items"]
                     if l["acquisition_type"] == "BORROWED"), None)
        marked = lina.call("POST", "/api/v1/supplier-invoices/sold", {
            "command_id": str(uuid.uuid4()), "store_id": second_id,
            "stock_lot_id": lent and lent["stock_lot_id"], "quantity": 2})
        invoice = marked.json().get("id") if marked.status_code == 201 else None
        paid = lina.call("POST", f"/api/v1/supplier-invoices/{invoice}/payments",
                         {"command_id": str(uuid.uuid4()), "amount": "1000.00"})
        begun = lina.call("POST", "/api/v1/stocktakes", {"store_id": second_id, "location_id": shared})
        stocktake = begun.json().get("id") if begun.status_code == 201 else None
        counted = lina.call("POST", f"/api/v1/stocktakes/{stocktake}/counts", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "product_variant_id": m, "size_id": sizes["48"],
            "counted_quantity": 4, "expected_quantity": 4}, key=True)
        archived = owner.call("POST", f"/api/v1/stores/{second_id}/state", {
            "command_id": str(uuid.uuid4()), "state": "ARCHIVED", "reason": "Закрили магазин у ТЦ"})
        log.write(f"\nAnswers: the shared warehouse's Марсель {stocked.status_code}; borrowed {borrowed.status_code}; "
                  f"sold {[s.status_code for s in sold]}; marked sold {marked.status_code}; 1 000 paid at SECOND "
                  f"{paid.status_code}; the stocktake {begun.status_code}, its count {counted.status_code}; the archive "
                  f"{archived.status_code} {archived.json().get('state')}")
        log.check(stocked.status_code == 201 and borrowed.status_code == 201 and [s.status_code for s in sold] ==
                  [201, 201] and invoice is not None and paid.status_code == 201
                  and Decimal(paid.json()["owed"]) == 3000 and begun.status_code == 201
                  and counted.status_code == 201 and archived.status_code == 200
                  and archived.json().get("state") == "ARCHIVED",
                  f"Марсель 48 and 50, four of each, in «{SHARED}»; two Марсель 52 «Позичено» from «{LENDER}» into "
                  f"SECOND's own warehouse, sold by Тетяна and marked sold by Ліна: an invoice of 4 000, 1 000 paid at "
                  "SECOND, 3 000 owed; Ліна begins a stocktake of the shared warehouse through SECOND and counts "
                  "Марсель 48, 4 as on hand; the owner archives SECOND")

        phones = Phones(log)
        for key, tg, name in (("larysa", LARYSA_TG, "Лариса"), ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        larysa, her = hands["larysa"], hands["owner"]

        # --- D2: Лариса continues and finishes the stocktake --------------------------------------------
        log.write("\n# D2. Лариса, MAIN's manager, on her page: «Ще» › «Інвентаризація»; Ліна's stocktake continued; "
                  "Марсель 50, 3 against 4; finished")
        kw.opened(larysa)
        offered = to_stocktake(larysa)
        log.write(f"\nЛариса's «Інвентаризація»: `{offered[:900]}`")
        go_on = kw.count(larysa, role("button", "Продовжити")) > 0
        if go_on:
            larysa.tap(role("button", "Продовжити"))
        joined = larysa.see(role("heading", starts("Інвентаризація · «")), timeout=10000)
        log.write(f"\nThe stocktake on her page: `{plain(kw.words(larysa))[:900]}`")
        log.check(go_on and joined, "Ліна's stocktake, begun through the archived store, offered to Лариса "
                                    "(«Продовжити») and opened")
        larysa.calls()
        kw.count_at(larysa, MARCEL, "50", 3)
        time.sleep(3)
        larysa.tap(role("button", "Завершити"))
        finish = kw.sheet(larysa, starts("Завершити інвентаризацію складу"))
        asked = plain(larysa.phones.do("text", phone=larysa.phone, loc=[finish]))
        larysa.tap(finish, role("button", "Так, завершити"))
        larysa.see(role("region", "Інвентаризацію завершено"))
        kw.pause()
        result = plain(kw.words(larysa))
        posted = kw.posts(larysa.calls())
        log.write(f"\nIt sent {posted}\n\nAsked before finishing: `{asked[:600]}`\n\nThe result: `{result[:1200]}`")
        recorded = server.psql(
            "SELECT s.code || ' / ' || us.display_name || ' / ' || uf.display_name || ' / ' || st.counted_positions "
            "|| ' counted, ' || st.unchecked_positions || ' unchecked, ' || st.shortage_units || ' short in ' || "
            "st.shortage_positions || ', ' || st.surplus_units || ' over' FROM stocktake st "
            "JOIN store s ON s.id = st.store_id JOIN app_user us ON us.id = st.started_by_user_id "
            "JOIN app_user uf ON uf.id = st.finished_by_user_id;",
            title="The stocktake: its store, begun by, finished by, its frozen sums")
        counts = server.psql(
            "SELECT string_agg(u.display_name || ' ' || c.counted_quantity, ', ' ORDER BY c.created_at) "
            "FROM stocktake_count c JOIN app_user u ON u.id = c.counted_by_user_id;", title="Its counts, by whom")
        told = server.psql("SELECT count(*) FROM stocktake_message;", title="What the owner is to be told of it")
        options = owner.get(f"/api/v1/catalog/stock-options?store_id={main_id}&location_id={shared}&limit=100")
        held = {s: next((i["quantity"] for i in options["items"]
                         if i["product_variant_id"] == m and i["size_id"] == sizes[s]), 0) for s in ("48", "50")}
        log.write(f"\nThe stocktake: `{recorded}`; its counts: `{counts}`; messages queued: {told}; on hand now: {held}")
        log.check(sum(1 for c in posted if "/counts" in c and c.endswith(" 201")) == 1
                  and sum(1 for c in posted if c.endswith("/finish 200")) == 1 and "Інвентаризацію завершено" in result
                  and recorded.endswith("/ Ліна / Лариса / 2 counted, 0 unchecked, 1 short in 1, 0 over")
                  and counts == "Ліна 4, Лариса 3" and told == "1" and held == {"48": 4, "50": 3},
                  "Лариса's count recorded once and the stocktake finished on her page: begun by Ліна, finished by "
                  "Лариса, two positions counted, one short by one; Марсель 50 on hand 3; the owner's message queued")

        # --- D1: the invoice: Лариса's card, MAIN's «Постачальникам», the owner's write-off -----------------
        log.write("\n# D1. SECOND's invoice through MAIN: Лариса's card; the owner reads MAIN's «Постачальникам», then "
                  "writes off the 3 000 on her page")
        kw.opened(larysa)
        listed, plate, card = to_elsewhere_invoice(larysa)
        actions = kw.count(larysa, role("button", "Дії з накладною"))
        log.write(f"\nЛариса's list: `{listed[:500]}`\n\nHer card: `{card[:900]}`; «Дії з накладною» buttons: {actions}")
        log.check(LENDER in listed and plate and actions == 0 and "Списати" not in card,
                  f"on Лариса's page SECOND's invoice is listed through MAIN with its plate, «{PLATE}», and offers "
                  "nothing to write it off")
        kw.opened(her, kw.MAIN_DOOR)
        kw.more_row(her, "Постачальникам")
        her.see(role("heading", "Постачальникам"))
        time.sleep(2)
        kw.pause()
        log.write(f"\nMAIN's «Постачальникам», on the owner's page, SECOND archived: `{plain(kw.words(her))[:1500]}`")
        kw.opened(her, kw.MAIN_DOOR)
        listed, plate, card = to_elsewhere_invoice(her)
        log.write(f"\nThe owner's card: `{card[:900]}`")
        her.tap(role("button", "Дії з накладною"))
        menu = kw.sheet(her, None)
        offered = plain(her.phones.do("text", phone=her.phone, loc=[menu]))
        her.calls()
        her.tap(role("button", "Списати залишок"))
        sheet = kw.sheet(her, starts("Списати залишок"))
        asked = plain(her.phones.do("text", phone=her.phone, loc=[sheet]))
        her.type_in(FORGIVEN, sheet, label("Чому списуємо"))
        her.tap(sheet, role("button", starts("Так, списати")))
        time.sleep(3)
        kw.pause()
        after = body(her, role("main"))
        posted = kw.posts(her.calls())
        now = next((i for i in owner.get(f"/api/v1/supplier-invoices?store_id={main_id}&elsewhere=true&limit=50")
                    ["items"] if i["id"] == invoice), {})
        entry = next((e for e in now.get("entries", []) if e["kind"] == "WRITE_OFF"), {})
        summary = owner.call("GET", f"/api/v1/supplier-invoices/summary?store_id={second_id}")
        log.write(f"\nThe actions offered her: `{offered[:400]}`\n\nThe sheet: `{asked[:600]}`\n\nIt sent {posted}; "
                  f"then: `{plain(after)[:900]}`\n\nThe invoice, as the server has it: {now.get('status')}, owed "
                  f"{now.get('owed')}, written off {now.get('written_off')}, its entry's note «{entry.get('note')}», "
                  f"by {entry.get('by')}; what SECOND owes its suppliers: {summary.status_code} "
                  f"{summary.json().get('owed') if summary.status_code == 200 else summary.text[:200]}")
        log.check(plate and "Списати залишок" in offered
                  and sum(1 for c in posted if "/write-off" in c and c.endswith(" 200")) == 1
                  and now.get("status") == "WRITTEN_OFF" and Decimal(str(now.get("owed"))) == 0
                  and Decimal(str(now.get("written_off"))) == 3000 and entry.get("note") == FORGIVEN
                  and summary.status_code == 200 and Decimal(str(summary.json().get("owed"))) == 0,
                  f"on the owner's page, through MAIN: SECOND's invoice offers «Списати залишок»; she writes off the "
                  f"3 000 saying «{FORGIVEN}»: sent once, written off, nothing owed; SECOND owes its suppliers nothing")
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

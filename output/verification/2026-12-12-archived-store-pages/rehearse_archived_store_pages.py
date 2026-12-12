"""An archived store's money on phones: the pages the run of 2026-12-11 read
only through the API (archived-store-money-rehearsal-2026-12-11-report.md,
«Not rehearsed»), as a pair:

L. **The owner archives SECOND on her phone.** SECOND owes «Сусідня
   крамниця» 4 000 on an invoice, and a jacket taken «Під реалізацію» from
   «Ательє на Подолі» is sold and not marked sold. On «Ще» › «Магазини» she
   opens SECOND and closes it in the archive. What the sheet says before she
   does, what the door says after, and what SECOND's «Ще» and «Гроші» offer
   her once it is archived are recorded as they are.
K. **Лариса pays SECOND's invoice on her phone.** A manager of MAIN: «Гроші»
   › «Накладні магазину «Магазин на Ринку»» › «Накладні магазинів, що не
   працюють», SECOND's invoice with its plate, «Сплатити», 1 500 on the
   keypad. The server should record it paid through MAIN, 2 500 still owed.

One server at main, used through the API for the goods (as the phones send
them) and through the pages for the pair. Compose project
`birka-kept-check`, Caddy on this Mac's loopback (58280/58643), the phones'
server on 58992. The phones are headless Chromium pages, a Pixel 7's screen
in Kyiv's time, each with its own storage, opened without a Telegram
version. Test secrets are made for the run and kept out of the log. This
project's images are removed at the end; the build cache stays.

Usage: rehearse_archived_store_pages.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The 2026-12-07 kept-work script, through the 2026-12-10 pair: its project
# (`birka-kept-check`), install, people and phones.
ksc = _load("kept_stale_cancel", HERE.parent / "2026-12-10-kept-stale-cancel/rehearse_kept_stale_cancel.py")
kr = ksc.kr
kw, pages = kr.kw, kr.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone = kr.Log, kr.Server, kr.Phone
REPO, DOCKER_BIN, OWNER_TG, LARYSA_TG, TETIANA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.LARYSA_TG, kr.TETIANA_TG
Phones, Hand, role, label, text, css, starts = kr.Phones, kr.Hand, kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-archived-store-pages-1212"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = WORK
LINA_TG = 700_000_405   # the second store's manager of the 2026-12-03 rehearsals
SECOND, MAIN = kw.SECOND_NAME, "Магазин на Ринку"
PLATE = f"Накладна магазину «{SECOND}» (закрито). Сплачуєте ви, борг — за «{SECOND}»."


def body(hand: Hand, *loc: list) -> str:
    return " ".join(hand.phones.do("text", phone=hand.phone, loc=list(loc) or [css("body")]).split())


def owed_now(owner: Phone, invoice: str, main_id: str) -> dict:
    items = owner.get(f"/api/v1/supplier-invoices?store_id={main_id}&elsewhere=true&limit=50")["items"]
    return next(i for i in items if i["id"] == invoice)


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
    log.write(f"# Rehearsal: an archived store's money on phones — archived on the owner's, paid on Лариса's\n\n"
              f"One server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way "
              "out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, "
              f"on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, "
              "opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's borrowed and consigned goods ------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; SECOND's borrowed goods sold and marked sold, a jacket "
                  "under consignment sold and not marked")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {LINA_TG} --store SECOND --role MANAGER --name \"Ліна\"",
                  title="Install step 7 again: Ліна, a manager of SECOND")
        owner, lina, tetiana = Phone(OWNER_TG, "Власниця"), Phone(LINA_TG, "Ліна"), Phone(TETIANA_TG, "Тетяна")
        stores = {s["code"]: s["id"] for s in owner.get("/api/v1/me")["stores"]}
        main_id, second_id = stores["MAIN"], stores["SECOND"]
        child = server.psql("SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';",
                            title="The second store's own warehouse")
        marcel = lina.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m, sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        lender = owner.ok("POST", "/api/v1/suppliers", {"store_id": second_id, "name": "Сусідня крамниця",
                                                        "phone": "0671234569"}, expect=201)["id"]
        maker = owner.ok("POST", "/api/v1/suppliers", {"store_id": second_id, "name": "Ательє на Подолі",
                                                       "phone": "0671234570"}, expect=201)["id"]

        def receipt(size: str, n: int, kind: str, cost: str, supplier: str) -> dict:
            return {"store_id": second_id, "location_id": child, "command_id": str(uuid.uuid4()),
                    "supplier_id": supplier, "notes": None,
                    "lines": [{"product_variant_id": m, "size_id": sizes[size], "quantity": n,
                               "acquisition_type": kind, "unit_cost": cost}]}

        def sale(size: str, price: str) -> dict:
            return {"store_id": second_id, "command_id": str(uuid.uuid4()), "payment_method": "CASH",
                    "lines": [{"product_variant_id": m, "size_id": sizes[size], "source_location_id": child,
                               "quantity": 1, "unit_price": price}]}

        got = [lina.call("POST", "/api/v1/inventory/receipts", b, key=True)
               for b in (receipt("52", 2, "BORROWED", "2000.00", lender), receipt("50", 1, "CONSIGNMENT", "1800.00", maker))]
        sold = [tetiana.call("POST", "/api/v1/sales", sale(s, p), key=True)
                for s, p in (("52", "2600.00"), ("52", "2600.00"), ("50", "2400.00"))]
        lent = next((l for l in owner.get(f"/api/v1/borrowed?store_id={second_id}")["items"]
                     if l["acquisition_type"] == "BORROWED"), None)
        marked = lina.call("POST", "/api/v1/supplier-invoices/sold", {
            "command_id": str(uuid.uuid4()), "store_id": second_id,
            "stock_lot_id": lent and lent["stock_lot_id"], "quantity": 2})
        invoice = marked.json().get("id") if marked.status_code == 201 else None
        log.check([g.status_code for g in got] == [201, 201] and [s.status_code for s in sold] == [201] * 3
                  and invoice is not None and Decimal(marked.json()["owed"]) == 4000,
                  "Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, and one Марсель 50 «Під "
                  "реалізацію» from «Ательє на Подолі», 1 800, into SECOND's own warehouse; Тетяна sells all three; "
                  "Ліна marks the two borrowed sold: an invoice of 4 000 owed; the consigned one nobody marks")

        phones = Phones(log)
        for key, tg, name in (("owner", OWNER_TG, "Власниця"), ("larysa", LARYSA_TG, "Лариса")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        her, larysa = hands["owner"], hands["larysa"]

        # --- case L: the owner archives SECOND on her phone ----------------------
        log.write("\n# Case L. The owner archives SECOND on her phone, «Ще» › «Магазини»")
        kw.opened(her, kw.MAIN_DOOR)
        kw.more_row(her, "Магазини")
        her.see(role("heading", "Магазини"))
        her.tap(role("button", starts(f"Магазин {SECOND}")))
        store_card = role("article", f"Магазин {SECOND}")
        her.see(store_card, role("heading", SECOND))
        kw.pause()
        her.tap(store_card, role("button", "Закрити в архів"))
        asked = kw.sheet(her, f"Закрити «{SECOND}» в архів?")
        sheet_words = body(her, asked)
        log.write(f"\nThe sheet, before she closes it: `{sheet_words}`")
        her.type_in("Закрили магазин у ТЦ", asked, label(starts("Причина")))
        her.tap(asked, role("button", f"Так, закрити в архів «{SECOND}»"))
        recorded = her.see(store_card, text(f"«{SECOND}»: в архіві."))
        state_now = next(s["state"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "SECOND")
        log.write(f"\nIts card after: `{body(her, store_card)[:600]}`\n\nSECOND, as the server has it: {state_now}")
        # The door again, as the app opens: the owner has two stores.
        her.open()
        her.see(role("button", starts(SECOND)))
        door = kw.words(her)
        log.write(f"\nThe door: `{door[:600]}`")
        her.tap(role("button", starts(SECOND)))
        her.see(role("navigation", "Розділи"))
        sections = body(her, role("navigation", "Розділи"))
        money = ""
        try:
            if kw.count(her, role("navigation", "Розділи"), role("button", "Гроші")):
                her.tap(role("navigation", "Розділи"), role("button", "Гроші"))
                her.see(role("heading", "Гроші"))
                time.sleep(2)
                money = kw.words(her)
                log.write(f"\nAt SECOND, archived, «Гроші»: `{money[:2400]}`")
        except RuntimeError as error:
            log.write(f"\nAt SECOND, archived, «Гроші» not read: {error!r}")
        kw.pause()
        if not kw.count(her, role("heading", "Ще")):
            her.tap(role("navigation", "Розділи"), role("button", starts("Ще")))
        her.see(role("navigation", "Ще"))
        rows = body(her, role("navigation", "Ще"))
        log.write(f"\nAt SECOND, archived: «Розділи» `{sections}`; «Ще» `{rows}`")
        log.check(recorded and state_now == "ARCHIVED" and "Закрити можна лише порожній магазин" in sheet_words
                  and "в архіві з" in door.lower()
                  and "Позичене" not in rows and "Накладні" not in rows,
                  "case L: archived on her phone — the sheet asks only for an empty store (own warehouses, «Брак», "
                  "open orders) and says customers' debts move to any trading store; the door says SECOND is in the "
                  "archive since today; inside it her «Ще» offers neither «Позичене й під реалізацію» nor «Накладні»")

        # --- case K: Лариса pays SECOND's invoice on her phone ---------------------
        log.write("\n# Case K. Лариса pays 1 500 of SECOND's invoice on her phone, through MAIN")
        kw.opened(larysa)
        larysa.tap(role("navigation", "Розділи"), role("button", "Гроші"))
        larysa.tap(role("article", "Ви винні постачальникам"), role("button", starts("Накладні магазину")))
        larysa.see(role("heading", "Накладні"))
        larysa.tap(role("button", starts("Накладні магазинів, що не працюють")))
        larysa.see(role("heading", "Накладні магазинів, що не працюють"))
        # Read once its tags are drawn, not while «Завантажуємо накладні…».
        larysa.see(role("list", "Накладні"), role("article"), ["filter", {"hasText": "Сусідня крамниця"}])
        listed = body(larysa, role("main"))
        log.write(f"\nThe invoices MAIN pays for stores that do not trade: `{listed[:600]}`")
        kw.pause()
        # A tag's row opens its card; a row tapped within 0.7 s of its list
        # drawn is let go, so it is tapped again until the plate shows.
        plate = False
        for _ in range(3):
            larysa.tap(role("list", "Накладні"), role("article"), ["filter", {"hasText": "Сусідня крамниця"}],
                       css(".order-row"), ["first"])
            plate = larysa.see(css(".banner-blocked"), text(PLATE), timeout=6000)
            if plate:
                break
        log.write(f"\nIts card: `{body(larysa, role('main'))[:700]}`")
        larysa.tap(css(".order-dock"), role("button", "Сплатити"))
        for key in "1500":
            larysa.tap(css(".keypad"), role("button", key))
        larysa.tap(role("group", "Оплата"), role("button", starts("Сплатити")))
        paid = larysa.see(css(".invoice-result"), text("Залишок 2 500,00 грн."))
        result = body(larysa, css(".invoice-result")) if paid else body(larysa, role("main"))[:700]
        now = owed_now(owner, invoice, main_id)
        payments = [(e["amount"], e["paid_at"], e["by"]) for e in now["entries"] if e["kind"] == "PAYMENT"]
        log.write(f"\nThe result: `{result}`\n\nThe invoice, as the server has it: {now['status']}, owed "
                  f"{now['owed']}; payments {payments}")
        log.check("Сусідня крамниця" in listed and SECOND in listed and plate and paid
                  and Decimal(now["owed"]) == 2500 and now["status"] == "OPEN"
                  and payments == [("1500.00", MAIN, "Лариса")],
                  f"case K: on Лариса's phone MAIN lists SECOND's invoice among the stores that do not trade; its card "
                  f"says «{PLATE}»; she pays 1 500 on the keypad: «Залишок 2 500,00 грн.»; the server has it paid "
                  f"through «{MAIN}» by Лариса, 2 500 owed")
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

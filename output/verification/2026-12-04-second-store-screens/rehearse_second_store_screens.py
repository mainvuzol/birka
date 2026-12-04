"""The second store's screens, rehearsed on 2026-12-04 on real pages of the
app with the server runbook as it stands at main.

The deeper second-store rehearsal of 2026-12-04 did the child's warehouse's
work through the API, and tapped only the till on the pages. It listed as
not rehearsed: the lists, the stocktake, the transfers, the order, the
returns and the drawer on the screens; the list page of a blocked store
with its «Відхилити список»; a paused warehouse under a waiting list; a
return, an order's step or a count kept on a phone while its person is
taken out; a role changed rather than taken away; an archived store. This
installs one server from main (steps 1-4 and 6-7, as written), then, on the
pages:

1. **The child's list approved** by the owner on «Початкові залишки»,
   through `SECOND`.
2. **A stocktake** of the child's warehouse by `SECOND`'s manager.
3. **The till**: a sale from the child's warehouse, returned from its
   receipt; the drawer's first count.
4. **An order** from the child's warehouse to «Клієнт забрав»; another sent
   and come back to the warehouse.
5. **Kept on phones while people change**: a return (its seller taken out
   of `SECOND`, the last store), an order's «Відправлено» (its seller taken
   out of `SECOND`, keeping `MAIN`), a stocktake's count (its manager made a
   seller). Each given back.
6. **The shared warehouse's list, its store blocked, the warehouse paused**:
   started through `SECOND`; the warehouse paused (a database change, the
   operator's: nothing in the app pauses one), `SECOND` blocked on
   «Магазини»; then opened again, and the list rejected on its page through
   `MAIN`.
7. **An archived store under a waiting list**: refused while it holds
   goods; emptied, archived on «Магазини»; its list rejected through `MAIN`;
   `SECOND` opened again.

Transfers have no screen (API only, `POST /api/v1/transfers`): the deeper
rehearsal did them through the API, and nothing more is tried here.

Everything runs in the Compose project `birka-edge-check`, Caddy on this
Mac's loopback (58080/58443) and nothing else published; the containers sit
on an internal network. The phones are headless Chromium pages (the phone
rehearsal's `phones.mjs`), opened as a browser opens the app, without a
Telegram version, so each screen's one action is on the page rather than
Telegram's MainButton. Test secrets are made for the run and kept out of
the log.

Usage: rehearse_second_store_screens.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


deeper = _load("second_store_deeper", HERE.parent / "2026-12-04-second-store-deeper/rehearse_second_store_deeper.py")
second, pages = deeper.second, deeper.pages
install = second.install

Log, Server, Phone = install.Log, install.Server, install.Phone
REPO, HOME, PROJECT = install.REPO, install.HOME, install.PROJECT
OWNER_TG, FILE_1, FILE_2 = install.OWNER_TG, install.FILE_1, install.FILE_2
TETIANA_TG, HALYNA_TG, LINA_TG, MARKO_TG = second.TETIANA_TG, second.HALYNA_TG, second.LINA_TG, deeper.MARKO_TG
SEED, CHILD_FILE = second.SEED, second.CHILD_FILE
grant, Place, stores_of, warehouses, answer_all, approve, sold = (second.grant, second.Place, second.stores_of,
                                                                  second.warehouses, second.answer_all,
                                                                  second.approve, second.sold)
code, stock, remove, child_sale = deeper.code, deeper.stock, deeper.remove, deeper.child_sale
Phones, Hand, role, label, text, css, starts = (pages.Phones, pages.Hand, pages.role, pages.label, pages.text,
                                                pages.css, pages.starts)
WORK = HOME / ".cache/birka-runtime/rehearsal-second-screens-1204"
pages.WORK = WORK
SECOND_DOOR, MAIN_DOOR, SECOND_NAME = "Магазин у ТЦ SECOND", "Магазин на Ринку MAIN", "Магазин у ТЦ"
MARCEL = "Марсель чорний чорний"


# --- a hand on the pages --------------------------------------------------
def count(hand: Hand, *loc: list) -> int:
    return hand.phones.do("count", phone=hand.phone, loc=list(loc))


def said(hand: Hand, *loc: list) -> list[str]:
    """The page's headings, alerts and statuses, as a person reads them."""
    screen = hand.screen(*(loc or [css("body")]))
    return [l.strip() for l in screen.splitlines()
            if l.strip().startswith(("- alert", "- heading", "- status"))][:12]


def words(hand: Hand) -> str:
    return hand.phones.do("text", phone=hand.phone, loc=[css("body")])


def pause() -> None:
    """A tap within 0.7 s of an answer is taken as meant for the step
    before (the e2e journeys' `readTheAnswer`)."""
    time.sleep(0.9)


def opened(hand: Hand, door: str | None = None) -> None:
    hand.open()
    hand.into_store(door) if door else hand.into_store()


def more_row(hand: Hand, row: str, *, catalogue: bool = False) -> None:
    """«Ще», then its row; «Товар і каталог» first for its screens."""
    if not count(hand, role("heading", "Ще")):
        hand.tap(role("navigation", "Розділи"), role("button", starts("Ще")))
    nav = "Ще"
    if catalogue and count(hand, role("navigation", "Ще"), role("button", starts("Товар і каталог"))):
        hand.tap(role("navigation", "Ще"), role("button", starts("Товар і каталог")))
        nav = "Товар і каталог"
    hand.tap(role("navigation", nav), role("button", starts(row)))


def tab(hand: Hand, name: str) -> None:
    hand.tap(role("navigation", "Розділи"), role("button", name))


def sheet(hand: Hand, name: str | dict) -> list:
    dialog = role("dialog", name)
    hand.settled(dialog)
    return dialog


def words_of(hand: Hand, loc: list) -> str:
    """The words of what is there, once it shows; nothing if it never does."""
    return hand.phones.do("text", phone=hand.phone, loc=[loc]) if hand.see(loc, timeout=10000) else ""


def kept(hand: Hand, kind: str) -> bool:
    return any(k.startswith(f"birka:{kind}:") for k in hand.storage())


def until_sent(hand: Hand, path: str, *, timeout: int = 75) -> list[str]:
    calls: list[str] = []
    for _ in range(timeout):
        calls += hand.calls()
        if any(c.startswith(path) for c in calls):
            time.sleep(3)
            return calls + hand.calls()
        time.sleep(1)
    return calls


# --- the screens ----------------------------------------------------------
def sheet_name(hand: Hand) -> str:
    """The open sheet's name, «Марсель чорний чорний · 50»; none if none is open."""
    if not count(hand, role("dialog")):
        return ""
    first = hand.screen(role("dialog")).splitlines()[0]
    return first.split('"')[1] if '"' in first else first


def count_cell(hand: Hand, size: str, n: int) -> str:
    """A size counted. The sheet stays open after a count and goes on to the
    model's next size not counted; it goes, with a toast, after the last."""
    if not sheet_name(hand).endswith(f"· {size}"):
        hand.tap(role("region", "Інвентаризація"), role("button", starts(f"{size}, в обліку")), ["first"])
    dialog = sheet(hand, None)
    if not sheet_name(hand).endswith(f"· {size}"):
        raise RuntimeError(f"{hand.phone}: the sheet is «{sheet_name(hand)}», not {size}")
    for digit in str(n):
        hand.tap(dialog, role("button", digit))
    hand.tap(dialog, role("button", f"Записати · {n} шт."))
    for _ in range(40):
        if not sheet_name(hand).endswith(f"· {size}"):
            break
        time.sleep(0.25)
    told = ""
    for loc in (css(".count-told"), css(".toast-text")):
        if count(hand, loc):
            told = hand.phones.do("text", phone=hand.phone, loc=[loc])
            break
    pause()
    return " ".join(told.split())


def begin_stocktake(hand: Hand, warehouse: str) -> None:
    more_row(hand, "Інвентаризація")
    hand.tap(role("group", "Склад"), role("button", warehouse))
    hand.tap(role("button", "Почати інвентаризацію"))
    start = sheet(hand, starts("Почати інвентаризацію складу"))
    hand.tap(start, role("button", "Почати"))
    if not hand.see(role("heading", starts("Інвентаризація · «"))):
        raise RuntimeError(f"{hand.phone}: no stocktake")


def finish_stocktake(hand: Hand) -> tuple[str, str]:
    hand.tap(role("button", "Завершити"))
    finish = sheet(hand, starts("Завершити інвентаризацію складу"))
    asked = hand.screen(finish)
    hand.tap(finish, role("button", "Так, завершити"))
    hand.see(role("region", "Інвентаризацію завершено"))
    return asked, words(hand)


def new_order(hand: Hand, variant: str, size: str, location: str, price: str) -> bool:
    tab(hand, "Замовлення")
    hand.tap(css(".screen-title"), role("button", "Нове замовлення"))
    hand.type_in("Марсель", role("searchbox", "Знайти модель"))
    hand.tap(css(f'button.size-cell[data-stock="{variant}:{size}"][data-location="{location}"]'))
    tray = role("dialog", "У замовленні")
    if not hand.see(tray, timeout=3000):
        hand.tap(css(".till-tray .tray-basket"))
    hand.settled(tray)
    hand.type_in(price, tray, css(".line"), ["last"], label("Ціна, грн"))
    hand.tap(tray, role("button", "Готово"))
    hand.tap(role("group", "Куди"), role("button", "Нова пошта"))
    hand.tap(role("button", "Замовити та зарезервувати"))
    done = hand.see(text("Зарезервовано: 1 шт. Чекає відправлення."))
    pause()
    return done


def dispatch(hand: Hand) -> None:
    hand.tap(role("button", "Відправити"))
    sending = sheet(hand, "Відправити")
    hand.tap(sending, role("button", "Відправлено"))


def store_screen(hand: Hand, name: str) -> list:
    more_row(hand, "Магазини")
    hand.tap(role("button", starts(f"Магазин {name}")))
    card = role("article", f"Магазин {name}")
    hand.see(card)
    return card


def store_state(hand: Hand, name: str, button: str, question: str, yes: str, reason: str) -> list:
    card = store_screen(hand, name)
    hand.tap(card, role("button", button))
    asked = sheet(hand, question)
    hand.type_in(reason, asked, label(starts("Причина")))
    hand.tap(asked, role("button", yes))
    return asked


def list_named(phone: Phone, snapshot: str, store: str) -> str:
    return phone.get(f"/api/v1/snapshots/{snapshot}?store_id={store}")["source_document_ref"]


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(install.OVERRIDE)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: the second store's screens\n\nMain at `{commit}`; started "
              f"{time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose project `{PROJECT}`; test secrets, the tests' fake "
              "bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium "
              "pages (`phones.mjs` of the phone rehearsal), a Pixel 7's screen in Kyiv's time, each with its own "
              "storage, opened without a Telegram version.")
    server: Server | None = None
    phones: Phones | None = None
    try:
        server = second.install_server(log, WORK / "server/srv/birka", override, commit, owner_pc)

        # --- the shop, through the runbook and the API ----------------------
        log.write("\n# The shop: step 6 with the flag, step 7, the catalogue, the child's list filled")
        server.sh(SEED + " \\\n  --with-child-warehouse", title="6. The seed, its first run, with the flag")
        server.sh(grant(OWNER_TG, "--store SECOND", "OWNER") + "\n"
                  + grant(LINA_TG, "--store SECOND", "MANAGER", "Ліна") + "\n"
                  + grant(TETIANA_TG, "--store SECOND", "SELLER", "Тетяна") + "\n"
                  + grant(MARKO_TG, "--store SECOND", "SELLER", "Марко") + "\n"
                  + grant(MARKO_TG, "--store MAIN", "SELLER") + "\n"
                  + grant(HALYNA_TG, "--all-stores", "MANAGER", "Галина") + "\n"
                  "docker compose run --rm --no-deps api python -m scripts.people list",
                  title="7. The owner's own role in SECOND; Ліна, a manager of SECOND; Тетяна, a seller of SECOND; "
                        "Марко, a seller of both; Галина, a manager of every store")
        owner = Phone(OWNER_TG, "Власниця")
        ids = stores_of(owner)
        main_id, second_id = ids["MAIN"], ids["SECOND"]
        shared_id = warehouses(owner, main_id)["BOOTSTRAP-SHARED"]["id"]
        child_id = server.psql("SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';",
                               title="The child's warehouse")
        child_name = server.psql("SELECT name FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';",
                                 title="Its name")
        child = Place(second_id, child_id)
        lina, tetiana, marko = Phone(LINA_TG, "Ліна"), Phone(TETIANA_TG, "Тетяна"), Phone(MARKO_TG, "Марко")
        halyna = Phone(HALYNA_TG, "Галина")
        marcel = lina.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m, m_sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        child_list = lina.ok("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "location_id": child_id,
            "file": CHILD_FILE, "file_name": "zoshyt-tc.json",
            "source_document_ref": CHILD_FILE["source"]}, expect=201)["snapshot_id"]
        answer_all(lina, child_list, {
            "Марсель чорний 48 2 шт 2100": {"allocations": [{"product_variant_id": m, "size_id": m_sizes["48"],
                                                             "quantity": 2}], "quantity_basis": "STATED"},
            "Марсель чорний 50-1 52-1": {"allocations": [{"product_variant_id": m, "size_id": m_sizes[c],
                                                          "quantity": 1} for c in ("50", "52")],
                                         "quantity_basis": "STATED_BY_SIZE"},
        }, via=None, log=log)
        log.write(f"\nЛіна created «Марсель чорний» (48, 50, 52) and filled the child's list "
                  f"«{list_named(lina, child_list, second_id)}» through SECOND (the API).")

        phones = Phones(log)
        hands: dict[str, Hand] = {}
        for key, tg, name in (("owner", OWNER_TG, "Власниця"), ("lina", LINA_TG, "Ліна"),
                              ("tetiana", TETIANA_TG, "Тетяна"), ("marko", MARKO_TG, "Марко"),
                              ("halyna", HALYNA_TG, "Галина")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        o_hand, l_hand, t_hand, m_hand, h_hand = (hands[k] for k in ("owner", "lina", "tetiana", "marko", "halyna"))

        # --- part 1: the child's list approved on its page ------------------
        log.write("\n# Part 1. The child's list approved on «Початкові залишки», through SECOND")
        opened(o_hand, SECOND_DOOR)
        more_row(o_hand, "Початкові залишки", catalogue=True)
        o_hand.tap(role("article", f"Список {list_named(owner, child_list, second_id)}"), role("button", "Відкрити"))
        o_hand.tap(role("button", starts("Затвердити · ")))
        asked = sheet(o_hand, starts("Затвердити «"))
        question = o_hand.screen(asked)
        o_hand.tap(asked, role("button", "Так, затвердити"))
        done = o_hand.see(text(starts("Затверджено: 4 шт. стали початковим залишком складу «")))
        log.check(done and child.on_hand(lina) == {f"{MARCEL} 48": 2, f"{MARCEL} 50": 1, f"{MARCEL} 52": 1},
                  f"the owner opens it through SECOND and approves it: «Затвердити · 4 шт.», «Так, затвердити», "
                  f"«Затверджено: 4 шт. стали початковим залишком складу «{child_name}».»; its sheet said "
                  f"`{' '.join(question.split())[:240]}`")
        for size in ("48", "50", "52"):
            lina.ok("POST", "/api/v1/inventory/receipts", child.receipt(m, m_sizes[size], 4), key=True, expect=201)
        log.write(f"\nDeliveries through the API: 4 of each size to the child's warehouse. On hand: "
                  f"{child.on_hand(lina)}")

        # --- part 2: a stocktake of the child's warehouse --------------------
        log.write("\n# Part 2. A stocktake of the child's warehouse, by SECOND's manager")
        opened(l_hand)
        begin_stocktake(l_hand, child_name)
        log.write(f"\nЛіна: «Ще» › «Інвентаризація», «{child_name}», «Почати інвентаризацію», «Почати»: "
                  f"{said(l_hand)[:3]}")
        toasts = {size: count_cell(l_hand, size, n) for size, n in (("48", 6), ("50", 4), ("52", 6))}
        log.write(f"\nCounted 48: 6, 50: 4, 52: 6; the toasts: {toasts}")
        asked, result = finish_stocktake(l_hand)
        held_now = {s: stock(lina, child, m, m_sizes[s])[0] for s in ("48", "50", "52")}
        log.check("Інвентаризацію завершено" in result and "Нестача 1 шт." in result and "Надлишок 1 шт." in result
                  and held_now == {"48": 6, "50": 4, "52": 6},
                  f"«Завершити», «Так, завершити»: «Інвентаризацію завершено», a shortage of 1 and a surplus of 1; "
                  f"the warehouse holds what was counted ({held_now}); the sheet asked "
                  f"`{' '.join(asked.split())[:200]}`")

        # --- part 3: the till: a sale, its return from the receipt, the drawer -
        log.write("\n# Part 3. The till at SECOND: a sale from the child's warehouse, returned from its receipt; "
                  "the drawer's first count")
        opened(t_hand)
        child_sale(t_hand, m, m_sizes["48"], child_id, "2100")
        receipt = t_hand.see(role("heading", "Продаж записано"))
        log.check(receipt and stock(tetiana, child, m, m_sizes["48"])[0] == 5,
                  "Тетяна sells Марсель 48 from the child's warehouse (2 100 готівкою): «Продаж записано»")
        t_hand.tap(role("button", "Оформити повернення"))
        t_hand.see(role("heading", "Повернення"))
        t_hand.tap(css(".line-return"), role("button", "Цілі: більше"))
        t_hand.tap(role("button", starts("Повернути покупцю")))
        returned = t_hand.see(text("Повернення записано"))
        said_return = words(t_hand)
        log.check(returned and "Цілі: 1 шт. — на склад, з якого продали." in said_return
                  and stock(tetiana, child, m, m_sizes["48"])[0] == 6,
                  "«Оформити повернення» on its receipt, «Цілі: більше», «Повернути покупцю 2 100,00 грн готівкою»: "
                  "«Повернення записано», «Цілі: 1 шт. — на склад, з якого продали.»; back in the child's warehouse")
        tab(t_hand, "Каса")
        t_hand.tap(role("button", "Перший підрахунок"))
        t_hand.type_in("500", label("Скільки готівки в касі зараз"))
        t_hand.tap(role("button", "Закрити касу"))
        closing = sheet(t_hand, starts("Закрити касу: у касі"))
        t_hand.tap(closing, role("button", "Так, закрити"))
        log.check(t_hand.see(text("Перший підрахунок записано")),
                  "«Каса», «Перший підрахунок», 500, «Закрити касу», «Так, закрити»: «Перший підрахунок записано»")

        # --- part 4: orders from the child's warehouse ----------------------
        log.write("\n# Part 4. Orders from the child's warehouse")
        opened(m_hand, SECOND_DOOR)
        made = new_order(m_hand, m, m_sizes["50"], child_id, "2300")
        log.check(made and stock(marko, child, m, m_sizes["50"]) == (4, 1),
                  "Марко: «Замовлення», «Нове замовлення», Марсель 50 from the child's warehouse, 2 300, «Нова пошта», "
                  "«Замовити та зарезервувати»: «Зарезервовано: 1 шт. Чекає відправлення.»; one held there")
        dispatch(m_hand)
        sent = m_hand.see(text("Відправлено. ТТН можна вписати пізніше."))
        pause()
        m_hand.tap(role("button", "Прибув на пошту"))
        arrived = m_hand.see(role("status"), ["filter", {"hasText": "Прибув на пошту"}])
        pause()
        m_hand.tap(role("button", "Клієнт забрав"))
        ways = sheet(m_hand, "Клієнт забрав — як оплачено?")
        m_hand.tap(ways, role("button", "Готівка"))
        collected = m_hand.see(role("heading", "Продаж записано"))
        log.check(sent and arrived and collected and stock(marko, child, m, m_sizes["50"]) == (3, 0),
                  "«Відправити» › «Відправлено», «Прибув на пошту», «Клієнт забрав» › «Готівка»: «Продаж записано»; "
                  "the coat leaves the child's warehouse")
        made = new_order(m_hand, m, m_sizes["52"], child_id, "2300")
        dispatch(m_hand)
        m_hand.see(text("Відправлено. ТТН можна вписати пізніше."))
        pause()
        m_hand.tap(role("button", "Товар повернувся на склад"))
        where = m_hand.screen(role("list", "Куди повернеться товар"))
        form = "document.querySelector('.order-returned fieldset')?.disabled"
        for _ in range(40):
            if m_hand.phones.do("eval", phone="marko", js=form) is False:
                break
            time.sleep(0.5)
        if m_hand.phones.do("eval", phone="marko", js=form) is not False:
            log.check(False, f"«Товар повернувся на склад» opens with its form disabled for 20 s (`{where}`); the "
                             f"page says {said(m_hand)[:8]}; the phone keeps {list(m_hand.storage())}")
            log.write("\nThe page's whole screen then:\n\n```\n" + m_hand.screen(css("body"))[:3000] + "\n```")
            for order in [o for o in marko.get(f"/api/v1/orders?store_id={second_id}&limit=100")["orders"]
                          if o["status"] == "DISPATCHED"]:
                back = marko.call("POST", f"/api/v1/orders/{order['id']}/return",
                                  {"command_id": str(uuid.uuid4()), "reason": "Клієнт не забрав, товар повернувся",
                                   "physically_received": True}, key=True)
                log.write(f"\nThe order come back to the warehouse through the API instead: {code(back)}")
            opened(m_hand, SECOND_DOOR)
        else:
            # Its label holds its hint too, «Без імен і телефонів покупців.»
            m_hand.type_in("Клієнт не забрав, товар повернувся", label("Причина повернення", exact=False))
            pause()
            m_hand.tick(label("Усі товари фізично отримані на складах відправлення"))
            m_hand.tap(role("button", "Прийняти повернення"))
            back = m_hand.see(role("status"), ["filter", {"hasText": f"Повернено на склад «{child_name}»: 1 шт."}])
            log.check(made and back and stock(marko, child, m, m_sizes["52"]) == (6, 0),
                      f"another, sent, then «Товар повернувся на склад»: `{' '.join(where.split())}`; «Прийняти "
                      f"повернення»: «Повернено на склад «{child_name}»: 1 шт.»; the coat is free there again")

        # --- part 5: kept on phones while people change -----------------------
        log.write("\n# Part 5. Kept on the phones while their people change")
        child_sale(t_hand, m, m_sizes["50"], child_id, "2100")
        t_hand.see(role("heading", "Продаж записано"))
        t_hand.till()
        t_hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Повернути"))
        t_hand.type_in("Марсель", role("searchbox", "Що повертають?"))
        t_hand.press(loc=[role("searchbox", "Що повертають?")], key="Enter")
        t_hand.tap(role("button", starts(f"Оформити повернення: {MARCEL} · 50,")), ["first"])
        t_hand.tap(css(".line-return"), role("button", "Цілі: більше"))
        t_hand.offline(on=True)
        t_hand.tap(role("button", starts("Повернути покупцю")))
        log.check(t_hand.see(role("heading", "Повернення ще не підтверджено")) and kept(t_hand, "return-pending"),
                  "Тетяна's phone, no network: a return of Марсель 50 kept, «Повернення ще не підтверджено»")
        made = new_order(m_hand, m, m_sizes["48"], child_id, "2300")
        m_hand.offline(on=True)
        dispatch(m_hand)
        m_hand.see(text("Операцію «Відправлено» ще не підтверджено"), timeout=20000)
        log.check(made and kept(m_hand, "pending"),
                  f"Марко's phone, no network: an order's «Відправлено» kept: {said(m_hand)[:4]}")
        begin_stocktake(l_hand, child_name)
        l_hand.offline(on=True)
        count_cell(l_hand, "48", 6)
        log.check(l_hand.see(role("heading", "Підрахунок ще не підтверджено"))
                  and kept(l_hand, "stocktake-count-pending"),
                  "Ліна's phone, no network: a new stocktake's count of 48 kept, «Підрахунок ще не підтверджено»")
        server.sh(remove(TETIANA_TG, "--store SECOND") + "\n" + remove(MARKO_TG, "--store SECOND") + "\n"
                  + grant(LINA_TG, "--store SECOND", "SELLER") + "\n"
                  "docker compose run --rm --no-deps api python -m scripts.people list",
                  title="Тетяна taken out of SECOND (the last store Тетяна had), Марко out of SECOND (keeps MAIN), Ліна made a "
                        "seller of SECOND (the people report)")
        for hand in (t_hand, m_hand, l_hand):
            hand.calls()
            hand.offline(on=False)
        seen = {}
        for name, hand, path in (("Тетяна", t_hand, "POST /api/v1/sales/"), ("Марко", m_hand, "POST /api/v1/orders"),
                                 ("Ліна", l_hand, "POST /api/v1/stocktakes")):
            calls = until_sent(hand, path)
            hand.see(role("alert"), timeout=8000)
            seen[name] = ([c for c in calls if c.startswith("POST")], words(hand))
            log.write(f"\n{name}'s phone back on the network: {seen[name][0]}; it says {said(hand)[:6]}")
        log.check(any(" 401" in c for c in seen["Тетяна"][0]) and "Доступ до магазину закрито" in seen["Тетяна"][1]
                  and kept(t_hand, "return-pending"),
                  "Тетяна, out of the last store Тетяна had: turned off, «Доступ до магазину закрито…»; the return still kept")
        log.check(any(" 403" in c for c in seen["Марко"][0]) and kept(m_hand, "pending"),
                  "Марко, a store no longer theirs: refused, and the «Відправлено» still kept (a store not theirs "
                  "waits, owner, 2026-10-08)")
        log.check(any(" 403" in c for c in seen["Ліна"][0]) and "Підрахунок не записано" in seen["Ліна"][1]
                  and not kept(l_hand, "stocktake-count-pending"),
                  "Ліна, a seller now: the right gone, the count proven unrecorded; the phone settles it, «Підрахунок не "
                  "записано: …»")
        server.sh(grant(TETIANA_TG, "--store SECOND", "SELLER") + "\n" + grant(MARKO_TG, "--store SECOND", "SELLER")
                  + "\n" + grant(LINA_TG, "--store SECOND", "MANAGER") + "\n"
                  "docker compose run --rm --no-deps api python -m scripts.people list",
                  title="Each given back: Тетяна and Марко sellers of SECOND again, Ліна its manager")
        for name, hand, door, kind in (("Тетяна", t_hand, None, "return-pending"), ("Марко", m_hand, SECOND_DOOR,
                                                                                    "pending")):
            hand.calls()
            opened(hand, door)
            settled = False
            for _ in range(30):
                if not kept(hand, kind):
                    settled = True
                    break
                time.sleep(1)
            text_now = words(hand)
            log.check(settled and "записано один раз" in text_now,
                      f"{name}, reopened: settled once ({[c for c in hand.calls() if c.startswith('POST')]}); "
                      f"{said(hand)[:4]}")
        held_48 = stock(lina, child, m, m_sizes["48"])
        sent_orders = [o for o in owner.get(f"/api/v1/orders?store_id={second_id}&limit=100")["orders"]
                       if o["status"] == "DISPATCHED"]
        log.check(len(sent_orders) == 1 and held_48 in ((5, 0), (6, 1)),
                  f"Марко's «Відправлено» recorded once: one order sent from SECOND; Марсель 48 at the child's "
                  f"{held_48} (on hand, reserved)")
        opened(o_hand, SECOND_DOOR)
        more_row(o_hand, "Інвентаризація")
        o_hand.tap(role("group", "Склад"), role("button", child_name))
        o_hand.see(role("button", "Продовжити"), timeout=10000)
        open_one = said(o_hand)
        if count(o_hand, role("button", "Продовжити")):
            o_hand.tap(role("button", "Продовжити"))
            o_hand.see(role("button", "Завершити"), timeout=10000)
        if count(o_hand, role("button", "Завершити")):
            asked, result = finish_stocktake(o_hand)
        else:
            asked, result = "", words(o_hand)
        log.check("Інвентаризацію завершено" in result,
                  f"the stocktake Ліна started and can no longer finish: the owner, «Продовжити» on its tag "
                  f"({open_one[:3]}), finishes it")

        # --- part 6: the shared warehouse's list, blocked and paused ---------
        log.write("\n# Part 6. The shared warehouse's list: its store blocked, the warehouse paused")
        waiting = lina.ok("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "location_id": shared_id,
            "file": FILE_1, "file_name": "zoshyt-1.json",
            "source_document_ref": FILE_1["source"]}, expect=201)["snapshot_id"]
        name_1 = list_named(lina, waiting, second_id)
        log.write(f"\nЛіна starts the shared warehouse's list «{name_1}» through SECOND (the API).")
        server.psql("UPDATE stock_location SET is_active = false WHERE code = 'BOOTSTRAP-SHARED';",
                    title="The operator pauses the shared warehouse: a change in the database, as nothing in the app "
                          "pauses one (`transfers/service.py`)")
        opened(h_hand, MAIN_DOOR)
        more_row(h_hand, "Початкові залишки", catalogue=True)
        # Waited for, up to 8 s: the screen reads its lists after it opens.
        from_main = int(h_hand.see(role("article", f"Список {name_1}"), timeout=8000))
        opened(l_hand)
        more_row(l_hand, "Початкові залишки", catalogue=True)
        from_second = int(l_hand.see(role("article", f"Список {name_1}"), timeout=8000))
        read_main = halyna.call("GET", f"/api/v1/snapshots/{waiting}?store_id={main_id}")
        read_second = lina.call("GET", f"/api/v1/snapshots/{waiting}?store_id={second_id}")
        listed = [x.get("source_document_ref") for x in
                  lina.get(f"/api/v1/snapshots?store_id={second_id}&limit=20").get("items", [])]
        log.write(f"\nPaused: on Галина's page through MAIN {from_main} such list, on Ліна's through SECOND "
                  f"{from_second}; Ліна's page says {said(l_hand)[:6]}; the API to Ліна through SECOND: "
                  f"{code(read_second)}, its lists {listed}; to Галина through MAIN: {code(read_main)}")
        log.check(not from_main and from_second,
                  f"paused, its list is seen only from the store that started it: Ліна through SECOND sees it, "
                  f"Галина through MAIN does not (the API: {code(read_main)})")
        opened(o_hand, MAIN_DOOR)
        store_state(o_hand, SECOND_NAME, "Заблокувати", f"Заблокувати «{SECOND_NAME}»?",
                    f"Так, заблокувати «{SECOND_NAME}»", "Репетиція: магазин зупинено")
        blocked = o_hand.see(text(f"«{SECOND_NAME}»: заблоковано."))
        l_hand.open()
        l_words = words_of(l_hand, text(starts("Магазин заблоковано власником з")))
        log.write(f"\nЛіна, reopened: {said(l_hand)[:5]}")
        log.check(blocked and "Магазин заблоковано власником з" in l_words,
                  f"the owner blocks SECOND on «Магазини» («Заблокувати», a reason, «Так, заблокувати «{SECOND_NAME}»»); "
                  f"Ліна, reopened, sees only «Магазин заблоковано власником з …»")
        opened(h_hand, MAIN_DOOR)
        more_row(h_hand, "Початкові залишки", catalogue=True)
        log.check(not h_hand.see(role("article", f"Список {name_1}"), timeout=8000),
                  "blocked and paused: through MAIN the list is not reached, as the runbook says")
        server.psql("UPDATE stock_location SET is_active = true WHERE code = 'BOOTSTRAP-SHARED';",
                    title="The operator opens the warehouse again")
        opened(h_hand, MAIN_DOOR)
        more_row(h_hand, "Початкові залишки", catalogue=True)
        h_hand.tap(role("article", f"Список {name_1}"), role("button", "Відкрити"))
        banner = words_of(h_hand, text(starts(f"Магазин «{SECOND_NAME}», що почав цей список")))
        h_hand.tap(role("button", "Дії зі списком"))
        h_hand.settled(role("dialog"))
        pause()
        offered = h_hand.phones.do("eval", phone="halyna", js="[...document.querySelectorAll('[role=dialog] button')]"
                                                              ".map(b => b.textContent.trim())")
        h_hand.tap(role("dialog"), role("button", "Відхилити список"))
        reject = sheet(h_hand, starts("Відхилити «"))
        h_hand.type_in("Магазин у ТЦ зупинено; список почнемо через Ринок", reject, label("Чому відхиляємо"))
        h_hand.tap(reject, role("button", "Так, відхилити"))
        rejected = h_hand.see(text(starts("Відхилено: Магазин у ТЦ зупинено")))
        log.check(f"Магазин «{SECOND_NAME}», що почав цей список, не працює" in banner
                  and "Відхилити список" in offered and "Затвердити" not in " ".join(offered) and rejected,
                  f"opened again, Галина through MAIN opens the list: `{' '.join(banner.split())[:200]}`; «Дії зі "
                  f"списком» offers {offered}; rejected with a reason: «Відхилено: … Залишків цей список не змінив.»")
        store_state(o_hand, SECOND_NAME, "Розблокувати", f"Розблокувати «{SECOND_NAME}»?",
                    f"Так, магазин працює «{SECOND_NAME}»", "Репетиція: магазин знову працює")
        log.check(o_hand.see(text(f"«{SECOND_NAME}»: працює.")), "the owner lets SECOND trade again on «Магазини»")

        # --- part 7: an archived store under a waiting list -----------------
        log.write("\n# Part 7. An archived store under a waiting list")
        waiting = lina.ok("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "location_id": shared_id,
            "file": FILE_2, "file_name": "zoshyt-2.json",
            "source_document_ref": FILE_2["source"]}, expect=201)["snapshot_id"]
        name_2 = list_named(lina, waiting, second_id)
        log.write(f"\nЛіна starts the shared warehouse's list again through SECOND, «{name_2}».")
        asked = store_state(o_hand, SECOND_NAME, "Закрити в архів", f"Закрити «{SECOND_NAME}» в архів?",
                            f"Так, закрити в архів «{SECOND_NAME}»", "Репетиція: магазин закрито")
        o_hand.see(role("alert"))
        left = o_hand.screen(asked)
        log.check("Закрити в архів можна лише порожній магазин." in left and child_name in left
                  and "Відкриті замовлення · 1" in left,
                  f"archiving it is refused while it holds goods and an open order: "
                  f"`{' '.join(left.split())[-300:]}`")
        o_hand.tap(asked, role("button", "Скасувати"))
        for order in sent_orders:
            back = owner.call("POST", f"/api/v1/orders/{order['id']}/return",
                              {"command_id": str(uuid.uuid4()), "reason": "Репетиція: замовлення повернулось",
                               "physically_received": True}, key=True)
            log.write(f"\nMarko's sent order come back to the warehouse through the API (standing for the store "
                      f"emptied): {code(back)}")
        for s in ("48", "50", "52"):
            n = stock(owner, child, m, m_sizes[s])[0]
            if n:
                body = child.sale(m, m_sizes[s], price="2000.00")
                body["lines"][0]["quantity"] = n
                done = sold(owner, body)
                log.write(f"\nThe child's {n} × {s} sold through the API (standing for the store emptied): {code(done)}")
        log.check(child.on_hand(owner) == {}, "the child's warehouse is empty")
        store_state(o_hand, SECOND_NAME, "Закрити в архів", f"Закрити «{SECOND_NAME}» в архів?",
                    f"Так, закрити в архів «{SECOND_NAME}»", "Репетиція: магазин закрито")
        archived = o_hand.see(text(f"«{SECOND_NAME}»: в архіві."))
        t_hand.open()
        time.sleep(6)
        t_words = said(t_hand)
        log.check(archived and not count(t_hand, role("navigation", "Розділи")),
                  f"emptied, it is archived on «Магазини»; Тетяна, reopened, has no screen of it: {t_words[:4]}")
        opened(h_hand, MAIN_DOOR)
        more_row(h_hand, "Початкові залишки", catalogue=True)
        h_hand.tap(role("article", f"Список {name_2}"), role("button", "Відкрити"))
        banner = words_of(h_hand, text(starts(f"Магазин «{SECOND_NAME}», що почав цей список")))
        h_hand.tap(role("button", "Дії зі списком"))
        h_hand.settled(role("dialog"))
        pause()
        h_hand.tap(role("dialog"), role("button", "Відхилити список"))
        reject = sheet(h_hand, starts("Відхилити «"))
        h_hand.type_in("Магазин у ТЦ в архіві", reject, label("Чому відхиляємо"))
        h_hand.tap(reject, role("button", "Так, відхилити"))
        log.check(f"Магазин «{SECOND_NAME}», що почав цей список, не працює" in banner
                  and h_hand.see(text(starts("Відхилено: Магазин у ТЦ в архіві"))),
                  f"its list, through MAIN, says so (`{' '.join(banner.split())[:160]}`) and is rejected")
        store_state(o_hand, SECOND_NAME, "Відкрити знову", f"Відкрити «{SECOND_NAME}» знову?",
                    f"Так, магазин працює «{SECOND_NAME}»", "Репетиція: відкриваємось")
        log.check(o_hand.see(text(f"«{SECOND_NAME}»: працює.")), "the owner opens SECOND again")
        opened(t_hand)
        log.check(count(t_hand, role("navigation", "Розділи")) > 0, "Тетяна, reopened, works in SECOND again")
        errors = {key: hand.errors() for key, hand in hands.items()}
        log.write(f"\nThe pages' console errors: {errors}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        try:
            if phones:
                phones.quit()
            if server:
                server.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None)
        except Exception as error:  # noqa: BLE001
            log.write(f"\nCould not remove: {error!r}")
        shutil.rmtree(WORK, ignore_errors=True)
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

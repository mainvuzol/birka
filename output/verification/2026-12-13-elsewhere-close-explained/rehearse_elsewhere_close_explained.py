"""A blocked store's debt paid at another store's till in cash but marked
«Картка», found at that store's close as a surplus, then fixed by the owner
while the debt's store is still blocked: does the fix explain that close?
The item the way changed elsewhere left
(elsewhere-way-fix-rehearsal-2026-12-13-report.md, «Not rehearsed»: the
correction after the close, explaining a past close's difference), on one
server at main's code.

The rules: a card and cash mix-up found after the close is fixed by a
manager or the owner, not the seller, and explains that close's difference
(G43); a correction of a closed day is dated the day it is made and does
not change what the drawer should hold now (business rules, «A correction
of a closed day explains that day's difference»); a payment's drawer is the
store that took it (`cash/service.py`):

1. Through the API: Ліна, a manager of SECOND, sells on credit to Олена
   Винна, 2 600, 600 paid now. On their pages Зоряна makes SECOND's first
   count, 500, and Оксана MAIN's, 1 000; both moved a business day back.
2. The owner blocks SECOND. Оксана, a seller of MAIN alone, at MAIN's till
   takes 300 for Олена's debt in cash, and taps «Картка».
3. Оксана closes MAIN's drawer, counting 1 300: «Мало бути 1 000,00 грн»,
   «Надлишок 300,00 грн»; she writes why. Her «Змінити спосіб оплати»
   after the close: nothing of hers to change?
4. SECOND still blocked, the owner at «Гроші» › «Каса · Магазин на Ринку»,
   «Змінити спосіб оплати», today: the payment, «Пояснить різницю закриття
   12.12», «Готівка». Recorded at MAIN's drawer, explaining MAIN's close?
5. The close read again, through the API and in «Закриття» on the owner's
   page: the 300 explained, nothing left unexplained?
6. Today's «Звіт про продажі»: the 300 at MAIN, in cash? The owner then
   lets SECOND trade again.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_elsewhere_close_explained.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import json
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


# The way changed elsewhere, of the same night, and through it the card paid
# elsewhere and the runs before.
ew = _load("elsewhere_way_fix", HERE.parent / "2026-12-13-elsewhere-way-fix/rehearse_elsewhere_way_fix.py")
ec, el, be, bc, bsm, bsp, bs, kr, kw, pages = ew.ec, ew.el, ew.be, ew.bc, ew.bsm, ew.bsp, ew.bs, ew.kr, ew.kw, ew.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, ZORIANA_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.ZORIANA_TG, kr.SELLER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-elsewhere-close-explained-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = be.WORK = el.WORK = ec.WORK = ew.WORK = WORK
set_state, plain, pay_elsewhere = bsp.set_state, el.plain, ec.pay_elsewhere
BUYER, BUYER_PHONE, DAY_BACK = be.BUYER, be.BUYER_PHONE, bc.DAY_BACK
WHY = "Внесок прийняли готівкою, а позначили картку"
NOTHING_MINE = "Після останнього закриття ви ще нічого не провели."


def close_with_reason(hand: Hand, counted: str, why: str) -> tuple[str, str]:
    """«Каса», «Закрити касу», the count, «Так, закрити»; then the reason
    typed and «Записати причину». The words after the close, then after the
    reason."""
    hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
    hand.tap(role("button", "Закрити касу"))
    hand.type_in(counted, label("Скільки готівки в касі зараз"))
    hand.tap(role("button", "Закрити касу"))
    asked = role("dialog", starts("Закрити касу: у касі"))
    hand.settled(asked)
    hand.tap(asked, role("button", "Так, закрити"))
    hand.see(text("Касу закрито"))
    kw.pause()
    closed = plain(kw.words(hand))
    hand.type_in(why, css(".cash-reason-form textarea"))
    hand.tap(role("button", "Записати причину"))
    hand.see(text(starts("Причину записано")))
    kw.pause()
    return closed, plain(kw.words(hand))


def mine_after_close(hand: Hand) -> str:
    """The seller's «Змінити спосіб оплати · Ваші операції до закриття»."""
    hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
    hand.tap(role("button", starts("Змінити спосіб оплати")))
    hand.see(role("heading", "Змінити спосіб оплати"))
    time.sleep(2)
    kw.pause()
    return plain(kw.words(hand))


def owner_way_to_cash(hand: Hand, store: str) -> tuple[str, str, str]:
    """«Гроші» › «Каса · {store}», «Змінити спосіб оплати», today's one
    operation, «Готівка», «Змінити на «Готівка»»: the list, the card, and
    the words after."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("navigation", "Гроші"), role("button", f"Каса · {store}"))
    hand.tap(role("button", starts("Змінити спосіб оплати")))
    hand.see(role("list", "Операції дня"))
    kw.pause()
    listed = plain(hand.phones.do("text", phone=hand.phone, loc=[role("list", "Операції дня")]))
    hand.tap(role("list", "Операції дня"), role("button"), ["first"])
    hand.tap(role("group", "Новий спосіб оплати"), role("button", starts("Готівка")))
    card = plain(kw.words(hand))
    hand.tap(role("button", "Змінити на «Готівка»"))
    hand.see(text(starts("Спосіб оплати змінено")))
    kw.pause()
    return listed, card, plain(kw.words(hand))


def closes_on_page(hand: Hand) -> str:
    """«Каса» (the store chosen before), «Закриття · Усі закриття й різниці»."""
    hand.tap(role("button", starts("Закриття")))
    hand.see(role("heading", starts("Закриття")))
    time.sleep(2)
    kw.pause()
    return plain(kw.words(hand))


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
    log.write(f"# Rehearsal: a payment taken in cash at another store but marked «Картка», found at its close, fixed "
              f"by the owner while its store is blocked\n\nOne server at main, `{new}`; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; "
              "test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The "
              f"phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen "
              "in Kyiv's time, each with its own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's debt; both stores' first counts ---------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; Олена's debt at SECOND; each store's first count")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {bsp.LINA_TG} --store SECOND --role MANAGER "
                  "--name \"Ліна\"", title="Install step 7 again: Ліна, a manager of SECOND")
        lina_api = Phone(bsp.LINA_TG, "Ліна")
        goods.receive("Марсель чорний", "48", 2, store=goods.second, at=goods.child, by=lina_api)
        variant, size = goods.size("Марсель чорний", "48")
        credit = lina_api.ok("POST", "/api/v1/sales", {
            "store_id": goods.second, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": goods.child,
                       "quantity": 1, "unit_price": "2600.00"}], "payment_method": "CASH",
            "credit": {"customer_name": BUYER, "customer_phone": BUYER_PHONE, "paid_now": "600.00"}},
            key=True, expect=201)["credit"]["credit_id"]

        def owed() -> Decimal:
            return Decimal(owner.get(f"/api/v1/credits/{credit}")["owed"])

        def report() -> dict:
            day = kyiv_now().date()
            got = owner.get(f"/api/v1/reports/sales?date_from={day:%Y-%m-%d}&date_to={day:%Y-%m-%d}")
            return {s["store_name"]: {k: s.get(k) for k in ("sales", "debt_payments", "corrected_into_till", "money")}
                    for s in got["stores"]}

        phones = Phones(log)
        for key, tg, name in (("zoriana", ZORIANA_TG, "Зоряна"), ("oksana", SELLER_TG, "Оксана"),
                              ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        zoriana, oksana, owner_page = hands["zoriana"], hands["oksana"], hands["owner"]
        second_first = bc.count_drawer(zoriana, True, "500")
        main_first = bc.count_drawer(oksana, True, "1000")
        moved = server.psql(DAY_BACK, title="Staged: both first counts moved one business day back")
        log.write(f"\nThe closes now: `{moved}`")
        log.check(owed() == 2000 and "Перший підрахунок записано" in second_first
                  and "Перший підрахунок записано" in main_first,
                  f"{BUYER} owes SECOND {owed()}; {kyiv_now():%H:%M} the first counts: SECOND 500, MAIN 1 000, a "
                  "business day back")

        # --- part 2: SECOND blocked; Олена pays in cash at MAIN, marked «Картка» ------------
        log.write(f"\n# Part 2. SECOND blocked; {BUYER} pays 300 in cash at MAIN's till; Оксана taps «Картка»")
        blocked = set_state(owner, goods.second, "BLOCKED", "Перевірка в магазині у ТЦ")
        log.write(f"\nThe block's answer: {bs.answer(blocked)}")
        kw.opened(oksana)
        oksana.calls()
        pay_elsewhere(oksana, BUYER_PHONE, "300", "Картка")
        oksana.see(text(starts("Внесок записано")))
        time.sleep(2)
        posted = kw.posts(oksana.calls())
        log.check(blocked.status_code == 200 and sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 1
                  and owed() == 1700,
                  f"SECOND blocked; at MAIN's till Оксана takes 300 for {BUYER}'s debt of SECOND, marked «Картка»: "
                  f"recorded once; {BUYER} owes {owed()}")

        # --- part 3: MAIN's close finds the 300; the seller's own list after it ----------------
        log.write("\n# Part 3. Оксана closes MAIN's drawer, counting 1 300, and writes why; then her «Змінити спосіб "
                  "оплати»")
        kw.opened(oksana)
        closed, reasoned = close_with_reason(oksana, "1300", WHY)
        main_close = server.psql(
            "SELECT id::text || ' ' || counted::text || ' of ' || expected::text || ' (' || difference::text || ')' "
            f"FROM cash_close WHERE store_id = '{goods.main}' AND NOT is_opening;",
            title="MAIN's close, its id")
        close_id = main_close.split()[0] if main_close.strip() else ""
        kw.opened(oksana)
        mine = mine_after_close(oksana)
        log.write(f"\nMAIN's close: `{closed[:700]}`\n\nAfter the reason: `{reasoned[:400]}`\n\nHer «Змінити спосіб "
                  f"оплати» after the close: `{mine[:500]}`")
        log.check("Мало бути 1 000,00 грн" in closed and "Надлишок 300,00 грн" in closed
                  and main_close.endswith("1300.00 of 1000.00 (300.00)") and "Причину записано" in reasoned,
                  f"MAIN's close: «Мало бути 1 000,00 грн», «Надлишок 300,00 грн»; the reason written "
                  f"(`{main_close.split(' ', 1)[-1]}`)")
        log.check(NOTHING_MINE in mine,
                  f"after the close, Оксана's «Змінити спосіб оплати»: «{NOTHING_MINE}» — the fix is not hers to make")

        # --- part 4: the owner's fix, SECOND still blocked -------------------------------------
        log.write("\n# Part 4. SECOND still blocked: the owner, «Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб "
                  "оплати», card to cash")
        kw.opened(owner_page)
        owner_page.calls()
        listed, card, done = owner_way_to_cash(owner_page, "Магазин на Ринку")
        posted = kw.posts(owner_page.calls())
        fixed = server.psql(
            "SELECT CASE WHEN c.credit_entry_id IS NOT NULL THEN 'PAYMENT' ELSE 'OTHER' END || ' ' || "
            "coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || s.code || ' ' || "
            "coalesce(c.explains_close_id::text, 'explains nothing') "
            "FROM payment_correction c JOIN store s ON s.id = c.store_id;",
            title="The correction: what it corrects, from and to, at whose drawer, the close it explains")
        log.write(f"\nThe day's operations: `{listed[:500]}`\n\nThe card: `{card[:700]}`\n\nIt sent {posted}; then: "
                  f"`{done[:500]}`")
        log.check(sum(1 for c in posted if c.startswith("POST /api/v1/cash/corrections ") and c.endswith(" 201")) == 1
                  and "Пояснить різницю закриття" in card and "Спосіб оплати змінено: Картка → Готівка" in done
                  and bool(close_id) and fixed == f"PAYMENT CARD CASH 300.00 MAIN {close_id}",
                  "SECOND still blocked, the owner's fix: the card says «Пояснить різницю закриття …»; recorded once, "
                  f"at MAIN's drawer, explaining MAIN's close (`{fixed}`)")

        # --- part 5: the close read again -------------------------------------------------------
        log.write("\n# Part 5. MAIN's close read again: through the API, then «Закриття» on the owner's page")
        again = owner.get(f"/api/v1/cash/closes/{close_id}")
        shown = {k: again.get(k) for k in ("business_day", "expected", "counted", "difference", "reason", "explained",
                                           "unexplained", "card")}
        shown["explanations"] = [{k: e.get(k) for k in ("kind", "by")} for e in again.get("explanations", [])]
        log.write(f"\nThrough the API: {json.dumps(shown, ensure_ascii=False)}")
        history = closes_on_page(owner_page)
        log.write(f"\nOn the owner's page: `{history[:800]}`")
        log.check(str(again.get("difference")) == "300.00" and str(again.get("explained")) == "300.00"
                  and str(again.get("unexplained")) == "0.00" and again.get("reason") == WHY
                  and [e["kind"] for e in shown["explanations"]] == ["CORRECTION"]
                  and "Надлишок 300,00 грн" in history and "пояснено +300,00" in history,
                  "MAIN's close: its difference 300 explained by the owner's correction, nothing unexplained, her "
                  "reason kept; «Закриття» says «Надлишок 300,00 грн» and «пояснено +300,00»")

        # --- part 6: today's «Звіт про продажі»; SECOND trades again ------------------------------
        log.write("\n# Part 6. Today's «Звіт про продажі»: through the API, then on the owner's page; SECOND trades "
                  "again")
        figures = report()
        log.write(f"\nThrough the API, by store: {json.dumps(figures, ensure_ascii=False)}")
        kw.opened(owner_page)
        owner_page.tap(role("navigation", "Розділи"), role("button", "Гроші"))
        owner_page.tap(role("button", starts("Звіт про продажі")))
        owner_page.see(role("heading", starts("Звіт про продажі")))
        kw.pause()
        page = plain(kw.words(owner_page))
        log.write(f"\nOn the owner's page: `{page[:1500]}`")
        active = set_state(owner, goods.second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe owner lets SECOND trade again: {bs.answer(active)}")
        main_fig = figures.get("Магазин на Ринку", {})
        log.check(str(main_fig.get("debt_payments")) == "300.00" and str(main_fig.get("money")) == "300.00"
                  and "Готівка 300,00 600,00 900,00" in page and "Картка 0,00 0,00 0,00" in page
                  and active.status_code == 200,
                  "today's report: at «Магазин на Ринку» the 300 in «Готівка», «Картка» 0,00; «Магазин у ТЦ» only the "
                  "600 paid at its sale; SECOND trades again")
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

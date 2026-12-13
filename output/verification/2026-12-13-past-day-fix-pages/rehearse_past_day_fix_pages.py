"""Yesterday's payment, marked «Картка» though taken in cash and found at
yesterday's close, fixed today on the page by choosing «Вчора»; and
«Звіт про продажі» for yesterday and today on the owner's page. The items
the fix's next day left (elsewhere-fix-next-day-rehearsal-2026-12-13-
report.md, «Not rehearsed»: yesterday's operation chosen on the page, and
«Звіт»'s page for a past day), on one server at main's code.

The rules: the owner's and managers' correction is of a day — today,
yesterday, or another — each the drawer's day from 06:00 (G8); a closed
day's event explains that close's difference and changes no expected sum
now (G7, G43; `cash/Cash.tsx`, `CorrectStep`); in «Звіт» a day is the
store's own, and a correction counts on the day it is made, so a past day
never changes (owner decisions, 2026-10-02 and 2026-10-04;
`reports/sales.py`):

1. Through the API, the owner sells on credit at MAIN to Ірина Боржник,
   2 000, 500 paid now. Оксана makes MAIN's first count, 1 000, moved a
   business day back.
2. Оксана takes 300 from Ірина in cash and taps «Картка»; she closes the
   drawer counting 1 300 and writes why.
3. Staged: the payment moved one calendar day back, the closes one
   business day back: yesterday's payment, found at yesterday's close.
4. The owner's «Звіт про продажі» › «Вчора»: the 300 by card?
5. The owner's «Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб
   оплати», «Вчора»: the payment listed? «Готівка»: it explains
   yesterday's close?
6. «Звіт» › «Вчора» again: unchanged? «Сьогодні»: the fix, card −300?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_past_day_fix_pages.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import time
import uuid
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The owner's fix after the close, of the same night, and through it the way
# changed elsewhere and the runs before.
ce = _load("elsewhere_close_explained",
           HERE.parent / "2026-12-13-elsewhere-close-explained/rehearse_elsewhere_close_explained.py")
ew, ec, el, be, bc, bsm, bsp, bs, kr, kw, pages = (ce.ew, ce.ec, ce.el, ce.be, ce.bc, ce.bsm, ce.bsp, ce.bs, ce.kr,
                                                   ce.kw, ce.pages)
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-past-day-fix-pages-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = be.WORK = el.WORK = ec.WORK = ew.WORK = ce.WORK = WORK
plain, close_with_reason, closes_on_page = el.plain, ce.close_with_reason, ce.closes_on_page
DAY_BACK = bc.DAY_BACK
DEBTOR, DEBTOR_PHONE = "Ірина Боржник", "0671234567"
WHY = "Внесок прийняли готівкою, а позначили картку"
MAIN_NAME = "Магазин на Ринку"


def pay_by_card(hand: Hand, debtor: str, amount: str) -> None:
    """«Внесок», the debt, the sum, «Картка»."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Внесок"))
    hand.tap(role("button", starts(f"Відкрити борг: {debtor}")))
    for digit in amount:
        hand.tap(role("group", "Внесок"), role("button", digit))
    hand.tap(role("group", "Внесок"), role("button", "Картка"))


def report_page(hand: Hand, period: str) -> str:
    """«Гроші» › «Звіт про продажі», the period: its words."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("button", starts("Звіт про продажі")))
    hand.see(role("heading", starts("Звіт про продажі")))
    kw.pause()
    time.sleep(2)
    hand.tap(role("group", "Період"), role("button", period))
    time.sleep(3)
    kw.pause()
    return plain(kw.words(hand))


def fix_yesterday(hand: Hand, store: str) -> tuple[str, str, str]:
    """«Гроші» › «Каса · {store}», «Змінити спосіб оплати», «Вчора», its one
    operation, «Готівка», «Змінити на «Готівка»»: the list, the card, and
    the words after."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("navigation", "Гроші"), role("button", f"Каса · {store}"))
    hand.tap(role("button", starts("Змінити спосіб оплати")))
    hand.see(role("group", "Який день"))
    hand.tap(role("group", "Який день"), role("button", "Вчора"))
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
    log.write(f"# Rehearsal: yesterday's payment fixed today by choosing «Вчора», and «Звіт про продажі» for "
              f"yesterday and today, on the owner's page\n\nOne server at main, `{new}`; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; "
              "test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The "
              f"phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen "
              "in Kyiv's time, each with its own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; Ірина's debt; MAIN's first count -----------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; {DEBTOR}'s debt; MAIN's first count, a business day back")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран шоколад", "L", 2)
        choc, choc_l = goods.size("Лоран шоколад", "L")
        credit = owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": choc, "size_id": choc_l, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "2000.00"}], "payment_method": "CASH",
            "credit": {"customer_name": DEBTOR, "customer_phone": DEBTOR_PHONE, "paid_now": "500.00"}},
            key=True, expect=201)["credit"]["credit_id"]

        def owed() -> Decimal:
            return Decimal(owner.get(f"/api/v1/credits/{credit}")["owed"])

        def main_report(day) -> dict:
            got = owner.get(f"/api/v1/reports/sales?date_from={day:%Y-%m-%d}&date_to={day:%Y-%m-%d}")
            store = next(s for s in got["stores"] if s["store_name"] == MAIN_NAME)
            figures = {k: store[k] for k in ("debt_payments", "corrected_into_till", "money")}
            for way in store["ways"]:
                if way["method"] in ("CASH", "CARD"):
                    figures[way["method"]] = {k: way[k] for k in ("came_in", "corrected", "net")}
            return figures

        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana, owner_page = hands["oksana"], hands["owner"]
        first = bc.count_drawer(oksana, True, "1000")
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        log.write(f"\nThe closes now: `{moved}`")
        log.check(owed() == 1500 and "Перший підрахунок записано" in first,
                  f"{DEBTOR} owes {owed()}; {kyiv_now():%H:%M} MAIN's first count, 1 000, a business day back")

        # --- part 2: the payment marked «Картка»; the close --------------------------------------------
        log.write(f"\n# Part 2. {DEBTOR} pays 300 in cash; Оксана taps «Картка»; she closes counting 1 300")
        kw.opened(oksana)
        oksana.calls()
        pay_by_card(oksana, DEBTOR, "300")
        oksana.see(text(starts("Внесок записано")))
        time.sleep(2)
        kw.pause()
        posted = kw.posts(oksana.calls())
        kw.opened(oksana)
        closed, reasoned = close_with_reason(oksana, "1300", WHY)
        main_close = server.psql(
            "SELECT id::text || ' ' || counted::text || ' of ' || expected::text || ' (' || difference::text || ')' "
            f"FROM cash_close WHERE store_id = '{goods.main}' AND NOT is_opening;",
            title="MAIN's close, its id")
        close_id = main_close.split()[0] if main_close.strip() else ""
        log.write(f"\nIt sent {posted}\n\nThe close: `{closed[:500]}`")
        log.check(sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 1 and owed() == 1200
                  and "Надлишок 300,00 грн" in closed and main_close.endswith("1300.00 of 1000.00 (300.00)")
                  and "Причину записано" in reasoned,
                  f"the payment by «Картка» recorded once ({DEBTOR} owes {owed()}); the close: «Надлишок 300,00 грн», "
                  "the reason written")

        # --- part 3: staged a day back -------------------------------------------------------------------
        log.write("\n# Part 3. Staged: the payment one calendar day back, the closes one business day back")
        staged = server.psql(
            "SET session_replication_role = replica;\n"
            "UPDATE credit_entry SET created_at = created_at - interval '1 day' WHERE kind = 'PAYMENT' "
            f"AND credit_id = '{credit}' AND amount = 300;\n"
            "SELECT to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') FROM credit_entry "
            f"WHERE kind = 'PAYMENT' AND credit_id = '{credit}' AND amount = 300;",
            title="Staged: Ірина's payment of 300 moved one calendar day back").splitlines()[-1]
        moved = server.psql(DAY_BACK, title="Staged: the closes moved one business day back again")
        today = kyiv_now().date()
        yesterday = today - timedelta(days=1)
        closed_day = server.psql(f"SELECT business_day FROM cash_close WHERE id = '{close_id}';",
                                 title="The close's business day now")
        log.write(f"\nThe payment now: `{staged}`; the closes: `{moved}`")
        log.check(staged.startswith(f"{yesterday:%Y-%m-%d} ") and bool(closed_day),
                  f"the payment taken {staged}, the close of the business day {closed_day}")

        # --- part 4: yesterday's «Звіт» on the owner's page -------------------------------------------------
        log.write("\n# Part 4. The owner's «Звіт про продажі» › «Вчора»")
        kw.opened(owner_page)
        before_page = report_page(owner_page, "Вчора")
        before_api = main_report(yesterday)
        log.write(f"\nThe page: `{before_page[:1500]}`\n\nThrough the API, {MAIN_NAME}: "
                  f"{json.dumps(before_api, ensure_ascii=False)}")
        log.check("Картка 300,00 0,00 300,00" in before_page and "Внески за борг 300,00 0,00 300,00" in before_page
                  and before_api["CARD"]["net"] == "300.00",
                  "yesterday's «Звіт» on the page: «Внески за борг» 300 and «Картка» 300 at MAIN")

        # --- part 5: the fix, «Вчора» chosen -----------------------------------------------------------------
        log.write("\n# Part 5. The owner: «Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб оплати», «Вчора», the "
                  "payment, «Готівка»")
        kw.opened(owner_page)
        owner_page.calls()
        listed, card, done = fix_yesterday(owner_page, MAIN_NAME)
        posted = kw.posts(owner_page.calls())
        fixed = server.psql(
            "SELECT coalesce(from_method, '-') || ' ' || to_method || ' ' || amount::text || ' ' || "
            "coalesce(explains_close_id::text, 'explains nothing') FROM payment_correction;",
            title="The correction: from and to, the close it explains")
        explained = owner.get(f"/api/v1/cash/closes/{close_id}")
        log.write(f"\nYesterday's operations: `{listed[:400]}`\n\nThe card: `{card[:600]}`\n\nIt sent {posted}; then: "
                  f"`{done[:400]}`\n\nThe close through the API: explained {explained.get('explained')}, unexplained "
                  f"{explained.get('unexplained')}")
        log.check("Внесок" in listed and "300,00 грн" in listed and f"закриття {closed_day[8:10]}.{closed_day[5:7]}" in listed
                  and "Зараз: Картка" in card
                  and "Пояснить різницю закриття" in card
                  and sum(1 for c in posted if c.startswith("POST /api/v1/cash/corrections ") and c.endswith(" 201")) == 1
                  and fixed == f"CARD CASH 300.00 {close_id}" and str(explained.get("explained")) == "300.00"
                  and str(explained.get("unexplained")) == "0.00",
                  "«Вчора» lists the payment, with yesterday's close and no buyer's name; its card says «Зараз: Картка», «Пояснить різницю закриття …»; recorded "
                  f"once, explaining yesterday's close (`{fixed}`), nothing left unexplained")

        # --- part 6: «Звіт» again ---------------------------------------------------------------------------
        log.write("\n# Part 6. «Звіт про продажі» › «Вчора» again, then «Сьогодні»")
        kw.opened(owner_page)
        after_page = report_page(owner_page, "Вчора")
        kw.opened(owner_page)
        today_page = report_page(owner_page, "Сьогодні")
        after_api, today_api = main_report(yesterday), main_report(today)
        log.write(f"\nYesterday's page: `{after_page[:1500]}`\n\nToday's page: `{today_page[:1500]}`\n\nThrough the "
                  f"API, {MAIN_NAME}: yesterday {json.dumps(after_api, ensure_ascii=False)}; today "
                  f"{json.dumps(today_api, ensure_ascii=False)}")
        log.check(after_api == before_api and "Картка 300,00 0,00 300,00" in after_page,
                  "yesterday's «Звіт» unchanged, on the page and through the API")
        log.check(today_api["CARD"] == {"came_in": "0.00", "corrected": "-300.00", "net": "-300.00"}
                  and today_api["CASH"]["corrected"] == "300.00" and "Картка −300,00 0,00 −300,00" in today_page,
                  "today's «Звіт»: the fix on its own day, «Картка» −300 at MAIN, the cash +300")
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

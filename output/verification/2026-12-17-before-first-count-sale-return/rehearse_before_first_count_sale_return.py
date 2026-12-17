"""A sale and a return taken before the store's first count, each marked
«Картка» though the money was cash, found later and fixed by the owner
choosing their days on «Інший день»'s calendar. The items a run of
2026-12-16 left (before-first-count-fix-rehearsal-2026-12-16-report.md,
«Not rehearsed»: the owner fixing; a sale or a return rather than a
payment), on one server at main's code, the first run since the first
count's words were fixed (#305).

The rules: the owner's and managers' correction is of a day — today,
yesterday, or another chosen on a calendar — each the drawer's day from
06:00 (G8; `cash/Cash.tsx`, `CorrectStep`); the owner or a manager corrects
any money row with a period — a sale, a debt's payment or a refund — any
time, while the store trades (ADR-0012 §7); a money row's period is its
drawer's next close's, so money taken before any close is in the period the
store's first count closes (`birka_drawer_period`, revision 0035); a
correction of a closed period changes no period's expected cash (§7); an
opening count records what was counted, with no expected sum and no
difference (§4.8), so a correction falling to it says it was before the
first count and moves no sum in the drawer, never that it explains a
difference (§7, 2026-12-16); in «Звіт» a correction counts on the day it is
made — a refund's the other way, its money having gone out — and a past day
never changes (§7; `reports/sales.py`).

1. Through the API, Оксана sells at MAIN «Лоран шоколад» L for 1 200 by
   «Картка», the buyer having paid cash; then another for 800 in cash,
   returned at once, the refund by «Картка», the money having gone back in
   cash. Then, on her phone, she makes MAIN's first count, 1 000.
2. Staged: the first sale three calendar days back, the second and its
   return two, the first count one business day back: both of days before
   the store's first count.
3. The owner, on her phone, at «Гроші» › «Каса · Магазин на Ринку»,
   «Змінити спосіб оплати», «Інший день»: the sale's day, the sale,
   «Готівка»; then the return's day, the return, «Готівка». Each listed in
   the first count's period and changeable? What the card and the answer
   say? Recorded by her, naming the first count? The first count through
   the API and opened on «Закриття · Магазин на Ринку».
4. Оксана closes MAIN's drawer counting 1 000: today's expected not moved?
   Today's report: cash +1 200 − 800, card the opposite? Each day's report
   unchanged?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_before_first_count_sale_return.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The payment before the first count, of 2026-12-16, and through it a
# manager's fix of an older day and the runs before.
bf = _load("before_first_count_fix",
           HERE.parent / "2026-12-16-before-first-count-fix/rehearse_before_first_count_fix.py")
od, pd, ce, bc, kr, kw, pages = bf.od, bf.pd, bf.ce, bf.bc, bf.kr, bf.kw, bf.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG
role, label, text, starts = kr.role, kr.label, kr.text, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-before-first-count-sale-return-1217"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ce.bs.asp.ksc.WORK = ce.bs.WORK = ce.bsp.WORK = ce.bsm.WORK = WORK
bc.bos.WORK = bc.WORK = ce.be.WORK = ce.el.WORK = ce.ec.WORK = ce.ew.WORK = ce.WORK = pd.WORK = od.WORK = WORK
bf.WORK = WORK
plain, dd_mm, first_count_on_page = bf.plain, bf.dd_mm, bf.first_count_on_page
DAY_BACK, MAIN_NAME = bf.DAY_BACK, bf.MAIN_NAME
EXPLAINS = "різницю закриття"


def fix_on_day(hand: Hand, store: str, day: str, what: str) -> tuple[str, str, str]:
    """«Гроші» › «Каса · {store}», «Змінити спосіб оплати», «Інший день», the
    day on the calendar, the operation whose title starts with `what`,
    «Готівка», «Змінити на «Готівка»»: the list, the card, and the words
    after."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("navigation", "Гроші"), role("button", f"Каса · {store}"))
    hand.tap(role("button", starts("Змінити спосіб оплати")))
    hand.see(role("group", "Який день"))
    hand.tap(role("group", "Який день"), role("button", "Інший день"))
    hand.type_in(day, label("День"))
    hand.see(role("list", "Операції дня"))
    kw.pause()
    listed = plain(hand.phones.do("text", phone=hand.phone, loc=[role("list", "Операції дня")]))
    hand.tap(role("list", "Операції дня"), role("button", starts(what)))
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
    log.write(f"# Rehearsal: a sale and a return of days before the store's first count, fixed by the owner "
              f"choosing their days on «Інший день»\n\nOne server at main, `{new}`; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/"
              f"{HTTPS}; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's "
              f"loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a "
              "Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; a sale and a return before any count; the first count --------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; before any count, Оксана's sale of 1 200 marked "
                  "«Картка», and a sale of 800 returned, the refund marked «Картка»; then MAIN's first count")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран шоколад", "L", 3)
        choc, choc_l = goods.size("Лоран шоколад", "L")
        seller = Phone(SELLER_TG, "Оксана")

        def sell(price: str, way: str) -> dict:
            return seller.ok("POST", "/api/v1/sales", {
                "store_id": goods.main, "command_id": str(uuid.uuid4()),
                "lines": [{"product_variant_id": choc, "size_id": choc_l, "source_location_id": goods.shared,
                           "quantity": 1, "unit_price": price}], "payment_method": way},
                key=True, expect=201)

        sold = sell("1200.00", "CARD")
        returned = sell("800.00", "CASH")
        refund = seller.ok("POST", f"/api/v1/sales/{returned['id']}/refunds", {
            "command_id": str(uuid.uuid4()), "payment_method": "CARD",
            "lines": [{"sale_item_id": returned["items"][0]["id"], "quantity": 1, "restock": True,
                       "condition": "INTACT"}]}, key=True, expect=201)
        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana, owner_page = hands["oksana"], hands["owner"]
        first = bc.count_drawer(oksana, True, "1000")
        rows = server.psql(
            "SELECT string_agg(what, ', ' ORDER BY at) FROM ("
            "SELECT s.sold_at AS at, 'sale ' || s.total::text || ' ' || s.payment_method || ' period ' || "
            f"s.drawer_period AS what FROM sale s WHERE s.store_id = '{goods.main}' "
            "UNION ALL SELECT r.created_at, 'refund ' || r.total_amount::text || ' ' || r.payment_method || "
            f"' period ' || r.drawer_period FROM refund r WHERE r.store_id = '{goods.main}') x;",
            title="MAIN's sales and refunds: way and drawer period")
        opening = server.psql(
            f"SELECT id || ' ' || number || ' ' || is_opening FROM cash_close WHERE store_id = '{goods.main}';",
            title="MAIN's closes: id, number, opening")
        opening_id = opening.split()[0] if opening else ""
        log.write(f"\nThe first count: `{plain(first)[:300]}`\n\nMAIN's money rows: `{rows}`; MAIN's closes: "
                  f"`{opening}`")
        log.check("Перший підрахунок записано" in first and opening.endswith(" 1 true")
                  and rows == "sale 1200.00 CARD period 1, sale 800.00 CASH period 1, refund 800.00 CARD period 1",
                  "before any count, the sale by «Картка», the sale in cash and its refund by «Картка» recorded; "
                  f"MAIN's first count, 1 000, is close № 1, and all three are in its period (`{rows}`)")

        # --- part 2: staged -----------------------------------------------------------------------
        log.write("\n# Part 2. Staged: the first sale three calendar days back, the second and its return two, the "
                  "first count one business day back")
        day_of = ("to_char({c} AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') || ' ' || "
                  "(({c} AT TIME ZONE 'Europe/Kyiv') - interval '6 hours')::date")
        staged = server.psql(
            "SET session_replication_role = replica;\n"
            "UPDATE sale SET sold_at = sold_at - interval '3 days', created_at = created_at - interval '3 days' "
            f"WHERE id = '{sold['id']}';\n"
            "UPDATE sale SET sold_at = sold_at - interval '2 days', created_at = created_at - interval '2 days' "
            f"WHERE id = '{returned['id']}';\n"
            f"UPDATE refund SET created_at = created_at - interval '2 days' WHERE id = '{refund['id']}';\n"
            f"SELECT {day_of.format(c='sold_at')} FROM sale WHERE id = '{sold['id']}' UNION ALL "
            f"SELECT {day_of.format(c='created_at')} FROM refund WHERE id = '{refund['id']}';",
            title="Staged: the sale three days back, the returned sale and its refund two; their drawer's days"
        ).splitlines()[-2:]
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        (sold_at, sold_day), (refunded_at, refunded_day) = (line.rsplit(" ", 1) for line in staged)
        counted_day = server.psql(f"SELECT business_day FROM cash_close WHERE id = '{opening_id}';",
                                  title="The first count's business day now")
        log.write(f"\nThe sale now: `{sold_at}`, the drawer's day {sold_day}; the refund: `{refunded_at}`, the "
                  f"drawer's day {refunded_day}; the closes: `{moved}`")
        log.check(bool(counted_day) and sold_day < refunded_day < counted_day,
                  f"the sale of {sold_day} and the refund of {refunded_day}: days before the first count's "
                  f"{counted_day}")
        note = f"Це було до першого підрахунку {dd_mm(counted_day)}"

        # --- part 3: the owner's fixes, «Інший день» ----------------------------------------------
        log.write(f"\n# Part 3. The owner: «Змінити спосіб оплати», «Інший день», {sold_day}, the sale, «Готівка»; "
                  f"then {refunded_day}, the return, «Готівка»; the first count read after")
        fixed: dict[str, tuple[str, str, str, list[str]]] = {}
        for what, day in (("Продаж", sold_day), ("Повернення", refunded_day)):
            kw.opened(owner_page)
            owner_page.calls()
            listed, card, done = fix_on_day(owner_page, MAIN_NAME, day, what)
            posted = kw.posts(owner_page.calls())
            fixed[what] = (listed, card, done, posted)
            log.write(f"\n«{what}», {day}. The day's operations: `{listed[:400]}`\n\nThe card: `{card[:700]}`\n\n"
                      f"It sent {posted}; then: `{done[:400]}`")
        corrections = server.psql(
            "SELECT string_agg(coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || "
            "c.direction || ' ' || coalesce(c.explains_close_id::text, 'explains nothing') || ' ' || u.display_name, "
            "', ' ORDER BY c.created_at) FROM payment_correction c JOIN app_user u ON u.id = c.actor_user_id;",
            title="The corrections: from and to, direction, the close each explains, by whom")
        log.write(f"\nThe corrections: `{corrections}`")
        listed, card, done, posted = fixed["Продаж"]
        log.check(listed.startswith("Продаж") and "1 200,00 грн" in listed
                  and f"перший підрахунок {dd_mm(counted_day)}" in listed and "змінити не можна" not in listed
                  and "Зараз: Картка" in card and f"{note} — суму в касі не змінить" in card
                  and f"{note} — суму в касі не змінює." in done and EXPLAINS not in card + done
                  and sum(1 for c in posted if c.startswith("POST /api/v1/cash/corrections ") and c.endswith(" 201")) == 1,
                  f"the sale on {sold_day}: listed in the first count's period («перший підрахунок "
                  f"{dd_mm(counted_day)}»), changeable; the card and the answer say it was before the first count and "
                  "moves no sum in the drawer, nothing of a difference; recorded once")
        listed, card, done, posted = fixed["Повернення"]
        log.check("Повернення" in listed and "800,00 грн" in listed
                  and f"перший підрахунок {dd_mm(counted_day)}" in listed and "змінити не можна" not in listed
                  and "Зараз: Картка" in card and f"{note} — суму в касі не змінить" in card
                  and f"{note} — суму в касі не змінює." in done and EXPLAINS not in card + done
                  and sum(1 for c in posted if c.startswith("POST /api/v1/cash/corrections ") and c.endswith(" 201")) == 1,
                  f"the return on {refunded_day}: listed in the first count's period, changeable; the same words; "
                  "recorded once")
        log.check(corrections == f"CARD CASH 1200.00 IN {opening_id} Власниця, "
                                 f"CARD CASH 800.00 OUT {opening_id} Власниця",
                  "both recorded by the owner, the sale's money in and the refund's out, each naming the first count, "
                  f"the close of its period (`{corrections}`)")
        count = owner.get(f"/api/v1/cash/closes/{opening_id}")
        shown = {k: count.get(k) for k in ("opening", "business_day", "counted", "expected", "difference",
                                           "explained", "unexplained")}
        shown["explanations"] = [{k: e.get(k) for k in ("kind", "by", "cash")} for e in count.get("explanations", [])]
        kw.opened(owner_page)
        history, opened = first_count_on_page(owner_page, counted_day)
        tree = owner_page.screen()
        log.write(f"\nThe first count through the API: {json.dumps(shown, ensure_ascii=False)}\n\n«Закриття · "
                  f"{MAIN_NAME}»: `{history[:500]}`\n\nThe first count opened: `{opened[:900]}`\n\nIts lists, as a "
                  f"reader hears them: {[line.strip() for line in tree.splitlines() if '- list ' in line]}")
        log.check(count.get("opening") is True and count.get("expected") is None and count.get("difference") is None
                  and count.get("unexplained") is None and str(count.get("counted")) == "1000.00"
                  and 'list "Що змінили після підрахунку"' in tree and "Що пояснює різницю" not in tree
                  and EXPLAINS not in opened,
                  "the first count: no expected sum, no difference, nothing unexplained, 1 000 counted; opened, the "
                  "fixes under it are what was changed after the count, never what explains a difference")

        # --- part 4: today's close; the reports ----------------------------------------------------
        log.write("\n# Part 4. Оксана closes MAIN's drawer counting 1 000; today's report and the two days', "
                  "through the API")
        kw.opened(oksana)
        closed = plain(bc.count_drawer(oksana, False, "1000"))
        log.write(f"\nHer close: `{closed[:700]}`")
        log.check("Мало бути 1 000,00 грн" in closed and "Збіглося до копійки" in closed,
                  "today's close: «Мало бути 1 000,00 грн», the first count's, «Збіглося до копійки»: the fixes "
                  "moved no expected cash")

        def ways_on(day: str) -> dict[str, dict[str, str]]:
            got = owner.get(f"/api/v1/reports/sales?date_from={day}&date_to={day}")
            fig = next((s for s in got["stores"] if s["store_id"] == goods.main), {"ways": []})
            return {w["method"]: {k: str(w[k]) for k in ("came_in", "went_out", "corrected")} for w in fig["ways"]}

        today = ways_on(f"{kyiv_now():%Y-%m-%d}")
        then_sold, then_refunded = ways_on(sold_at[:10]), ways_on(refunded_at[:10])
        log.write(f"\nToday's report at MAIN, by way: {today}\n\nThe report of {sold_at[:10]}, the sale's day: "
                  f"{then_sold}\n\nThe report of {refunded_at[:10]}, the return's day: {then_refunded}")
        log.check(today.get("CASH", {}).get("corrected") == "400.00"
                  and today.get("CARD", {}).get("corrected") == "-400.00"
                  and then_sold.get("CARD") == {"came_in": "1200.00", "went_out": "0.00", "corrected": "0.00"}
                  and then_refunded.get("CARD") == {"came_in": "0.00", "went_out": "800.00", "corrected": "0.00"}
                  and then_refunded.get("CASH", {}).get("came_in") == "800.00",
                  "today's report: cash +1 200 − 800 = 400, card the opposite; the sale's day keeps it by card, the "
                  "return's day its refund by card, unchanged")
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

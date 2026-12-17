"""Two operations of days before the stores' first counts, each marked
«Картка» though the money was cash, found later and fixed by a manager
choosing its day on «Інший день»: a sale at MAIN, fixed by Лариса, MAIN's
manager; and a return of a MAIN sale taken at SECOND, fixed by Ліна,
SECOND's manager. The items a run of 2026-12-17 left
(before-first-count-sale-return-rehearsal-2026-12-17-report.md, «Not
rehearsed»: a manager fixing a sale or a return before the first count; a
return taken at another store before either store's first count), on one
server at main's code.

The rules: the owner's and managers' correction is of a day — today,
yesterday, or another chosen on a calendar — each the drawer's day from
06:00 (G8; `cash/Cash.tsx`, `CorrectStep`); the owner or a manager corrects
any money row with a period at its drawer, any time, while the store trades
(ADR-0012 §7); any store of the network may take goods back, and the store
taking them hands the money back (owner decisions, 2026-10-01;
`refunds/service.py`, `taken_at_store_id`), so the return's period is that
drawer's;
money taken before a drawer's first close is in the period its first count
closes (`birka_drawer_period`, revision 0035); a correction of a closed
period changes no expected cash (§7); an opening count has no expected sum
and no difference (§4.8), so a correction falling to it says it was before
the first count and moves no sum in the drawer (§7, 2026-12-16); in «Звіт»
a correction counts on the day it is made, at the store whose till the
money went through, a refund's the other way, and a past day never changes
(§7; `reports/sales.py`). «Звіт» reads calendar days in the store's zone.

1. Through the API, before any count: Оксана sells at MAIN «Лоран шоколад»
   L for 1 200 by «Картка», the buyer having paid cash; then another for
   900 in cash, which Зоряна takes back at SECOND, the refund by «Картка»,
   the money having gone back in cash from SECOND's drawer; the goods go
   back to the network's warehouse they were sold from, which SECOND
   reaches. Then, on their phones, Зоряна makes SECOND's first count, 500,
   and Оксана MAIN's, 1 000.
2. Staged: the first sale three calendar days back, the second and its
   return two, both first counts one business day back.
3. Лариса, MAIN's manager, on her phone: «Гроші» › «Каса · Магазин на
   Ринку», «Змінити спосіб оплати», «Інший день», the sale's day, the sale,
   «Готівка». Ліна, SECOND's manager: «Каса · Магазин у ТЦ», the return's
   day, the return, «Готівка». Each listed in its store's first count's
   period and changeable? What the card and the answer say? Recorded by
   each, at the drawer that took the money, naming that drawer's first
   count? Both first counts through the API; SECOND's opened by Ліна.
4. Оксана closes MAIN counting 1 000, Зоряна SECOND counting 500: neither
   expected moved? Today's report: MAIN cash +1 200 and card −1 200; SECOND
   cash −900 and card +900? The past days unchanged?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

The first run stopped at the return: the script named SECOND's own
warehouse, and intact goods go back to the warehouse they were sold from
when the store taking them reaches it (`refunds/service.py`), as the
network's does: the script's miss. Kept beside the evidence as
first-run.md.

Usage: rehearse_before_first_count_elsewhere_manager.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import json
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


# The owner's fix of a sale and a return before the first count, of
# 2026-12-17, and through it the payment's of 2026-12-16 and the runs before.
sr = _load("before_first_count_sale_return",
           HERE.parent / "2026-12-17-before-first-count-sale-return/rehearse_before_first_count_sale_return.py")
bf, od, pd, ce, bc, kr, kw, pages = sr.bf, sr.od, sr.pd, sr.ce, sr.bc, sr.kr, sr.kw, sr.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG
LARYSA_TG, ZORIANA_TG, LINA_TG = kr.LARYSA_TG, kr.ZORIANA_TG, ce.bsp.LINA_TG
role, text, starts = kr.role, kr.text, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-before-first-count-elsewhere-manager-1218"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ce.bs.asp.ksc.WORK = ce.bs.WORK = ce.bsp.WORK = ce.bsm.WORK = WORK
bc.bos.WORK = bc.WORK = ce.be.WORK = ce.el.WORK = ce.ec.WORK = ce.ew.WORK = ce.WORK = pd.WORK = od.WORK = WORK
bf.WORK = sr.WORK = WORK
plain, dd_mm, fix_on_day, EXPLAINS = sr.plain, sr.dd_mm, sr.fix_on_day, sr.EXPLAINS
DAY_BACK, MAIN_NAME = sr.DAY_BACK, sr.MAIN_NAME
SECOND_NAME = "Магазин у ТЦ"


def count_on_page(hand: Hand, store: str, day: str) -> tuple[str, str, str]:
    """«Гроші» › «Закриття · {store}», the close of `day` opened: the list's
    words, the close's words, and its tree as a reader hears it."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("navigation", "Гроші"), role("button", f"Закриття · {store}"))
    hand.see(role("list", "Закриття каси"))
    time.sleep(2)
    kw.pause()
    listed = plain(hand.phones.do("text", phone=hand.phone, loc=[role("list", "Закриття каси")]))
    hand.tap(role("listitem", f"Закриття {dd_mm(day)}"), role("button"))
    time.sleep(2)
    kw.pause()
    return listed, plain(kw.words(hand)), hand.screen()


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
    log.write(f"# Rehearsal: a sale at MAIN and a return taken at SECOND, of days before the stores' first counts, "
              f"each fixed by its store's manager on «Інший день»\n\nOne server at main, `{new}`; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/"
              f"{HTTPS}; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's "
              f"loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a "
              "Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; a sale at MAIN, a return at SECOND, before any count; the counts -----
        log.write(f"\n# Part 1. Installed at main, `{new}`; Ліна, SECOND's manager; before any count, Оксана's sale "
                  "of 1 200 marked «Картка», and a sale of 900 taken back at SECOND, the refund marked «Картка»; then "
                  "each store's first count")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {LINA_TG} --store SECOND --role MANAGER "
                  "--name \"Ліна\"", title="Install step 7 again: Ліна, a manager of SECOND")
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран шоколад", "L", 3)
        choc, choc_l = goods.size("Лоран шоколад", "L")
        seller, zoriana_api = Phone(SELLER_TG, "Оксана"), Phone(ZORIANA_TG, "Зоряна")

        def sell(price: str, way: str) -> dict:
            return seller.ok("POST", "/api/v1/sales", {
                "store_id": goods.main, "command_id": str(uuid.uuid4()),
                "lines": [{"product_variant_id": choc, "size_id": choc_l, "source_location_id": goods.shared,
                           "quantity": 1, "unit_price": price}], "payment_method": way},
                key=True, expect=201)

        sold = sell("1200.00", "CARD")
        returned = sell("900.00", "CASH")
        refund = zoriana_api.ok("POST", f"/api/v1/sales/{returned['id']}/refunds", {
            "command_id": str(uuid.uuid4()), "store_id": goods.second, "payment_method": "CARD",
            "lines": [{"sale_item_id": returned["items"][0]["id"], "quantity": 1, "restock": True,
                       "condition": "INTACT"}]}, key=True, expect=201)
        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("zoriana", ZORIANA_TG, "Зоряна"),
                              ("larysa", LARYSA_TG, "Лариса"), ("lina", LINA_TG, "Ліна")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana, zoriana, larysa, lina = hands["oksana"], hands["zoriana"], hands["larysa"], hands["lina"]
        second_first = bc.count_drawer(zoriana, True, "500")
        main_first = bc.count_drawer(oksana, True, "1000")
        store_of = f"CASE {{c}} WHEN '{goods.main}' THEN 'MAIN' WHEN '{goods.second}' THEN 'SECOND' END"
        rows = server.psql(
            "SELECT string_agg(what, ', ' ORDER BY at) FROM ("
            "SELECT s.sold_at AS at, 'sale ' || s.total::text || ' ' || s.payment_method || ' at ' || "
            f"{store_of.format(c='s.store_id')} || ' period ' || s.drawer_period AS what FROM sale s "
            "UNION ALL SELECT r.created_at, 'refund ' || r.total_amount::text || ' ' || r.payment_method || "
            f"' at ' || {store_of.format(c='coalesce(r.taken_at_store_id, r.store_id)')} || ' period ' || "
            "r.drawer_period FROM refund r) x;",
            title="The sales and refunds: way, the drawer that took the money, its period")
        closes = server.psql(
            f"SELECT string_agg({store_of.format(c='store_id')} || ' ' || number || ' ' || is_opening, ', ' "
            "ORDER BY store_id = '" + goods.second + "' DESC) FROM cash_close;",
            title="The closes: store, number, opening")
        openings = server.psql(
            f"SELECT {store_of.format(c='store_id')} || ' ' || id FROM cash_close WHERE is_opening;",
            title="The first counts' ids").splitlines()
        opening = dict(line.split(" ", 1) for line in openings if " " in line)
        log.write(f"\nSECOND's first count: `{plain(second_first)[:300]}`\n\nMAIN's: `{plain(main_first)[:300]}`\n\n"
                  f"The money rows: `{rows}`; the closes: `{closes}`")
        log.check("Перший підрахунок записано" in second_first and "Перший підрахунок записано" in main_first
                  and closes == "SECOND 1 true, MAIN 1 true"
                  and rows == "sale 1200.00 CARD at MAIN period 1, sale 900.00 CASH at MAIN period 1, "
                              "refund 900.00 CARD at SECOND period 1",
                  "before any count, the sale by «Картка» and the sale in cash at MAIN, the return taken at SECOND "
                  "by «Картка», in SECOND's drawer; each store's first count is its close № 1, and each row is in "
                  f"its own drawer's first period (`{rows}`)")

        # --- part 2: staged -----------------------------------------------------------------------
        log.write("\n# Part 2. Staged: the first sale three calendar days back, the second and its return two, "
                  "both first counts one business day back")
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
        moved = server.psql(DAY_BACK, title="Staged: both first counts moved one business day back")
        (sold_at, sold_day), (refunded_at, refunded_day) = (line.rsplit(" ", 1) for line in staged)
        counted = dict(line.split(" ", 1) for line in server.psql(
            f"SELECT {store_of.format(c='store_id')} || ' ' || business_day FROM cash_close WHERE is_opening;",
            title="The first counts' business days now").splitlines() if " " in line)
        log.write(f"\nThe sale now: `{sold_at}`, the drawer's day {sold_day}; the refund: `{refunded_at}`, the "
                  f"drawer's day {refunded_day}; the closes: `{moved}`")
        main_day, second_day = counted.get("MAIN", ""), counted.get("SECOND", "")
        log.check(bool(main_day) and bool(second_day) and sold_day < main_day and refunded_day < second_day,
                  f"the sale of {sold_day}, before MAIN's first count of {main_day}; the return of {refunded_day}, "
                  f"before SECOND's first count of {second_day}")

        # --- part 3: each manager's fix, «Інший день» ---------------------------------------------
        log.write(f"\n# Part 3. Лариса, MAIN's manager: «Інший день», {sold_day}, the sale, «Готівка». Ліна, "
                  f"SECOND's manager: «Інший день», {refunded_day}, the return, «Готівка». The first counts read "
                  "after")
        fixed: dict[str, tuple[str, str, str, list[str]]] = {}
        for hand, store, what, day in ((larysa, MAIN_NAME, "Продаж", sold_day),
                                       (lina, SECOND_NAME, "Повернення", refunded_day)):
            kw.opened(hand)
            hand.calls()
            listed, card, done = fix_on_day(hand, store, day, what)
            posted = kw.posts(hand.calls())
            fixed[what] = (listed, card, done, posted)
            log.write(f"\n«{what}» at {store}, {day}. The day's operations: `{listed[:400]}`\n\nThe card: "
                      f"`{card[:700]}`\n\nIt sent {posted}; then: `{done[:400]}`")
        corrections = server.psql(
            "SELECT string_agg(coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || "
            f"c.direction || ' at ' || {store_of.format(c='c.store_id')} || ' explains ' || "
            f"coalesce({store_of.format(c='k.store_id')} || ' ' || k.number || ' ' || k.is_opening, 'nothing') || "
            "' ' || u.display_name, ', ' ORDER BY c.created_at) FROM payment_correction c "
            "JOIN app_user u ON u.id = c.actor_user_id LEFT JOIN cash_close k ON k.id = c.explains_close_id;",
            title="The corrections: from and to, direction, the drawer, the close each explains, by whom")
        log.write(f"\nThe corrections: `{corrections}`")
        for what, sum_, day, name in (("Продаж", "1 200,00 грн", main_day, "Лариса"),
                                      ("Повернення", "900,00 грн", second_day, "Ліна")):
            listed, card, done, posted = fixed[what]
            note = f"Це було до першого підрахунку {dd_mm(day)}"
            log.check(listed.startswith(what) and sum_ in listed and f"перший підрахунок {dd_mm(day)}" in listed
                      and "змінити не можна" not in listed
                      and "Зараз: Картка" in card and f"{note} — суму в касі не змінить" in card
                      and f"{note} — суму в касі не змінює." in done and EXPLAINS not in card + done
                      and sum(1 for c in posted
                              if c.startswith("POST /api/v1/cash/corrections ") and c.endswith(" 201")) == 1,
                      f"{name}'s «{what}»: listed in her store's first count's period («перший підрахунок "
                      f"{dd_mm(day)}»), changeable; the card and the answer say it was before the first count and "
                      "moves no sum in the drawer, nothing of a difference; recorded once")
        log.check(corrections == "CARD CASH 1200.00 IN at MAIN explains MAIN 1 true Лариса, "
                                 "CARD CASH 900.00 OUT at SECOND explains SECOND 1 true Ліна",
                  "the sale's fix by Лариса at MAIN's drawer, naming MAIN's first count; the return's by Ліна at "
                  f"SECOND's, the drawer that paid it back, naming SECOND's first count (`{corrections}`)")
        shown = {}
        for code in ("MAIN", "SECOND"):
            count = owner.get(f"/api/v1/cash/closes/{opening.get(code, '')}")
            shown[code] = {k: count.get(k) for k in ("opening", "business_day", "counted", "expected", "difference",
                                                     "explained", "unexplained")}
            shown[code]["explanations"] = [{k: e.get(k) for k in ("kind", "by", "cash")}
                                           for e in count.get("explanations", [])]
        kw.opened(lina)
        history, opened, tree = count_on_page(lina, SECOND_NAME, second_day)
        log.write(f"\nThe first counts through the API: {json.dumps(shown, ensure_ascii=False)}\n\n«Закриття · "
                  f"{SECOND_NAME}»: `{history[:400]}`\n\nSECOND's first count opened: `{opened[:900]}`\n\nIts "
                  f"lists, as a reader hears them: {[line.strip() for line in tree.splitlines() if '- list ' in line]}")
        log.check(all(s.get("opening") is True and s.get("expected") is None and s.get("difference") is None
                      and s.get("unexplained") is None for s in shown.values())
                  and str(shown["MAIN"].get("counted")) == "1000.00" and str(shown["SECOND"].get("counted")) == "500.00"
                  and 'list "Що змінили після підрахунку"' in tree and "Що пояснює різницю" not in tree
                  and EXPLAINS not in opened,
                  "both first counts: no expected sum, no difference, nothing unexplained; SECOND's opened by Ліна "
                  "lists the return's fix as changed after the count, nothing of a difference")

        # --- part 4: today's closes; the reports ---------------------------------------------------
        log.write("\n# Part 4. Оксана closes MAIN counting 1 000, Зоряна SECOND counting 500; the reports, through "
                  "the API")
        kw.opened(oksana)
        main_closed = plain(bc.count_drawer(oksana, False, "1000"))
        kw.opened(zoriana)
        second_closed = plain(bc.count_drawer(zoriana, False, "500"))
        log.write(f"\nMAIN's close: `{main_closed[:600]}`\n\nSECOND's close: `{second_closed[:600]}`")
        log.check("Мало бути 1 000,00 грн" in main_closed and "Збіглося до копійки" in main_closed
                  and "Мало бути 500,00 грн" in second_closed and "Збіглося до копійки" in second_closed,
                  "today's closes: MAIN «Мало бути 1 000,00 грн», SECOND «Мало бути 500,00 грн», each its first "
                  "count's, both «Збіглося до копійки»: the fixes moved no expected cash")

        def ways_on(day: str, store: str) -> dict[str, dict[str, str]]:
            got = owner.get(f"/api/v1/reports/sales?date_from={day}&date_to={day}")
            fig = next((s for s in got["stores"] if s["store_id"] == store), {"ways": []})
            return {w["method"]: {k: str(w[k]) for k in ("came_in", "went_out", "corrected")} for w in fig["ways"]}

        today = f"{kyiv_now():%Y-%m-%d}"
        figures = {"MAIN today": ways_on(today, goods.main), "SECOND today": ways_on(today, goods.second),
                   f"MAIN {sold_at[:10]}": ways_on(sold_at[:10], goods.main),
                   f"MAIN {refunded_at[:10]}": ways_on(refunded_at[:10], goods.main),
                   f"SECOND {refunded_at[:10]}": ways_on(refunded_at[:10], goods.second)}
        log.write("\nThe reports, by way:\n\n" + "\n".join(f"- {k}: {v}" for k, v in figures.items()))
        log.check(figures["MAIN today"].get("CASH", {}).get("corrected") == "1200.00"
                  and figures["MAIN today"].get("CARD", {}).get("corrected") == "-1200.00"
                  and figures["SECOND today"].get("CASH", {}).get("corrected") == "-900.00"
                  and figures["SECOND today"].get("CARD", {}).get("corrected") == "900.00"
                  and figures[f"MAIN {sold_at[:10]}"].get("CARD") == {"came_in": "1200.00", "went_out": "0.00",
                                                                      "corrected": "0.00"}
                  and figures[f"MAIN {refunded_at[:10]}"].get("CASH", {}).get("came_in") == "900.00"
                  and figures[f"SECOND {refunded_at[:10]}"].get("CARD") == {"came_in": "0.00", "went_out": "900.00",
                                                                            "corrected": "0.00"},
                  "today's report: MAIN cash +1 200, card −1 200; SECOND, whose drawer paid the return, cash −900, "
                  "card +900; the sale's day keeps it by card, the return's day its refund by card at SECOND, "
                  "unchanged")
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

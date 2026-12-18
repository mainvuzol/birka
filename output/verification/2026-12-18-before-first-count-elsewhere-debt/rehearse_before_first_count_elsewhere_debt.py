"""Two debts' payments, each taken at the other store's till while the store
that sold was blocked, on days before either store's first count; each
marked by the till as a way the money was not, found later and fixed on
«Інший день» at the drawer that took it: SECOND's debt paid at MAIN by
«Картка», fixed by Лариса, MAIN's manager; MAIN's debt paid at SECOND by
«Переказ», fixed by the owner. The item a run of 2026-12-18 left
(before-first-count-elsewhere-manager-rehearsal-2026-12-18-report.md, «Not
rehearsed»: a debt's payment taken at another store before either first
count), on one server at main's code.

The rules: while the store that sold is blocked or archived, any store of
the network that trades takes its debts' payments (`store_id`), and the debt
stays the selling store's (owner decisions, 2026-10-01; `api/v1/credits.py`);
the money is the taking store's: its drawer, its close, its report
(elsewhere runs of 2026-12-13); the owner's and managers' correction is of a
day — today, yesterday, or another chosen on a calendar — each the drawer's
day from 06:00 (G8; `cash/Cash.tsx`, `CorrectStep`); the owner or a manager
corrects any money row with a period at its drawer, any time, while the
store trades (ADR-0012 §7); money taken before a drawer's first close is in
the period its first count closes (`birka_drawer_period`, revision 0035); a
correction of a closed period changes no expected cash (§7); an opening
count has no expected sum and no difference (§4.8), so a correction falling
to it says it was before the first count and moves no sum in the drawer
(§7, 2026-12-16); a debt's history shows each payment's way as it stands
after corrections (ADR-0012, B10); in «Звіт» a correction counts on the day
it is made, at the store whose till the money went through, and a past day
never changes (§7; `reports/sales.py`). «Звіт» reads calendar days in the
store's zone.

1. Through the API, before any count: Ліна sells at SECOND on credit to
   Олена, 2 600, 600 paid now; the owner at MAIN to Ірина, 2 000, 500 paid
   now. SECOND blocked: Оксана takes 300 from Олена at MAIN's till in cash
   and marks «Картка»; SECOND trades again. MAIN blocked: Зоряна takes 400
   from Ірина at SECOND's till in cash and marks «Переказ»; MAIN trades
   again. Then, on their phones, Зоряна makes SECOND's first count, 500,
   and Оксана MAIN's, 1 000.
2. Staged: Олена's 300 three calendar days back, Ірина's 400 two, both
   first counts one business day back.
3. Лариса, MAIN's manager, on her phone: «Гроші» › «Каса · Магазин на
   Ринку», «Змінити спосіб оплати», «Інший день», the 300's day, «Внесок»,
   «Готівка». The owner: «Каса · Магазин у ТЦ», the 400's day, «Внесок»,
   «Готівка». Each listed in the taking store's first count's period and
   changeable? What the card and the answer say? Recorded by each, at the
   drawer that took the money, naming that drawer's first count? Each debt
   owed as before, its payment's way «Готівка», taken at the other store?
   Both first counts through the API; MAIN's opened by Лариса.
4. Оксана closes MAIN counting 1 000, Зоряна SECOND counting 500: neither
   expected moved? Today's report: MAIN cash +300 and card −300; SECOND
   cash +400 and transfer −400? The past days unchanged, each payment at
   the store that took it?

The first run stopped at the owner's fix: the script opened her app at the
door's first store, MAIN, whose «Гроші» has no SECOND drawer; a network
owner enters the store she corrects at the door. The script's miss: fixed,
and the first run kept beside the evidence as first-run.md.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_before_first_count_elsewhere_debt.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import uuid
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The managers' fix of a sale and a return taken elsewhere before the first
# counts, of 2026-12-18, and through it the runs before.
em = _load("before_first_count_elsewhere_manager",
           HERE.parent / "2026-12-18-before-first-count-elsewhere-manager/"
           "rehearse_before_first_count_elsewhere_manager.py")
sr = em.sr
bf, od, pd, ce, bc, kr, kw, pages = sr.bf, sr.od, sr.pd, sr.ce, sr.bc, sr.kr, sr.kw, sr.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG
LARYSA_TG, ZORIANA_TG, LINA_TG = kr.LARYSA_TG, kr.ZORIANA_TG, ce.bsp.LINA_TG
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-before-first-count-elsewhere-debt-1218"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ce.bs.asp.ksc.WORK = ce.bs.WORK = ce.bsp.WORK = ce.bsm.WORK = WORK
bc.bos.WORK = bc.WORK = ce.be.WORK = ce.el.WORK = ce.ec.WORK = ce.ew.WORK = ce.WORK = pd.WORK = od.WORK = WORK
bf.WORK = sr.WORK = em.WORK = WORK
plain, dd_mm, fix_on_day, EXPLAINS, count_on_page = sr.plain, sr.dd_mm, sr.fix_on_day, sr.EXPLAINS, em.count_on_page
DAY_BACK, MAIN_NAME, SECOND_NAME = sr.DAY_BACK, sr.MAIN_NAME, em.SECOND_NAME
set_state = ce.bsp.set_state
SECOND_BUYER, SECOND_BUYER_PHONE = ce.be.BUYER, ce.be.BUYER_PHONE
MAIN_BUYER, MAIN_BUYER_PHONE = bf.DEBTOR, bf.DEBTOR_PHONE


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
    log.write(f"# Rehearsal: two debts' payments, each taken at the other store while the selling one was blocked, "
              f"of days before either store's first count, each fixed on «Інший день» at the drawer that took it\n\n"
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
        # --- part 1: installed; two debts; each paid at the other store; the counts ---------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; Ліна, SECOND's manager; {SECOND_BUYER}'s debt at SECOND "
                  f"and {MAIN_BUYER}'s at MAIN; before any count, 300 of {SECOND_BUYER}'s taken at MAIN while SECOND "
                  f"is blocked, marked «Картка», and 400 of {MAIN_BUYER}'s at SECOND while MAIN is blocked, marked "
                  "«Переказ»; then each store's first count")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {LINA_TG} --store SECOND --role MANAGER "
                  "--name \"Ліна\"", title="Install step 7 again: Ліна, a manager of SECOND")
        owner, lina_api = Phone(OWNER_TG, "Власниця"), Phone(LINA_TG, "Ліна")
        seller, zoriana_api = Phone(SELLER_TG, "Оксана"), Phone(ZORIANA_TG, "Зоряна")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран шоколад", "L", 2)
        choc, choc_l = goods.size("Лоран шоколад", "L")
        goods.receive("Марсель чорний", "48", 2, store=goods.second, at=goods.child, by=lina_api)
        coat, coat_48 = goods.size("Марсель чорний", "48")

        def on_credit(by: Phone, store: str, variant: str, size: str, at: str, price: str, name: str, phone: str,
                      now: str) -> str:
            return by.ok("POST", "/api/v1/sales", {
                "store_id": store, "command_id": str(uuid.uuid4()),
                "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": at,
                           "quantity": 1, "unit_price": price}], "payment_method": "CASH",
                "credit": {"customer_name": name, "customer_phone": phone, "paid_now": now}},
                key=True, expect=201)["credit"]["credit_id"]

        second_debt = on_credit(lina_api, goods.second, coat, coat_48, goods.child, "2600.00", SECOND_BUYER,
                                SECOND_BUYER_PHONE, "600.00")
        main_debt = on_credit(owner, goods.main, choc, choc_l, goods.shared, "2000.00", MAIN_BUYER, MAIN_BUYER_PHONE,
                              "500.00")

        def owed(credit: str) -> Decimal:
            return Decimal(owner.get(f"/api/v1/credits/{credit}")["owed"])

        def pay(by: Phone, credit: str, store: str, amount: str, way: str) -> dict:
            return by.ok("POST", f"/api/v1/credits/{credit}/payments", {
                "command_id": str(uuid.uuid4()), "amount": amount, "store_id": store, "payment_method": way},
                key=True, expect=201)

        states = [set_state(owner, goods.second, "BLOCKED", "Перевірка в магазині у ТЦ")]
        pay(seller, second_debt, goods.main, "300.00", "CARD")
        states.append(set_state(owner, goods.second, "ACTIVE", "Перевірку закінчено"))
        states.append(set_state(owner, goods.main, "BLOCKED", "Перевірка в магазині на Ринку"))
        pay(zoriana_api, main_debt, goods.second, "400.00", "TRANSFER")
        states.append(set_state(owner, goods.main, "ACTIVE", "Перевірку закінчено"))
        answered = [(s.status_code, s.json().get("state")) for s in states]
        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("zoriana", ZORIANA_TG, "Зоряна"),
                              ("larysa", LARYSA_TG, "Лариса"), ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana, zoriana, larysa, owner_page = hands["oksana"], hands["zoriana"], hands["larysa"], hands["owner"]
        second_first = bc.count_drawer(zoriana, True, "500")
        main_first = bc.count_drawer(oksana, True, "1000")
        store_of = f"CASE {{c}} WHEN '{goods.main}' THEN 'MAIN' WHEN '{goods.second}' THEN 'SECOND' END"
        rows = server.psql(
            f"SELECT string_agg({store_of.format(c='c.store_id')} || ' debt ' || e.amount::text || ' ' || "
            f"e.payment_method || ' at ' || {store_of.format(c='coalesce(e.taken_at_store_id, c.store_id)')} || "
            "' period ' || e.drawer_period, ', ' ORDER BY e.created_at) FROM credit_entry e "
            "JOIN customer_credit c ON c.id = e.credit_id WHERE e.kind = 'PAYMENT';",
            title="The debts' payments: whose debt, the sum, the way, the drawer that took it, its period")
        closes = server.psql(
            f"SELECT string_agg({store_of.format(c='store_id')} || ' ' || number || ' ' || is_opening, ', ' "
            "ORDER BY store_id = '" + goods.second + "' DESC) FROM cash_close;",
            title="The closes: store, number, opening")
        openings = server.psql(
            f"SELECT {store_of.format(c='store_id')} || ' ' || id FROM cash_close WHERE is_opening;",
            title="The first counts' ids").splitlines()
        opening = dict(line.split(" ", 1) for line in openings if " " in line)
        log.write(f"\nThe stores' states as answered: {answered}\n\nSECOND's first count: "
                  f"`{plain(second_first)[:300]}`\n\nMAIN's: `{plain(main_first)[:300]}`\n\nThe payments: `{rows}`; "
                  f"the closes: `{closes}`; owed: {SECOND_BUYER} {owed(second_debt)}, {MAIN_BUYER} {owed(main_debt)}")
        log.check(answered == [(200, "BLOCKED"), (200, "ACTIVE"), (200, "BLOCKED"), (200, "ACTIVE")]
                  and "Перший підрахунок записано" in second_first and "Перший підрахунок записано" in main_first
                  and closes == "SECOND 1 true, MAIN 1 true"
                  and rows == "SECOND debt 600.00 CASH at SECOND period 1, MAIN debt 500.00 CASH at MAIN period 1, "
                              "SECOND debt 300.00 CARD at MAIN period 1, MAIN debt 400.00 TRANSFER at SECOND period 1"
                  and owed(second_debt) == 1700 and owed(main_debt) == 1100,
                  "before any count: SECOND's debt paid 300 at MAIN while SECOND was blocked, by «Картка»; MAIN's "
                  "paid 400 at SECOND while MAIN was blocked, by «Переказ»; each in the taking drawer's first period; "
                  f"both stores trade again; each store's first count is its close № 1 (`{rows}`)")

        # --- part 2: staged -----------------------------------------------------------------------
        log.write("\n# Part 2. Staged: the 300 three calendar days back, the 400 two, both first counts one "
                  "business day back")
        day_of = ("to_char({c} AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') || ' ' || "
                  "(({c} AT TIME ZONE 'Europe/Kyiv') - interval '6 hours')::date")
        picked = (f"kind = 'PAYMENT' AND ((credit_id = '{second_debt}' AND amount = 300) "
                  f"OR (credit_id = '{main_debt}' AND amount = 400))")
        staged = server.psql(
            "SET session_replication_role = replica;\n"
            "UPDATE credit_entry SET created_at = created_at - interval '3 days' "
            f"WHERE kind = 'PAYMENT' AND credit_id = '{second_debt}' AND amount = 300;\n"
            "UPDATE credit_entry SET created_at = created_at - interval '2 days' "
            f"WHERE kind = 'PAYMENT' AND credit_id = '{main_debt}' AND amount = 400;\n"
            f"SELECT d FROM (SELECT amount, {day_of.format(c='created_at')} AS d FROM credit_entry "
            f"WHERE {picked}) x ORDER BY amount;",
            title="Staged: the 300 three days back, the 400 two; their drawers' days").splitlines()[-2:]
        moved = server.psql(DAY_BACK, title="Staged: both first counts moved one business day back")
        (at_main_at, at_main_day), (at_second_at, at_second_day) = (line.rsplit(" ", 1) for line in staged)
        counted = dict(line.split(" ", 1) for line in server.psql(
            f"SELECT {store_of.format(c='store_id')} || ' ' || business_day FROM cash_close WHERE is_opening;",
            title="The first counts' business days now").splitlines() if " " in line)
        log.write(f"\nThe 300 at MAIN now: `{at_main_at}`, the drawer's day {at_main_day}; the 400 at SECOND: "
                  f"`{at_second_at}`, the drawer's day {at_second_day}; the closes: `{moved}`")
        main_day, second_day = counted.get("MAIN", ""), counted.get("SECOND", "")
        log.check(bool(main_day) and bool(second_day) and at_main_day < main_day and at_main_day < second_day
                  and at_second_day < second_day and at_second_day < main_day,
                  f"the 300 taken at MAIN on {at_main_day}, the 400 at SECOND on {at_second_day}: each before either "
                  f"store's first count (MAIN {main_day}, SECOND {second_day})")

        # --- part 3: Лариса's fix at MAIN, the owner's at SECOND ------------------------------------
        log.write(f"\n# Part 3. Лариса, MAIN's manager: «Інший день», {at_main_day}, the 300, «Готівка». The owner, "
                  f"at SECOND: «Інший день», {at_second_day}, the 400, «Готівка». The debts and the first counts "
                  "read after")
        fixed: dict[str, tuple[str, str, str, list[str]]] = {}
        for hand, who, store, door, day in ((larysa, "Лариса", MAIN_NAME, None, at_main_day),
                                            (owner_page, "Власниця", SECOND_NAME, kw.SECOND_DOOR, at_second_day)):
            kw.opened(hand, door)
            hand.calls()
            listed, card, done = fix_on_day(hand, store, day, "Внесок")
            posted = kw.posts(hand.calls())
            fixed[who] = (listed, card, done, posted)
            log.write(f"\n{who} at {store}, {day}. The day's operations: `{listed[:400]}`\n\nThe card: "
                      f"`{card[:700]}`\n\nIt sent {posted}; then: `{done[:400]}`")
        corrections = server.psql(
            "SELECT string_agg(coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || "
            f"c.direction || ' at ' || {store_of.format(c='c.store_id')} || ' explains ' || "
            f"coalesce({store_of.format(c='k.store_id')} || ' ' || k.number || ' ' || k.is_opening, 'nothing') || "
            "' ' || u.display_name, ', ' ORDER BY c.created_at) FROM payment_correction c "
            "JOIN app_user u ON u.id = c.actor_user_id LEFT JOIN cash_close k ON k.id = c.explains_close_id;",
            title="The corrections: from and to, direction, the drawer, the close each explains, by whom")
        log.write(f"\nThe corrections: `{corrections}`")
        for who, sum_, was, day in (("Лариса", "300,00 грн", "Картка", main_day),
                                    ("Власниця", "400,00 грн", "Переказ", second_day)):
            listed, card, done, posted = fixed[who]
            note = f"Це було до першого підрахунку {dd_mm(day)}"
            log.check(listed.startswith("Внесок") and sum_ in listed and f"перший підрахунок {dd_mm(day)}" in listed
                      and "змінити не можна" not in listed
                      and f"Зараз: {was}" in card and f"{note} — суму в касі не змінить" in card
                      and f"{note} — суму в касі не змінює." in done and EXPLAINS not in card + done
                      and sum(1 for c in posted
                              if c.startswith("POST /api/v1/cash/corrections ") and c.endswith(" 201")) == 1,
                      f"{who}'s «Внесок» of {sum_}: listed in the taking store's first count's period («перший "
                      f"підрахунок {dd_mm(day)}»), changeable; the card and the answer say it was before the first "
                      "count and moves no sum in the drawer, nothing of a difference; recorded once")
        log.check(corrections == "CARD CASH 300.00 IN at MAIN explains MAIN 1 true Лариса, "
                                 "TRANSFER CASH 400.00 IN at SECOND explains SECOND 1 true Власниця",
                  "the 300's fix by Лариса at MAIN's drawer, which took it, naming MAIN's first count; the 400's by "
                  f"the owner at SECOND's, which took it, naming SECOND's first count (`{corrections}`)")

        def debt(credit: str, amount: str) -> dict:
            got = owner.get(f"/api/v1/credits/{credit}")
            entry = next((e for e in got["entries"] if e["kind"] == "PAYMENT" and Decimal(str(e["amount"])) ==
                          Decimal(amount)), {})
            return {"owed": str(got["owed"]), "store": got["store_name"]} | {
                k: entry.get(k) for k in ("taken_at", "payment_method", "corrected")}

        debts = {SECOND_BUYER: debt(second_debt, "300"), MAIN_BUYER: debt(main_debt, "400")}
        log.write(f"\nThe debts after, through the API: {json.dumps(debts, ensure_ascii=False)}")
        log.check(debts[SECOND_BUYER] == {"owed": "1700.00", "store": SECOND_NAME, "taken_at": MAIN_NAME,
                                          "payment_method": "CASH", "corrected": True}
                  and debts[MAIN_BUYER] == {"owed": "1100.00", "store": MAIN_NAME, "taken_at": SECOND_NAME,
                                            "payment_method": "CASH", "corrected": True},
                  f"each debt still its selling store's and owed as before ({SECOND_BUYER} 1 700, {MAIN_BUYER} "
                  "1 100); its history shows the payment taken at the other store, «Готівка», as corrected")
        shown = {}
        for code in ("MAIN", "SECOND"):
            count = owner.get(f"/api/v1/cash/closes/{opening.get(code, '')}")
            shown[code] = {k: count.get(k) for k in ("opening", "business_day", "counted", "expected", "difference",
                                                     "explained", "unexplained")}
            shown[code]["explanations"] = [{k: e.get(k) for k in ("kind", "by", "cash")}
                                           for e in count.get("explanations", [])]
        kw.opened(larysa)
        history, opened, tree = count_on_page(larysa, MAIN_NAME, main_day)
        log.write(f"\nThe first counts through the API: {json.dumps(shown, ensure_ascii=False)}\n\n«Закриття · "
                  f"{MAIN_NAME}»: `{history[:400]}`\n\nMAIN's first count opened: `{opened[:900]}`\n\nIts lists, as "
                  f"a reader hears them: {[line.strip() for line in tree.splitlines() if '- list ' in line]}")
        log.check(all(s.get("opening") is True and s.get("expected") is None and s.get("difference") is None
                      and s.get("unexplained") is None for s in shown.values())
                  and str(shown["MAIN"].get("counted")) == "1000.00" and str(shown["SECOND"].get("counted")) == "500.00"
                  and 'list "Що змінили після підрахунку"' in tree and "Що пояснює різницю" not in tree
                  and EXPLAINS not in opened,
                  "both first counts: no expected sum, no difference, nothing unexplained; MAIN's opened by Лариса "
                  "lists the 300's fix as changed after the count, nothing of a difference")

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
        a_day, b_day = at_main_at[:10], at_second_at[:10]
        figures = {"MAIN today": ways_on(today, goods.main), "SECOND today": ways_on(today, goods.second),
                   f"MAIN {a_day}": ways_on(a_day, goods.main), f"SECOND {a_day}": ways_on(a_day, goods.second),
                   f"SECOND {b_day}": ways_on(b_day, goods.second), f"MAIN {b_day}": ways_on(b_day, goods.main)}
        log.write("\nThe reports, by way:\n\n" + "\n".join(f"- {k}: {v}" for k, v in figures.items()))
        nothing = {"came_in": "0.00", "went_out": "0.00", "corrected": "0.00"}
        log.check(figures["MAIN today"].get("CASH", {}).get("corrected") == "300.00"
                  and figures["MAIN today"].get("CARD", {}).get("corrected") == "-300.00"
                  and figures["SECOND today"].get("CASH", {}).get("corrected") == "400.00"
                  and figures["SECOND today"].get("TRANSFER", {}).get("corrected") == "-400.00"
                  and figures[f"MAIN {a_day}"].get("CARD") == {"came_in": "300.00", "went_out": "0.00",
                                                               "corrected": "0.00"}
                  and figures[f"SECOND {a_day}"].get("CARD", nothing) == nothing
                  and figures[f"SECOND {b_day}"].get("TRANSFER") == {"came_in": "400.00", "went_out": "0.00",
                                                                     "corrected": "0.00"}
                  and figures[f"MAIN {b_day}"].get("TRANSFER", nothing) == nothing,
                  "today's report: MAIN cash +300, card −300; SECOND cash +400, transfer −400; the 300's day keeps "
                  "it by card at MAIN, the store that took it, the 400's by transfer at SECOND; nothing at the "
                  "stores whose debts they were")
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

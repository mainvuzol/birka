"""A debt's payment taken in cash but marked «Картка» on a day before the
store's first count, found later and fixed by a manager choosing that day
on «Інший день»'s calendar. The item a run of 2026-12-13 left
(other-day-fix-manager-rehearsal-2026-12-13-report.md, «Not rehearsed»: a
day before the store's first count on the calendar), on one server at
main's code.

The rules: the owner's and managers' correction is of a day — today,
yesterday, or another chosen on a calendar — each the drawer's day from
06:00 (G8; `cash/Cash.tsx`, `CorrectStep`); the owner or a manager corrects
any money row with a period, any time, while the store trades (ADR-0012
§7); a money row's period is its drawer's next close's, so money taken
before any close is in the period the store's first count closes
(`birka_drawer_period`, revision 0035); a correction of a closed period
changes no period's expected cash and explains that close (§7); an opening
count records what was counted, with no expected sum and no difference
(§4.8); in «Звіт» a correction counts on the day it is made, and a past day
never changes (§7). The rules say nothing of a correction explaining an
opening count, which has no difference to explain: what the screens say of
it is logged, not judged.

1. Through the API, the owner sells on credit at MAIN to Ірина Боржник,
   2 000, 500 paid now. Before any count, Оксана takes 300 from Ірина in
   cash and taps «Картка». Then she makes MAIN's first count, 1 000.
2. Staged: the payment moved two calendar days back, the first count one
   business day back: a payment of a day before the store's first count.
3. Лариса, a manager of MAIN, at «Гроші» › «Каса · Магазин на Ринку»,
   «Змінити спосіб оплати», «Інший день», that day on the calendar: the
   payment listed, may it be changed? «Готівка»: recorded by her,
   explaining the first count? The first count through the API and on
   «Закриття · Магазин на Ринку».
4. Оксана closes MAIN's drawer counting 1 000: today's expected not moved
   by the fix? Today's report: the correction's 300 from card to cash? The
   payment's day's report unchanged?

The first run's checks held but one, which the script got wrong: it read
a boolean joined to text as `t`, and PostgreSQL writes `true`. Kept beside
the evidence as first-run.md.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_before_first_count_fix.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# A manager's fix of an older day, of 2026-12-13, and through it the past
# day's fix on the page and the runs before.
od = _load("other_day_fix_manager", HERE.parent / "2026-12-13-other-day-fix-manager/rehearse_other_day_fix_manager.py")
pd, ce, bc, kr, kw, pages = od.pd, od.ce, od.bc, od.kr, od.kw, od.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, LARYSA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG, kr.LARYSA_TG
role, text, starts = kr.role, kr.text, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-before-first-count-fix-1216"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ce.bs.asp.ksc.WORK = ce.bs.WORK = ce.bsp.WORK = ce.bsm.WORK = WORK
bc.bos.WORK = bc.WORK = ce.be.WORK = ce.el.WORK = ce.ec.WORK = ce.ew.WORK = ce.WORK = pd.WORK = od.WORK = WORK
plain, pay_by_card, fix_other_day = od.plain, od.pay_by_card, od.fix_other_day
DAY_BACK, DEBTOR, DEBTOR_PHONE, MAIN_NAME = od.DAY_BACK, od.DEBTOR, od.DEBTOR_PHONE, od.MAIN_NAME


def dd_mm(day: str) -> str:
    return f"{day[8:10]}.{day[5:7]}"


def first_count_on_page(hand: Hand, day: str) -> str:
    """«Гроші» › «Закриття · {MAIN}», the first count's row: its words."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("navigation", "Гроші"), role("button", f"Закриття · {MAIN_NAME}"))
    hand.see(role("list", "Закриття каси"))
    time.sleep(2)
    kw.pause()
    listed = plain(hand.phones.do("text", phone=hand.phone, loc=[role("list", "Закриття каси")]))
    hand.tap(role("listitem", f"Закриття {dd_mm(day)}"), role("button"))
    time.sleep(2)
    kw.pause()
    return listed, plain(kw.words(hand))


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
    log.write(f"# Rehearsal: a payment of a day before the store's first count, fixed by a manager choosing that day "
              f"on «Інший день»\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose "
              f"project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no "
              "way out of the compose network but Caddy's loopback. The phones: headless Chromium pages "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own "
              "storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; the debt; the payment before any count; the first count ------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; {DEBTOR}'s debt; before any count, 300 in cash marked "
                  "«Картка»; then MAIN's first count")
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
        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("larysa", LARYSA_TG, "Лариса")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana, larysa = hands["oksana"], hands["larysa"]
        oksana.calls()
        pay_by_card(oksana, DEBTOR, "300")
        oksana.see(text(starts("Внесок записано")))
        time.sleep(2)
        kw.pause()
        posted = kw.posts(oksana.calls())
        kw.opened(oksana)
        first = bc.count_drawer(oksana, True, "1000")
        periods = server.psql(
            "SELECT string_agg(e.amount::text || ' ' || e.payment_method::text || ' period ' || e.drawer_period, ', ' "
            f"ORDER BY e.created_at) FROM credit_entry e WHERE e.credit_id = '{credit}' AND e.kind = 'PAYMENT';",
            title="Ірина's payments: way and drawer period")
        opening = server.psql(
            f"SELECT id || ' ' || number || ' ' || is_opening FROM cash_close WHERE store_id = '{goods.main}';",
            title="MAIN's closes: id, number, opening")
        opening_id = opening.split()[0] if opening else ""
        log.write(f"\nIt sent {posted}\n\nThe first count: `{plain(first)[:300]}`\n\nHer payments: `{periods}`; "
                  f"MAIN's closes: `{opening}`")
        log.check(sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 1
                  and "Перший підрахунок записано" in first and opening.endswith(" 1 true")
                  and periods == "500.00 CASH period 1, 300.00 CARD period 1",
                  "before any count, the payment by «Картка» recorded once; MAIN's first count, 1 000, is close № 1, "
                  f"and both her payments are in its period (`{periods}`)")

        # --- part 2: staged -----------------------------------------------------------------------
        log.write("\n# Part 2. Staged: the payment two calendar days back, the first count one business day back")
        staged = server.psql(
            "SET session_replication_role = replica;\n"
            "UPDATE credit_entry SET created_at = created_at - interval '2 days' WHERE kind = 'PAYMENT' "
            f"AND credit_id = '{credit}' AND amount = 300;\n"
            "SELECT to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') || ' ' || "
            "((created_at AT TIME ZONE 'Europe/Kyiv') - interval '6 hours')::date FROM credit_entry "
            f"WHERE kind = 'PAYMENT' AND credit_id = '{credit}' AND amount = 300;",
            title="Staged: Ірина's payment of 300 moved two calendar days back; its drawer's day").splitlines()[-1]
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        paid_at, paid_day = staged.rsplit(" ", 1)
        counted_day = server.psql(f"SELECT business_day FROM cash_close WHERE id = '{opening_id}';",
                                  title="The first count's business day now")
        log.write(f"\nThe payment now: `{paid_at}`, the drawer's day {paid_day}; the closes: `{moved}`")
        log.check(bool(paid_day) and bool(counted_day) and paid_day < counted_day,
                  f"the payment taken {paid_at}, the drawer's day {paid_day}: a day before the first count's "
                  f"{counted_day}")

        # --- part 3: Лариса's fix, «Інший день» ---------------------------------------------------
        log.write(f"\n# Part 3. Лариса, a manager of MAIN: «Змінити спосіб оплати», «Інший день», {paid_day}, the "
                  "payment, «Готівка»; the first count read after")
        kw.opened(larysa)
        larysa.calls()
        listed, card, done = fix_other_day(larysa, MAIN_NAME, paid_day)
        posted = kw.posts(larysa.calls())
        fixed = server.psql(
            "SELECT coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || "
            "coalesce(c.explains_close_id::text, 'explains nothing') || ' ' || u.display_name "
            "FROM payment_correction c JOIN app_user u ON u.id = c.actor_user_id;",
            title="The correction: from and to, the close it explains, by whom")
        log.write(f"\nThe day's operations: `{listed[:400]}`\n\nThe card: `{card[:700]}`\n\nIt sent {posted}; then: "
                  f"`{done[:400]}`\n\nThe correction: `{fixed}`")
        log.check("Внесок" in listed and "300,00 грн" in listed and f"закриття {dd_mm(counted_day)}" in listed
                  and "змінити не можна" not in listed,
                  f"«Інший день», {paid_day} on the calendar: the payment listed, in the first count's period "
                  f"(«закриття {dd_mm(counted_day)}»), and a manager may change it")
        log.check("Зараз: Картка" in card
                  and sum(1 for c in posted if c.startswith("POST /api/v1/cash/corrections ") and c.endswith(" 201")) == 1
                  and fixed == f"CARD CASH 300.00 {opening_id} Лариса",
                  f"«Готівка»: recorded once, by Лариса, naming the first count, the close of its period (`{fixed}`)")
        count = owner.get(f"/api/v1/cash/closes/{opening_id}")
        shown = {k: count.get(k) for k in ("opening", "business_day", "counted", "expected", "difference",
                                           "explained", "unexplained")}
        shown["explanations"] = [{k: e.get(k) for k in ("kind", "by", "cash")} for e in count.get("explanations", [])]
        kw.opened(larysa)
        history, opened = first_count_on_page(larysa, counted_day)
        log.write(f"\nThe first count through the API: {json.dumps(shown, ensure_ascii=False)}\n\n«Закриття · "
                  f"{MAIN_NAME}»: `{history[:500]}`\n\nThe first count opened: `{opened[:900]}`")
        log.check(count.get("opening") is True and count.get("expected") is None and count.get("difference") is None
                  and count.get("unexplained") is None and str(count.get("counted")) == "1000.00",
                  "the first count still has no expected sum and no difference, nothing left unexplained: 1 000 "
                  "counted")

        # --- part 4: today's close; the reports ----------------------------------------------------
        log.write("\n# Part 4. Оксана closes MAIN's drawer counting 1 000; today's report and the payment's day's, "
                  "through the API")
        kw.opened(oksana)
        closed = plain(bc.count_drawer(oksana, False, "1000"))
        log.write(f"\nHer close: `{closed[:700]}`")
        log.check("Мало бути 1 000,00 грн" in closed and "Збіглося до копійки" in closed,
                  "today's close: «Мало бути 1 000,00 грн», the first count's, «Збіглося до копійки»: the fix moved "
                  "no expected cash")

        def ways_on(day: str) -> dict[str, dict[str, str]]:
            got = owner.get(f"/api/v1/reports/sales?date_from={day}&date_to={day}")
            fig = next((s for s in got["stores"] if s["store_id"] == goods.main), {"ways": []})
            return {w["method"]: {"came_in": str(w["came_in"]), "corrected": str(w["corrected"])} for w in fig["ways"]}

        today = ways_on(f"{kyiv_now():%Y-%m-%d}")
        then = ways_on(paid_at[:10])
        log.write(f"\nToday's report at MAIN, by way: {today}\n\nThe report of {paid_at[:10]}, the payment's "
                  f"calendar day, at MAIN: {then}")
        log.check(today.get("CASH", {}).get("corrected") == "300.00"
                  and today.get("CARD", {}).get("corrected") == "-300.00"
                  and then.get("CARD") == {"came_in": "300.00", "corrected": "0.00"},
                  "today's report: the correction's 300, into cash and out of card; the payment's day keeps it by "
                  "card, unchanged")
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

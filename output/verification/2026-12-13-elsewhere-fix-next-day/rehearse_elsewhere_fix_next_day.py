"""A blocked store's debt paid in cash at another store's till but marked
«Картка», fixed by the owner after that store's close: the day after. The
items the owner's fix after the close left
(elsewhere-close-explained-rehearsal-2026-12-13-report.md, «Not
rehearsed»: what the drawer should hold next) and the card's report
(elsewhere-card-report-rehearsal-2026-12-13-report.md: a past day's «Звіт»
with such a payment), on one server at main's code.

The rules: a mix-up found after the close is fixed by a manager or the
owner and explains that close's difference (G43); what the drawer should
hold is the last count plus what moved since, a correction counting only
when it corrects the period's own rows (`cash/service.py`, `expected_cash`,
B4 step 11); in «Звіт» a correction counts on the day it is made, at the
drawer of the money it corrects, so a past day never changes (owner
decisions, 2026-10-04; `reports/sales.py`):

1. Through the API: Ліна, a manager of SECOND, sells on credit to Олена
   Винна, 2 600, 600 paid now. Зоряна makes SECOND's first count, 500, and
   Оксана MAIN's, 1 000; both moved a business day back.
2. The owner blocks SECOND. Оксана, at MAIN's till, takes 300 for Олена's
   debt in cash and taps «Картка».
3. Оксана closes MAIN's drawer, counting 1 300, and writes why.
4. The owner, at «Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб
   оплати»: the payment, «Готівка». Today's «Звіт» through the API.
5. Staged: the payment moved one calendar day back, as if taken yesterday
   and fixed today. Yesterday's «Звіт» and today's, through the API: the
   payment by card yesterday, unchanged; the fix today, card −300, cash
   +300?
6. The next evening (the closes moved a business day back again), Оксана
   counts 1 300 again: «Мало бути 1 300,00 грн», nothing asked?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_elsewhere_fix_next_day.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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
REPO, DOCKER_BIN, OWNER_TG, ZORIANA_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.ZORIANA_TG, kr.SELLER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-elsewhere-fix-next-day-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = be.WORK = el.WORK = ec.WORK = ew.WORK = ce.WORK = WORK
set_state, plain, pay_elsewhere = bsp.set_state, el.plain, ec.pay_elsewhere
close_with_reason, owner_way_to_cash = ce.close_with_reason, ce.owner_way_to_cash
BUYER, BUYER_PHONE, DAY_BACK = be.BUYER, be.BUYER_PHONE, bc.DAY_BACK
WHY = "Внесок прийняли готівкою, а позначили картку"
MAIN_NAME = "Магазин на Ринку"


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
    log.write(f"# Rehearsal: a payment taken in cash at another store but marked «Картка», fixed by the owner after "
              f"that store's close: yesterday's «Звіт» and the next close\n\nOne server at main, `{new}`; started "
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

        def main_report(day) -> dict:
            got = owner.get(f"/api/v1/reports/sales?date_from={day:%Y-%m-%d}&date_to={day:%Y-%m-%d}")
            store = next(s for s in got["stores"] if s["store_name"] == MAIN_NAME)
            figures = {k: store[k] for k in ("debt_payments", "corrected_into_till", "money")}
            for way in store["ways"]:
                if way["method"] in ("CASH", "CARD"):
                    figures[way["method"]] = {k: way[k] for k in ("came_in", "corrected", "net")}
            return figures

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
        kw.pause()
        posted = kw.posts(oksana.calls())
        log.write(f"\nIt sent {posted}; it says `{plain(kw.words(oksana))[:400]}`")
        log.check(blocked.status_code == 200 and sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 1
                  and owed() == 1700,
                  f"SECOND blocked; at MAIN's till Оксана takes 300 for {BUYER}'s debt, marked «Картка»: recorded "
                  f"once; {BUYER} owes {owed()}")

        # --- part 3: MAIN's close finds the 300 -------------------------------------------------
        log.write("\n# Part 3. Оксана closes MAIN's drawer, counting 1 300, and writes why")
        kw.opened(oksana)
        closed, reasoned = close_with_reason(oksana, "1300", WHY)
        main_close = server.psql(
            "SELECT id::text || ' ' || counted::text || ' of ' || expected::text || ' (' || difference::text || ')' "
            f"FROM cash_close WHERE store_id = '{goods.main}' AND NOT is_opening;",
            title="MAIN's close, its id")
        close_id = main_close.split()[0] if main_close.strip() else ""
        log.write(f"\nMAIN's close: `{closed[:600]}`")
        log.check("Надлишок 300,00 грн" in closed and main_close.endswith("1300.00 of 1000.00 (300.00)")
                  and "Причину записано" in reasoned,
                  f"MAIN's close: «Надлишок 300,00 грн», the reason written (`{main_close.split(' ', 1)[-1]}`)")

        # --- part 4: the owner's fix; today's «Звіт» ---------------------------------------------
        log.write("\n# Part 4. The owner, «Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб оплати», card to cash; "
                  "today's «Звіт» through the API")
        kw.opened(owner_page)
        owner_page.calls()
        listed, card, done = owner_way_to_cash(owner_page, MAIN_NAME)
        posted = kw.posts(owner_page.calls())
        fixed = server.psql(
            "SELECT coalesce(from_method, '-') || ' ' || to_method || ' ' || amount::text || ' ' || "
            "coalesce(explains_close_id::text, 'explains nothing') FROM payment_correction;",
            title="The correction: from and to, the close it explains")
        today = kyiv_now().date()
        same_day = main_report(today)
        log.write(f"\nThe card: `{card[:500]}`\n\nIt sent {posted}; then: `{done[:300]}`\n\nToday's «Звіт» at "
                  f"{MAIN_NAME}, through the API: {json.dumps(same_day, ensure_ascii=False)}")
        log.check(sum(1 for c in posted if c.startswith("POST /api/v1/cash/corrections ") and c.endswith(" 201")) == 1
                  and bool(close_id) and fixed == f"CARD CASH 300.00 {close_id}"
                  and same_day["debt_payments"] == "300.00" and same_day["CARD"]["net"] == "0.00"
                  and same_day["CASH"]["net"] == "300.00",
                  f"the owner's fix recorded once, explaining MAIN's close (`{fixed}`); today's «Звіт»: the payment "
                  "300, the card's net 0, the cash's 300")

        # --- part 5: staged a day back: yesterday's «Звіт» and today's ------------------------------
        log.write("\n# Part 5. Staged: the payment moved one calendar day back, as if taken yesterday and fixed today; "
                  "yesterday's «Звіт» and today's, through the API")
        staged = server.psql(
            "SET session_replication_role = replica;\n"
            "UPDATE credit_entry SET created_at = created_at - interval '1 day' WHERE kind = 'PAYMENT' "
            f"AND taken_at_store_id = '{goods.main}';\n"
            "SELECT to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') FROM credit_entry "
            f"WHERE kind = 'PAYMENT' AND taken_at_store_id = '{goods.main}';",
            title="Staged: the payment taken at MAIN moved one calendar day back").splitlines()[-1]
        yesterday = today - timedelta(days=1)
        before_day, fix_day = main_report(yesterday), main_report(today)
        log.write(f"\nThe payment now: `{staged}`\n\nYesterday's «Звіт» at {MAIN_NAME}: "
                  f"{json.dumps(before_day, ensure_ascii=False)}\n\nToday's: {json.dumps(fix_day, ensure_ascii=False)}")
        log.check(staged.startswith(f"{yesterday:%Y-%m-%d} ") and before_day["debt_payments"] == "300.00"
                  and before_day["CARD"] == {"came_in": "300.00", "corrected": "0.00", "net": "300.00"}
                  and before_day["CASH"]["net"] == "0.00",
                  "yesterday's «Звіт»: the payment 300 by card, as it was taken; the fix moved nothing there")
        log.check(fix_day["debt_payments"] == "0.00"
                  and fix_day["CARD"] == {"came_in": "0.00", "corrected": "-300.00", "net": "-300.00"}
                  and fix_day["CASH"] == {"came_in": "0.00", "corrected": "300.00", "net": "300.00"}
                  and fix_day["corrected_into_till"] == "0.00" and fix_day["money"] == "0.00",
                  "today's «Звіт»: the fix on its own day, card −300, cash +300, the till's sum unchanged")

        # --- part 6: the next evening's close ------------------------------------------------------
        log.write("\n# Part 6. The next evening: Оксана counts 1 300 again")
        moved = server.psql(DAY_BACK, title="Staged: the closes moved one business day back again")
        log.write(f"\nThe closes now: `{moved}`")
        kw.opened(oksana)
        after = plain(bc.count_drawer(oksana, False, "1300"))
        last = owner.get(f"/api/v1/cash/closes?store_id={goods.main}")["items"][0]
        shown = {k: last.get(k) for k in ("number", "expected", "counted", "difference", "card", "reason_required")}
        log.write(f"\nHer close: `{after[:600]}`\n\nThrough the API: {json.dumps(shown, ensure_ascii=False)}")
        log.check("Мало бути 1 300,00 грн" in after and "Збіглося до копійки" in after
                  and "Картка звірте з чеком терміналу 0,00 грн" in after and "Чому не збігається" not in after
                  and shown["expected"] == "1300.00" and shown["difference"] == "0.00"
                  and shown["card"]["corrected"] == "0.00",
                  "the next close: «Мало бути 1 300,00 грн», «Збіглося до копійки», the card 0; nothing asked — the "
                  "fix, explaining the close before, is not counted again")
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

"""A blocked store's debt paid by card at another store's till, its way then
changed to cash at that till while the store is still blocked: where the
corrected money lands. The item the card paid elsewhere left
(elsewhere-card-report-rehearsal-2026-12-13-report.md, «Not rehearsed»:
«Змінити спосіб оплати» on a payment taken elsewhere), on one server at
main's code.

The rules: a correction of the way counts on the day it is made, at the
drawer of the money it corrects (owner decisions 2026-10-04; ADR-0012) —
for a debt's payment, the store that took it (`cash/service.py`,
`taken_at_store_id or` the debt's store); a seller may change the way of
their own operations of the drawer's open period, «Ваші операції до
закриття» (G16):

1. Through the API: Ліна, a manager of SECOND, sells on credit to Олена
   Винна, 2 600, 600 paid now. On their pages Зоряна makes SECOND's first
   count, 500, and Оксана MAIN's, 1 000; both moved a business day back.
2. The owner blocks SECOND. Оксана, a seller of MAIN alone, at MAIN's till
   takes 300 for Олена's debt by «Картка».
3. SECOND still blocked, Оксана at MAIN's «Каса»: «Змінити спосіб оплати»,
   her payment, «Готівка», «Змінити на «Готівка»». Recorded, at MAIN's
   drawer? The owner then lets SECOND trade again.
4. Оксана closes MAIN's drawer, counting 1 300: the 300 in it, nothing by
   card? Зоряна closes SECOND's, counting 500: nothing of it?
5. Today's «Звіт про продажі», through the API and on the owner's page:
   the 300 at MAIN, in cash?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_elsewhere_way_fix.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The card paid elsewhere, of the same night, and through it where a payment
# taken elsewhere lands and the runs before.
ec = _load("elsewhere_card_report", HERE.parent / "2026-12-13-elsewhere-card-report/rehearse_elsewhere_card_report.py")
el, be, bc, bsm, bsp, bs, kr, kw, pages = ec.el, ec.be, ec.bc, ec.bsm, ec.bsp, ec.bs, ec.kr, ec.kw, ec.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, ZORIANA_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.ZORIANA_TG, kr.SELLER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-elsewhere-way-fix-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = be.WORK = el.WORK = ec.WORK = WORK
set_state, plain, pay_elsewhere = bsp.set_state, el.plain, ec.pay_elsewhere
BUYER, BUYER_PHONE, DAY_BACK = be.BUYER, be.BUYER_PHONE, bc.DAY_BACK


def way_to_cash(hand: Hand) -> tuple[str, str]:
    """«Каса», «Змінити спосіб оплати», the one operation of hers, «Готівка»,
    «Змінити на «Готівка»»: the card as it read, and the words after."""
    hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
    hand.tap(role("button", starts("Змінити спосіб оплати")))
    hand.see(role("list", "Ваші операції"))
    kw.pause()
    listed = plain(hand.phones.do("text", phone=hand.phone, loc=[role("list", "Ваші операції")]))
    hand.tap(role("list", "Ваші операції"), role("button"), ["first"])
    hand.tap(role("group", "Новий спосіб оплати"), role("button", starts("Готівка")))
    card = plain(kw.words(hand))
    hand.tap(role("button", "Змінити на «Готівка»"))
    hand.see(text(starts("Спосіб оплати змінено")))
    kw.pause()
    return listed + " || " + card, plain(kw.words(hand))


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
    log.write(f"# Rehearsal: a payment taken by card at another store, its way changed there while its store is "
              f"blocked\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way "
              "out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, "
              f"on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, "
              "opened without a Telegram version.")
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

        def closes(store: str, title: str) -> str:
            return server.psql("SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text "
                               "ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, "
                               f"', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '{store}';", title=title)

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

        # --- part 2: SECOND blocked; Олена pays by card at MAIN ----------------------------
        log.write(f"\n# Part 2. SECOND blocked; {BUYER} pays 300 by card at MAIN's till, to Оксана")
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
                  f"SECOND blocked; at MAIN's till Оксана takes 300 by card for {BUYER}'s debt of SECOND: recorded "
                  f"once; {BUYER} owes {owed()}")

        # --- part 3: the way changed at MAIN, SECOND still blocked ----------------------------
        log.write("\n# Part 3. SECOND still blocked: Оксана, MAIN's «Каса», «Змінити спосіб оплати», card to cash")
        kw.opened(oksana)
        oksana.calls()
        seen, done = way_to_cash(oksana)
        posted = kw.posts(oksana.calls())
        fixed = server.psql(
            "SELECT CASE WHEN c.credit_entry_id IS NOT NULL THEN 'PAYMENT' ELSE 'OTHER' END || ' ' || "
            "coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || s.code "
            "FROM payment_correction c JOIN store s ON s.id = c.store_id;",
            title="The correction: what it corrects, from and to, at whose drawer")
        log.write(f"\nThe list and the card: `{seen[:900]}`\n\nIt sent {posted}; then: `{done[:600]}`")
        log.check(sum(1 for c in posted if c.startswith("POST /api/v1/cash/corrections ") and c.endswith(" 201")) == 1
                  and "Спосіб оплати змінено: Картка → Готівка" in done and fixed == "PAYMENT CARD CASH 300.00 MAIN",
                  f"SECOND still blocked, the way changed once at MAIN's «Каса»: «Спосіб оплати змінено: Картка → "
                  f"Готівка.»; at MAIN's drawer (`{fixed}`)")
        active = set_state(owner, goods.second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe owner lets SECOND trade again: {bs.answer(active)}")

        # --- part 4: the closes --------------------------------------------------------------
        log.write("\n# Part 4. Оксана closes MAIN's drawer, counting 1 300; Зоряна closes SECOND's, counting 500")
        kw.opened(oksana)
        main_close = plain(bc.count_drawer(oksana, False, "1300"))
        kw.opened(zoriana)
        second_close = plain(bc.count_drawer(zoriana, False, "500"))
        made = (closes(goods.main, "MAIN's closes"), closes(goods.second, "SECOND's closes"))
        log.write(f"\nMAIN's close: `{main_close[:600]}`\n\nSECOND's close: `{second_close[:600]}`")
        log.check(active.status_code == 200 and "Мало бути 1 300,00 грн" in main_close
                  and "Збіглося до копійки" in main_close
                  and "Картка оплати 300,00 грн · повернення 0,00 грн · виправлено " + chr(0x2212)
                  + "300,00 грн · звірте з чеком терміналу 0,00 грн" in main_close
                  and made[0] == "opening 1000.00, 1300.00 of 1300.00 (0.00)",
                  f"MAIN's close: «Мало бути 1 300,00 грн», «Збіглося до копійки», «Картка оплати 300,00 грн · "
                  f"повернення 0,00 грн · виправлено {chr(0x2212)}300,00 грн · звірте з чеком терміналу 0,00 грн»: the "
                  f"300 in its cash (`{made[0]}`)")
        log.check("Мало бути 500,00 грн" in second_close and "Збіглося до копійки" in second_close
                  and made[1] == "opening 500.00, 500.00 of 500.00 (0.00)",
                  f"SECOND's close: «Мало бути 500,00 грн», «Збіглося до копійки»: nothing of it (`{made[1]}`)")

        # --- part 5: today's «Звіт про продажі» ------------------------------------------------
        log.write("\n# Part 5. Today's «Звіт про продажі»: through the API, then on the owner's page")
        figures = report()
        log.write(f"\nThrough the API, by store: {json.dumps(figures, ensure_ascii=False)}")
        owner_page.tap(role("navigation", "Розділи"), role("button", "Гроші"))
        owner_page.tap(role("button", starts("Звіт про продажі")))
        owner_page.see(role("heading", starts("Звіт про продажі")))
        kw.pause()
        page = plain(kw.words(owner_page))
        log.write(f"\nOn the owner's page: `{page[:1400]}`")
        main_fig = figures.get("Магазин на Ринку", {})
        # SECOND's «Внески за борг» holds the 600 paid at the sale, made today before the first count.
        log.check(str(main_fig.get("debt_payments")) == "300.00" and str(main_fig.get("money")) == "300.00"
                  and "Готівка 300,00 600,00 900,00" in page and "Картка 0,00 0,00 0,00" in page,
                  "today's report: at «Магазин на Ринку» the 300 in «Готівка», «Картка» 0,00; «Магазин у ТЦ» only the "
                  "600 paid at its sale")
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

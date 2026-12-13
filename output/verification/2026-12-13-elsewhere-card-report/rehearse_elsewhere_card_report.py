"""A blocked store's debt paid by card at another store's till, and the
money in each store's close and «Звіт про продажі». The items where a
payment taken elsewhere lands left (elsewhere-lands-rehearsal-2026-12-13-report.md,
«Not rehearsed»: the same paid by card; «Гроші»'s other reads), on one
server at main's code.

The sales report's rule (owner decision 2026-10-02, `reports/sales.py`):
a sale is the store's that sold; money is the store's whose till it went
through, so a debt paid at another store is that store's money. The drawer
counts only cash; a card is shown beside it, to check against the
terminal:

1. Through the API: Ліна, a manager of SECOND, sells on credit to Олена
   Винна, 2 600, 600 paid now: she owes 2 000. On their pages Зоряна makes
   SECOND's first count, 500, and Оксана MAIN's, 1 000; both are moved a
   business day back.
2. The owner blocks SECOND. Оксана, a seller of MAIN alone, at MAIN's till
   takes 300 for Олена's debt by «Картка». The owner lets SECOND trade
   again.
3. Зоряна, at SECOND's till, takes 200 from Олена in cash: 1 500 owed.
4. Оксана closes MAIN's drawer, counting 1 000: the card beside it, not in
   it? Зоряна closes SECOND's, counting 700: the 500 and the 200?
5. Through the API and on the owner's page, today's «Звіт про продажі»:
   «Внески за борг» 300 at MAIN, by card, and at SECOND the 600 paid at the
   sale and the 200, in cash?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_elsewhere_card_report.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# Where a payment taken elsewhere lands, of the same night, and through it
# the buyer paying elsewhere and the runs before: the project, install,
# people, phones, the block, the first counts, the closes.
el = _load("elsewhere_lands", HERE.parent / "2026-12-13-elsewhere-lands/rehearse_elsewhere_lands.py")
be, bc, bsm, bsp, bs, kr, kw, pages = el.be, el.bc, el.bsm, el.bsp, el.bs, el.kr, el.kw, el.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, ZORIANA_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.ZORIANA_TG, kr.SELLER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-elsewhere-card-report-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = be.WORK = el.WORK = WORK
set_state, plain = bsp.set_state, el.plain
BUYER, BUYER_PHONE, DAY_BACK = be.BUYER, be.BUYER_PHONE, bc.DAY_BACK


def pay_elsewhere(hand: Hand, phone: str, amount: str, way: str) -> None:
    """The till's «Внесок», the buyer's whole phone, «Шукати за цим
    номером», the debt under «Магазини, що не працюють», the sum, the way."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Внесок"))
    hand.type_in(phone, label("Ім’я або телефон"))
    hand.tap(role("button", "Шукати за цим номером"))
    hand.see(role("heading", "Магазини, що не працюють"))
    hand.tap(role("button", starts(f"Відкрити борг: {BUYER}")))
    for digit in amount:
        hand.tap(role("group", "Внесок"), role("button", digit))
    hand.tap(role("group", "Внесок"), role("button", way))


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
    log.write(f"# Rehearsal: a blocked store's debt paid by card at another store, and each store's money\n\n"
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
            return {s["store_name"]: {k: s.get(k) for k in ("sales", "sold", "paid_in_full", "debt_payments", "money",
                                                             "cash", "card", "transfer")}
                    for s in got["stores"]}

        log.check(owed() == 2000, f"{BUYER} owes SECOND {owed()}")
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
        log.check("Перший підрахунок записано" in second_first and "Перший підрахунок записано" in main_first,
                  f"{kyiv_now():%H:%M} the first counts: SECOND 500 by Зоряна, MAIN 1 000 by Оксана, on their pages; "
                  "a business day back")

        # --- part 2: SECOND blocked; Олена pays by card at MAIN ----------------------------
        log.write(f"\n# Part 2. SECOND blocked; {BUYER} pays 300 by card at MAIN's till, to Оксана; SECOND trades "
                  "again")
        blocked = set_state(owner, goods.second, "BLOCKED", "Перевірка в магазині у ТЦ")
        log.write(f"\nThe block's answer: {bs.answer(blocked)}")
        kw.opened(oksana)
        oksana.calls()
        pay_elsewhere(oksana, BUYER_PHONE, "300", "Картка")
        oksana.see(text(starts("Внесок записано")))
        time.sleep(2)
        posted = kw.posts(oksana.calls())
        paid = plain(kw.words(oksana))
        taken = server.psql(
            "SELECT s.code || ' ' || e.amount::text || ' ' || e.payment_method || ' ' || t.code FROM credit_entry e\n"
            "JOIN customer_credit c ON c.id = e.credit_id JOIN store s ON s.id = c.store_id\n"
            "JOIN store t ON t.id = e.taken_at_store_id WHERE e.kind = 'PAYMENT';",
            title="The payments taken by another store: the debt's store, the sum, the way, the store that took it")
        log.write(f"\nIt sent {posted}; it says `{paid[:600]}`")
        log.check(blocked.status_code == 200 and sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 1
                  and taken == "SECOND 300.00 CARD MAIN" and owed() == 1700,
                  f"SECOND blocked; at MAIN's till Оксана takes 300 by card for {BUYER}'s debt of SECOND: recorded "
                  f"once, taken by MAIN (`{taken}`); {BUYER} owes {owed()}")
        active = set_state(owner, goods.second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe owner lets SECOND trade again: {bs.answer(active)}")

        # --- part 3: Олена pays at SECOND ----------------------------------------------------
        log.write(f"\n# Part 3. {BUYER} pays 200 in cash at SECOND's till, to Зоряна")
        kw.opened(zoriana)
        kw.pay_in(zoriana, BUYER, "200")
        zoriana.see(text(starts("Внесок записано")))
        kw.pause()
        log.write(f"\nЗоряна's till: `{plain(kw.words(zoriana))[:500]}`")
        log.check(active.status_code == 200 and owed() == 1500,
                  f"SECOND trades again; Зоряна takes 200 in cash at its till: {BUYER} owes {owed()}")

        # --- part 4: the closes --------------------------------------------------------------
        log.write("\n# Part 4. Оксана closes MAIN's drawer, counting 1 000; Зоряна closes SECOND's, counting 700")
        kw.opened(oksana)
        main_close = plain(bc.count_drawer(oksana, False, "1000"))
        kw.opened(zoriana)
        second_close = plain(bc.count_drawer(zoriana, False, "700"))
        made = (closes(goods.main, "MAIN's closes"), closes(goods.second, "SECOND's closes"))
        log.write(f"\nMAIN's close: `{main_close[:600]}`\n\nSECOND's close: `{second_close[:600]}`")
        log.check("Мало бути 1 000,00 грн" in main_close and "Збіглося до копійки" in main_close
                  and "Картка звірте з чеком терміналу 300,00 грн" in main_close
                  and made[0] == "opening 1000.00, 1000.00 of 1000.00 (0.00)",
                  f"MAIN's close: «Мало бути 1 000,00 грн», «Збіглося до копійки», «Картка звірте з чеком терміналу "
                  f"300,00 грн»: the card beside the drawer, not in it (`{made[0]}`)")
        log.check("Мало бути 700,00 грн" in second_close and "Збіглося до копійки" in second_close
                  and made[1] == "opening 500.00, 700.00 of 700.00 (0.00)",
                  f"SECOND's close: «Мало бути 700,00 грн», «Збіглося до копійки»: its own 200, not MAIN's 300 "
                  f"(`{made[1]}`)")

        # --- part 5: today's «Звіт про продажі» ------------------------------------------------
        log.write("\n# Part 5. Today's «Звіт про продажі»: through the API, then on the owner's page")
        figures = report()
        log.write(f"\nThrough the API, by store: {json.dumps(figures, ensure_ascii=False)}")
        owner_page.tap(role("navigation", "Розділи"), role("button", "Гроші"))
        owner_page.tap(role("button", starts("Звіт про продажі")))
        owner_page.see(role("heading", starts("Звіт про продажі")))
        kw.pause()
        page = plain(kw.words(owner_page))
        log.write(f"\nOn the owner's page: `{page[:1300]}`")
        main_fig, second_fig = figures.get("Магазин на Ринку", {}), figures.get("Магазин у ТЦ", {})
        # SECOND's «Внески за борг» holds the 600 paid at the sale too, made today before the first count, as
        # «Звіт»'s rule says («a sale paid in parts, what was paid then, and every later payment»).
        log.check(str(main_fig.get("debt_payments")) == "300.00" and str(second_fig.get("debt_payments")) == "800.00"
                  and "Внески за борг 300,00 800,00 1 100,00" in page and "Картка 300,00 0,00 300,00" in page
                  and "Готівка 0,00 800,00 800,00" in page,
                  "today's report: «Внески за борг» 300 at «Магазин на Ринку», by card; 800 at «Магазин у ТЦ», the 600 "
                  "paid at the sale and the 200, in cash; 1 100 together")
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

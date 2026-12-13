"""Where a blocked store's debt paid at another store's till lands: in that
store's drawer, and on the debt, named by the store that took it. The two
items the blocked store's buyer paying elsewhere of the same night left
(blocked-elsewhere-rehearsal-2026-12-13-report.md, «Not rehearsed»), on one
server at main's code.

Owner decisions 2026-10-01: while the store that sold does not trade, any
store of the network that trades takes the payments, and the debt stays the
selling store's. The drawer counts a payment where it was taken
(`coalesce(taken_at_store_id, credit.store_id)`, `cash/service.py`), and a
debt's history names the store that took it («прийняв магазин «…»»,
`credits/Debt.tsx`):

1. Through the API: Ліна, a manager of SECOND, takes two Марсель 48 into
   SECOND's own warehouse and sells one on credit to Олена Винна, 2 600, 600
   paid now: she owes 2 000. On their pages, Зоряна makes SECOND's first
   count, 500, and Оксана MAIN's, 1 000. Both are moved a business day back,
   so that the next closes are ordinary ones.
2. The owner blocks SECOND. Оксана, a seller of MAIN alone, at MAIN's till:
   «Внесок», Олена's whole phone, «Шукати за цим номером», her debt under
   «Магазини, що не працюють», 300, «Готівка». The owner lets SECOND trade
   again.
3. Оксана closes MAIN's drawer, counting 1 300: 1 000 and the 300. Nothing
   short or over?
4. Зоряна closes SECOND's drawer, counting 500. Nothing short or over: the
   300 is not SECOND's?
5. Ліна, «Ще» › «Покупці», Олена's card: the 300 named as taken by «Магазин
   на Ринку», 1 700 owed?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_elsewhere_lands.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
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


# The buyer paying elsewhere of the same night, and through it the blocked
# store's two counts and the runs before them: the project, install,
# people, phones, the block, the first count, the till's «Внесок» elsewhere.
be = _load("blocked_elsewhere", HERE.parent / "2026-12-13-blocked-elsewhere/rehearse_blocked_elsewhere.py")
bc, bsm, bsp, bs, kr, kw, pages = be.bc, be.bsm, be.bsp, be.bs, be.kr, be.kw, be.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, ZORIANA_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.ZORIANA_TG, kr.SELLER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-elsewhere-lands-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = be.WORK = WORK
set_state = bsp.set_state
BUYER, BUYER_PHONE, DAY_BACK = be.BUYER, be.BUYER_PHONE, bc.DAY_BACK
TAKEN = "прийняв магазин «Магазин на Ринку»"


def plain(words: str) -> str:
    """Money's thousands kept apart by a no-break space, read as a space."""
    return words.replace("\u00a0", " ").replace("\u202f", " ")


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
    log.write(f"# Rehearsal: where a blocked store's debt paid at another store's till lands\n\n"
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

        log.write("\nUsed through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 "
                  f"into «Власний склад другого магазину» and sells one on credit to {BUYER}, 2 600, 600 paid now.")
        log.check(owed() == 2000, f"{BUYER} owes SECOND {owed()}")
        phones = Phones(log)
        for key, tg, name in (("zoriana", ZORIANA_TG, "Зоряна"), ("lina", bsp.LINA_TG, "Ліна"),
                              ("oksana", SELLER_TG, "Оксана")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        zoriana, lina, oksana = hands["zoriana"], hands["lina"], hands["oksana"]
        second_first = bc.count_drawer(zoriana, True, "500")
        main_first = bc.count_drawer(oksana, True, "1000")
        moved = server.psql(DAY_BACK, title="Staged: both first counts moved one business day back")
        log.write(f"\nThe closes now: `{moved}`")
        log.check("Перший підрахунок записано" in second_first and "Перший підрахунок записано" in main_first
                  and closes(goods.second, "SECOND's closes") == "opening 500.00"
                  and closes(goods.main, "MAIN's closes") == "opening 1000.00",
                  f"{kyiv_now():%H:%M} the first counts: SECOND 500 by Зоряна, MAIN 1 000 by Оксана, on their pages; "
                  "a business day back")

        # --- part 2: SECOND blocked; Олена pays at MAIN; SECOND trades again ------------
        log.write(f"\n# Part 2. SECOND blocked; {BUYER} pays 300 at MAIN's till, to Оксана; SECOND trades again")
        blocked = set_state(owner, goods.second, "BLOCKED", "Перевірка в магазині у ТЦ")
        log.write(f"\nThe block's answer: {bs.answer(blocked)}")
        kw.opened(oksana)
        oksana.calls()
        seen = be.pay_elsewhere(oksana, BUYER_PHONE, "300")
        oksana.see(text(starts("Внесок записано")))
        time.sleep(2)
        posted = kw.posts(oksana.calls())
        log.write(f"\nОксана's till on the way: `{seen}`\n\nIt sent {posted}; it says `{kw.words(oksana)[:600]}`")
        taken = server.psql(
            "SELECT s.code || ' ' || e.amount::text || ' ' || t.code FROM credit_entry e\n"
            "JOIN customer_credit c ON c.id = e.credit_id JOIN store s ON s.id = c.store_id\n"
            "JOIN store t ON t.id = e.taken_at_store_id WHERE e.kind = 'PAYMENT';",
            title="The payments taken by another store: the debt's store, the sum, the store that took it")
        log.check(blocked.status_code == 200 and sum(1 for c in posted if "/payments" in c) == 1
                  and any("/payments" in c and c.endswith(" 201") for c in posted)
                  and taken == "SECOND 300.00 MAIN" and owed() == 1700,
                  f"SECOND blocked; at MAIN's till Оксана takes 300 in cash for {BUYER}'s debt of SECOND: recorded "
                  f"once, taken by MAIN (`{taken}`); {BUYER} owes {owed()}")
        active = set_state(owner, goods.second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe owner lets SECOND trade again: {bs.answer(active)}")
        log.check(active.status_code == 200, "SECOND trades again")

        # --- part 3: MAIN's close ----------------------------------------------------
        log.write("\n# Part 3. Оксана closes MAIN's drawer, counting 1 300")
        kw.opened(oksana)
        oksana.tap(role("navigation", "Розділи"), role("button", "Каса"))
        oksana.see(role("button", "Закрити касу"))
        before = kw.words(oksana)
        log.write(f"\nMAIN's «Каса» before the close: `{before[:900]}`")
        main_close = plain(bc.count_drawer(oksana, False, "1300"))
        made = closes(goods.main, "MAIN's closes after hers")
        log.write(f"\nOksana's close: `{main_close[:700]}`")
        log.check("Мало бути 1 300,00 грн" in main_close and "Збіглося до копійки" in main_close
                  and made == "opening 1000.00, 1300.00 of 1300.00 (0.00)",
                  f"MAIN's close: «Мало бути 1 300,00 грн», «Збіглося до копійки»: the 300 taken for SECOND's debt is "
                  f"MAIN's drawer's: `{made}`")

        # --- part 4: SECOND's close --------------------------------------------------
        log.write("\n# Part 4. Зоряна closes SECOND's drawer, counting 500")
        kw.opened(zoriana)
        second_close = plain(bc.count_drawer(zoriana, False, "500"))
        made = closes(goods.second, "SECOND's closes after hers")
        log.write(f"\nЗоряна's close: `{second_close[:700]}`")
        log.check("Мало бути 500,00 грн" in second_close and "Збіглося до копійки" in second_close
                  and made == "opening 500.00, 500.00 of 500.00 (0.00)",
                  f"SECOND's close: «Мало бути 500,00 грн», «Збіглося до копійки»: the 300 is not SECOND's drawer's: "
                  f"`{made}`")

        # --- part 5: SECOND's «Покупці» ------------------------------------------------
        log.write(f"\n# Part 5. Ліна, «Ще» › «Покупці», {BUYER}'s card")
        kw.opened(lina)
        kw.more_row(lina, "Покупці")
        lina.see(role("button", starts(f"{BUYER}, ")))
        listed = kw.words(lina)
        lina.tap(role("button", starts(f"{BUYER}, ")))
        lina.see(role("list", "Історія покупця"))
        time.sleep(1)
        history = lina.phones.do("text", phone="lina", loc=[role("list", "Історія покупця")])
        card = kw.words(lina)
        log.write(f"\nSECOND's «Покупці»: `{listed[:600]}`\n\n{BUYER}'s card: `{card[:1200]}`\n\nIts history: "
                  f"`{history[:900]}`")
        log.check(TAKEN in history and "1 700,00" in plain(card),
                  f"{BUYER}'s card in SECOND names the 300 «{TAKEN}», and 1 700 owed")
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

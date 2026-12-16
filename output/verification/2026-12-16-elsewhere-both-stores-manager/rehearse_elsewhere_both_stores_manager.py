"""A blocked store's debt paid in cash at another store's till but marked
«Переказ», found at that store's close; a manager of both stores sets out
to fix it. The item a run of 2026-12-15 left
(elsewhere-blocked-manager-rehearsal-2026-12-15-report.md, «Not
rehearsed»: a manager of both stores), on one server at main's code.

The rules: a payment's drawer is the store that took it (`cash/service.py`);
a way of paying is corrected by the owner or a manager at that drawer, or
by a seller their own operation (B6.2); a mix-up found after the close is
fixed by a manager or the owner and explains that close's difference
(G43); a person of two stores, one blocked, finds the blocked one named so
at the door and the other whole (the rehearsal of 2026-12-12,
blocked-store-more). So a manager of both should fix it at MAIN, as
Лариса, MAIN's manager, did on 2026-12-13, while the store the debt is
owed to stays blocked:

1. Through the API: Ліна, a manager of SECOND and of MAIN, sells at SECOND
   on credit to Олена Винна, 2 600, 600 paid now. Зоряна makes SECOND's
   first count, 500, and Оксана MAIN's, 1 000; both moved a business day
   back.
2. The owner blocks SECOND. Оксана, at MAIN's till, takes 300 for Олена's
   debt in cash and taps «Переказ».
3. Оксана closes MAIN's drawer, counting 1 300, and writes why.
4. SECOND still blocked: Ліна's app opened — the door names SECOND blocked,
   MAIN open? Into MAIN: «Гроші» offers «Каса · Магазин на Ринку»?
   «Змінити спосіб оплати»: the 300 listed; «Готівка», «Змінити на
   «Готівка»»: recorded once, at MAIN's drawer, explaining MAIN's close, by
   her?
5. MAIN's close through the API: its 300 explained by her correction,
   nothing unexplained; the payment now cash; Олена still owes 1 700; SECOND
   still blocked.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_elsewhere_both_stores_manager.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The fix by MAIN's manager, of 2026-12-13, and through it the runs before.
tm = _load("elsewhere_transfer_manager",
           HERE.parent / "2026-12-13-elsewhere-transfer-manager/rehearse_elsewhere_transfer_manager.py")
ce, ew, ec, el, be, bc, bsm, bsp, bs, kr, kw, pages = (tm.ce, tm.ew, tm.ec, tm.el, tm.be, tm.bc, tm.bsm, tm.bsp, tm.bs,
                                                       tm.kr, tm.kw, tm.pages)
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
assert callable(getattr(bsp, "reopened", None)) and callable(getattr(bsp, "tabs", None))
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, ZORIANA_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.ZORIANA_TG, kr.SELLER_TG
LINA_TG = bsp.LINA_TG
role, text, css, starts = kr.role, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-elsewhere-both-stores-manager-1216"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = be.WORK = el.WORK = ec.WORK = ew.WORK = ce.WORK = tm.WORK = WORK
set_state, plain, pay_elsewhere = tm.set_state, tm.plain, tm.pay_elsewhere
close_with_reason, way_to_cash_after = tm.close_with_reason, tm.way_to_cash_after
BUYER, BUYER_PHONE, DAY_BACK, WHY = tm.BUYER, tm.BUYER_PHONE, tm.DAY_BACK, tm.WHY
MAIN_DOOR = "Магазин на Ринку MAIN"


def money_sections(hand: Hand) -> list[str]:
    """«Гроші»: the buttons of its own navigation."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.see(role("navigation", "Гроші"))
    time.sleep(1)
    return hand.phones.do("eval", phone=hand.phone, js=(
        "[...document.querySelectorAll('nav[aria-label=\"Гроші\"] button')].map(b => b.textContent.trim())"))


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
    log.write(f"# Rehearsal: a payment taken in cash at another store but marked «Переказ», found at its close; a "
              f"manager of both stores sets out to fix it\n\nOne server at main, `{new}`; started "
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
        log.write(f"\n# Part 1. Installed at main, `{new}`; Ліна, a manager of both stores; Олена's debt at SECOND; "
                  "each store's first count")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {LINA_TG} --store SECOND --role MANAGER "
                  "--name \"Ліна\"", title="Install step 7 again: Ліна, a manager of SECOND")
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {LINA_TG} --store MAIN --role MANAGER "
                  "--name \"Ліна\"", title="And again: Ліна, a manager of MAIN too")
        lina_api = Phone(LINA_TG, "Ліна")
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

        phones = Phones(log)
        for key, tg, name in (("zoriana", ZORIANA_TG, "Зоряна"), ("oksana", SELLER_TG, "Оксана"),
                              ("lina", LINA_TG, "Ліна")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        zoriana, oksana, lina = hands["zoriana"], hands["oksana"], hands["lina"]
        second_first = bc.count_drawer(zoriana, True, "500")
        main_first = bc.count_drawer(oksana, True, "1000")
        moved = server.psql(DAY_BACK, title="Staged: both first counts moved one business day back")
        log.write(f"\nThe closes now: `{moved}`")
        log.check(owed() == 2000 and "Перший підрахунок записано" in second_first
                  and "Перший підрахунок записано" in main_first,
                  f"{BUYER} owes SECOND {owed()}; {kyiv_now():%H:%M} the first counts: SECOND 500, MAIN 1 000, a "
                  "business day back")

        # --- part 2: SECOND blocked; Олена pays in cash at MAIN, marked «Переказ» ------------
        log.write(f"\n# Part 2. SECOND blocked; {BUYER} pays 300 in cash at MAIN's till; Оксана taps «Переказ»")
        blocked = set_state(owner, goods.second, "BLOCKED", "Перевірка в магазині у ТЦ")
        log.write(f"\nThe block's answer: {bs.answer(blocked)}")
        kw.opened(oksana)
        oksana.calls()
        pay_elsewhere(oksana, BUYER_PHONE, "300", "Переказ")
        oksana.see(text(starts("Внесок записано")))
        time.sleep(2)
        kw.pause()
        paid = plain(kw.words(oksana))
        posted = kw.posts(oksana.calls())
        log.write(f"\nIt sent {posted}; it says `{paid[:500]}`")
        log.check(blocked.status_code == 200 and sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 1
                  and owed() == 1700,
                  f"SECOND blocked; at MAIN's till Оксана takes 300 for {BUYER}'s debt of SECOND, marked «Переказ»: "
                  f"recorded once; {BUYER} owes {owed()}")
        entry = server.psql(
            "SELECT id::text FROM credit_entry "
            f"WHERE credit_id = '{credit}' AND kind = 'PAYMENT' AND amount = 300;",
            title="The 300's own id, as the drawer's list would carry it")

        # --- part 3: MAIN's close finds the 300 -------------------------------------------------
        log.write("\n# Part 3. Оксана closes MAIN's drawer, counting 1 300, and writes why")
        kw.opened(oksana)
        closed, reasoned = close_with_reason(oksana, "1300", WHY)
        main_close = server.psql(
            "SELECT id::text || ' ' || counted::text || ' of ' || expected::text || ' (' || difference::text || ')' "
            f"FROM cash_close WHERE store_id = '{goods.main}' AND NOT is_opening;",
            title="MAIN's close, its id")
        close_id = main_close.split()[0] if main_close.strip() else ""
        log.write(f"\nMAIN's close: `{closed[:700]}`\n\nAfter the reason: `{reasoned[:400]}`")
        log.check("Надлишок 300,00 грн" in closed and "Переказ 300,00 грн" in closed
                  and main_close.endswith("1300.00 of 1000.00 (300.00)") and "Причину записано" in reasoned,
                  "MAIN's close: «Надлишок 300,00 грн», «Переказ 300,00 грн» beside the drawer; the reason written "
                  f"(`{main_close.split(' ', 1)[-1]}`)")

        # --- part 4: SECOND still blocked; Ліна at MAIN -------------------------------------------
        log.write("\n# Part 4. SECOND still blocked: Ліна, a manager of both stores, opens her app; into MAIN; "
                  "«Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб оплати», transfer to cash")
        lina.open()
        time.sleep(6)
        door = plain(kw.words(lina))
        lina.into_store(MAIN_DOOR)
        offered = money_sections(lina)
        log.write(f"\nHer app, before a store is chosen: `{door[:700]}`\n\nIn MAIN, «Гроші» offers her: {offered}")
        log.check("Магазин у ТЦ" in door and "заблоковано" in door.casefold() and "Магазин на Ринку" in door
                  and any(s.startswith("Каса · Магазин на Ринку") for s in offered),
                  "her door names SECOND blocked and MAIN open; in MAIN, «Гроші» offers «Каса · Магазин на Ринку»")
        lina.calls()
        listed, card, done = way_to_cash_after(lina, "Магазин на Ринку")
        posted = kw.posts(lina.calls())
        fixed = server.psql(
            "SELECT CASE WHEN c.credit_entry_id IS NOT NULL THEN 'PAYMENT' ELSE 'OTHER' END || ' ' || "
            "coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || s.code || ' ' || "
            "coalesce(c.explains_close_id::text, 'explains nothing') || ' ' || u.display_name "
            "FROM payment_correction c JOIN store s ON s.id = c.store_id JOIN app_user u ON u.id = c.actor_user_id;",
            title="The correction: what it corrects, from and to, at whose drawer, the close it explains, by whom")
        log.write(f"\nThe day's operations: `{listed[:500]}`\n\nThe card: `{card[:700]}`\n\nIt sent {posted}; then: "
                  f"`{done[:500]}`")
        log.check("300,00" in listed
                  and sum(1 for c in posted if c.startswith("POST /api/v1/cash/corrections ") and c.endswith(" 201")) == 1
                  and "Зараз: Переказ" in card and "Пояснить різницю закриття" in card
                  and "Спосіб оплати змінено: Переказ → Готівка" in done
                  and bool(close_id) and fixed == f"PAYMENT TRANSFER CASH 300.00 MAIN {close_id} Ліна",
                  "SECOND still blocked, Ліна's fix at MAIN: the 300 listed; the card says «Зараз: Переказ», «Пояснить "
                  f"різницю закриття …»; recorded once, at MAIN's drawer, explaining MAIN's close, by her (`{fixed}`)")

        # --- part 5: MAIN's close read again; SECOND still blocked -----------------------------------
        log.write("\n# Part 5. MAIN's close through the API; the 300's way, the debt, SECOND's state")
        again = owner.get(f"/api/v1/cash/closes/{close_id}")
        shown = {k: again.get(k) for k in ("difference", "explained", "unexplained", "transfer")}
        shown["explanations"] = [{k: e.get(k) for k in ("kind", "by")} for e in again.get("explanations", [])]
        way = server.psql(
            "SELECT coalesce((SELECT to_method FROM payment_correction "
            f"WHERE credit_entry_id = '{entry}' ORDER BY seq DESC LIMIT 1), "
            f"(SELECT payment_method FROM credit_entry WHERE id = '{entry}'))::text;",
            title="The 300's way of paying now")
        state = server.psql(f"SELECT state FROM store WHERE id = '{goods.second}';", title="SECOND's state")
        log.write(f"\nMAIN's close: {json.dumps(shown, ensure_ascii=False)}\n\nThe 300's way: `{way}`; {BUYER} owes "
                  f"{owed()}; SECOND is `{state}`")
        log.check(str(again.get("explained")) == "300.00" and str(again.get("unexplained")) == "0.00"
                  and shown["explanations"] == [{"kind": "CORRECTION", "by": "Ліна"}] and way == "CASH"
                  and owed() == 1700 and state == "BLOCKED",
                  f"MAIN's close: its 300 explained by Ліна's correction, nothing unexplained; the payment now cash; "
                  f"{BUYER} still owes 1 700; SECOND still blocked")
        active = set_state(owner, goods.second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe owner lets SECOND trade again: {bs.answer(active)}")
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

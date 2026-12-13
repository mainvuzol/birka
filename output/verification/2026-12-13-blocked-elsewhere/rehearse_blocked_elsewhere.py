"""A blocked store's buyer paying at another store's till, and cash put into
the blocked store's drawer and kept there: the two gaps the blocked store's
money of the same night left (blocked-money-rehearsal-2026-12-13-report.md,
«Not rehearsed»), on one server at main's code.

Owner decisions 2026-10-01: a debt is paid in the store that sold while it
trades, and in any store of the network that trades while it does not; the
other store finds it only by the buyer's whole phone (2026-10-10), and the
debt stays the selling store's. A «Розмін» put into the drawer is a movement,
which the drawer refuses first in a store that does not trade
(`cash/service.py`), so it should be held as the expense was:

1. Through the API: Ліна, a manager of SECOND, takes two Марсель 48 into
   SECOND's own warehouse and sells one on credit to Олена Винна, 2 600, 600
   paid now: she owes 2 000. Зоряна, a seller of SECOND alone, makes SECOND's
   first count, 500, on her page.
2. With no network: Ліна puts 500 «Розмін» into SECOND's drawer («Гроші» ›
   «Каса · …» › «Внести в касу»). Kept. The owner blocks SECOND.
3. Ліна's page back on the network: refused and kept? Opened again: the
   block's plate, still kept?
4. While SECOND is blocked, Олена pays at MAIN: Оксана, a seller of MAIN,
   at the till's «Внесок» types her whole phone, «Шукати за цим номером»,
   opens SECOND's debt under «Магазини, що не працюють» and takes 300 in
   cash. Recorded, taken by MAIN, the debt still SECOND's: 1 700 owed.
5. The owner lets SECOND trade again. Ліна's app opened in SECOND sends the
   «Розмін» once.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_blocked_elsewhere.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The blocked store's two counts of the same night, and through it the
# blocked store's runs of 2026-12-12 and the 2026-12-07 and 2026-12-05
# kept-work scripts: the project, install, people, phones, the block, the
# first count, the till.
bc = _load("blocked_counts", HERE.parent / "2026-12-13-blocked-counts/rehearse_blocked_counts.py")
bsm, bsp, bs, kr, kw, pages = bc.bsm, bc.bsp, bc.bs, bc.kr, bc.kw, bc.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, ZORIANA_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.ZORIANA_TG, kr.SELLER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-blocked-elsewhere-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = WORK
set_state, reopened, tabs, BLOCKED_WORDS = bsp.set_state, bsp.reopened, bsp.tabs, bsp.BLOCKED_WORDS
BUYER, BUYER_PHONE = "Олена Винна", "0671110007"

# Cash put in as a kind of the 2026-12-07 script (the «Розмін» of
# 2026-12-12: cash/Kept.tsx).
kr.HEADINGS["change"] = "Внесення ще не підтверджено"
kr.CHECKS["change"] = "Перевірити внесення"
kr.JOURNALS["change"] = "cash-pending"
kr.PATHS["change"] = "POST /api/v1/cash/movements"


def is_movement(call: str) -> bool:
    return call.startswith("POST /api/v1/cash/movements")


def change_in(hand: Hand, amount: str) -> None:
    """«Гроші» › «Каса · …», «Внести в касу», the sum on the keys, «Внести …»
    pressed with no network (the «Розмін» of 2026-12-12)."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("button", starts("Каса · ")))
    hand.see(role("button", "Внести в касу"))
    hand.tap(role("button", "Внести в касу"))
    put = kw.sheet(hand, "Внести в касу")
    kw.pause()
    for key in amount:
        hand.tap(put, css(".keypad"), role("button", key))
    hand.offline(on=True)
    hand.tap(put, role("button", starts(f"Внести {amount}")))


def pay_elsewhere(hand: Hand, phone: str, amount: str) -> str:
    """The till's «Внесок», the buyer's whole phone, «Шукати за цим номером»,
    the debt under «Магазини, що не працюють», the sum, «Готівка»; the words
    seen on the way."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Внесок"))
    hand.type_in(phone, label("Ім’я або телефон"))
    hand.see(role("button", "Шукати за цим номером"))
    here = kw.words(hand)
    hand.tap(role("button", "Шукати за цим номером"))
    hand.see(role("heading", "Магазини, що не працюють"))
    hand.see(role("button", starts(f"Відкрити борг: {BUYER}")))
    there = kw.words(hand)
    hand.tap(role("button", starts(f"Відкрити борг: {BUYER}")))
    for digit in amount:
        hand.tap(role("group", "Внесок"), role("button", digit))
    hand.tap(role("group", "Внесок"), role("button", "Готівка"))
    return f"{here[:500]} ⟶ {there[:500]}"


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
    log.write(f"# Rehearsal: a blocked store's buyer paying at another store, and cash put in kept there\n\n"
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
        # --- part 1: installed; SECOND's debt; its first count -----------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; Олена's debt at SECOND; SECOND's first count")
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

        # psql's -At drops the trailing space of «0 »: no movement reads «0».
        def movements(title: str) -> str:
            return server.psql("SELECT count(*) || ' ' || coalesce(string_agg(direction || ' ' || amount::text, ','), "
                               f"'') FROM cash_movement WHERE store_id = '{goods.second}';", title=title)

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
        first = bc.count_drawer(zoriana, True, "500")
        log.check("Перший підрахунок записано" in first and movements("SECOND's movements") == "0",
                  f"{kyiv_now():%H:%M} SECOND's first count: 500, by Зоряна, on her page; no movement")

        # --- part 2: kept; SECOND blocked -------------------------------------------
        log.write("\n# Part 2. With no network: Ліна's 500 «Розмін»; the owner blocks SECOND")
        kw.opened(lina)
        change_in(lina, "500")
        log.check(kr.shown_kept(lina, "change") and kr.keeping(lina, "change")
                  and movements("What the server holds with it kept") == "0",
                  f"{kyiv_now():%H:%M:%S} kept: «{kr.HEADINGS['change']}» on Ліна's page; the server holds no "
                  f"movement: {kw.keeps(lina)}")
        log.write(f"\nЛіна's page: `{kw.words(lina)[:700]}`")
        blocked = set_state(owner, goods.second, "BLOCKED", "Перевірка в магазині у ТЦ")
        state_now = next(s["state"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "SECOND")
        log.write(f"\nThe block's answer: {bs.answer(blocked)}\n\nSECOND, as the server has it: {state_now}")
        log.check(blocked.status_code == 200 and state_now == "BLOCKED", "the owner blocks SECOND, with a reason")

        # --- part 3: Ліна's page back on the network; opened again --------------------
        log.write("\n# Part 3. Ліна's page back on the network, then opened again")
        sent, told, kept_now = bsm.back_on(lina, "Ліна", is_movement, log)
        log.check(sum(1 for c in sent if is_movement(c)) == 1 and any(c.endswith(" 403") for c in sent
                                                                     if is_movement(c))
                  and movements("What the server holds after Ліна's page") == "0",
                  f"Ліна's «Розмін» sent once and refused (403): nothing recorded; sent {sent}")
        log.check(kr.JOURNALS["change"] in kept_now and any(BLOCKED_WORDS in t for t in told),
                  f"her phone keeps it and says «{BLOCKED_WORDS}»: {told[:4]}")
        again = reopened(lina)
        log.write(f"\nЛіна's app opened again: `{again[:700]}`\n\nIts sections: {tabs(lina)}")
        log.check("Магазин заблоковано власником з" in again and kr.JOURNALS["change"] in kw.keeps(lina),
                  "Ліна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone "
                  "still keeps the «Розмін»")

        # --- part 4: Олена pays at MAIN while SECOND is blocked ------------------------
        log.write(f"\n# Part 4. While SECOND is blocked, {BUYER} pays 300 at MAIN's till, to Оксана")
        oksana.calls()
        # The heading reads in capitals on the page (`t-label`), as its
        # words are taken (first-run.md).
        seen = pay_elsewhere(oksana, BUYER_PHONE, "300")
        oksana.see(text(starts("Внесок записано")))
        time.sleep(2)
        posted = kw.posts(oksana.calls())
        paid_words = kw.words(oksana)
        log.write(f"\nОксана's till on the way: `{seen}`\n\nIt sent {posted}; it says `{paid_words[:600]}`")
        taken = server.psql(
            "SELECT s.code || ' ' || e.amount::text || ' ' || t.code FROM credit_entry e\n"
            "JOIN customer_credit c ON c.id = e.credit_id JOIN store s ON s.id = c.store_id\n"
            "JOIN store t ON t.id = e.taken_at_store_id WHERE e.kind = 'PAYMENT';",
            title="The payments taken by another store: the debt's store, the sum, the store that took it")
        log.check("магазини, що не працюють" in seen.lower() and sum(1 for c in posted if "/payments" in c) == 1
                  and any("/payments" in c and c.endswith(" 201") for c in posted)
                  and taken == "SECOND 300.00 MAIN" and owed() == 1700 and "1 700,00" in paid_words,
                  f"at MAIN's till Оксана finds {BUYER}'s debt of SECOND by her whole phone, under «Магазини, що не "
                  f"працюють», and takes 300 in cash: recorded once ({posted}), taken by MAIN, the debt still "
                  f"SECOND's: `{taken}`; {BUYER} owes {owed()}")

        # --- part 5: SECOND trades again -----------------------------------------------
        log.write("\n# Part 5. The owner lets SECOND trade again; Ліна's app opened in SECOND")
        active = set_state(owner, goods.second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe answer: {bs.answer(active)}")
        lina.calls()
        kw.opened(lina)
        done = bsm.settled(lina, kr.JOURNALS["change"])
        posted = kw.posts(lina.calls())
        made = movements("SECOND's movements after Ліна's app")
        log.write(f"\nЛіна's app sent {posted}; it says `{kw.words(lina)[:500]}`\n\nSECOND's movements: {made}")
        log.check(active.status_code == 200 and done and sum(1 for c in posted if is_movement(c)) <= 1
                  and made == "1 IN 500.00" and owed() == 1700,
                  f"SECOND trades again; opened there, Ліна's app sends the «Розмін» once by itself: {made}; her "
                  f"phone keeps nothing; {BUYER} still owes {owed()}")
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

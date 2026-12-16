"""A buyer with two debts at one store pays a part of one in cash and a part
of the other by card, from her card in «Покупці», both left open. The item
a run of 2026-12-15 left (two-debts-part-each-rehearsal-2026-12-15-report.md,
«Not rehearsed»: a part of one debt by card and of the other in cash), on
one server at main's code.

The rules: the card's «Внесок», with more than one debt, asks «На який
борг вносить?» first, nothing chosen; with one, it is that debt's payment
(owner decision, 2026-10-01; `credits/Customer.tsx`); each payment is of
one debt, paid one way, given by the button that takes it: «Готівка»,
«Картка» or «Переказ» (owner decision, 2026-10-04; ADR-0012 §B12, G23);
«Покупці» adds a buyer's debts up on one row and shows one status at a
time, «Винні зараз · Сплачені · Списані» (owner decision, 2026-11-01,
В2 (а)); a debt's payment in cash is the drawer's (G7), one by card is
the terminal's, shown beside the drawer at the close:

1. Through the API, the owner sells on credit at MAIN to Ірина Боржник
   twice: «Лоран шоколад» L, 2 000, 500 paid now; «Лоран бежевий» M,
   1 800, 800 paid now. Оксана makes MAIN's first count, 1 000, moved
   a business day back.
2. Оксана, «Ще» › «Покупці», Ірина's card: «Внесок» — the choice, nothing
   chosen; «Лоран шоколад», 600, «Готівка»; back on the card, «Внесок» —
   both still open, so the choice again; «Лоран бежевий», 400, «Картка».
   Each payment recorded with its own way?
3. «Покупці»: Ірина under «Винні зараз», 1 500 on one row, two debts; not
   under «Сплачені»?
4. Оксана closes MAIN's drawer counting 1 600: expected 1 000 + 600, the
   card's 400 beside the drawer? The day's report: 400 by card, 1 900 in
   cash (the two sales' 1 300 paid now, and 600); debt payments 2 300, as
   the report counts a debt's first payment, made with its sale, among them
   (`reports/sales.py`, `Figures`)? The first run expected 1 000 there and
   logged the app's 2 300 as a finding: the script's miss, kept beside the
   evidence as first-run.md.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_two_debts_card_and_cash.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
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


# Both debts paid off one after the other, of 2026-12-13, and through it the
# runs before. (A part of each in cash, of 2026-12-15, is this run's model:
# its choice and its card are copied here, not loaded.)
td = _load("two_debts_card", HERE.parent / "2026-12-13-two-debts-card/rehearse_two_debts_card.py")
pd, ce, bc, kr, kw, pages = td.pd, td.ce, td.bc, td.kr, td.kw, td.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG
role, text, css, starts = kr.role, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-two-debts-card-and-cash-1216"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ce.bs.asp.ksc.WORK = ce.bs.WORK = ce.bsp.WORK = ce.bsm.WORK = WORK
bc.bos.WORK = bc.WORK = ce.be.WORK = ce.el.WORK = ce.ec.WORK = ce.ew.WORK = ce.WORK = pd.WORK = td.WORK = WORK
plain, DAY_BACK = td.plain, td.DAY_BACK
DEBTOR, DEBTOR_PHONE = td.DEBTOR, td.DEBTOR_PHONE
listed_as = td.listed_as
DEBTS = "Борги, на які можна внести"


def pay_on_card(hand: Hand, amount: str, way: str) -> str:
    """S21 from the card: the sum on the keypad, then the way's button; the
    result's words. (2026-12-13's took «Готівка» alone.)"""
    hand.see(role("group", "Внесок"))
    for digit in amount:
        hand.tap(role("group", "Внесок"), role("button", digit))
    hand.tap(role("group", "Внесок"), role("button", way))
    hand.see(role("heading", starts("Внесок записано")))
    time.sleep(2)
    kw.pause()
    return plain(kw.words(hand))


def choose(hand: Hand) -> str:
    """The card's «Внесок» when it asks: the list it offers."""
    hand.tap(role("button", "Внесок"))
    hand.see(role("list", DEBTS))
    time.sleep(1)
    return plain(hand.phones.do("text", phone=hand.phone, loc=[role("list", DEBTS)]))


def back_on_card(hand: Hand) -> str:
    hand.tap(role("button", DEBTOR))
    hand.see(role("list", "Історія покупця"))
    time.sleep(2)
    kw.pause()
    return plain(kw.words(hand))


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
    log.write(f"# Rehearsal: a part of one of a buyer's two debts paid in cash and of the other by card, from her "
              "card in «Покупці», both left open"
              f"\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way "
              "out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, "
              f"on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, "
              "opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; two debts; MAIN's first count --------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; {DEBTOR}'s two debts; MAIN's first count")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран шоколад", "L", 1)
        goods.receive("Лоран бежевий", "M", 1)
        credits = []
        for model, code, price, now in (("Лоран шоколад", "L", "2000.00", "500.00"),
                                         ("Лоран бежевий", "M", "1800.00", "800.00")):
            variant, size = goods.size(model, code)
            credits.append(owner.ok("POST", "/api/v1/sales", {
                "store_id": goods.main, "command_id": str(uuid.uuid4()),
                "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": goods.shared,
                           "quantity": 1, "unit_price": price}], "payment_method": "CASH",
                "credit": {"customer_name": DEBTOR, "customer_phone": DEBTOR_PHONE, "paid_now": now}},
                key=True, expect=201)["credit"]["credit_id"])
        phones = Phones(log)
        phones.do("new", phone="oksana", tg=SELLER_TG, name="Оксана", version=None)
        oksana = hands["oksana"] = Hand(phones, "oksana")
        kw.opened(oksana)
        first = bc.count_drawer(oksana, True, "1000")
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        log.write(f"\nThe closes now: `{moved}`")
        log.check("Перший підрахунок записано" in first and len(credits) == 2,
                  f"two debts of {DEBTOR}: 1 500 and 1 000 owed; {kyiv_now():%H:%M} MAIN's first count, 1 000, a "
                  "business day back")

        # --- part 2: her card; a part of each ------------------------------------------------------
        log.write(f"\n# Part 2. Оксана, «Ще» › «Покупці», {DEBTOR}'s card: «Внесок», 600 of «Лоран шоколад», "
                  "«Готівка»; «Внесок» again, 400 of «Лоран бежевий», «Картка»")
        kw.opened(oksana)
        kw.more_row(oksana, "Покупці")
        oksana.see(role("button", starts(f"{DEBTOR}, ")))
        oksana.tap(role("button", starts(f"{DEBTOR}, ")))
        oksana.see(role("list", "Історія покупця"))
        time.sleep(1)
        card = plain(kw.words(oksana))
        oksana.calls()
        choice = choose(oksana)
        oksana.tap(role("list", DEBTS), role("button", starts("Лоран шоколад")))
        first_paid = pay_on_card(oksana, "600", "Готівка")
        between = back_on_card(oksana)
        again = choose(oksana)
        oksana.tap(role("list", DEBTS), role("button", starts("Лоран бежевий")))
        second_paid = pay_on_card(oksana, "400", "Картка")
        after = back_on_card(oksana)
        posted = kw.posts(oksana.calls())
        log.write(f"\nHer card: `{card[:900]}`\n\n«На який борг вносить?»: `{choice[:500]}`\n\nThe first paid: "
                  f"`{first_paid[:500]}`\n\nBack on her card: `{between[:900]}`\n\n«Внесок» again: `{again[:500]}`"
                  f"\n\nThe second paid: `{second_paid[:500]}`\n\nBack on her card: `{after[:900]}`\n\nIt sent "
                  f"{posted}")
        log.check("1 500,00 грн" in choice and "1 000,00 грн" in choice and "Лоран шоколад" in choice
                  and "Лоран бежевий" in choice,
                  f"«Внесок» with two debts: «На який борг вносить?», both offered, nothing chosen: `{choice[:300]}`")
        log.check("Залишок боргу 900,00 грн" in first_paid and "Лоран шоколад" in again and "Лоран бежевий" in again
                  and "900,00 грн" in again and "1 000,00 грн" in again,
                  "600 of «Лоран шоколад» in cash: «Залишок боргу 900,00 грн»; back on her card, «Внесок» asks "
                  "again, both still offered, 900 and 1 000")
        log.check("Залишок боргу 600,00 грн" in second_paid
                  and sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 2,
                  "400 of «Лоран бежевий» by card: «Залишок боргу 600,00 грн»; two payments recorded, one each")
        paid = server.psql(
            "SELECT string_agg(c.status || ' ' || e.amount::text || ' ' || e.payment_method::text, ', ' "
            "ORDER BY e.amount DESC) FROM customer_credit c "
            "JOIN credit_entry e ON e.credit_id = c.id AND e.kind = 'PAYMENT' "
            f"WHERE c.id IN ('{credits[0]}', '{credits[1]}') AND e.amount IN (600, 400);",
            title="Her debts and their payments")
        owing = [owner.get(f"/api/v1/credits/{credit}")["owed"] for credit in credits]
        log.write(f"\nThe database: `{paid}`; owed, through the API: {owing}")
        log.check(paid == "OPEN 600.00 CASH, OPEN 400.00 CARD" and owing == ["900.00", "600.00"],
                  f"each debt paid by its own payment, each its own way, both open: 900 and 600 owed (`{paid}`)")

        # --- part 3: «Покупці» ------------------------------------------------------------------------
        log.write("\n# Part 3. «Покупці»: «Винні зараз», «Сплачені»")
        kw.opened(oksana)
        kw.more_row(oksana, "Покупці")
        time.sleep(2)
        owing_now = listed_as(oksana, "Винні зараз")
        settled = listed_as(oksana, "Сплачені")
        log.write(f"\n«Винні зараз»: `{owing_now[:600]}`\n\n«Сплачені»: `{settled[:600]}`")
        log.check(DEBTOR in owing_now and "1 500,00 грн" in owing_now and "2 борги" in owing_now
                  and DEBTOR not in settled,
                  f"{DEBTOR} under «Винні зараз», 1 500 on one row, two debts; not under «Сплачені»")

        # --- part 4: the close; the day's report --------------------------------------------------------
        log.write("\n# Part 4. Оксана closes MAIN's drawer counting 1 600; the day's report, through the API")
        kw.opened(oksana)
        closed = plain(bc.count_drawer(oksana, False, "1600"))
        log.write(f"\nHer close: `{closed[:700]}`")
        log.check("Мало бути 1 600,00 грн" in closed and "Збіглося до копійки" in closed
                  and "Картка звірте з чеком терміналу 400,00 грн" in closed,
                  "the close: «Мало бути 1 600,00 грн» — the first count's 1 000 and the 600 in cash — «Збіглося до "
                  "копійки»; «Картка звірте з чеком терміналу 400,00 грн» beside the drawer")
        day = kyiv_now().date()
        got = owner.get(f"/api/v1/reports/sales?date_from={day:%Y-%m-%d}&date_to={day:%Y-%m-%d}")
        main_fig = next(s for s in got["stores"] if s["store_id"] == goods.main)
        ways = {w["method"]: w["came_in"] for w in main_fig["ways"]}
        log.write(f"\nThe day's report at MAIN: debt payments {main_fig['debt_payments']}, money {main_fig['money']}, "
                  f"came in by way {ways}")
        log.check(str(main_fig["debt_payments"]) == "2300.00" and str(ways.get("CARD")) == "400.00"
                  and str(ways.get("CASH")) == "1900.00",
                  "the day's report at MAIN: by card 400; in cash 1 900, the sales' 1 300 paid now and the 600; debt "
                  "payments 2 300, the first payments made with the sales among them")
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

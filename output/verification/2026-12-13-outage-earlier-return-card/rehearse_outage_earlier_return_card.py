"""A sale and its return of the evening before, typed from paper after
midnight, and a debt's payment from paper by card. The items the paper
return and payment typed after the close left
(outage-return-payment-close-rehearsal-2026-12-13-report.md, «Not
rehearsed»: a return or payment of an earlier day; by card from paper), on
one server at main's code.

The rules: anything typed from paper counts on the day it was typed, its
mark naming the paper's time (owner decisions 2026-10-04, 2026-10-07 and
2026-10-10; ADR-0013 §5.6, ADR-0021); «Звіт про продажі» cuts days by the
store's calendar; a payment taken by card during the outage never says to
charge the terminal: the customer is gone and a second charge is the risk
(owner decision 2026-10-07; `paidDuringOutage`, «Уже взяли під час
збою»):

1. Installed at main, after midnight. Through the API, the owner sells
   Лоран шоколад L to Ірина Боржник on credit, 2 000, 500 paid now. MAIN's
   «Звіт» of yesterday and of today, through the API.
2. Оксана, a seller of MAIN, types from paper a sale of yesterday 19:00,
   Лоран бежевий M, 1 800, cash; then its return of yesterday 20:30.
3. She types from paper Ірина's payment of yesterday 20:45, 300, «З паперу
   · Картка». What the page says: no «Проведіть на терміналі»?
4. The reports again: yesterday's as it was; today's holds the paper sale,
   its return and the payment?
5. On the owner's page, «Звіт про продажі» › «Продажі й повернення»: the
   return's mark with the paper's day and time?

The outage itself is not staged: the paper is of the evening before, as a
seller brings it the next day. The phones are headless Chromium pages, a
Pixel 7's screen in Kyiv's time, each with its own storage, opened without
a Telegram version. Everything runs in the Compose project
`birka-kept-check`, Caddy on this Mac's loopback (58280/58643), the phones'
server on 58992. Test secrets are made for the run and kept out of the log.
This project's images are removed at the end; the build cache stays.

Usage: rehearse_outage_earlier_return_card.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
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


# The paper of the evening before, of the same night, and the paper return
# and payment typed after the close: through them the paper's sheet, the
# install, people and phones.
oe = _load("outage_earlier_day", HERE.parent / "2026-12-13-outage-earlier-day/rehearse_outage_earlier_day.py")
orp = _load("outage_return_payment_close",
            HERE.parent / "2026-12-13-outage-return-payment-close/rehearse_outage_return_payment_close.py")
op, bc, bsm, bsp, bs, kr, kw, pages = oe.op, oe.bc, oe.bsm, oe.bsp, oe.bs, oe.kr, oe.kw, oe.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-outage-earlier-return-card-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = op.WORK = oe.WORK = orp.WORK = WORK
PAPER, plain, from_paper = op.PAPER, op.plain, orp.from_paper
BEIGE = oe.BEIGE
DEBTOR, DEBTOR_PHONE = orp.DEBTOR, "0671110009"


def yesterday_on(hand: Hand) -> None:
    hand.tick(label("Це було вчора"))


def paper_return_yesterday(hand: Hand, model_size: str, search: str, at: str) -> None:
    """The till's «Повернути», the sale found, «Вношу повернення з паперу»
    of yesterday, its one unit, «З паперу · Повернути покупцю …»."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Повернути"))
    hand.type_in(search, role("searchbox", "Що повертають?"))
    hand.press(loc=[role("searchbox", "Що повертають?")], key="Enter")
    hand.tap(role("button", starts(f"Оформити повернення: {model_size},")), ["first"])
    from_paper(hand, "Вношу повернення з паперу", at)
    yesterday_on(hand)
    hand.tap(css(".line-return"), role("button", "Цілі: більше"))
    hand.tap(role("button", starts("З паперу · Повернути покупцю")))


def paper_card_payment_yesterday(hand: Hand, debtor: str, amount: str, at: str) -> None:
    """The till's «Внесок», the debt, «Вношу внесок з паперу» of yesterday,
    the sum, «З паперу · Картка»."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Внесок"))
    hand.tap(role("button", starts(f"Відкрити борг: {debtor}")))
    from_paper(hand, "Вношу внесок з паперу", at)
    yesterday_on(hand)
    for digit in amount:
        hand.tap(role("group", "Внесок"), role("button", digit))
    hand.tap(role("group", "Внесок"), role("button", "З паперу · Картка"))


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
    log.write(f"# Rehearsal: a sale and its return of the evening before from paper, and a payment from paper by "
              f"card\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way "
              "out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, "
              f"on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, "
              "opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; Ірина's debt; the reports before --------------------------
        today = kyiv_now().date()
        yesterday = today - timedelta(days=1)
        log.write(f"\n# Part 1. Installed at main, `{new}`; {DEBTOR}'s debt; «Звіт» of {yesterday:%d.%m} and "
                  f"{today:%d.%m}")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран шоколад", "L", 2)
        choc, choc_l = goods.size("Лоран шоколад", "L")
        beige, beige_m = goods.size("Лоран бежевий", "M")
        credit = owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": choc, "size_id": choc_l, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "2000.00"}], "payment_method": "CASH",
            "credit": {"customer_name": DEBTOR, "customer_phone": DEBTOR_PHONE, "paid_now": "500.00"}},
            key=True, expect=201)["credit"]["credit_id"]

        def owed() -> Decimal:
            return Decimal(owner.get(f"/api/v1/credits/{credit}")["owed"])

        def report(day) -> dict:
            got = owner.get(f"/api/v1/reports/sales?date_from={day:%Y-%m-%d}&date_to={day:%Y-%m-%d}")
            main = next(s for s in got["stores"] if s.get("store_id") == goods.main)
            return {k: main.get(k) for k in ("sales", "sold", "returns", "returned", "paid_in_full", "debt_payments",
                                              "paid_back", "money")}

        before = {yesterday: report(yesterday), today: report(today)}
        log.write(f"\nMAIN's report before: {json.dumps({str(k): v for k, v in before.items()}, ensure_ascii=False)}")
        log.check(before[yesterday]["sales"] == 0 and before[today]["sales"] == 1 and owed() == 1500,
                  f"{kyiv_now():%H:%M}: nothing at MAIN yesterday; today the credit sale alone; {DEBTOR} owes "
                  f"{owed()}")

        # --- part 2: a sale and its return of yesterday, from paper -----------------------------
        log.write(f"\n# Part 2. Оксана types from paper a sale of {yesterday:%d.%m} 19:00, then its return of 20:30")
        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana, owner_page = hands["oksana"], hands["owner"]
        oksana.calls()
        oe.paper_sale_yesterday(oksana, beige, beige_m, goods.shared, "1800", "19:00")
        oksana.see(text(starts("Продаж записано")))
        kw.pause()
        paper_return_yesterday(oksana, f"{BEIGE} · M", "Лоран", "20:30")
        oksana.see(text(starts("Повернення записано")))
        kw.pause()
        returned = plain(kw.words(oksana))
        posted = kw.posts(oksana.calls())
        refund = server.psql(
            "SELECT during_outage || ' ' || total_amount::text || ' ' || "
            "to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM') || ' ' || "
            "to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM HH24:MI') FROM refund;",
            title="The return: its mark, sum, the day typed and the paper's day and time")
        mark = f"за папером {yesterday:%d.%m}, 20:30"
        log.write(f"\nIt sent {posted}; the return says `{returned[:700]}`")
        log.check(sum(1 for c in posted if c.startswith("POST /api/v1/sales ") and c.endswith(" 201")) == 1
                  and sum(1 for c in posted if "/refunds" in c and c.endswith(" 201")) == 1
                  and "Повернено під час збою" in returned and mark in returned
                  and refund == f"true 1800.00 {today:%d.%m} {yesterday:%d.%m} 20:30",
                  f"the sale and its return each recorded once; the return says «Повернено під час збою … {mark}»; "
                  f"the database: typed {today:%d.%m}, the paper's {yesterday:%d.%m} 20:30 beside it (`{refund}`)")

        # --- part 3: a payment of yesterday from paper, by card -----------------------------------
        log.write(f"\n# Part 3. Оксана types from paper {DEBTOR}'s payment of {yesterday:%d.%m} 20:45, 300, by card")
        paper_card_payment_yesterday(oksana, DEBTOR, "300", "20:45")
        oksana.see(text(starts("Внесок записано")))
        kw.pause()
        paid = plain(kw.words(oksana))
        posted = kw.posts(oksana.calls())
        entry = server.psql(
            "SELECT during_outage || ' ' || amount::text || ' ' || payment_method || ' ' || "
            "to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM') || ' ' || "
            "to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM HH24:MI') FROM credit_entry "
            "WHERE kind = 'PAYMENT' AND during_outage;",
            title="The payment: its mark, sum, way, the day typed and the paper's day and time")
        log.write(f"\nIt sent {posted}; the payment says `{paid[:700]}`")
        log.check(sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 1
                  and "Уже взяли під час збою" in paid and "Проведіть на терміналі" not in paid
                  and entry == f"true 300.00 CARD {today:%d.%m} {yesterday:%d.%m} 20:45" and owed() == 1200,
                  f"recorded once; the page says «Уже взяли під час збою», nothing of the terminal; the database: "
                  f"by card, typed {today:%d.%m}, the paper's {yesterday:%d.%m} 20:45 (`{entry}`); {DEBTOR} owes "
                  f"{owed()}")

        # --- part 4: the reports after -----------------------------------------------------------
        log.write("\n# Part 4. The reports after")
        after = {yesterday: report(yesterday), today: report(today)}
        log.write(f"\nMAIN's report after: {json.dumps({str(k): v for k, v in after.items()}, ensure_ascii=False)}")
        log.check(after[yesterday] == before[yesterday] and after[today]["sales"] == 2 and after[today]["returns"] == 1
                  and str(after[today]["returned"]) == "1800.00" and str(after[today]["debt_payments"]) == "800.00",
                  f"{yesterday:%d.%m}'s report as it was; {today:%d.%m}'s holds the paper sale and its return, 1 800, "
                  "and the payment beside the 500 paid at the credit sale, 800")

        # --- part 5: «Звіт про продажі» on the owner's page ------------------------------------------
        log.write("\n# Part 5. On the owner's page: «Гроші» › «Звіт про продажі» › «Продажі й повернення»")
        owner_page.tap(role("navigation", "Розділи"), role("button", "Гроші"))
        owner_page.tap(role("button", starts("Звіт про продажі")))
        owner_page.see(role("heading", starts("Звіт про продажі")))
        kw.pause()
        summary = plain(kw.words(owner_page))
        owner_page.tap(role("button", starts("Продажі й повернення")))
        owner_page.see(role("list", "Продажі й повернення"))
        kw.pause()
        entries = plain(owner_page.phones.do("text", phone="owner", loc=[role("list", "Продажі й повернення")]))
        log.write(f"\nThe report: `{summary[:1000]}`\n\nIts «Продажі й повернення»: `{entries[:1200]}`")
        log.check(f"Повернено під час збою · {mark} · внесено: Оксана" in entries
                  and f"Продано під час збою · за папером {yesterday:%d.%m}, 19:00 · внесено: Оксана" in entries,
                  f"today's list on the owner's page: the return «Повернено під час збою · {mark} · внесено: "
                  f"Оксана», and its sale with the paper's 19:00")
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

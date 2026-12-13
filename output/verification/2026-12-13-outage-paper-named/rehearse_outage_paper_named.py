"""A paper sale naming who sold, and a debt's payment from paper by
transfer naming who took it. The items the paper of the evening before and
its return left (outage-earlier-day-rehearsal-2026-12-13-report.md and
outage-earlier-return-card-rehearsal-2026-12-13-report.md, «Not
rehearsed»: who sold or took it, named on the paper; by transfer from
paper), on one server at main's code.

The rules: the paper sale's mark says who sold and the paper's time, as
the paper says, and `by` stays whoever typed it (owner decisions 2026-10-04
and 2026-10-07; ADR-0013 §5.6); a return's or payment's says who took it
(owner decision 2026-10-10; ADR-0021). Whoever is named is chosen from the
store's people in «З паперу», «Не вказано» first (В-ЗП5 (а)). Money taken
by transfer during the outage is checked against the paper, never asked
again: «отримано під час збою, звірте з папером» (owner decision
2026-10-07):

1. Installed at main. Through the API, the owner sells Лоран шоколад L to
   Ірина Боржник on credit, 2 000, 500 paid now.
2. Оксана, a seller of MAIN, types from paper a sale of a quarter of an
   hour ago: «Вношу продаж з паперу», «Сервер не відповідав», «Хто
   продав»: Дарина; the paper's time; Лоран бежевий M, 1 800, cash. The
   receipt names Дарина; the database too, the sale typed by Оксана?
3. She types from paper Ірина's payment of the same time, 300, «Хто
   прийняв»: Дарина, «З паперу · Переказ». The page names Дарина, says to
   check the transfer against the paper, and nothing of waiting for it?
4. On the owner's page, «Звіт про продажі» › «Продажі й повернення»: the
   sale's mark names Дарина as the seller and Оксана as who typed it?

The outage itself is not staged: the paper is typed afterwards, as a
seller brings it. The phones are headless Chromium pages, a Pixel 7's
screen in Kyiv's time, each with its own storage, opened without a
Telegram version. Everything runs in the Compose project
`birka-kept-check`, Caddy on this Mac's loopback (58280/58643), the phones'
server on 58992. Test secrets are made for the run and kept out of the log.
This project's images are removed at the end; the build cache stays.

Usage: rehearse_outage_paper_named.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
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


# The paper return and payment of the evening before, of the same night,
# and through it the paper's sheet, the install, people and phones.
oc = _load("outage_earlier_return_card",
           HERE.parent / "2026-12-13-outage-earlier-return-card/rehearse_outage_earlier_return_card.py")
oe, orp, op, bc, bsm, bsp, bs, kr, kw, pages = oc.oe, oc.orp, oc.op, oc.bc, oc.bsm, oc.bsp, oc.bs, oc.kr, oc.kw, oc.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, CASHIER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG, kr.CASHIER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-outage-paper-named-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = op.WORK = oe.WORK = orp.WORK = oc.WORK = WORK
PAPER, plain = op.PAPER, op.plain
DEBTOR, DEBTOR_PHONE, NAMED = oc.DEBTOR, oc.DEBTOR_PHONE, "Дарина"


def from_paper_naming(hand: Hand, switch: str, who: str, at: str) -> None:
    """The paper switch on; in «З паперу», «Сервер не відповідав» and the
    person the paper names; the paper's time."""
    hand.tick(label(switch))
    if not hand.see(PAPER, timeout=3000):
        hand.tap(css(".paper-series"))
    hand.settled(PAPER)
    hand.tick(PAPER, role("radio", "Сервер не відповідав"))
    hand.tick(PAPER, role("radio", who))
    hand.tap(PAPER, role("button", "Готово"))
    hand.type_in(at, label("Час з паперу"))


def named_paper_sale(hand: Hand, variant: str, size: str, location: str, price: str, who: str, at: str) -> None:
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
    from_paper_naming(hand, "Вношу продаж з паперу", who, at)
    hand.tap(css(f'button.size-cell[data-stock="{variant}:{size}"][data-location="{location}"]'))
    hand.settled(role("dialog", "Кошик"))
    hand.type_in(price, role("dialog", "Кошик"), label("Ціна, грн"))
    hand.tap(role("dialog", "Кошик"), role("button", "Готово"))
    hand.tap(pages.PAY, role("button", "З паперу · Готівка"))


def named_paper_transfer(hand: Hand, debtor: str, amount: str, who: str, at: str) -> str:
    """«Внесок», the debt, from paper naming who took it, the sum; what the
    panel says under its buttons; «З паперу · Переказ»."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Внесок"))
    hand.tap(role("button", starts(f"Відкрити борг: {debtor}")))
    from_paper_naming(hand, "Вношу внесок з паперу", who, at)
    for digit in amount:
        hand.tap(role("group", "Внесок"), role("button", digit))
    before = plain(kw.words(hand))
    hand.tap(role("group", "Внесок"), role("button", "З паперу · Переказ"))
    return before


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
    log.write(f"# Rehearsal: a paper sale naming who sold, and a payment from paper by transfer naming who took it"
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
        # --- part 1: installed; Ірина's debt ----------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; {DEBTOR}'s debt")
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

        people = server.psql(f"SELECT string_agg(display_name || ' ' || telegram_user_id::text, ', ') FROM app_user "
                             f"WHERE telegram_user_id IN ({SELLER_TG}, {CASHIER_TG});",
                             title="Оксана and Дарина, by name")
        log.check(owed() == 1500 and NAMED in people, f"{DEBTOR} owes {owed()}; {NAMED} is one of MAIN's people")

        # --- part 2: the paper sale, naming who sold ----------------------------------------
        on_paper = kyiv_now() - timedelta(minutes=15)
        at = f"{on_paper:%H:%M}"
        today = f"{on_paper:%d.%m}"
        log.write(f"\n# Part 2. Оксана types from paper a sale of {at}, the paper naming {NAMED} as who sold")
        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana, owner_page = hands["oksana"], hands["owner"]
        oksana.calls()
        named_paper_sale(oksana, beige, beige_m, goods.shared, "1800", NAMED, at)
        oksana.see(text(starts("Продаж записано")))
        kw.pause()
        receipt = plain(kw.words(oksana))
        posted = kw.posts(oksana.calls())
        sale = server.psql(
            "SELECT s.during_outage || ' ' || sold.display_name || ' ' || typed.display_name || ' ' || "
            "to_char(s.outage_sold_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM sale s\n"
            "JOIN app_user sold ON sold.id = s.outage_sold_by JOIN app_user typed ON typed.id = s.seller_user_id;",
            title="The sale: its mark, who sold by the paper, who typed it, the paper's time")
        mark = f"Продано під час збою · продавець: {NAMED} · за папером {today}, {at}"
        log.write(f"\nIt sent {posted}; its receipt: `{receipt[:700]}`")
        log.check(sum(1 for c in posted if c.startswith("POST /api/v1/sales ") and c.endswith(" 201")) == 1
                  and mark in receipt and sale == f"true {NAMED} Оксана {at}",
                  f"recorded once; the receipt says «{mark}»; the database: sold by {NAMED} on the paper, typed by "
                  f"Оксана (`{sale}`)")

        # --- part 3: the payment by transfer, naming who took it -------------------------------
        log.write(f"\n# Part 3. Оксана types from paper {DEBTOR}'s payment of {at}, 300, by transfer, the paper naming "
                  f"{NAMED} as who took it")
        panel = named_paper_transfer(oksana, DEBTOR, "300", NAMED, at)
        oksana.see(text(starts("Внесок записано")))
        kw.pause()
        paid = plain(kw.words(oksana))
        posted = kw.posts(oksana.calls())
        entry = server.psql(
            "SELECT e.during_outage || ' ' || e.amount::text || ' ' || e.payment_method || ' ' || took.display_name "
            "|| ' ' || to_char(e.outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM credit_entry e\n"
            "JOIN app_user took ON took.id = e.outage_taken_by WHERE e.kind = 'PAYMENT' AND e.during_outage;",
            title="The payment: its mark, sum, way, who took it by the paper, the paper's time")
        log.write(f"\nUnder the panel's buttons, before the press: `{panel[-300:]}`\n\nIt sent {posted}; the payment "
                  f"says `{paid[:800]}`")
        log.check(f"Хто прийняв: {NAMED} · за папером сьогодні, {at}" in panel,
                  f"before the press, under the buttons: «Хто прийняв: {NAMED} · за папером сьогодні, {at}»")
        log.check(sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 1
                  and f"хто прийняв: {NAMED}" in paid and "отримано під час збою, звірте з папером" in paid
                  and "Перевірте, що переказ надійшов" not in paid
                  and entry == f"true 300.00 TRANSFER {NAMED} {at}" and owed() == 1200,
                  f"recorded once; the page names {NAMED}, says «отримано під час збою, звірте з папером», nothing of "
                  f"checking the transfer came; the database: by transfer, taken by {NAMED} on the paper "
                  f"(`{entry}`); {DEBTOR} owes {owed()}")

        # --- part 4: «Звіт про продажі» on the owner's page --------------------------------------
        log.write("\n# Part 4. On the owner's page: «Гроші» › «Звіт про продажі» › «Продажі й повернення»")
        owner_page.tap(role("navigation", "Розділи"), role("button", "Гроші"))
        owner_page.tap(role("button", starts("Звіт про продажі")))
        owner_page.see(role("heading", starts("Звіт про продажі")))
        kw.pause()
        owner_page.tap(role("button", starts("Продажі й повернення")))
        owner_page.see(role("list", "Продажі й повернення"))
        kw.pause()
        entries = plain(owner_page.phones.do("text", phone="owner", loc=[role("list", "Продажі й повернення")]))
        log.write(f"\nIts «Продажі й повернення»: `{entries[:900]}`")
        log.check(f"{mark} · внесено: Оксана" in entries,
                  f"the owner's list: «{mark} · внесено: Оксана»")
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

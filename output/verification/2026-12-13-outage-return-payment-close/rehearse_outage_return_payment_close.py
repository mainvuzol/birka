"""A return and a debt payment of an outage typed from paper after the
drawer's close: their marks and money, and the pair they leave on two
closes, with the close's other quick reason. The sibling of the paper sale
of the same night (outage-paper-close-rehearsal-2026-12-13-report.md), and
the drawer's side of a return typed again across a close, which the
2026-12-07 restore left uncounted (restore-gaps-rehearsal-2026-12-07-report.md,
«Not rehearsed»), on one server at main's code, with a real outage.

Owner decision G8: under «Чому не збігається?» two quick choices fill the
reason: «Продаж під час збою», and «Повернення чи внесок під час збою» for
the pair a return or a debt payment typed after the close leaves:

1. Through the API: the goods; a cash sale at MAIN, Лоран бежевий M for
   2 500; a credit sale to Ірина Боржник, 3 000, 1 000 paid now, 2 000 owed.
   Оксана, a seller of MAIN, makes MAIN's first count, 5 000, on her page;
   it is moved a business day back.
2. The outage: the API stopped. On paper, Оксана hands 2 500 back for the
   Лоран and takes 400 from Ірина. The drawer holds 5 000 − 2 500 + 400 =
   2 900. The API started again.
3. Before typing the paper, Оксана closes the drawer, counting 2 900. Short
   by 2 100? The reason, «Повернення чи внесок під час збою», one tap.
4. She types the return («Повернути», «Вношу повернення з паперу») and the
   payment («Внесок», «Вношу внесок з паперу»), each «Сервер не відповідав»
   and the paper's time. Their marks, and their money in the next period?
5. The closes moved a business day back again: the next evening. Оксана
   counts 2 900 again. Over by 2 100? The same tap.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_outage_return_payment_close.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import uuid
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The paper sale typed after the close, of the same night, and through it
# the runs before: the project, install, people, phones, the first count,
# the staging of a business day, the outage, the close with a quick reason.
op = _load("outage_paper_close", HERE.parent / "2026-12-13-outage-paper-close/rehearse_outage_paper_close.py")
bc, bsm, bsp, bs, kr, kw, pages = op.bc, op.bsm, op.bsp, op.bs, op.kr, op.kw, op.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-outage-return-payment-close-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = op.WORK = WORK
DAY_BACK, PAPER, plain = bc.DAY_BACK, op.PAPER, op.plain
REASON = "Повернення чи внесок під час збою"
BEIGE, DEBTOR, DEBTOR_PHONE = "Лоран бежевий бежевий", "Ірина Боржник", "0671110009"


def from_paper(hand: Hand, switch: str, at: str) -> None:
    """The paper switch on, «Сервер не відповідав» in «З паперу», the paper's
    time."""
    hand.tick(label(switch))
    if not hand.see(PAPER, timeout=3000):
        hand.tap(css(".paper-series"))
    hand.settled(PAPER)
    hand.tick(PAPER, role("radio", "Сервер не відповідав"))
    hand.tap(PAPER, role("button", "Готово"))
    hand.type_in(at, label("Час з паперу"))


def paper_return(hand: Hand, model_size: str, search: str, at: str) -> None:
    """The till's «Повернути», the sale found, «Вношу повернення з паперу»,
    its one unit, «З паперу · Повернути покупцю …»."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Повернути"))
    hand.type_in(search, role("searchbox", "Що повертають?"))
    hand.press(loc=[role("searchbox", "Що повертають?")], key="Enter")
    hand.tap(role("button", starts(f"Оформити повернення: {model_size},")), ["first"])
    from_paper(hand, "Вношу повернення з паперу", at)
    hand.tap(css(".line-return"), role("button", "Цілі: більше"))
    hand.tap(role("button", starts("З паперу · Повернути покупцю")))


def paper_payment(hand: Hand, debtor: str, amount: str, at: str) -> None:
    """The till's «Внесок», the debt, «Вношу внесок з паперу», the sum,
    «З паперу · Готівка»."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Внесок"))
    hand.tap(role("button", starts(f"Відкрити борг: {debtor}")))
    from_paper(hand, "Вношу внесок з паперу", at)
    for digit in amount:
        hand.tap(role("group", "Внесок"), role("button", digit))
    hand.tap(role("group", "Внесок"), role("button", "З паперу · Готівка"))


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
    log.write(f"# Rehearsal: a return and a debt payment of an outage typed from paper after the drawer's close\n\n"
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
        # --- part 1: installed; a sale, a debt; MAIN's first count -----------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; a cash sale and a debt; MAIN's first count")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        seller = Phone(SELLER_TG, "Оксана")
        beige, beige_m = goods.size("Лоран бежевий", "M")
        marcel, marcel_48 = goods.size("Марсель чорний", "48")

        def sell(variant: str, size: str, price: str, credit: dict | None = None) -> dict:
            return seller.ok("POST", "/api/v1/sales", {
                "store_id": goods.main, "command_id": str(uuid.uuid4()),
                "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": goods.shared,
                           "quantity": 1, "unit_price": price}], "payment_method": "CASH",
                **({"credit": credit} if credit else {})}, key=True, expect=201)

        sell(beige, beige_m, "2500.00")
        debt = sell(marcel, marcel_48, "3000.00", {"customer_name": DEBTOR, "customer_phone": DEBTOR_PHONE,
                                                  "paid_now": "1000.00"})["credit"]["credit_id"]

        def owed() -> Decimal:
            return Decimal(owner.get(f"/api/v1/credits/{debt}")["owed"])

        def closes(title: str) -> str:
            return server.psql("SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text "
                               "ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, "
                               f"', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '{goods.main}';",
                               title=title)

        def reasons(title: str) -> str:
            return server.psql("SELECT coalesce(string_agg(c.number || ': ' || r.reason, '; ' ORDER BY c.number), '-') "
                               "FROM cash_close_reason r JOIN cash_close c ON c.id = r.close_id;", title=title)

        log.write(f"\nThrough the API, by Оксана: {BEIGE} M sold for 2 500 in cash; Марсель 48 sold on credit to "
                  f"{DEBTOR}, 3 000, 1 000 paid now.")
        log.check(owed() == 2000, f"{DEBTOR} owes MAIN {owed()}")
        phones = Phones(log)
        phones.do("new", phone="oksana", tg=SELLER_TG, name="Оксана", version=None)
        oksana = hands["oksana"] = Hand(phones, "oksana")
        kw.opened(oksana)
        first = bc.count_drawer(oksana, True, "5000")
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        log.write(f"\nMAIN's closes now: `{moved}`")
        log.check("Перший підрахунок записано" in first and closes("MAIN's closes") == "opening 5000.00",
                  f"{kyiv_now():%H:%M} MAIN's first count: 5 000, by Оксана, on her page; a business day back")

        # --- part 2: the outage --------------------------------------------------------
        log.write("\n# Part 2. The outage: the API stopped; a return and a payment on paper; the API started again")
        server.sh("docker compose stop api", title="The outage: the API stopped")
        on_paper = kyiv_now()
        down = op.outage_seen(oksana)
        log.write(f"\nОксана's app opened with the API stopped: `{down[:700]}`\n\nOn paper, {on_paper:%H:%M}: 2 500 "
                  f"handed back for {BEIGE} M; 400 taken from {DEBTOR}, in cash.")
        log.check("Сервер не відповідає" in down, "her app says the server does not answer")
        server.sh("docker compose start api", title="The API started again")
        server.wait_ready()
        log.write(f"\nReady again at {kyiv_now():%H:%M:%S}.")

        # --- part 3: the close before the paper ----------------------------------------
        log.write("\n# Part 3. Before typing the paper, Оксана closes the drawer, counting 2 900")
        kw.opened(oksana)
        seen = plain(op.close_over(oksana, "2900", REASON))
        made, why = closes("MAIN's closes after the first"), reasons("The closes' reasons")
        log.write(f"\nHer close: `{seen}`")
        log.check("Мало бути 5 000,00 грн" in seen and "Порахували 2 900,00 грн" in seen
                  and made == "opening 5000.00, 2900.00 of 5000.00 (-2100.00)" and why == f"2: {REASON}",
                  f"the close: «Мало бути 5 000,00 грн», «Порахували 2 900,00 грн», short by 2 100 (`{made}`); one "
                  f"tap gives «{REASON}», recorded (`{why}`)")

        # --- part 4: the paper typed -----------------------------------------------------
        log.write("\n# Part 4. Оксана types the return and the payment from paper")
        oksana.calls()
        paper_return(oksana, f"{BEIGE} · M", "Лоран", f"{on_paper:%H:%M}")
        oksana.see(text(starts("Повернено під час збою")))
        kw.pause()
        returned = plain(kw.words(oksana))
        paper_payment(oksana, DEBTOR, "400", f"{on_paper:%H:%M}")
        oksana.see(text(starts("Внесок записано")))
        kw.pause()
        paid = plain(kw.words(oksana))
        posted = kw.posts(oksana.calls())
        typed = server.psql(
            "SELECT 'refund ' || during_outage || ' ' || total_amount::text || ' ' || drawer_period || ' ' || "
            "to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM refund\n"
            "UNION ALL SELECT 'payment ' || during_outage || ' ' || amount::text || ' ' || drawer_period || ' ' || "
            "to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM credit_entry WHERE during_outage\n"
            "ORDER BY 1;", title="The return and the payment typed: their mark, sum, period and the paper's time")
        log.write(f"\nIt sent {posted}\n\nThe return's result: `{returned[:700]}`\n\nThe payment's: `{paid[:700]}`")
        log.check(sum(1 for c in posted if "/refunds" in c and c.endswith(" 201")) == 1
                  and sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 1
                  and "Повернено під час збою" in returned and owed() == 1600
                  and typed == f"payment true 400.00 3 {on_paper:%H:%M}\nrefund true 2500.00 3 {on_paper:%H:%M}",
                  f"each recorded once, marked as of the outage, the paper's time kept, its money in the period "
                  f"after the close (3): `{typed}`; {DEBTOR} owes {owed()}")

        # --- part 5: the next evening's close ----------------------------------------------
        log.write("\n# Part 5. The next evening: Оксана counts 2 900 again")
        moved = server.psql(DAY_BACK, title="Staged: the closes moved one business day back again")
        log.write(f"\nMAIN's closes now: `{moved}`")
        kw.opened(oksana)
        seen = plain(op.close_over(oksana, "2900", REASON))
        made, why = closes("MAIN's closes after the next"), reasons("The closes' reasons")
        log.write(f"\nHer close: `{seen}`")
        log.check("Мало бути 800,00 грн" in seen and "Порахували 2 900,00 грн" in seen
                  and made == "opening 5000.00, 2900.00 of 5000.00 (-2100.00), 2900.00 of 800.00 (2100.00)"
                  and why == f"2: {REASON}; 3: {REASON}",
                  f"the next close: «Мало бути 800,00 грн», «Порахували 2 900,00 грн», over by 2 100: the pair, "
                  f"−2 100 and +2 100 (`{made}`), each «{REASON}» (`{why}`)")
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

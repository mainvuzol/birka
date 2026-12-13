"""A card sale and a transfer payment of an outage, typed from paper after
that day's close: what each close's card and transfer lines say, the lines
a seller compares by eye with the terminal's slip. The items the paper's
closes left (outage-earlier-return-card-rehearsal-2026-12-13-report.md,
«Not rehearsed»: a card from paper at the drawer's close; the cash pair,
outage-paper-close-rehearsal-2026-12-13-report.md), on one server at main's
code.

The rules: a sale or a payment typed from paper is dated the day it is
typed, its money in the drawer's period it is typed in (ADR-0013 §5.1); a
card of the outage was charged on the terminal at once, and its record says
not to charge it again, a transfer to check it against the paper (owner,
2026-10-07); a close shows the card's and the transfer's sums for comparing
by eye with the terminal's slip (owner, answer 11); a reason is asked for
cash alone, 1,00 грн or more either way (G41):

1. Installed at main. Through the API, the owner sells on credit to Ірина
   Боржник, 2 000, 500 paid now, before any count. Оксана makes MAIN's
   first count, 1 000, moved a business day back.
2. During an outage, on paper, a quarter of an hour back: «Лоран бежевий»
   M, 2 300, by card, charged on the terminal; Ірина pays 300 by transfer.
3. Before typing the paper, Оксана closes the drawer, counting 1 000: the
   card and the transfer at 0, nothing asked?
4. Оксана types the paper: the sale «З паперу · Картка», the payment «З
   паперу · Переказ». What each says; in the period after the close?
5. The next evening (the closes moved a business day back again), Оксана
   counts 1 000 again: the card 2 300 and the transfer 300 on this close,
   nothing asked?

No outage is staged: the paper says «Сервер не відповідав»; a real outage
was rehearsed with the cash pair. Everything runs in the Compose project
`birka-kept-check`, Caddy on this Mac's loopback (58280/58643), the phones'
server on 58992. The phones are headless Chromium pages, a Pixel 7's screen
in Kyiv's time, each with its own storage, opened without a Telegram
version. Test secrets are made for the run and kept out of the log. This
project's images are removed at the end; the build cache stays.

Usage: rehearse_outage_paper_card_close.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The paper that names, of the same night, and through it the paper's
# closes, the paper's sheet, the install, people, phones, the first count
# and the staging of a business day.
pn = _load("outage_paper_named", HERE.parent / "2026-12-13-outage-paper-named/rehearse_outage_paper_named.py")
oc, oe, orp, op, bc, bsm, bsp, bs, kr, kw, pages = (pn.oc, pn.oe, pn.orp, pn.op, pn.bc, pn.bsm, pn.bsp, pn.bs, pn.kr,
                                                    pn.kw, pn.pages)
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-outage-paper-card-close-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = op.WORK = oe.WORK = orp.WORK = oc.WORK = pn.WORK = WORK
PAPER, plain, from_paper_naming, paper_transfer = op.PAPER, op.plain, pn.from_paper_naming, pn.named_paper_transfer
DEBTOR, DEBTOR_PHONE, DAY_BACK = pn.DEBTOR, pn.DEBTOR_PHONE, bc.DAY_BACK
NOBODY = "Не вказано"
CARD_SAYS = "оплату провели під час збою, на терміналі не проводьте ще раз"
TRANSFER_SAYS = "отримано під час збою, звірте з папером"


def paper_card_sale(hand: Hand, variant: str, size: str, location: str, price: str, at: str) -> None:
    """The till's «Продати», from paper naming nobody, the size's cell and
    its price, «З паперу · Картка»."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
    from_paper_naming(hand, "Вношу продаж з паперу", NOBODY, at)
    hand.tap(css(f'button.size-cell[data-stock="{variant}:{size}"][data-location="{location}"]'))
    hand.settled(role("dialog", "Кошик"))
    hand.type_in(price, role("dialog", "Кошик"), label("Ціна, грн"))
    hand.tap(role("dialog", "Кошик"), role("button", "Готово"))
    hand.tap(pages.PAY, role("button", "З паперу · Картка"))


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
    log.write(f"# Rehearsal: a card sale and a transfer payment of an outage, typed from paper after the drawer's "
              f"close\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way "
              "out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, "
              f"on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, "
              "opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; Ірина's debt; MAIN's first count --------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; {DEBTOR}'s debt; MAIN's first count, a business day back")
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

        def closes(title: str) -> str:
            return server.psql("SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text "
                               "ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, "
                               f"', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '{goods.main}';",
                               title=title)

        def last_close() -> dict:
            got = owner.get(f"/api/v1/cash/closes?store_id={goods.main}")["items"][0]
            return {k: got.get(k) for k in ("number", "business_day", "expected", "counted", "difference", "card",
                                            "transfer", "reason_required")}

        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana = hands["oksana"]
        first = bc.count_drawer(oksana, True, "1000")
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        log.write(f"\nThe closes now: `{moved}`")
        log.check(owed() == 1500 and "Перший підрахунок записано" in first,
                  f"{DEBTOR} owes {owed()}; {kyiv_now():%H:%M} MAIN's first count, 1 000, a business day back")

        # --- part 2/3: the paper; the close before it is typed ------------------------------------------
        on_paper = kyiv_now() - timedelta(minutes=15)
        at = f"{on_paper:%H:%M}"
        log.write(f"\n# Part 2. On paper during an outage at {at}: «Лоран бежевий» M, 2 300, by card, charged on the "
                  f"terminal; {DEBTOR} pays 300 by transfer. Nothing typed yet.")
        log.write("\n# Part 3. Before typing the paper, Оксана closes the drawer, counting 1 000")
        kw.opened(oksana)
        before = plain(bc.count_drawer(oksana, False, "1000"))
        made = closes("MAIN's closes after the first evening")
        first_close = last_close()
        log.write(f"\nHer close: `{before[:700]}`\n\nThrough the API: {json.dumps(first_close, ensure_ascii=False)}")
        log.check("Мало бути 1 000,00 грн" in before and "Збіглося до копійки" in before
                  and "Картка звірте з чеком терміналу 0,00 грн" in before and "Переказ 0,00 грн" in before
                  and "Чому не збігається" not in before and made == "opening 1000.00, 1000.00 of 1000.00 (0.00)",
                  "the close before the paper: «Мало бути 1 000,00 грн», «Збіглося до копійки», «Картка звірте з чеком "
                  f"терміналу 0,00 грн», «Переказ 0,00 грн»; nothing asked (`{made}`) — the terminal's slip has 2 300")

        # --- part 4: the paper typed --------------------------------------------------------------------
        log.write("\n# Part 4. Оксана types the paper: the card sale, then the transfer")
        kw.opened(oksana)
        oksana.calls()
        paper_card_sale(oksana, beige, beige_m, goods.shared, "2300", at)
        oksana.see(text(starts("Продаж записано")))
        kw.pause()
        receipt = plain(kw.words(oksana))
        panel = paper_transfer(oksana, DEBTOR, "300", NOBODY, at)
        oksana.see(text(starts("Внесок записано")))
        kw.pause()
        paid = plain(kw.words(oksana))
        posted = kw.posts(oksana.calls())
        sale = server.psql(
            "SELECT during_outage || ' ' || total::text || ' ' || payment_method || ' ' || drawer_period || ' ' || "
            "to_char(outage_sold_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM sale WHERE during_outage;",
            title="The paper sale: its mark, sum, way, period, the paper's time")
        entry = server.psql(
            "SELECT during_outage || ' ' || amount::text || ' ' || payment_method || ' ' || "
            "to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') FROM credit_entry "
            "WHERE kind = 'PAYMENT' AND during_outage;",
            title="The paper payment: its mark, sum, way, the paper's time")
        log.write(f"\nIt sent {posted}\n\nThe sale's receipt: `{receipt[:700]}`\n\nThe payment, before the press: "
                  f"`{panel[-300:]}`; after: `{paid[:700]}`")
        log.check(sum(1 for c in posted if c.startswith("POST /api/v1/sales ") and c.endswith(" 201")) == 1
                  and CARD_SAYS in receipt.lower() and "Проведіть на терміналі" not in receipt
                  and sale == f"true 2300.00 CARD 3 {at}",
                  f"the card sale recorded once, «{CARD_SAYS}», never «Проведіть на терміналі»; in the period after "
                  f"the close (`{sale}`)")
        log.check(sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 1 and TRANSFER_SAYS in paid
                  and entry == f"true 300.00 TRANSFER {at}" and owed() == 1200,
                  f"the transfer recorded once, «{TRANSFER_SAYS}» (`{entry}`); {DEBTOR} owes {owed()}")

        # --- part 5: the next evening's close ------------------------------------------------------------
        log.write("\n# Part 5. The next evening: Оксана counts 1 000 again")
        moved = server.psql(DAY_BACK, title="Staged: the closes moved one business day back again")
        log.write(f"\nMAIN's closes now: `{moved}`")
        kw.opened(oksana)
        after = plain(bc.count_drawer(oksana, False, "1000"))
        made = closes("MAIN's closes after the next evening")
        next_close = last_close()
        log.write(f"\nHer close: `{after[:700]}`\n\nThrough the API: {json.dumps(next_close, ensure_ascii=False)}")
        log.check("Мало бути 1 000,00 грн" in after and "Збіглося до копійки" in after
                  and "Картка звірте з чеком терміналу 2 300,00 грн" in after and "Переказ 300,00 грн" in after
                  and "Чому не збігається" not in after
                  and made == "opening 1000.00, 1000.00 of 1000.00 (0.00), 1000.00 of 1000.00 (0.00)"
                  and next_close["card"]["net"] == "2300.00" and next_close["transfer"]["net"] == "300.00",
                  "the next close: «Мало бути 1 000,00 грн», «Збіглося до копійки», «Картка звірте з чеком терміналу "
                  f"2 300,00 грн», «Переказ 300,00 грн»; nothing asked (`{made}`) — that day's slip has none of it")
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

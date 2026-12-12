"""«Клієнт забрав» paid other ways than cash, and in parts by a buyer who
already owes: the pair the run of 2026-12-12 left (kept-collect-paid-
rehearsal-2026-12-12-report.md, «Not rehearsed»), on phones, at main's code.
Nothing is kept or taken back here: the kept path of «Клієнт забрав» was
rehearsed that night, and the way pressed does not change it.

A. **Three ways off the drawer.** Orders D, E and F of MAIN, sent and arrived.
   Ніна presses «Клієнт забрав» and «Картка» on D, then «Переказ» on E;
   Оксана presses «Переказ наперед» on F. Each should be recorded with its
   way, and none should reach «Покупці».
B. **In parts, by card, for a buyer who already owes.** Галина owes MAIN
   900 already: order C, collected in parts through the API with 1 000 now
   in cash, after the first count (the first run's was before it, so its
   cash fell in the first count's period; first-run.md). Оксана presses «Клієнт забрав» on order G, turns «Оплата
   частинами» on, types Галина's number — the sheet should say what that
   number already owes — and 500 now, and presses «Картка». «Покупці»
   should show Галина owing both debts, added up, on one row.

The drawer is checked by MAIN's close after both: only cash is counted, so
Оксана counts 300 (the first count) + 1 000 (Галина's cash part of C) =
1 300, and the close should find nothing short or over, with the card,
transfer and advance transfer shown beside it, not counted.

The first count is made on a phone and moved one business day back in the
database — the one thing staged, as in the drawer rehearsals — so that
today's close is not the day's second. The run must end before the next
06:00 Kyiv.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992, as the
2026-12-12 collect rehearsal. The phones are headless Chromium pages, a
Pixel 7's screen in Kyiv's time, each with its own storage, opened without a
Telegram version. Test secrets are made for the run and kept out of the log.
This project's images are removed at the end; the build cache stays.

Usage: rehearse_collect_other_ways.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import re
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


# The 2026-12-12 collect pair, and through it the 2026-12-11 order-steps and
# the 2026-12-07 kept-work scripts: the project, ports, phones, the order's
# card and MAIN's drawer count.
kcp = _load("kept_collect_paid", HERE.parent / "2026-12-12-kept-collect-paid/rehearse_kept_collect_paid.py")
kos, kr, kw, pages = kcp.kos, kcp.kr, kcp.kw, kcp.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, NINA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG, kr.NINA_TG
role, label, text, starts = kr.role, kr.label, kr.text, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-collect-other-ways-1212"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = kcp.ksc.WORK = kcp.WORK = WORK
card, count_drawer = kos.card, kcp.count_drawer
BUYER, BUYER_PHONE = kcp.BUYER, kcp.BUYER_PHONE
WAYS = "Клієнт забрав — як оплачено?"


def answered(hand: Hand) -> bool:
    """The sheet gone once its way is answered: the step is recorded."""
    for _ in range(40):
        if not hand.see(role("dialog", WAYS), timeout=500):
            return True
        time.sleep(0.5)
    return False


def collected(hand: Hand, model: str, way: str) -> bool:
    """«Клієнт забрав» on the card, its way pressed on the network."""
    card(hand, "Прибув на пошту", model)
    hand.tap(role("button", "Клієнт забрав"))
    ways = kw.sheet(hand, WAYS)
    hand.tap(ways, role("button", way))
    return answered(hand)


def in_parts_owing(hand: Hand, model: str, paid: str, way: str) -> tuple[bool, str, bool]:
    """«Клієнт забрав», «Оплата частинами» with Галина's name and number:
    what the sheet says that number owes, then the part paid now, its way
    pressed on the network."""
    card(hand, "Прибув на пошту", model)
    hand.tap(role("button", "Клієнт забрав"))
    ways = kw.sheet(hand, WAYS)
    kw.pause()
    hand.tap(ways, role("switch", "Оплата частинами"))
    hand.type_in(BUYER, ways, label("Ім’я покупця"))
    hand.type_in(BUYER_PHONE, ways, label("Телефон покупця"))
    owes = hand.see(ways, text("За номером уже винні"), timeout=10000)
    found = re.search(r"За номером уже винні [^А-ЯҐЄІЇа-яґєії]*грн", kw.words(hand))
    said = found.group(0) if found else ""
    hand.type_in(paid, ways, label("Сплачує зараз, грн"))
    hand.see(ways, text("винен"))
    hand.tap(ways, role("button", way))
    return owes, said, answered(hand)


def newest_sale(server: Server, order_ref: str) -> str:
    return server.psql("SELECT s.payment_method || '|' || s.total FROM sale s JOIN customer_order o "
                       f"ON o.sale_id = s.id WHERE o.id = '{order_ref}';", title="The order's sale")


def main() -> int:
    kcp.guard()
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    (owner_pc / "birka-backups").mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(kr.OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: «Клієнт забрав» by card, transfer and advance transfer, and in parts by a buyer who "
              f"already owes\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose "
              f"project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; "
              "no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its "
              "own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed and used ---------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`, and used; MAIN's first count; {BUYER}'s first debt")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        orders = {"C": goods.order("Лоран бежевий", "XL", "1900.00"),
                  "D": goods.order("Марсель чорний", "48", "2300.00"),
                  "E": goods.order("Марсель чорний", "50", "2100.00"),
                  "F": goods.order("Лоран шоколад", "L", "1700.00"),
                  "G": goods.order("Лоран бежевий", "M", "1500.00")}
        for ref in orders.values():
            for step in ("dispatch", "arrive"):
                owner.ok("POST", f"/api/v1/orders/{ref}/{step}", {"command_id": str(uuid.uuid4())}, key=True)
        log.write(f"\nUsed through the API: three models; deliveries into «{kr.SHARED}»; five orders of MAIN by «Нова "
                  "пошта», all sent and arrived: C, Лоран бежевий XL, 1 900; D, Марсель 48, 2 300; E, Марсель 50, "
                  "2 100; F, Лоран шоколад L, 1 700; G, Лоран бежевий M, 1 500.")

        phones = Phones(log)
        for key, tg, name in (("nina", NINA_TG, "Ніна"), ("oksana", SELLER_TG, "Оксана")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        nina, oksana = hands["nina"], hands["oksana"]
        first = count_drawer(oksana, True, "300")
        log.check("Перший підрахунок записано" in first, f"{kyiv_now():%H:%M} MAIN's first count: 300, by Оксана")
        moved = server.psql("SET session_replication_role = replica;\n"
                            "UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';\n"
                            "SELECT business_day || ' ' || is_opening || ' ' || counted FROM cash_close;",
                            title="Staged: the first count moved one business day back (the one thing staged)")
        log.write(f"\nMAIN's first count now: `{moved}`")
        # After the first count, so that its 1 000 in cash falls in today's
        # close (the first run collected it before; first-run.md).
        owner.ok("POST", f"/api/v1/orders/{orders['C']}/collect", {
            "command_id": str(uuid.uuid4()), "payment_method": "CASH",
            "credit": {"customer_name": BUYER, "customer_phone": BUYER_PHONE, "paid_now": "1000.00"}}, key=True)
        before = [(c["customer_name"], c["owed"], c["open_debts"])
                  for c in owner.get(f"/api/v1/credits/customers?store_id={goods.main}")["items"]]
        log.write(f"\nOrder C collected through the API in parts, {BUYER}, 1 000 now in cash: "
                  f"{goods.order_status(orders['C'])}.\n\n«Покупці» of MAIN, as the owner reads them: {before}")
        log.check(before == [(BUYER, "900.00", 1)]
                  and all(goods.order_status(orders[k]) == "ARRIVED" for k in "DEFG"),
                  f"{BUYER} owes MAIN 900, one debt; orders D, E, F and G arrived")

        # --- case A: three ways off the drawer ---------------------------------
        log.write("\n# Case A. Ніна's «Картка» on D and «Переказ» on E; Оксана's «Переказ наперед» on F")
        pressed = {"D": collected(nina, "Марсель чорний чорний · 48", "Картка"),
                   "E": collected(nina, "Марсель чорний чорний · 50", "Переказ"),
                   "F": collected(oksana, "Лоран шоколад шоколад · L", "Переказ наперед")}
        sales = {k: newest_sale(server, orders[k]) for k in "DEF"}
        after_a = [(c["customer_name"], c["owed"], c["open_debts"])
                   for c in owner.get(f"/api/v1/credits/customers?store_id={goods.main}")["items"]]
        log.write(f"\nThe sheets answered: {pressed}\n\nThe orders' sales: {sales}\n\n«Покупці» of MAIN: {after_a}")
        log.check(all(pressed.values()) and all(goods.order_status(orders[k]) == "COLLECTED" for k in "DEF")
                  and sales == {"D": "CARD|2300.00", "E": "TRANSFER|2100.00", "F": "PREPAID_TRANSFER|1700.00"},
                  "each recorded with its way: D 2 300 by card, E 2 100 by transfer, F 1 700 by advance transfer; "
                  "all three collected")
        log.check(after_a == before, f"«Покупці» as before: {BUYER} owes 900, one debt; none of the three there")

        # --- case B: in parts by card, owing already -----------------------------
        log.write(f"\n# Case B. Оксана's «Клієнт забрав» on G in parts: {BUYER}, her number, 500 now, «Картка»")
        owes, said, done = in_parts_owing(oksana, "Лоран бежевий бежевий · M", "500", "Картка")
        sale_g = newest_sale(server, orders["G"])
        after_b = [(c["customer_name"], c["owed"], c["open_debts"])
                   for c in owner.get(f"/api/v1/credits/customers?store_id={goods.main}")["items"]]
        log.write(f"\nThe sheet, her number typed: `{said}`\n\nThe sheet answered: {done}\n\nOrder G's sale: "
                  f"`{sale_g}`\n\n«Покупці» of MAIN: {after_b}")
        log.check(owes and "900,00" in said.replace(" ", " ").replace(" ", " "),
                  f"the sheet said what her number already owes: «{said}»")
        log.check(done and goods.order_status(orders["G"]) == "COLLECTED" and sale_g == "CARD|1500.00"
                  and after_b == [(BUYER, "1900.00", 2)],
                  f"order G collected, 1 500, its part now by card; «Покупці»: {BUYER} owes 900 + 1 000 = 1 900, two "
                  "debts, one row")

        # --- the drawer -----------------------------------------------------------
        log.write("\n# The drawer. Оксана closes MAIN's: 300 + 1 000 = 1 300 counted")
        closed = count_drawer(oksana, False, "1300")
        log.write(f"\nОксана's page: `{closed[:900]}`")
        closes = owner.get(f"/api/v1/cash/closes?store_id={goods.main}")["items"]
        today = closes[0] if closes and not closes[0]["opening"] else None
        if today:
            today = owner.get(f"/api/v1/cash/closes/{today['id']}")
            log.write(f"\nMAIN's close as the owner reads it: counted {today['counted']}, expected {today['expected']}, "
                      f"difference {today['difference']}; card {today['card']}; transfer {today['transfer']}; "
                      f"advance transfer {today['prepaid_transfer']}; on delivery {today['carrier_cod']}")
        log.check(today is not None and Decimal(today["counted"]) == 1300 and Decimal(today["expected"]) == 1300
                  and Decimal(today["difference"]) == 0 and "Касу закрито" in closed
                  and "Чому не збігається" not in closed,
                  "MAIN's close: 1 300 expected — the first count's 300 and Галина's 1 000 in cash — 1 300 counted, "
                  "nothing short or over, no reason asked")
        log.check(today is not None and Decimal(today["card"]["net"]) == 2800
                  and Decimal(today["transfer"]["net"]) == 2100 and Decimal(today["prepaid_transfer"]) == 1700,
                  "beside it, not counted: card 2 800 (D's 2 300 and G's 500 now), transfer 2 100, advance transfer "
                  "1 700")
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

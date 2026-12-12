"""«Клієнт забрав» paid at the counter, kept on phones across going back
whole: the pair the run of 2026-12-11 left (kept-order-steps-rehearsal-
2026-12-11-report.md, «Not rehearsed»), on the same server at main's code:

A. **In cash.** Order B of MAIN, sent and arrived before the night. Ніна
   presses «Клієнт забрав», «Готівка» with no network: kept. Back on the
   network after going back, it should be sent once and recorded, its sale
   in cash, and its 2 300 in the drawer.
B. **In parts.** Order C of MAIN, sent and arrived before the night. Оксана
   presses «Клієнт забрав», turns «Оплата частинами» on — Галина, her
   number, 1 000 now — and presses «Готівка» with no network: kept. Back on
   the network, it should be sent once and recorded: its sale, Галина owing
   900 in «Покупці», and the 1 000 in the drawer.

Both drawer sums are checked by MAIN's close after both are sent: Оксана
counts 300 (the first count) + 2 300 + 1 000 = 3 600, and the close should
find nothing short or over. A card (`CARD`) reaches neither the drawer nor
«Покупці», and is not tried.

The first count is made before the night and moved one business day back
in the database — the one thing staged, as in the drawer rehearsals — so
that today's close is not the day's second. The run must end before the
next 06:00 Kyiv.

The server is installed at main, used through the API (the 2026-12-07
script's goods and people; orders B and C made and moved on by the owner),
takes a night, and goes back whole to it by the server runbook's block as
printed. Nothing changed since the night but the two kept steps, so nothing
is listed at its `# here` lines.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_kept_collect_paid.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The 2026-12-11 order-steps pair, and through it the 2026-12-10 and
# 2026-12-07 kept-work scripts: the project (`birka-kept-check`), ports,
# phones' port, and the «Клієнт забрав» kind.
kos = _load("kept_order_steps", HERE.parent / "2026-12-11-kept-order-steps/rehearse_kept_order_steps.py")
ksc, kr = kos.ksc, kos.kr
kw, pages = kr.kw, kr.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, collect, nights = kr.Log, kr.Server, kr.Phone, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, NINA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG, kr.NINA_TG
Phones, Hand, role, label, text, starts = kr.Phones, kr.Hand, kr.role, kr.label, kr.text, kr.starts
kyiv_now, state, running = kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-collect-paid-1212"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = WORK
NIGHT = ksc.NIGHT
card = kos.card
BUYER, BUYER_PHONE = "Галина", "0671234571"


def guard() -> None:
    """The first count, the night, going back and the close in one business
    day: two hours at least before the next 06:00 Kyiv."""
    now = kyiv_now()
    six = now.replace(hour=6, minute=0, second=0, microsecond=0)
    six = six if now < six else six + timedelta(days=1)
    if six - now < timedelta(hours=2):
        raise SystemExit(f"{now:%H:%M} Kyiv: less than two hours before 06:00; the close would fall in another day")


def count_drawer(hand: Hand, opening: bool, counted: str) -> str:
    """«Каса», its count, «Закрити касу», «Так, закрити»; the result's words
    (the drawer rehearsals' steps, 2026-12-05)."""
    hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
    hand.tap(role("button", "Перший підрахунок" if opening else "Закрити касу"))
    hand.type_in(counted, label("Скільки готівки в касі зараз"))
    hand.tap(role("button", "Закрити касу"))
    asked = role("dialog", starts("Закрити касу: у касі"))
    hand.settled(asked)
    hand.tap(asked, role("button", "Так, закрити"))
    hand.see(text("Перший підрахунок записано" if opening else "Касу закрито"))
    kw.pause()
    return kw.words(hand)


def collected_in_parts(hand: Hand, model: str, way: str) -> None:
    """«Клієнт забрав», «Оплата частинами» with the buyer and the part paid
    now, its way pressed with no network."""
    card(hand, "Прибув на пошту", model)
    hand.tap(role("button", "Клієнт забрав"))
    ways = kw.sheet(hand, "Клієнт забрав — як оплачено?")
    kw.pause()
    hand.tap(ways, role("switch", "Оплата частинами"))
    hand.type_in(BUYER, ways, label("Ім’я покупця"))
    hand.type_in(BUYER_PHONE, ways, label("Телефон покупця"))
    hand.type_in("1000", ways, label("Сплачує зараз, грн"))
    hand.see(ways, text("Лишиться винен"))
    hand.offline(on=True)
    hand.tap(ways, role("button", way))


def main() -> int:
    guard()
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected_dir = owner_pc / "birka-backups"
    collected_dir.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(kr.OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: «Клієнт забрав» in cash and in parts kept on phones, across going back whole\n\n"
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
        # --- part 1: installed and used ---------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`, and used; MAIN's first count; a night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        order_b = goods.order("Марсель чорний", "48", "2300.00")
        order_c = goods.order("Лоран бежевий", "XL", "1900.00")
        for order in (order_b, order_c):
            for step in ("dispatch", "arrive"):
                owner.ok("POST", f"/api/v1/orders/{order}/{step}", {"command_id": str(uuid.uuid4())}, key=True)
        log.write(f"\nUsed through the API: three models; deliveries into «{kr.SHARED}»; two orders of MAIN by «Нова "
                  f"пошта», both sent and arrived: B, Марсель 48, 2 300, {goods.order_status(order_b)}; C, Лоран "
                  f"бежевий XL, 1 900, {goods.order_status(order_c)}.")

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
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        at_night = state(server, "What the night holds")
        pulled = collect(log, srv, server.infra / "backups", collected_dir, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected_dir) and at_night["closes"] == 1
                  and goods.order_status(order_b) == "ARRIVED" and goods.order_status(order_c) == "ARRIVED",
                  f"the owner's computer holds {night}: MAIN's first count, a day back; orders B and C arrived")

        # --- part 2: kept ---------------------------------------------------------
        log.write("\n# Part 2. Kept on the phones, never sent: Ніна's «Клієнт забрав», «Готівка», of order B; "
                  f"Оксана's «Клієнт забрав» of order C in parts — {BUYER}, 1 000 now, «Готівка»")
        kos.collected(nina, "Марсель", "Готівка")
        collected_in_parts(oksana, "Лоран бежевий", "Готівка")
        log.check(kr.keeping(nina, "collect") and kr.shown_kept(nina, "collect")
                  and kr.keeping(oksana, "collect") and kr.shown_kept(oksana, "collect"),
                  f"{kyiv_now():%H:%M:%S} kept: «Операцію «Клієнт забрав» ще не підтверджено» on both pages: "
                  f"{[('Ніна', kr.keeps(nina)), ('Оксана', kr.keeps(oksana))]}")
        log.check(state(server, "What the server holds") == at_night and goods.order_status(order_b) == "ARRIVED"
                  and goods.order_status(order_c) == "ARRIVED", "the server holds neither: as the night left it")

        # --- part 3: going back whole --------------------------------------------
        log.write(f"\n# Part 3. Going back whole on the same server to the night {night}, at main's code, the block "
                  "as printed")
        shutil.copy(ksc.open_night(log, owner_pc, collected_dir, night), server.infra / "backups/birka.dump")
        server.sh(ksc.going_back_whole(srv, new), title="Going back whole, the block (nothing to list at its `# here` "
                                                        "lines)", timeout=2400, tail=12)
        log.check(running(server)[0] == new and state(server, "What the server holds restored") == at_night,
                  f"the API runs `{new}`; the night's state")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- case A: in cash ------------------------------------------------------
        log.write("\n# Case A. Ніна's page back on the network")
        sent, told, kept_now = kr.back_on(nina, "Ніна", "collect", log)
        after_a = state(server, "What the server holds after Ніна's page")
        paid_a = server.psql("SELECT payment_method || '|' || total FROM sale ORDER BY sold_at DESC LIMIT 1;",
                             title="The newest sale on the server: order B's")
        log.write(f"\nThe newest sale: `{paid_a}`")
        log.check(goods.order_status(order_b) == "COLLECTED" and not kept_now
                  and sum(1 for c in sent if c.startswith("POST") and "/collect" in c) == 1
                  and after_a == kr.more(at_night, sales=1) and paid_a == "CASH|2300.00",
                  f"her «Клієнт забрав» sent once and recorded: order B {goods.order_status(order_b)}, its sale once, "
                  "2 300 in cash; her phone keeps nothing")

        # --- case B: in parts -----------------------------------------------------
        log.write("\n# Case B. Оксана's page back on the network")
        sent, told, kept_now = kr.back_on(oksana, "Оксана", "collect", log)
        after_b = state(server, "What the server holds after Оксана's page")
        paid_b = server.psql("SELECT payment_method || '|' || total FROM sale ORDER BY sold_at DESC LIMIT 1;",
                             title="The newest sale on the server: order C's")
        buyers = owner.get(f"/api/v1/credits/customers?store_id={goods.main}")["items"]
        owing = [(c["customer_name"], c["owed"], c["open_debts"]) for c in buyers]
        log.write(f"\nThe newest sale: `{paid_b}`\n\n«Покупці» of MAIN, as the owner reads them: {owing}")
        log.check(goods.order_status(order_c) == "COLLECTED" and not kept_now
                  and sum(1 for c in sent if c.startswith("POST") and "/collect" in c) == 1
                  and after_b == kr.more(at_night, sales=2) and paid_b.endswith("|1900.00")
                  and owing == [(BUYER, "900.00", 1)],
                  f"her «Клієнт забрав» in parts sent once and recorded: order C {goods.order_status(order_c)}, its sale "
                  f"once, 1 900; «Покупці»: {BUYER} owes 900, one debt; her phone keeps nothing")

        # --- the drawer -----------------------------------------------------------
        log.write("\n# The drawer. Оксана closes MAIN's: 300 + 2 300 + 1 000 = 3 600 counted")
        closed = count_drawer(oksana, False, "3600")
        log.write(f"\nОксана's page: `{closed[:900]}`")
        closes = owner.get(f"/api/v1/cash/closes?store_id={goods.main}")["items"]
        today = closes[0] if closes and not closes[0]["opening"] else None
        log.write(f"\nMAIN's closes: {[(c['business_day'], c['opening'], c['counted'], c['expected'], c['difference']) for c in closes]}")
        log.check(today is not None and Decimal(today["counted"]) == 3600 and Decimal(today["expected"]) == 3600
                  and Decimal(today["difference"]) == 0 and today["reason_required"] is False
                  and "Касу закрито" in closed and "Чому не збігається" not in closed,
                  "MAIN's close: 3 600 expected — the first count's 300, Ніна's 2 300 and the 1 000 Галина paid now — "
                  "3 600 counted, nothing short or over, no reason asked")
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

"""The second store's drawer across the night's 06:00, on real pages of
the app with the server runbook as it stands at main: first tried on
2026-12-05 (first-attempt.md), rehearsed whole across 06:00 of 2026-12-07.

The second store's screens of 2026-12-04 made only the drawer's first count
at the child store: its day runs 06:00 to 06:00 in Kyiv, one close a day,
so the next close is the next day's. This runs across a real 06:00, nothing
faked (no clock moved, no row dated back):

1. **Before 06:00** (the business day before): the second store sells from
   its own warehouse and from the shared one; the main store sells from the
   shared one; each store's first count. Then, still before 06:00, the
   second store sells once more.
2. **After 06:00** (the new business day): the second store sells from the
   shared warehouse and by card from its own, takes back the sale made
   after its first count, and gives cash out for expenses; the main store
   sells. Each store closes its drawer, the count typed as what the
   store's own money says it should hold.
3. **Read**: each close's day, what it says should be there and why; the
   second close of a day refused.

Everything runs in the Compose project `birka-edge-check`, Caddy on this
Mac's loopback (58080/58443) and nothing else published. The phones are
headless Chromium pages (the phone rehearsal's `phones.mjs`), a Pixel 7's
screen in Kyiv's time, opened without a Telegram version. Test secrets are
made for the run and kept out of the log.

Usage: rehearse_drawer_over_days.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
import uuid
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


deeper = _load("second_store_deeper", HERE.parent / "2026-12-04-second-store-deeper/rehearse_second_store_deeper.py")
second, pages = deeper.second, deeper.pages
install = second.install
Log, Server, Phone = install.Log, install.Server, install.Phone
REPO, HOME, PROJECT, KYIV, SELLER_TG, OWNER_TG = (install.REPO, install.HOME, install.PROJECT, install.KYIV,
                                                  install.SELLER_TG, install.OWNER_TG)
SEED, grant, Place, stores_of, warehouses = second.SEED, second.grant, second.Place, second.stores_of, second.warehouses
Phones, Hand, role, label, text, css, starts, PAY = (pages.Phones, pages.Hand, pages.role, pages.label, pages.text,
                                                     pages.css, pages.starts, pages.PAY)
TETIANA_TG, LINA_TG = second.TETIANA_TG, second.LINA_TG
WORK = HOME / ".cache/birka-runtime/rehearsal-drawer-days-1205"
pages.WORK = WORK
MARCEL = "Марсель чорний чорний"


def said(hand: Hand) -> list[str]:
    screen = hand.screen(css("body"))
    return [l.strip() for l in screen.splitlines()
            if l.strip().startswith(("- alert", "- heading", "- status"))][:12]


def words(hand: Hand) -> str:
    return " ".join(hand.phones.do("text", phone=hand.phone, loc=[css("body")]).split())


def pause() -> None:
    time.sleep(0.9)


def opened(hand: Hand) -> None:
    hand.open()
    hand.into_store()


def sell_from(hand: Hand, variant: str, size: str, location: str, price: str) -> bool:
    """A cash sale at the till, the size's cell of one warehouse."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
    hand.tap(css(f'button.size-cell[data-stock="{variant}:{size}"][data-location="{location}"]'))
    hand.settled(role("dialog", "Кошик"))
    hand.type_in(price, role("dialog", "Кошик"), label("Ціна, грн"))
    hand.tap(role("dialog", "Кошик"), role("button", "Готово"))
    hand.tap(PAY, role("button", "Готівка"))
    done = hand.see(role("heading", "Продаж записано"))
    pause()
    return done


def count_drawer(hand: Hand, opening: bool, counted: str) -> str:
    """«Каса», its count, «Закрити касу», «Так, закрити»; the result's words."""
    hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
    hand.tap(role("button", "Перший підрахунок" if opening else "Закрити касу"))
    hand.type_in(counted, label("Скільки готівки в касі зараз"))
    hand.tap(role("button", "Закрити касу"))
    asked = role("dialog", starts("Закрити касу: у касі"))
    hand.settled(asked)
    hand.tap(asked, role("button", "Так, закрити"))
    hand.see(text("Перший підрахунок записано" if opening else "Касу закрито"))
    pause()
    return words(hand)


def kyiv_now() -> datetime:
    return datetime.now(KYIV)


def next_six() -> datetime:
    now = kyiv_now()
    six = now.replace(hour=6, minute=0, second=0, microsecond=0)
    return six if now < six else six + timedelta(days=1)


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(install.OVERRIDE)
    boundary = next_six()
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: the second store's drawer across 06:00\n\nMain at `{commit}`; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv, the next business day beginning {boundary:%Y-%m-%d %H:%M}. "
              f"Compose project `{PROJECT}`; test secrets, the tests' fake bot token; no way out of the compose "
              "network but Caddy's loopback. The phones: headless Chromium pages, a Pixel 7's screen in Kyiv's time, "
              "opened without a Telegram version. The server is built and the shop made first, then the run waits "
              "for 30 minutes before 06:00: this Mac was to lose its power and network from 04:00 that night, and "
              "the build needs the network.")
    server: Server | None = None
    phones: Phones | None = None
    try:
        server = second.install_server(log, WORK / "server/srv/birka", override, commit, owner_pc)
        log.write("\n# The shop: step 6 with the child's warehouse, step 7")
        server.sh(SEED + " \\\n  --with-child-warehouse", title="6. The seed, with the flag")
        server.sh(grant(LINA_TG, "--store SECOND", "MANAGER", "Ліна") + "\n"
                  + grant(TETIANA_TG, "--store SECOND", "SELLER", "Тетяна") + "\n"
                  + grant(SELLER_TG, "--store MAIN", "SELLER", "Оксана") + "\n"
                  "docker compose run --rm --no-deps api python -m scripts.people list",
                  title="7. Ліна, a manager of SECOND; Тетяна, a seller of SECOND; Оксана, a seller of MAIN")
        owner = Phone(OWNER_TG, "Власниця")
        lina, tetiana_api = Phone(LINA_TG, "Ліна"), Phone(TETIANA_TG, "Тетяна")
        ids = stores_of(owner)
        main_id, second_id = ids["MAIN"], ids["SECOND"]
        shared_id = warehouses(owner, main_id)["BOOTSTRAP-SHARED"]["id"]
        child_id = warehouses(lina, second_id)["BOOTSTRAP-CHILD"]["id"]
        marcel = lina.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m, sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        child, shared, main_shared = Place(second_id, child_id), Place(second_id, shared_id), Place(main_id, shared_id)
        for size in ("48", "50", "52"):
            lina.ok("POST", "/api/v1/inventory/receipts", child.receipt(m, sizes[size], 4), key=True, expect=201)
        for size in ("48", "52"):
            lina.ok("POST", "/api/v1/inventory/receipts", shared.receipt(m, sizes[size], 2), key=True, expect=201)
        log.write(f"\nThrough the API: Марсель чорний 48, 50, 52, four of each in the child's warehouse; 48 and 52, two "
                  f"each in the shared one. The child's: {child.on_hand(lina)}; the shared: {shared.on_hand(lina)}")
        # Waited by the wall clock, a minute at a time: one long sleep does not
        # count the time the Mac itself slept (the run of 2026-12-06 woke at
        # 07:36, past its 06:00). Woken too late for part 1 before 06:00, it
        # waits for the next one instead, the server left standing.
        print(f"{kyiv_now():%H:%M} ready; waiting until 30 minutes before {boundary:%Y-%m-%d %H:%M}", flush=True)
        while True:
            left = (boundary - kyiv_now()).total_seconds()
            if left <= 30 * 60:
                if left > 20 * 60:
                    break
                boundary += timedelta(days=1)
                print(f"{kyiv_now():%H:%M} is too late for part 1; waiting for {boundary:%Y-%m-%d %H:%M}", flush=True)
                continue
            time.sleep(min(60.0, left - 30 * 60))
        log.write(f"\nThe server stood ready and waited; the phones open at {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv, the "
                  f"next business day beginning {boundary:%Y-%m-%d %H:%M}.")
        # The closes list is today's business day unless asked (`_period`): both days.
        days = f"&date_from={boundary - timedelta(days=1):%Y-%m-%d}&date_to={boundary:%Y-%m-%d}"
        phones = Phones(log)
        t_hand, o_hand = Hand(phones, "tetiana"), Hand(phones, "oksana")
        phones.do("new", phone="tetiana", tg=TETIANA_TG, name="Тетяна", version=None)
        phones.do("new", phone="oksana", tg=SELLER_TG, name="Оксана", version=None)
        opened(t_hand)
        opened(o_hand)

        # --- before 06:00 ----------------------------------------------------
        log.write(f"\n# Part 1. Before 06:00: the business day of {boundary - timedelta(days=1):%d.%m}")
        log.check(sell_from(t_hand, m, sizes["48"], child_id, "2100"),
                  f"{kyiv_now():%H:%M} Тетяна sells Марсель 48 from the child's warehouse at SECOND, 2 100 cash")
        log.check(sell_from(o_hand, m, sizes["52"], shared_id, "2300"),
                  f"{kyiv_now():%H:%M} Оксана sells Марсель 52 from the shared warehouse at MAIN, 2 300 cash")
        first_second = count_drawer(t_hand, True, "500")
        log.check("Перший підрахунок записано" in first_second,
                  f"{kyiv_now():%H:%M} SECOND's first count, 500: «Перший підрахунок записано»")
        first_main = count_drawer(o_hand, True, "300")
        log.check("Перший підрахунок записано" in first_main,
                  f"{kyiv_now():%H:%M} MAIN's first count, 300: «Перший підрахунок записано»")
        log.check(sell_from(t_hand, m, sizes["50"], child_id, "2200"),
                  f"{kyiv_now():%H:%M} after its first count, still before 06:00, Тетяна sells Марсель 50 from the "
                  "child's warehouse, 2 200 cash")
        closes = {s: owner.get(f"/api/v1/cash/closes?store_id={sid}{days}")["items"] for s, sid in
                  (("SECOND", second_id), ("MAIN", main_id))}
        day_one = {s: [(c["business_day"], c["opening"], c["counted"]) for c in items] for s, items in closes.items()}
        log.write(f"\nThe closes so far: {day_one}")
        left = (boundary - kyiv_now()).total_seconds()
        log.check(left > 30, f"part 1 done {left:.0f} s before 06:00")

        # --- across 06:00 ------------------------------------------------------
        while kyiv_now() < boundary + timedelta(seconds=20):
            time.sleep(5)
        log.write(f"\n# Part 2. After 06:00: the business day of {boundary:%d.%m}, from {kyiv_now():%H:%M:%S}")
        drawer = tetiana_api.get(f"/api/v1/cash/drawer?store_id={second_id}")
        seen_drawer = {k: drawer[k] for k in ("next_is_opening", "closed_today", "may_close", "unclosed_days")}
        seen_drawer["last_close"] = drawer["last_close"] and drawer["last_close"]["business_day"]
        log.write(f"\nSECOND's drawer as Тетяна's phone reads it after 06:00: {seen_drawer}")
        log.check(seen_drawer["last_close"] == f"{boundary - timedelta(days=1):%Y-%m-%d}"
                  and not drawer["closed_today"] and drawer["may_close"] and not drawer["next_is_opening"],
                  "after 06:00 the drawer's last close is the first count of the day before; not closed today; "
                  "Тетяна may close it")
        log.check(sell_from(t_hand, m, sizes["48"], shared_id, "2400"),
                  f"{kyiv_now():%H:%M} Тетяна sells Марсель 48 from the shared warehouse at SECOND, 2 400 cash")
        card = tetiana_api.call("POST", "/api/v1/sales", {**child.sale(m, sizes["52"], price="2500.00"),
                                                         "payment_method": "CARD"}, key=True)
        log.check(card.status_code == 201, f"{kyiv_now():%H:%M} Тетяна sells Марсель 52 from the child's warehouse by "
                                           f"card, 2 500 (through the API) ({card.status_code})")
        t_hand.till()
        t_hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Повернути"))
        t_hand.type_in("Марсель", role("searchbox", "Що повертають?"))
        t_hand.press(loc=[role("searchbox", "Що повертають?")], key="Enter")
        t_hand.tap(role("button", starts(f"Оформити повернення: {MARCEL} · 50,")), ["first"])
        t_hand.tap(css(".line-return"), role("button", "Цілі: більше"))
        t_hand.tap(role("button", starts("Повернути покупцю")))
        log.check(t_hand.see(text("Повернення записано")),
                  f"{kyiv_now():%H:%M} Тетяна takes back the Марсель 50 sold before 06:00: 2 200 cash given back")
        pause()
        newest = tetiana_api.get(f"/api/v1/cash/drawer?store_id={second_id}")["last_close"]["id"]
        out_ = tetiana_api.call("POST", "/api/v1/cash/movements", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "kind": "EXPENSES", "amount": "150.00",
            "note": "Пакети", "after_close_id": newest}, key=True)
        if out_.status_code != 201:
            log.write(f"\nТетяна's expense refused ({second.said(out_)}); Ліна, SECOND's manager, records it.")
            out_ = lina.call("POST", "/api/v1/cash/movements", {
                "store_id": second_id, "command_id": str(uuid.uuid4()), "kind": "EXPENSES", "amount": "150.00",
                "note": "Пакети", "after_close_id": newest}, key=True)
        log.check(out_.status_code == 201, f"150 given out of SECOND's drawer for expenses (through the API) "
                                           f"({out_.status_code})")
        log.check(sell_from(o_hand, m, sizes["52"], shared_id, "2600"),
                  f"{kyiv_now():%H:%M} Оксана sells Марсель 52 from the shared warehouse at MAIN, 2 600 cash")
        # What each drawer should hold, from the store's own money alone:
        # SECOND: 500 + 2 200 (after its first count) + 2 400 − 2 200 − 150.
        # MAIN: 300 + 2 600.
        expect_second, expect_main = Decimal("2750"), Decimal("2900")
        closed_second = count_drawer(t_hand, False, "2750")
        closed_main = count_drawer(o_hand, False, "2900")
        log.write(f"\nSECOND's close, as the page says it: `{closed_second[:700]}`")
        log.write(f"\nMAIN's close, as the page says it: `{closed_main[:500]}`")
        log.check("Касу закрито" in closed_second and "Збіглося до копійки" in closed_second,
                  f"{kyiv_now():%H:%M} SECOND closes with 2 750 counted: «Касу закрито», «Збіглося до копійки»")
        log.check("Касу закрито" in closed_main and "Збіглося до копійки" in closed_main,
                  f"{kyiv_now():%H:%M} MAIN closes with 2 900 counted: «Касу закрито», «Збіглося до копійки»")

        # --- read ---------------------------------------------------------------
        log.write("\n# Part 3. The closes read back")
        for name, sid, expected in (("SECOND", second_id, expect_second), ("MAIN", main_id, expect_main)):
            items = owner.get(f"/api/v1/cash/closes?store_id={sid}{days}")["items"]
            last = items[0]
            seen = {k: last[k] for k in ("business_day", "opening", "opening_float", "cash_in", "cash_out",
                                         "taken_out", "put_in", "expected", "counted", "difference", "card")}
            log.write(f"\n{name}'s closes: {[(c['business_day'], c['opening'], c['counted']) for c in items]}; the "
                      f"last: {seen}")
            want_day = f"{boundary:%Y-%m-%d}"
            log.check(len(items) == 2 and items[1]["business_day"] == f"{boundary - timedelta(days=1):%Y-%m-%d}"
                      and last["business_day"] == want_day and Decimal(last["expected"]) == expected
                      and Decimal(last["difference"]) == 0,
                      f"{name}: the first count is the day before 06:00's, the close the new day's; it should hold "
                      f"{expected} and holds it")
        second_last = owner.get(f"/api/v1/cash/closes?store_id={second_id}{days}")["items"][0]
        log.check(Decimal(second_last["opening_float"]) == 500 and Decimal(second_last["cash_in"]) == 4600
                  and Decimal(second_last["cash_out"]) == 2200 and Decimal(second_last["taken_out"]) == 150,
                  "SECOND's period: 500 at its start; 4 600 taken in cash, the sale after its first count (before "
                  "06:00) and the one after 06:00; 2 200 given back; 150 out; the sale before its first count in no "
                  "period's sum; MAIN's sales in none of SECOND's")
        again = tetiana_api.call("POST", "/api/v1/cash/closes", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "counted": "2750.00",
            "counted_at": datetime.now(KYIV).isoformat(), "after_close_id": second_last["id"]}, key=True)
        log.write(f"\nA second close of SECOND the same business day, through the API: {second.said(again)}")
        log.check(again.status_code >= 400, "a second close the same business day is refused")
        t_hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
        time.sleep(2)
        log.write(f"\nТетяна's «Каса» after the close: {said(t_hand)[:8]}")
        errors = {"tetiana": t_hand.errors(), "oksana": o_hand.errors()}
        log.write(f"\nThe pages' console errors: {errors}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        try:
            if phones:
                phones.quit()
            if server:
                server.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None)
        except Exception as error:  # noqa: BLE001
            log.write(f"\nCould not remove: {error!r}")
        shutil.rmtree(WORK, ignore_errors=True)
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

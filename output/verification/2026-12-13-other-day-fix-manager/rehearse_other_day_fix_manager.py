"""A payment of two days back, marked «Картка» though taken in cash and
found at that day's close, fixed today by a manager choosing «Інший день»
on the calendar. The items the past day's fix on the page left
(past-day-fix-pages-rehearsal-2026-12-13-report.md, «Not rehearsed»:
«Інший день», and a manager rather than the owner), on one server at
main's code.

The rules: the owner's and managers' correction is of a day — today,
yesterday, or another chosen on a calendar — each the drawer's day from
06:00 (G8); a closed day's event explains that close's difference and
changes no expected sum now (G7, G43; `cash/Cash.tsx`, `CorrectStep`):

1. Through the API, the owner sells on credit at MAIN to Ірина Боржник,
   2 000, 500 paid now. Оксана makes MAIN's first count, 1 000, moved a
   business day back.
2. Оксана takes 300 from Ірина in cash and taps «Картка»; she closes the
   drawer counting 1 300 and writes why.
3. Staged: the payment moved two calendar days back, the closes two
   business days back: a payment of the day before yesterday, found at
   that day's close.
4. Лариса, a manager of MAIN, at «Гроші» › «Каса · Магазин на Ринку»,
   «Змінити спосіб оплати», «Інший день», that day on the calendar: the
   payment listed? «Готівка»: recorded by her, explaining that day's
   close?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_other_day_fix_manager.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The past day's fix on the page, of the same night, and through it the
# owner's fix after the close and the runs before.
pd = _load("past_day_fix_pages", HERE.parent / "2026-12-13-past-day-fix-pages/rehearse_past_day_fix_pages.py")
ce, bc, kr, kw, pages = pd.ce, pd.bc, pd.kr, pd.kw, pd.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, LARYSA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG, kr.LARYSA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-other-day-fix-manager-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ce.bs.asp.ksc.WORK = ce.bs.WORK = ce.bsp.WORK = ce.bsm.WORK = WORK
bc.bos.WORK = bc.WORK = ce.be.WORK = ce.el.WORK = ce.ec.WORK = ce.ew.WORK = ce.WORK = pd.WORK = WORK
plain, close_with_reason, pay_by_card = pd.plain, pd.close_with_reason, pd.pay_by_card
DAY_BACK, DEBTOR, DEBTOR_PHONE, WHY, MAIN_NAME = pd.DAY_BACK, pd.DEBTOR, pd.DEBTOR_PHONE, pd.WHY, pd.MAIN_NAME


def fix_other_day(hand: Hand, store: str, day: str) -> tuple[str, str, str]:
    """«Гроші» › «Каса · {store}», «Змінити спосіб оплати», «Інший день», the
    day on the calendar, its one operation, «Готівка», «Змінити на
    «Готівка»»: the list, the card, and the words after."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("navigation", "Гроші"), role("button", f"Каса · {store}"))
    hand.tap(role("button", starts("Змінити спосіб оплати")))
    hand.see(role("group", "Який день"))
    hand.tap(role("group", "Який день"), role("button", "Інший день"))
    hand.type_in(day, label("День"))
    hand.see(role("list", "Операції дня"))
    kw.pause()
    listed = plain(hand.phones.do("text", phone=hand.phone, loc=[role("list", "Операції дня")]))
    hand.tap(role("list", "Операції дня"), role("button"), ["first"])
    hand.tap(role("group", "Новий спосіб оплати"), role("button", starts("Готівка")))
    card = plain(kw.words(hand))
    hand.tap(role("button", "Змінити на «Готівка»"))
    hand.see(text(starts("Спосіб оплати змінено")))
    kw.pause()
    return listed, card, plain(kw.words(hand))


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
    log.write(f"# Rehearsal: a payment of two days back fixed today by a manager choosing «Інший день»\n\nOne server "
              f"at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on "
              f"127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of the compose network "
              f"but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:"
              f"{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a "
              "Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; Ірина's debt; MAIN's first count -----------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; {DEBTOR}'s debt; MAIN's first count, a business day back")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран шоколад", "L", 2)
        choc, choc_l = goods.size("Лоран шоколад", "L")
        credit = owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": choc, "size_id": choc_l, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "2000.00"}], "payment_method": "CASH",
            "credit": {"customer_name": DEBTOR, "customer_phone": DEBTOR_PHONE, "paid_now": "500.00"}},
            key=True, expect=201)["credit"]["credit_id"]
        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("larysa", LARYSA_TG, "Лариса")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana, larysa = hands["oksana"], hands["larysa"]
        first = bc.count_drawer(oksana, True, "1000")
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        log.write(f"\nThe closes now: `{moved}`")
        log.check("Перший підрахунок записано" in first,
                  f"{kyiv_now():%H:%M} MAIN's first count, 1 000, a business day back")

        # --- part 2: the payment marked «Картка»; the close --------------------------------------------
        log.write(f"\n# Part 2. {DEBTOR} pays 300 in cash; Оксана taps «Картка»; she closes counting 1 300")
        kw.opened(oksana)
        oksana.calls()
        pay_by_card(oksana, DEBTOR, "300")
        oksana.see(text(starts("Внесок записано")))
        time.sleep(2)
        kw.pause()
        posted = kw.posts(oksana.calls())
        kw.opened(oksana)
        closed, reasoned = close_with_reason(oksana, "1300", WHY)
        close_id = server.psql(f"SELECT id FROM cash_close WHERE store_id = '{goods.main}' AND NOT is_opening;",
                               title="MAIN's close, its id")
        log.check(sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 1
                  and "Надлишок 300,00 грн" in closed and "Причину записано" in reasoned and bool(close_id),
                  "the payment by «Картка» recorded once; the close: «Надлишок 300,00 грн», the reason written")

        # --- part 3: staged two days back ------------------------------------------------------------------
        log.write("\n# Part 3. Staged: the payment two calendar days back, the closes two business days back")
        staged = server.psql(
            "SET session_replication_role = replica;\n"
            "UPDATE credit_entry SET created_at = created_at - interval '2 days' WHERE kind = 'PAYMENT' "
            f"AND credit_id = '{credit}' AND amount = 300;\n"
            "SELECT to_char(created_at AT TIME ZONE 'Europe/Kyiv', 'YYYY-MM-DD HH24:MI') FROM credit_entry "
            f"WHERE kind = 'PAYMENT' AND credit_id = '{credit}' AND amount = 300;",
            title="Staged: Ірина's payment of 300 moved two calendar days back").splitlines()[-1]
        server.psql(DAY_BACK, title="Staged: the closes moved one business day back")
        moved = server.psql(DAY_BACK, title="Staged: the closes moved one business day back again")
        closed_day = server.psql(f"SELECT business_day FROM cash_close WHERE id = '{close_id}';",
                                 title="The close's business day now")
        log.write(f"\nThe payment now: `{staged}`; the closes: `{moved}`")
        log.check(bool(staged) and bool(closed_day), f"the payment taken {staged}, the close of the business day "
                                                     f"{closed_day}")

        # --- part 4: Лариса's fix, «Інший день» -------------------------------------------------------------
        log.write(f"\n# Part 4. Лариса, a manager of MAIN: «Змінити спосіб оплати», «Інший день», {closed_day}, the "
                  "payment, «Готівка»")
        kw.opened(larysa)
        larysa.calls()
        listed, card, done = fix_other_day(larysa, MAIN_NAME, closed_day)
        posted = kw.posts(larysa.calls())
        fixed = server.psql(
            "SELECT coalesce(c.from_method, '-') || ' ' || c.to_method || ' ' || c.amount::text || ' ' || "
            "coalesce(c.explains_close_id::text, 'explains nothing') || ' ' || u.display_name "
            "FROM payment_correction c JOIN app_user u ON u.id = c.actor_user_id;",
            title="The correction: from and to, the close it explains, by whom")
        explained = owner.get(f"/api/v1/cash/closes/{close_id}")
        day_mark = f"закриття {closed_day[8:10]}.{closed_day[5:7]}"
        log.write(f"\nThe day's operations: `{listed[:400]}`\n\nThe card: `{card[:600]}`\n\nIt sent {posted}; then: "
                  f"`{done[:400]}`\n\nThe close through the API: explained {explained.get('explained')}, unexplained "
                  f"{explained.get('unexplained')}, explanations "
                  f"{[{k: e.get(k) for k in ('kind', 'by')} for e in explained.get('explanations', [])]}")
        log.check("Внесок" in listed and "300,00 грн" in listed and day_mark in listed,
                  f"«Інший день», {closed_day} on the calendar: the payment listed, with that day's close")
        log.check("Зараз: Картка" in card and f"Пояснить різницю {day_mark}" in card
                  and sum(1 for c in posted if c.startswith("POST /api/v1/cash/corrections ") and c.endswith(" 201")) == 1
                  and fixed == f"CARD CASH 300.00 {close_id} Лариса" and str(explained.get("explained")) == "300.00"
                  and str(explained.get("unexplained")) == "0.00",
                  f"its card says «Зараз: Картка», «Пояснить різницю {day_mark}»; recorded once, by Лариса, "
                  f"explaining that close (`{fixed}`), nothing left unexplained")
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

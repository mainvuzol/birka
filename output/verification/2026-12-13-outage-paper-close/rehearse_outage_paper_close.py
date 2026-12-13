"""A sale of an outage typed from paper after the drawer's close: its mark
and its money, and the pair it leaves on two closes. The server runbook's
«Expect the pair» and the paper sale's money the 2026-12-03 install left
unread (install-restore-rehearsal-2026-12-03-report.md, «Not rehearsed»),
on one server at main's code, with a real outage: the API stopped.

The runbook: a cash sale of the outage typed after that day's close shows
+X on that close and −X on the next, each with its reason «Продаж під час
збою» (the close's quick reason, G8). The money was in the drawer at the
first close but not yet in the app; typed after it, it belongs to the next
period, where the drawer no longer holds it apart:

1. Through the API: the goods. Оксана, a seller of MAIN, makes MAIN's first
   count, 1 000, on her page; it is moved a business day back, so that the
   next close is an ordinary one.
2. The outage: the API stopped (`docker compose stop api`). Оксана's page
   says the server does not answer. On paper she sells Лоран бежевий M for
   2 300 in cash. The API started again.
3. Before typing the paper, Оксана closes the drawer, counting 3 300: the
   1 000 and the 2 300. Over by 2 300? The reason, «Продаж під час збою»,
   one tap.
4. She types the paper sale: «Вношу продаж з паперу», «Сервер не
   відповідав», the paper's time, 2 300, «З паперу · Готівка». Its mark on
   the receipt and in the sales list? Its money in the next period?
5. The closes moved a business day back again: the next evening. Оксана
   counts 3 300 again, the drawer as she left it. Short by 2 300? The
   reason, the same tap.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_outage_paper_close.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
from datetime import timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The blocked store's two counts of the same night, and through it the runs
# before them: the project, install, people, phones, the first count, the
# staging of a business day.
bc = _load("blocked_counts", HERE.parent / "2026-12-13-blocked-counts/rehearse_blocked_counts.py")
bsm, bsp, bs, kr, kw, pages = bc.bsm, bc.bsp, bc.bs, bc.kr, bc.kw, bc.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-outage-paper-close-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = WORK
DAY_BACK = bc.DAY_BACK
PAPER = role("dialog", "З паперу")
REASON = "Продаж під час збою"


def plain(words: str) -> str:
    """Money's thousands kept apart by a no-break space, read as a space."""
    return words.replace(chr(0xA0), " ").replace(chr(0x202F), " ")


def outage_seen(hand: Hand) -> str:
    """The app opened as from the bot while the API is stopped: what it
    says. A page left open draws what it has read and asks nothing until it
    needs to (the first run, first-run.md)."""
    hand.open()
    hand.see(text(starts("Сервер не відповідає")), timeout=30000)
    kw.pause()
    return kw.words(hand)


def close_over(hand: Hand, counted: str, reason: str = REASON) -> str:
    """«Каса», «Закрити касу», the count, «Так, закрити»; then the quick
    reason and «Записати причину». The count's screen, the words after the
    close, the reason's field, then the words after the reason."""
    hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
    hand.tap(role("button", "Закрити касу"))
    # The count's own screen drawn, not «Каса» still (the first run).
    hand.see(label("Скільки готівки в касі зараз"))
    kw.pause()
    reminder = kw.words(hand)
    hand.type_in(counted, label("Скільки готівки в касі зараз"))
    hand.tap(role("button", "Закрити касу"))
    asked = role("dialog", starts("Закрити касу: у касі"))
    hand.settled(asked)
    hand.tap(asked, role("button", "Так, закрити"))
    hand.see(text("Касу закрито"))
    kw.pause()
    closed = kw.words(hand)
    hand.tap(role("button", reason))
    typed = hand.phones.do("eval", phone=hand.phone, js=(
        "(() => { const f = [...document.querySelectorAll('textarea, input')].find(e => "
        "(e.labels?.[0]?.textContent ?? '').startsWith('Чому не збігається?')); return f ? f.value : null; })()"))
    hand.tap(role("button", "Записати причину"))
    hand.see(text("Причину записано"))
    kw.pause()
    return f"{reminder[:600]} ⟶ {closed[:700]} ⟶ (the field: {typed!r}) ⟶ {kw.words(hand)[:500]}"


def paper_sale(hand: Hand, variant: str, size: str, location: str, price: str, at: str) -> None:
    """The till's «Продати», «Вношу продаж з паперу» on, «Сервер не
    відповідав» in «З паперу», the paper's time, the size's cell, the price,
    «З паперу · Готівка»."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
    hand.tick(label("Вношу продаж з паперу"))
    if not hand.see(PAPER, timeout=3000):
        hand.tap(css(".paper-series"))
    hand.settled(PAPER)
    hand.tick(PAPER, role("radio", "Сервер не відповідав"))
    hand.tap(PAPER, role("button", "Готово"))
    hand.type_in(at, label("Час з паперу"))
    hand.tap(css(f'button.size-cell[data-stock="{variant}:{size}"][data-location="{location}"]'))
    hand.settled(role("dialog", "Кошик"))
    hand.type_in(price, role("dialog", "Кошик"), label("Ціна, грн"))
    hand.tap(role("dialog", "Кошик"), role("button", "Готово"))
    hand.tap(pages.PAY, role("button", "З паперу · Готівка"))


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
    log.write(f"# Rehearsal: a sale of an outage typed from paper after the drawer's close\n\n"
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
        # --- part 1: installed; MAIN's first count -------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; MAIN's first count, a business day back")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        beige, beige_m = goods.size("Лоран бежевий", "M")

        def closes(title: str) -> str:
            return server.psql("SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text "
                               "ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, "
                               f"', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '{goods.main}';",
                               title=title)

        def reasons(title: str) -> str:
            return server.psql("SELECT coalesce(string_agg(c.number || ': ' || r.reason, '; ' ORDER BY c.number), '-') "
                               "FROM cash_close_reason r JOIN cash_close c ON c.id = r.close_id;", title=title)

        phones = Phones(log)
        phones.do("new", phone="oksana", tg=SELLER_TG, name="Оксана", version=None)
        oksana = hands["oksana"] = Hand(phones, "oksana")
        kw.opened(oksana)
        first = bc.count_drawer(oksana, True, "1000")
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        log.write(f"\nMAIN's closes now: `{moved}`")
        log.check("Перший підрахунок записано" in first and closes("MAIN's closes") == "opening 1000.00",
                  f"{kyiv_now():%H:%M} MAIN's first count: 1 000, by Оксана, on her page; a business day back")

        # --- part 2: the outage --------------------------------------------------------
        log.write("\n# Part 2. The outage: the API stopped; a sale on paper; the API started again")
        server.sh("docker compose stop api", title="The outage: the API stopped")
        sold_on_paper = kyiv_now()
        down = outage_seen(oksana)
        log.write(f"\nОксана's app opened with the API stopped: `{down[:700]}`\n\nOn paper, {sold_on_paper:%H:%M}: "
                  "Лоран бежевий M, 2 300, cash.")
        log.check("Сервер не відповідає" in down, "her app says the server does not answer")
        server.sh("docker compose start api", title="The API started again")
        server.wait_ready()
        log.write(f"\nReady again at {kyiv_now():%H:%M:%S}.")

        # --- part 3: the close before the paper ----------------------------------------
        log.write("\n# Part 3. Before typing the paper, Оксана closes the drawer, counting 3 300")
        kw.opened(oksana)
        seen = plain(close_over(oksana, "3300"))
        made, why = closes("MAIN's closes after the first"), reasons("The closes' reasons")
        log.write(f"\nHer close: `{seen}`")
        log.check("Спершу внесіть усе з паперу" in seen and "Мало бути 1 000,00 грн" in seen
                  and "Порахували 3 300,00 грн" in seen and made == "opening 1000.00, 3300.00 of 1000.00 (2300.00)"
                  and why == f"2: {REASON}",
                  f"the count's screen reminds her to type the paper first; the close: «Мало бути 1 000,00 грн», "
                  f"«Порахували 3 300,00 грн», over by 2 300 (`{made}`); one tap gives «{REASON}», recorded (`{why}`)")

        # --- part 4: the paper typed -----------------------------------------------------
        log.write("\n# Part 4. Оксана types the paper sale")
        oksana.calls()
        paper_sale(oksana, beige, beige_m, goods.shared, "2300", f"{sold_on_paper:%H:%M}")
        oksana.see(text(starts("Продаж записано")))
        kw.pause()
        receipt = plain(kw.words(oksana))
        posted = kw.posts(oksana.calls())
        sale = server.psql(
            "SELECT during_outage || ' ' || outage_first_days || ' ' || total::text || ' ' || payment_method || ' ' || "
            "drawer_period || ' ' || to_char(sold_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM HH24:MI') || ' ' || "
            "to_char(outage_sold_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM HH24:MI') FROM sale WHERE during_outage;",
            title="The paper sale: its mark, sum, way, period, when typed and when sold on paper")
        log.write(f"\nIt sent {posted}; its receipt: `{receipt[:800]}`")
        log.check(sum(1 for c in posted if c.startswith("POST /api/v1/sales ")) == 1
                  and any(c.startswith("POST /api/v1/sales ") and c.endswith(" 201") for c in posted)
                  and "продано під час збою" in receipt.lower()
                  and sale.startswith("true false 2300.00 CASH 3 ")
                  and sale.endswith(f"{sold_on_paper:%d.%m %H:%M}"),
                  f"recorded once, marked «продано під час збою» on the receipt; in the database: `{sale}` — "
                  "dated as typed, the paper's time kept beside it, its money in the period after the close (3)")
        oksana.tap(role("navigation", "Розділи"), role("button", "Продаж"))
        kw.pause()
        log.write(f"\nThe till after: `{plain(kw.words(oksana))[:600]}`")

        # --- part 5: the next evening's close ----------------------------------------------
        log.write("\n# Part 5. The next evening: Оксана counts 3 300 again")
        moved = server.psql(DAY_BACK, title="Staged: the closes moved one business day back again")
        log.write(f"\nMAIN's closes now: `{moved}`")
        kw.opened(oksana)
        seen = plain(close_over(oksana, "3300"))
        made, why = closes("MAIN's closes after the next"), reasons("The closes' reasons")
        log.write(f"\nHer close: `{seen}`")
        log.check("Мало бути 5 600,00 грн" in seen and "Порахували 3 300,00 грн" in seen
                  and made == "opening 1000.00, 3300.00 of 1000.00 (2300.00), 3300.00 of 5600.00 (-2300.00)"
                  and why == f"2: {REASON}; 3: {REASON}",
                  f"the next close: «Мало бути 5 600,00 грн», «Порахували 3 300,00 грн», short by 2 300: the pair, "
                  f"+2 300 and −2 300 (`{made}`), each «{REASON}» (`{why}`)")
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

"""A sale of an outage of the evening before, typed from paper after
midnight: the day it counts on, and its mark in the sales list and in
«Звіт про продажі». The two items the paper sale typed after the close of
the same night left (outage-paper-close-rehearsal-2026-12-13-report.md,
«Not rehearsed»), on one server at main's code.

The sales report's days are the store's calendar days (`reports/sales.py`,
`_bounded`: midnight to midnight in the store's zone). A sale typed from
paper counts on the day it was typed, like any sale; its entry says
«продано під час збою», who sold and the paper's time, and a past day's
report does not change (owner decisions 2026-10-04 and 2026-10-07; ADR-0013
§5.6; the server runbook):

1. Installed at main, after midnight. Through the API, the owner reads
   «Звіт про продажі» of yesterday and of today: nothing sold.
2. Оксана, a seller of MAIN, types from paper a sale of yesterday evening:
   «Вношу продаж з паперу», «Сервер не відповідав», «Час з паперу» 20:00,
   «Це було вчора», Лоран бежевий M, 1 800, «З паперу · Готівка». Its
   receipt says the paper's day and time?
3. Through the API: yesterday's report as it was; today's holds the sale?
4. On her page, «Повернути», «Лоран»: the sale's row in the list says
   «Продано під час збою»?
5. On the owner's page, «Гроші» › «Звіт про продажі» › «Продажі й
   повернення»: today's entry with the mark, who sold and the paper's time?

The outage itself is not staged: the paper is of the evening before, as a
seller brings it the next day (the outage of the same night was real, in
the paper sale's run). The phones are headless Chromium pages, a Pixel 7's
screen in Kyiv's time, each with its own storage, opened without a Telegram
version. Everything runs in the Compose project `birka-kept-check`, Caddy
on this Mac's loopback (58280/58643), the phones' server on 58992. Test
secrets are made for the run and kept out of the log. This project's images
are removed at the end; the build cache stays.

Usage: rehearse_outage_earlier_day.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from datetime import timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The paper sale typed after the close, of the same night, and through it
# the runs before: the project, install, people, phones, the paper's sheet.
op = _load("outage_paper_close", HERE.parent / "2026-12-13-outage-paper-close/rehearse_outage_paper_close.py")
bc, bsm, bsp, bs, kr, kw, pages = op.bc, op.bsm, op.bsp, op.bs, op.kr, op.kw, op.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-outage-earlier-day-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = op.WORK = WORK
PAPER, plain = op.PAPER, op.plain
BEIGE = "Лоран бежевий бежевий"


def paper_sale_yesterday(hand: Hand, variant: str, size: str, location: str, price: str, at: str) -> None:
    """The paper sale's steps, its time of yesterday: «Це було вчора» on."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
    hand.tick(label("Вношу продаж з паперу"))
    if not hand.see(PAPER, timeout=3000):
        hand.tap(css(".paper-series"))
    hand.settled(PAPER)
    hand.tick(PAPER, role("radio", "Сервер не відповідав"))
    hand.tap(PAPER, role("button", "Готово"))
    hand.type_in(at, label("Час з паперу"))
    hand.tick(label("Це було вчора"))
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
    log.write(f"# Rehearsal: a sale of the evening before typed from paper after midnight\n\n"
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
        # --- part 1: installed; the reports before ---------------------------------------
        today = kyiv_now().date()
        yesterday = today - timedelta(days=1)
        log.write(f"\n# Part 1. Installed at main, `{new}`; «Звіт про продажі» of {yesterday:%d.%m} and {today:%d.%m}")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        beige, beige_m = goods.size("Лоран бежевий", "M")

        def report(day) -> dict:
            got = owner.get(f"/api/v1/reports/sales?date_from={day:%Y-%m-%d}&date_to={day:%Y-%m-%d}")
            main = next(s for s in got["stores"] if s.get("store_id") == goods.main)
            figures = main.get("figures", main)
            return {k: figures.get(k) for k in ("sales", "units", "sold", "net", "paid_in_full")}

        before = {yesterday: report(yesterday), today: report(today)}
        log.write(f"\nMAIN's report before: {json.dumps({str(k): v for k, v in before.items()}, ensure_ascii=False)}")
        log.check(before[yesterday]["sales"] == 0 and before[today]["sales"] == 0,
                  f"{kyiv_now():%H:%M}: nothing sold at MAIN, yesterday or today")

        # --- part 2: the paper of the evening before ---------------------------------------
        log.write(f"\n# Part 2. Оксана types from paper a sale of {yesterday:%d.%m}, 20:00")
        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana, owner_page = hands["oksana"], hands["owner"]
        oksana.calls()
        paper_sale_yesterday(oksana, beige, beige_m, goods.shared, "1800", "20:00")
        oksana.see(text(starts("Продаж записано")))
        kw.pause()
        receipt = plain(kw.words(oksana))
        posted = kw.posts(oksana.calls())
        sale = server.psql(
            "SELECT during_outage || ' ' || total::text || ' ' || "
            "to_char(sold_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM') || ' ' || "
            "to_char(outage_sold_at AT TIME ZONE 'Europe/Kyiv', 'DD.MM HH24:MI') FROM sale;",
            title="The sale: its mark, sum, the day typed and the paper's day and time")
        mark = f"Продано під час збою · за папером {yesterday:%d.%m}, 20:00"
        log.write(f"\nIt sent {posted}; its receipt: `{receipt[:700]}`")
        log.check(sum(1 for c in posted if c.startswith("POST /api/v1/sales ") and c.endswith(" 201")) == 1
                  and mark in receipt
                  and sale == f"true 1800.00 {today:%d.%m} {yesterday:%d.%m} 20:00",
                  f"recorded once; the receipt says «{mark}»; the database: typed {today:%d.%m}, the paper's "
                  f"{yesterday:%d.%m} 20:00 beside it (`{sale}`)")

        # --- part 3: the reports after -------------------------------------------------------
        log.write("\n# Part 3. The reports after")
        after = {yesterday: report(yesterday), today: report(today)}
        log.write(f"\nMAIN's report after: {json.dumps({str(k): v for k, v in after.items()}, ensure_ascii=False)}")
        log.check(after[yesterday] == before[yesterday] and after[today]["sales"] == 1
                  and str(after[today]["sold"]) in ("1800.00", "1800", "1800.0"),
                  f"{yesterday:%d.%m}'s report as it was; {today:%d.%m}'s holds the sale, 1 800")

        # --- part 4: the sales list on her page ----------------------------------------------
        log.write("\n# Part 4. On Оксана's page, «Повернути», «Лоран»: the sales list")
        oksana.till()
        oksana.tap(role("group", "Продаж, повернення або внесок"), role("button", "Повернути"))
        oksana.type_in("Лоран", role("searchbox", "Що повертають?"))
        oksana.press(loc=[role("searchbox", "Що повертають?")], key="Enter")
        oksana.see(role("button", starts(f"Оформити повернення: {BEIGE} · M,")))
        kw.pause()
        listed = plain(kw.words(oksana))
        log.write(f"\nThe list: `{listed[:800]}`")
        log.check("Продано під час збою" in listed,
                  "the sale's row in her sales list says «Продано під час збою»")

        # --- part 5: «Звіт про продажі» on the owner's page --------------------------------------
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
        log.write(f"\nThe report: `{summary[:900]}`\n\nIts «Продажі й повернення»: `{entries[:900]}`")
        log.check(mark.split(" · ")[0] in entries and f"{yesterday:%d.%m}, 20:00" in entries
                  and "1 800,00" in entries,
                  f"today's report on the owner's page lists the sale with «Продано під час збою» and the paper's "
                  f"{yesterday:%d.%m}, 20:00, 1 800")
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

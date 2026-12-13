"""A drawer close kept while its store is blocked, for less than ten
minutes and past 06:00: the two gaps the blocked store's two counts of the
same night left (blocked-counts-rehearsal-2026-12-13-report.md, «Not
rehearsed»), on one server at main's code.

A count reaching the server over ten minutes after it was taken is refused
(`COUNT_IS_STALE`, G31; `cash/service.py` checks the store's state first,
then the age). Under ten minutes it should go through once the store trades
again. Past 06:00 the count is of another drawer's day, and the page is to
say to close as usual in the evening, that day going into that close
(`cash/errors.ts`, owner decision 2026-10-21, В3):

1. Through the API: the goods. Зоряна, a seller of SECOND, makes SECOND's
   first count, 500, on her page; it is moved a business day back.
2. Short: with no network, Зоряна closes SECOND's drawer, 500. Kept. The
   owner blocks SECOND. Her page back on the network: refused and kept? The
   owner lets SECOND trade again within two minutes of her count. Her app
   opened in SECOND: the close sent once and recorded?
3. Past 06:00: the closes moved a business day back again. With no network,
   Тетяна, a seller of SECOND, closes the drawer, 500. Kept. The owner
   blocks SECOND. Her page back on the network: refused and kept? Her
   phone's clock is moved to 06:05 of the next morning: the block, as she
   sees it, has outlasted the night. The owner lets SECOND trade again. Her
   app opened in SECOND: refused as too late, nothing recorded, and the page
   says to close as usual in the evening?

Staged, and only so: the phone's clock in part 3 (Playwright's clock on her
page, `setSystemTime`; it stays across her app's reopening). The server's
clock stays as it is: its refusal is by the count's age alone, the same on
either side of 06:00 (`close_day`, `age > STALE_AFTER`), and only the page's
words depend on the hour (`staleToday`, by the phone's clock). The phones'
driver is the 2026-12-04 `phones.mjs`, copied at the run's start into the
work directory with one more command, `clock`.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_blocked_drawer_hours.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The blocked store's two counts of the same night, and through it the
# blocked store's runs of 2026-12-12 and the 2026-12-07 and 2026-12-05
# kept-work scripts: the project, install, people, phones, the block, the
# first count, the kept close.
bc = _load("blocked_counts", HERE.parent / "2026-12-13-blocked-counts/rehearse_blocked_counts.py")
bsm, bsp, bs, kr, kw, pages = bc.bsm, bc.bsp, bc.bs, bc.kr, bc.kw, bc.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, ZORIANA_TG, TETIANA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.ZORIANA_TG, kr.TETIANA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-blocked-drawer-hours-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = WORK
set_state, reopened, tabs, BLOCKED_WORDS = bsp.set_state, bsp.reopened, bsp.tabs, bsp.BLOCKED_WORDS
is_close, close_kept, held, DAY_BACK, TOO_LATE = bc.is_close, bc.close_kept, bc.held, bc.DAY_BACK, bc.TOO_LATE
EVENING = ("Підрахунок не записано — він дійшов надто пізно. Закрийте касу, як завжди, увечері: цей день увійде в "
           "те закриття.")

# The 2026-12-04 driver with one more command: the page's clock moved, as a
# phone whose own time is then (Playwright's clock; it keeps running from
# there, and stays across the page's reloads). The server's clock is not
# touched.
CLOCK_OP = '''  // The page's clock moved to `at`: a phone whose own time is then. It
  // keeps running from there, across reloads; the server's is not touched.
  async clock({ phone, at }) {
    await phones.get(phone).page.clock.setSystemTime(new Date(at));
    return phones.get(phone).page.evaluate(() => new Date().toString());
  },
'''


def driver() -> Path:
    source = (pages.HERE / "phones.mjs").read_text()
    marker = "  async quit() {"
    assert source.count(marker) == 1
    folder = WORK / "driver"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "phones.mjs").write_text(source.replace(marker, CLOCK_OP + marker))
    return folder


def next_six(after) -> object:
    """06:05 of the first morning after `after`, in Kyiv."""
    six = after.replace(hour=6, minute=5, second=0, microsecond=0)
    return six if six > after else six + timedelta(days=1)


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(kr.OVERRIDE)
    pages.HERE = driver()
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: a drawer close kept while its store is blocked, under ten minutes and past 06:00\n\n"
              f"One server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way "
              "out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs` "
              "of 2026-12-04 with one more command, `clock`, copied into the work directory; "
              f"on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, "
              "opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's first count ----------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; SECOND's first count, a business day back")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        kr.make_goods(owner, server)
        second = next(s["id"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "SECOND")

        def closes(title: str) -> str:
            return server.psql("SELECT count(*) || ' ' || count(*) FILTER (WHERE NOT is_opening) || ' ' || "
                               f"coalesce(max(counted) FILTER (WHERE NOT is_opening)::text, '-') FROM cash_close "
                               f"WHERE store_id = '{second}';", title=title)

        phones = Phones(log)
        for key, tg, name in (("zoriana", ZORIANA_TG, "Зоряна"), ("tetiana", TETIANA_TG, "Тетяна")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        zoriana, tetiana = hands["zoriana"], hands["tetiana"]
        first = bc.count_drawer(zoriana, True, "500")
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        log.write(f"\nSECOND's closes now: `{moved}`")
        log.check("Перший підрахунок записано" in first and closes("SECOND's closes") == "1 0 -",
                  f"{kyiv_now():%H:%M} SECOND's first count: 500, by Зоряна, on her page; a business day back")

        # --- part 2: a block shorter than ten minutes ---------------------------------
        log.write("\n# Part 2. A block shorter than ten minutes: Зоряна's close kept, SECOND blocked and let trade "
                  "again")
        kw.opened(zoriana)
        close_kept(zoriana, "500")
        counted_at = kyiv_now()
        log.check(kr.shown_kept(zoriana, "count") and kr.keeping(zoriana, "count")
                  and closes("What the server holds with it kept") == "1 0 -",
                  f"{counted_at:%H:%M:%S} kept: Зоряна's close of 500, «{kr.HEADINGS['count']}» on her page; the "
                  f"server holds none: {kw.keeps(zoriana)}")
        blocked = set_state(owner, second, "BLOCKED", "Перевірка в магазині у ТЦ")
        log.write(f"\nThe block's answer: {bs.answer(blocked)}")
        sent, told, kept_now = bsm.back_on(zoriana, "Зоряна", is_close, log)
        log.check(blocked.status_code == 200 and sum(1 for c in sent if is_close(c)) == 1
                  and any(c.endswith(" 403") for c in sent if is_close(c))
                  and closes("What the server holds after her page") == "1 0 -",
                  f"SECOND blocked; Зоряна's close sent once and refused (403): nothing recorded; sent {sent}")
        log.check(kr.JOURNALS["count"] in kept_now and any(BLOCKED_WORDS in t for t in told),
                  f"her phone keeps it and says «{BLOCKED_WORDS}»: {told[:4]}")
        active = set_state(owner, second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe owner lets SECOND trade again, {(kyiv_now() - counted_at).total_seconds():.0f} s after "
                  f"her count: {bs.answer(active)}")
        zoriana.calls()
        zoriana.open()
        done = bsm.settled(zoriana, kr.JOURNALS["count"])
        time.sleep(3)
        posted = kw.posts(zoriana.calls())
        age = (kyiv_now() - counted_at).total_seconds()
        words, told = kw.words(zoriana), kw.said(zoriana)[:6]
        made = closes("SECOND's closes after Зоряна's app")
        log.write(f"\nЗоряна's app sent {posted}; it says {told}; its words `{words[:700]}`")
        log.check(active.status_code == 200 and done and age < 600 and sum(1 for c in posted if is_close(c)) == 1
                  and any(is_close(c) and c.endswith(" 201") for c in posted) and made == "2 1 500.00",
                  f"SECOND trades again; opened there, {age:.0f} s after her count, Зоряна's app sends her close "
                  f"once by itself: recorded ({made}); her phone keeps nothing ({kw.keeps(zoriana)})")
        log.check(TOO_LATE not in words and EVENING not in words and not any("надто пізно" in t for t in told),
                  "her page says nothing of a count come too late")

        # --- part 3: a block that outlasts 06:00 ---------------------------------------
        log.write("\n# Part 3. A block that outlasts 06:00: Тетяна's close kept, SECOND blocked, her phone's clock "
                  "past 06:00, SECOND let trade again")
        moved = server.psql(DAY_BACK, title="Staged: the closes moved one business day back again")
        log.write(f"\nSECOND's closes now: `{moved}`")
        kw.opened(tetiana)
        close_kept(tetiana, "500")
        counted_at = kyiv_now()
        log.check(kr.shown_kept(tetiana, "count") and kr.keeping(tetiana, "count")
                  and closes("What the server holds with it kept") == "2 1 500.00",
                  f"{counted_at:%H:%M:%S} kept: Тетяна's close of 500, «{kr.HEADINGS['count']}» on her page; the "
                  f"server holds only the earlier ones: {kw.keeps(tetiana)}")
        blocked = set_state(owner, second, "BLOCKED", "Перевірка в магазині у ТЦ")
        log.write(f"\nThe block's answer: {bs.answer(blocked)}")
        sent, told, kept_now = bsm.back_on(tetiana, "Тетяна", is_close, log)
        log.check(blocked.status_code == 200 and sum(1 for c in sent if is_close(c)) == 1
                  and any(c.endswith(" 403") for c in sent if is_close(c))
                  and closes("What the server holds after her page") == "2 1 500.00",
                  f"SECOND blocked; Тетяна's close sent once and refused (403): nothing recorded; sent {sent}")
        log.check(kr.JOURNALS["count"] in kept_now and any(BLOCKED_WORDS in t for t in told),
                  f"her phone keeps it and says «{BLOCKED_WORDS}»: {told[:4]}")
        morning = next_six(kyiv_now())
        shown = phones.do("clock", phone="tetiana", at=morning.isoformat())
        log.write(f"\nStaged: Тетяна's phone's clock moved to {morning:%Y-%m-%d %H:%M} Kyiv; her page's clock now "
                  f"reads `{shown}`. The server's clock: {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv, as it is.")
        active = set_state(owner, second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe owner lets SECOND trade again: {bs.answer(active)}")
        # Opened as from the bot, not waiting for «Розділи»: a count refused as
        # too late may leave her on the count's own screen (the counts pair
        # of the same night).
        tetiana.calls()
        tetiana.open()
        done = bsm.settled(tetiana, kr.JOURNALS["count"])
        time.sleep(4)
        posted = kw.posts(tetiana.calls())
        words, told = kw.words(tetiana), kw.said(tetiana)[:6]
        clock_now = tetiana.phones.do("eval", phone="tetiana", js="new Date().toString()")
        made = closes("SECOND's closes after Тетяна's app")
        log.write(f"\nТетяна's app sent {posted}; it says {told}; its words `{words[:900]}`\n\nHer page's clock: "
                  f"`{clock_now}`")
        log.check(active.status_code == 200 and done and any(is_close(c) and c.endswith(" 422") for c in posted)
                  and sum(1 for c in posted if is_close(c)) == 1 and made == "2 1 500.00",
                  "SECOND trades again; opened there, Тетяна's app sends her close once: refused (422, "
                  f"`COUNT_IS_STALE`), not recorded ({made}), let go ({kw.keeps(tetiana)})")
        log.check((any(EVENING in t for t in told) or EVENING in words)
                  and not (any(TOO_LATE in t for t in told) or TOO_LATE in words),
                  f"her page says «{EVENING}», not to count again now")
        offered = kw.count(tetiana, role("button", "Закрити касу"))
        log.write(f"\n«Закрити касу» on her screen after the refusal: {offered}")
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

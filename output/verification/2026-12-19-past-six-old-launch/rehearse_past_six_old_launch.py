"""Two things only a real night shows (the sweep of 2026-12-19, its pair C):

C1. **A blocked store's evening close after a block that outlasts 06:00,
    with the server's clock past it** (blocked-drawer-hours, 2026-12-13,
    «Not rehearsed»: there one phone's clock was moved; the server's stayed
    at 01:17). SECOND's first count is a business day back. Before 06:00
    Тетяна sells for 1 500 in cash and closes the drawer counting 2 000 with
    no network; the owner blocks SECOND; her page is back on the network.
    The block outlasts a real 06:00; SECOND trades again; her app is opened
    there: the count refused as too late, and her page should say to close
    as usual in the evening, that day going into that close. After 06:00 she
    sells for 1 000, then closes the drawer: should it expect 3 000 — the
    first count's 500, the lost day's 1 500 and the new day's 1 000 — on
    the new business day, the lost one left with no close?
C2. **A launch payload older than its hour** (going-back-pages, 2026-12-04,
    «Not rehearsed»: each reopening signed afresh). Оксана's app is opened
    with a launch Telegram signed 55 minutes before; it signs in. Seven
    minutes on, the payload past its hour, her session still works? Then the
    page is reloaded, as Telegram's «Reload» keeps the launch: its sign-in
    is sent again with that payload, and the server refuses it as expired
    (`InitData` older than `telegram_init_data_max_age_seconds`, 3 600).
    What her page says is recorded. A new launch from the bot signs her in.

Staged, and only so: Оксана's launch payload is dated 55 minutes back,
signed with the tests' bot token as the phones' driver signs every launch.
The phones' driver is the 2026-12-04 `phones.mjs`, copied at the run's start
into the work directory with a launch's age (`launched`) and a page reload
(`reload`). The first count is moved a business day back, as the counts
pair did on 2026-12-13. Nothing else: the server's and the phones' clocks
run as they are, across a real 06:00 Kyiv. The script waits until 04:55 to
start, and refuses to start after 05:20.

One server at main. Compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The phones are headless
Chromium pages, a Pixel 7's screen in Kyiv's time, each with its own
storage, opened without a Telegram version. Test secrets are made for the
run and kept out of the log. This project's images are removed at the end;
the build cache stays.

Usage: rehearse_past_six_old_launch.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The blocked store's drawer hours of 2026-12-13, and through it the blocked
# counts and the runs before: the project, install, people, phones, the
# block, the first count, the kept close.
bdh = _load("blocked_drawer_hours", HERE.parent / "2026-12-13-blocked-drawer-hours/rehearse_blocked_drawer_hours.py")
bc, bsm, bsp, bs, kr, kw, pages = bdh.bc, bdh.bsm, bdh.bsp, bdh.bs, bdh.kr, bdh.kw, bdh.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, ZORIANA_TG, TETIANA_TG, SELLER_TG = (kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.ZORIANA_TG,
                                                                  kr.TETIANA_TG, kr.SELLER_TG)
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-past-six-old-launch-1219"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = bdh.WORK = WORK
set_state, is_close, close_kept, DAY_BACK = bsp.set_state, bc.is_close, bc.close_kept, bc.DAY_BACK
EVENING, TOO_LATE = bdh.EVENING, bc.TOO_LATE
LAUNCH_AGE = 55 * 60
SESSION_ENDED = "Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті."
ORIGINAL = pages.HERE

# The 2026-12-04 driver with a launch's age and a reload. `launched` dates a
# phone's next launches `age` seconds back, as one Telegram signed then;
# `reload` reloads the page as it is, its launch kept in its address.
LAUNCH_OPS = '''  // The next launches dated `age` seconds back: one Telegram signed then.
  async launched({ phone, age }) {
    phones.get(phone).age = age;
    return age;
  },
  // The page reloaded as it is: its address, and the launch in it, kept.
  async reload({ phone }) {
    const page = phones.get(phone).page;
    await page.reload({ waitUntil: "load" });
    return new URLSearchParams(page.url().split("#")[1] ?? "").has("tgWebAppData");
  },
'''


def driver() -> Path:
    source = (ORIGINAL / "phones.mjs").read_text()
    edits = [("function initData(id, name) {", "function initData(id, name, age = 0) {"),
             ("    auth_date: String(Math.floor(Date.now() / 1000)),",
              "    auth_date: String(Math.floor(Date.now() / 1000) - age),"),
             ("tgWebAppData: initData(phone.tg, phone.name)", "tgWebAppData: initData(phone.tg, phone.name, phone.age ?? 0)"),
             ("  async quit() {", LAUNCH_OPS + "  async quit() {")]
    for old, new in edits:
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    folder = WORK / "driver"
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "phones.mjs").write_text(source)
    return folder


def plain(value: str) -> str:
    return " ".join(value.replace(chr(0xA0), " ").replace(chr(0x202F), " ").split())


def at(hour: int, minute: int) -> datetime:
    now = kyiv_now()
    return now.replace(hour=hour, minute=minute, second=0, microsecond=0)


def wait_until(log: Log, moment: datetime, why: str) -> None:
    now = kyiv_now()
    if now < moment:
        log.write(f"\n{now:%H:%M:%S} Kyiv: waiting until {moment:%H:%M} — {why}")
        time.sleep((moment - now).total_seconds())


def business_day(moment: datetime) -> str:
    return f"{(moment - timedelta(hours=6)):%Y-%m-%d}"


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    now = kyiv_now()
    if now.hour == 5 and now.minute > 20 or 6 <= now.hour < 22:
        raise SystemExit(f"{now:%H:%M} Kyiv: too late to start before 06:00")
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(kr.OVERRIDE)
    wait_until(log, at(4, 55) if now.hour < 5 else now, "to install before 05:05 and block before 06:00")
    pages.HERE = driver()
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: a blocked store's close past a real 06:00 and the evening's close after it; a launch "
              f"payload older than its hour\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} "
              f"Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake "
              "bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages "
              "(`phones.mjs` of 2026-12-04 with `launched` and `reload`, copied into the work directory; "
              f"on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, "
              "opened without a Telegram version. The server's and the phones' clocks as they are.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's first count; a sale before 06:00 -----------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; SECOND's first count, a business day back; Тетяна sells "
                  "for 1 500 in cash")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner, tetiana_api = Phone(OWNER_TG, "Власниця"), Phone(TETIANA_TG, "Тетяна")
        goods = kr.make_goods(owner, server)
        second = goods.second

        def sell(price: str) -> dict:
            variant, size = goods.size("Лоран шоколад", "L")
            return tetiana_api.ok("POST", "/api/v1/sales", {
                "store_id": second, "command_id": str(uuid.uuid4()), "payment_method": "CASH",
                "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": goods.shared,
                           "quantity": 1, "unit_price": price}]}, key=True, expect=201)

        def closes(title: str) -> str:
            return server.psql("SELECT string_agg(number || ' ' || business_day || ' ' || is_opening || ' ' || "
                               "counted || ' ' || coalesce(expected::text, '-'), ', ' ORDER BY number) FROM cash_close "
                               f"WHERE store_id = '{second}';", title=title)

        phones = Phones(log)
        for key, tg, name in (("zoriana", ZORIANA_TG, "Зоряна"), ("tetiana", TETIANA_TG, "Тетяна"),
                              ("oksana", SELLER_TG, "Оксана")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        zoriana, tetiana, oksana = hands["zoriana"], hands["tetiana"], hands["oksana"]
        kw.opened(zoriana)
        first = bc.count_drawer(zoriana, True, "500")
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        sold_before = sell("1500.00")
        sold_at = kyiv_now()
        log.write(f"\nSECOND's closes now: `{moved}`; Тетяна's sale at {sold_at:%H:%M:%S}, the drawer's day "
                  f"{business_day(sold_at)}")
        log.check("Перший підрахунок записано" in first and sold_before.get("id") and sold_at.hour < 6,
                  f"{kyiv_now():%H:%M} SECOND's first count, 500, by Зоряна, a business day back; Тетяна sells for "
                  f"1 500 in cash before 06:00")

        # --- C2: a launch payload older than its hour ------------------------------------------------
        log.write(f"\n# C2. Оксана's app opened with a launch signed {LAUNCH_AGE // 60} minutes before; used past "
                  "its hour; reloaded; a new launch")
        phones.do("launched", phone="oksana", age=LAUNCH_AGE)
        launched_at = kyiv_now() - timedelta(seconds=LAUNCH_AGE)
        oksana.calls()
        kw.opened(oksana)
        signed = kw.posts(oksana.calls())
        in_at = kyiv_now()
        log.write(f"\n{in_at:%H:%M:%S}: her app, launched as at {launched_at:%H:%M:%S}, sent {signed[:6]}")
        log.check(any(c.startswith("POST /api/v1/auth/telegram") and c.endswith(" 200") for c in signed)
                  and kw.count(oksana, role("navigation", "Розділи")) > 0,
                  f"a launch {LAUNCH_AGE // 60} minutes old signs her in: her sections shown")
        time.sleep(max(0, LAUNCH_AGE + 6 * 60 - (kyiv_now() - launched_at).total_seconds()))
        oksana.calls()
        oksana.tap(role("navigation", "Розділи"), role("button", "Каса"))
        time.sleep(3)
        reads = oksana.calls()
        age_now = (kyiv_now() - launched_at).total_seconds()
        log.write(f"\n{kyiv_now():%H:%M:%S}, the launch {age_now / 60:.1f} minutes old: «Каса» tapped; it asked "
                  f"{reads[:8]}; her page: `{plain(kw.words(oksana))[:400]}`")
        log.check(age_now > 3600 and any(c.endswith(" 200") for c in reads)
                  and not any(c.endswith(" 401") for c in reads)
                  and kw.count(oksana, role("navigation", "Розділи")) > 0,
                  "past the launch's hour her session still answers: «Каса» read, nothing refused")
        oksana.calls()
        kept_launch = phones.do("reload", phone="oksana")
        time.sleep(6)
        reloaded = kw.posts(oksana.calls())
        words = plain(kw.words(oksana))
        refusal = server.sh("docker compose logs --since 2m api | grep -iE 'init_data|sign_in|expired' | tail -4",
                            title="The API's log of that sign-in", release=False, expect=None, tail=4).stdout
        log.write(f"\nReloaded ({kyiv_now():%H:%M:%S}), the launch kept in its address: {kept_launch}; it sent "
                  f"{reloaded[:6]}; her page: `{words[:900]}`")
        log.check(kept_launch is True and any(c.startswith("POST /api/v1/auth/telegram") and c.endswith(" 401")
                                              for c in reloaded)
                  and kw.count(oksana, role("navigation", "Розділи")) == 0,
                  "reloaded with its launch past the hour: the sign-in sent again with it and refused (401); her "
                  "sections are gone")
        log.check(SESSION_ENDED in words, f"her page says «{SESSION_ENDED}»")
        phones.do("launched", phone="oksana", age=0)
        oksana.calls()
        kw.opened(oksana)
        again = kw.posts(oksana.calls())
        log.check(any(c.startswith("POST /api/v1/auth/telegram") and c.endswith(" 200") for c in again)
                  and kw.count(oksana, role("navigation", "Розділи")) > 0,
                  "a new launch from the bot signs her in again")
        log.write(f"\nThe API's lines: `{plain(refusal)[:600]}`")

        # --- C1: the block across 06:00 --------------------------------------------------------------
        wait_until(log, at(5, 44), "to count and block shortly before 06:00")
        log.write("\n# C1. Тетяна closes the drawer, 2 000, with no network; SECOND blocked across 06:00")
        kw.opened(tetiana)
        close_kept(tetiana, "2000")
        counted_at = kyiv_now()
        log.check(kr.shown_kept(tetiana, "count") and kr.keeping(tetiana, "count") and counted_at.hour < 6,
                  f"{counted_at:%H:%M:%S} kept: Тетяна's close of 2 000, «{kr.HEADINGS['count']}» on her page; the "
                  f"server holds `{closes('SECOND closes with it kept')}`")
        blocked = set_state(owner, second, "BLOCKED", "Перевірка в магазині у ТЦ")
        sent, told, kept_now = bsm.back_on(tetiana, "Тетяна", is_close, log)
        log.check(blocked.status_code == 200 and sum(1 for c in sent if is_close(c)) == 1
                  and any(c.endswith(" 403") for c in sent if is_close(c)) and kr.JOURNALS["count"] in kept_now,
                  f"SECOND blocked; her close sent once and refused (403); her phone keeps it: sent {sent}")
        wait_until(log, at(6, 2), "the server's clock past 06:00")
        active = set_state(owner, second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\n{kyiv_now():%H:%M:%S}: the owner lets SECOND trade again: {bs.answer(active)}")
        tetiana.calls()
        tetiana.open()
        done = bsm.settled(tetiana, kr.JOURNALS["count"])
        time.sleep(4)
        posted = kw.posts(tetiana.calls())
        words, told = kw.words(tetiana), kw.said(tetiana)[:6]
        made = closes("SECOND's closes after Тетяна's app")
        log.write(f"\nТетяна's app sent {posted}; it says {told}; its words `{plain(words)[:900]}`")
        log.check(active.status_code == 200 and done and sum(1 for c in posted if is_close(c)) == 1
                  and any(is_close(c) and c.endswith(" 422") for c in posted) and made.count(",") == 0,
                  f"SECOND trades again; opened there, her app sends the close once: refused (422) as too late, "
                  f"not recorded (`{made}`)")
        log.check((any(EVENING in t for t in told) or EVENING in words)
                  and not (any(TOO_LATE in t for t in told) or TOO_LATE in words),
                  f"with both clocks past 06:00 her page says «{EVENING}»")

        log.write("\n# C1, the evening. Тетяна sells for 1 000 in cash, then closes the drawer counting 3 000")
        sold_after = sell("1000.00")
        after_at = kyiv_now()
        kw.opened(tetiana)
        closed = plain(bc.count_drawer(tetiana, False, "3000"))
        made = closes("SECOND's closes after the evening's")
        today, lost = business_day(kyiv_now()), business_day(sold_at)
        sales = server.psql(
            "SELECT string_agg(total::text || ' ' || ((sold_at AT TIME ZONE 'Europe/Kyiv') - interval '6 hours')::date,"
            " ', ' ORDER BY sold_at) FROM sale "
            f"WHERE store_id = '{second}';", title="SECOND's sales: the sum, the drawer's day")
        log.write(f"\nThe new day's sale at {after_at:%H:%M:%S}; the close's words: `{closed[:700]}`; SECOND's closes: "
                  f"`{made}`; its sales: `{sales}`")
        log.check(bool(sold_after.get("id")) and "Мало бути" in closed and "3 000" in closed
                  and "Збіглося до копійки" in closed
                  and made.endswith(f"2 {today} false 3000.00 3000.00") and f" {lost} " not in f" {made} ",
                  f"the evening's close expects 3 000 — the first count's 500, the lost day's ({lost}) 1 500 and "
                  f"today's 1 000 — and is today's ({today}); the lost day has no close of its own")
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

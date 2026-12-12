"""Two managers' expenses named for a past close, each kept on a phone across
going back whole, both typed after a close that going back loses: the gaps
the «Розмін» run the same evening left (kept-change-past-close-rehearsal-
2026-12-12-report.md, «Not rehearsed»), on the same server at main's code.

Before the night, MAIN's first count (Оксана) and a close (Віра), each moved
a business day back, as that run did. After it, Оксана closes the day. Then
two managers of MAIN reach the drawer through «Гроші» › «Каса · …», «Видати
з каси», «Витрати», with no network; «Коли?» lists the closes of the last 30
days, the day's own among them:

H. **Олена's 200, «До закриття» the night's close.** The close it names is
   held; the newest close her screen showed (`after_close_id`), the day's,
   is lost.
L. **Лариса's 150, «До закриття» the day's close**, the one going back
   loses: both closes it names are lost.

A movement's refusal for an unknown close comes before its command's lookup
(`cash/service.py`, `record_movement`: `_closes_of`), saying nothing of what
was recorded, so each phone should keep its own and wait, as the «Розмін»
did (owner pack № 93's (а)). What each says is observed. (phones.mjs has no
select: «Коли?» is set through the page, as a person's choice would set it.)

The drawer's kept commands are sent again by the page itself once it is back
on the network.

The server is installed at main, used through the API (the 2026-12-07
script's goods and people), takes a night, and goes back whole to it by the
server runbook's block as printed. Nothing typed since the night is listed
at its `# here` lines: the lost close is the case.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_kept_lost_close_expense.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The «Розмін» pair of the same evening, and through it the expense and close
# pair, the correction and expense pair, the 2026-12-12 collect pair and the
# 2026-12-10 and 2026-12-07 kept-work scripts: the project, ports, phones,
# the night, going back, the drawer's count, its day moved back, «Коли?».
kcc = _load("kept_change_past_close", HERE.parent / "2026-12-12-kept-change-past-close/rehearse_kept_change_past_close.py")
kec, kce, kcp, ksc, kr, kw, pages = kcc.kec, kcc.kce, kcc.kcp, kcc.ksc, kcc.kr, kcc.kw, kcc.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, LARYSA_TG, OLENA_TG = (kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG,
                                                             kr.LARYSA_TG, kr.OLENA_TG)
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, state, running = kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-lost-close-expense-1212e"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = kcp.WORK = kce.WORK = kec.WORK = kcc.WORK = WORK
NIGHT, DAY_BACK = ksc.NIGHT, kec.DAY_BACK
assert kr.HEADINGS["movement"] == "Видачу ще не підтверджено" and kr.PATHS["movement"] == "POST /api/v1/cash/movements"


def main() -> int:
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
    log.write(f"# Rehearsal: two managers' expenses named for a past close, kept on phones across going back whole, "
              f"both typed after a close going back loses\n\nOne server at main, `{new}`; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/"
              f"{HTTPS}; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's "
              f"loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a "
              "Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed and used; two closes, each a day back; a night ------
        log.write(f"\n# Part 1. Installed at main, `{new}`, and used; MAIN's first count and a close, each moved a "
                  "business day back; a night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        kr.make_goods(owner, server)
        log.write("\nUsed through the API: three models; deliveries into «Спільний склад».")
        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("vira", kr.VIRA_TG, "Віра"),
                              ("olena", OLENA_TG, "Олена"), ("larysa", LARYSA_TG, "Лариса")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        oksana, vira, olena, larysa = hands["oksana"], hands["vira"], hands["olena"], hands["larysa"]
        kw.opened(oksana)
        first = kcp.count_drawer(oksana, True, "300")
        log.write(f"\nMAIN's closes now: `{server.psql(DAY_BACK, title='Staged: the first count moved one business day back')}`")
        kw.opened(vira)
        second = kcp.count_drawer(vira, False, "300")
        log.write(f"\nMAIN's closes now: `{server.psql(DAY_BACK, title='Staged: both moved one business day back again')}`")
        night_close = server.psql("SELECT to_char(business_day, 'DD.MM') FROM cash_close WHERE number = 2;",
                                  title="The close the night will hold: its day").strip()
        log.check("Перший підрахунок записано" in first and "Касу закрито" in second,
                  f"{kyiv_now():%H:%M} MAIN's first count by Оксана and a close by Віра, 300 each; the close's day "
                  f"now {night_close}")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        at_night = state(server, "What the night holds")
        at_night_drawer = kcc.drawer(server, "What the night holds")
        pulled = collect(log, srv, server.infra / "backups", collected_dir, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected_dir) and len(at_night_drawer) == 2
                  and not any(r.startswith("movement") for r in at_night_drawer),
                  f"the owner's computer holds {night}: two closes, no movement: {at_night_drawer}")

        # --- part 2: after the night; a close; kept --------------------------------
        log.write(f"\n# Part 2. After the night: Оксана closes the day, 300; then, kept: Олена's 200 «До закриття "
                  f"{night_close}», Лариса's 150 «До закриття» the day's")
        kw.opened(oksana)
        third = kcp.count_drawer(oksana, False, "300")
        day_close = server.psql("SELECT to_char(business_day, 'DD.MM') FROM cash_close WHERE number = 3;",
                                title="The day's close: its day").strip()
        kw.opened(olena)
        held = kcc.past_expense(olena, "200", "фарба для вітрини", f"До закриття {night_close}")
        kw.opened(larysa)
        lost = kcc.past_expense(larysa, "150", "лампочки в примірочну", f"До закриття {day_close}")
        log.write(f"\nОлена's «Коли?» offered and chose: {held}\n\nЛариса's: {lost}")
        log.check("Касу закрито" in third and day_close != night_close
                  and held[-1] == f"→ До закриття {night_close}" and lost[-1] == f"→ До закриття {day_close}",
                  f"Оксана's close of the day ({day_close}) recorded; Олена's «Коли?» is «До закриття {night_close}», "
                  f"Лариса's «До закриття {day_close}»")
        log.check(kr.keeping(olena, "movement") and kr.shown_kept(olena, "movement")
                  and kr.keeping(larysa, "movement") and kr.shown_kept(larysa, "movement"),
                  f"{kyiv_now():%H:%M:%S} kept: «Видачу ще не підтверджено» on both pages: "
                  f"{[('Олена', kr.keeps(olena)), ('Лариса', kr.keeps(larysa))]}")
        log.write(f"\nОлена's page: `{kw.words(olena)[:700]}`\n\nЛариса's page: `{kw.words(larysa)[:700]}`")
        now = kcc.drawer(server, "What the server holds of the drawer")
        log.check(len(now) == 3 and not any(r.startswith("movement") for r in now),
                  f"the server holds three closes and neither movement: {now}")

        # --- part 3: going back whole --------------------------------------------
        log.write(f"\n# Part 3. Going back whole on the same server to the night {night}, at main's code, the block "
                  "as printed")
        shutil.copy(ksc.open_night(log, owner_pc, collected_dir, night), server.infra / "backups/birka.dump")
        server.sh(ksc.going_back_whole(srv, new), title="Going back whole, the block (nothing listed at its `# here` "
                                                        "lines: the lost close is the case)", timeout=2400, tail=12)
        log.check(running(server)[0] == new and state(server, "What the server holds restored") == at_night
                  and kcc.drawer(server, "Restored") == at_night_drawer,
                  f"the API runs `{new}`; the night's state: two closes, no movement; the day's close gone")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- the two cases -----------------------------------------------------------
        for case, hand, name, what in (("H", olena, "Олена", f"her 200 «До закриття {night_close}», a close the "
                                                              "night holds"),
                                       ("L", larysa, "Лариса", f"her 150 «До закриття {day_close}», the close "
                                                               "going back lost")):
            log.write(f"\n# Case {case}. {name}'s page back on the network: {what}")
            sent, told, kept_now = kr.back_on(hand, name, "movement", log)
            log.write(f"\n{name}'s page: `{kw.words(hand)[:900]}`")
            log.check(sum(1 for c in sent if c.startswith("POST") and "/cash/movements" in c) >= 1
                      and any(c.endswith(" 404") for c in sent)
                      and kcc.drawer(server, f"After {name}'s page") == at_night_drawer,
                      f"her expense sent and refused (404, a close it names unknown): nothing recorded; sent {sent}")
            log.check("cash-pending" in kept_now and kr.shown_kept(hand, "movement", timeout=5000),
                      f"her phone keeps it and waits, «Видачу ще не підтверджено», as owner pack № 93's (а) says; "
                      f"it says {told[:3]}")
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

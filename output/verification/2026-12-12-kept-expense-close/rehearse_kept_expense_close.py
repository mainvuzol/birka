"""An expense and a day's close, each kept on a phone after a close the
night does not hold, across going back whole: the pair the run earlier the
same day left (kept-correction-expense-rehearsal-2026-12-12-report.md, «Not
rehearsed»), on the same server at main's code.

MAIN's first count is made before the night; its second close after it. So
going back whole loses the second close, which both kept operations name as
the newest close their screens showed (`after_close_id`).

E. **An expense.** Ніна, a seller of MAIN, takes 150 out of the drawer for
   «Витрати», «Пакети», after the second close, and presses «Видати» with no
   network: kept. Back on the network after going back, the server cannot
   find the close it names. It refuses before it looks the command up
   (`_closes_of`, 404 «Unknown close»), so the refusal does not say nothing
   was recorded. Read from the code, the phone should keep it and wait in
   MAIN: owner pack № 93's (а), «зараз так», for what came after the night.
C. **A day's close, not the first.** Оксана counts the drawer the next day,
   300, and presses «Так, закрити» with no network: kept. Back on the
   network, the server finds the close before hers is not the one her screen
   showed. It refuses after the lookup (`CLOSED_BY_ANOTHER`, `recorded:
   false`), so the phone should let it go, and she should be able to count
   and close again.

The two closes are moved one business day back each, right after they are
made (`business_day` and `closed_at`, the one thing staged, printed), so
that the next can be made the same day: the 2026-12-10 drawer scripts' way.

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

Usage: rehearse_kept_expense_close.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The correction and expense pair of the same day, and through it the
# 2026-12-12 collect pair and the 2026-12-10 and 2026-12-07 kept-work
# scripts: the project, ports, phones, the night, going back, the expense.
kce = _load("kept_correction_expense", HERE.parent / "2026-12-12-kept-correction-expense/rehearse_kept_correction_expense.py")
kcp, ksc, kr, kw, pages = kce.kcp, kce.ksc, kce.kr, kce.kw, kce.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, NINA_TG, LARYSA_TG = (kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG,
                                                             kr.NINA_TG, kr.LARYSA_TG)
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, state, running = kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-expense-close-1212c"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = kcp.WORK = kce.WORK = WORK
NIGHT = ksc.NIGHT
NOTE = kce.NOTE
assert kr.HEADINGS["movement"] == "Видачу ще не підтверджено" and kr.PATHS["count"] == "POST /api/v1/cash/closes"

DAY_BACK = ("SET session_replication_role = replica;\n"
            "UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';\n"
            "SELECT number || ' ' || business_day || ' ' || is_opening || ' ' || counted FROM cash_close ORDER BY number;")


def close_kept(hand: Hand, counted: str) -> None:
    """«Каса», «Закрити касу», the sum, «Закрити касу», «Так, закрити» pressed
    with no network (the 2026-12-07 first count's steps)."""
    hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
    hand.tap(role("button", "Закрити касу"))
    hand.type_in(counted, label("Скільки готівки в касі зараз"))
    hand.tap(role("button", "Закрити касу"))
    asked = role("dialog", starts("Закрити касу: у касі"))
    hand.settled(asked)
    hand.offline(on=True)
    hand.tap(asked, role("button", "Так, закрити"))


def tabs(hand: Hand) -> list[str]:
    """«Розділи»'s tabs, each with «(недоступно)» when it is disabled."""
    return hand.phones.do("eval", phone=hand.phone, js=(
        "[...document.querySelectorAll('nav[aria-label=\"Розділи\"] button')]"
        ".map(b => b.textContent.trim() + (b.disabled ? ' (недоступно)' : ''))"))


def drawer(server: Server, title: str) -> dict[str, int]:
    rows = server.psql("SELECT 'movements', count(*) FROM cash_movement\n"
                       "UNION ALL SELECT 'closes', count(*) FROM cash_close;", title=title).splitlines()
    return {r.split("|")[0]: int(r.split("|")[1]) for r in rows if r}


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
    log.write(f"# Rehearsal: an expense and a day's close, each kept after a close the night does not hold, across "
              f"going back whole\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. "
              f"Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot "
              "token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its "
              "own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed and used; the first count; a night ----------------
        log.write(f"\n# Part 1. Installed at main, `{new}`, and used; MAIN's first count, a day back; a night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        log.write("\nUsed through the API: three models; deliveries into «Спільний склад».")
        phones = Phones(log)
        for key, tg, name in (("vira", kr.VIRA_TG, "Віра"), ("nina", NINA_TG, "Ніна"),
                              ("oksana", SELLER_TG, "Оксана")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        vira, nina, oksana = hands["vira"], hands["nina"], hands["oksana"]
        first = kcp.count_drawer(oksana, True, "300")
        log.check("Перший підрахунок записано" in first, f"{kyiv_now():%H:%M} MAIN's first count: 300, by Оксана")
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        log.write(f"\nMAIN's closes now: `{moved}`")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        at_night = state(server, "What the night holds")
        at_night_drawer = drawer(server, "What the night holds: the drawer")
        pulled = collect(log, srv, server.infra / "backups", collected_dir, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected_dir)
                  and at_night_drawer == {"movements": 0, "closes": 1},
                  f"the owner's computer holds {night}: MAIN's first count, no movement of the drawer")

        # --- part 2: after the night; the second close; kept ---------------------
        log.write("\n# Part 2. After the night: Віра closes MAIN, 300; a day back; kept on the phones, never sent: "
                  "Ніна's 150 for «Витрати», Оксана's close, 300")
        second = kcp.count_drawer(vira, False, "300")
        moved = server.psql(DAY_BACK, title="Staged: both closes moved one business day back again")
        log.write(f"\nMAIN's closes now: `{moved}`")
        log.check("Касу закрито" in second and drawer(server, "The drawer after the second close")
                  == {"movements": 0, "closes": 2},
                  f"{kyiv_now():%H:%M} MAIN's second close: 300, by Віра; the server holds two closes")
        kce.expense(nina, "150", NOTE)
        # Her page had stayed on «Каса» since the first count and does not read
        # it again by itself: she opens the app again, as the next day
        # (the second run; second-run.md).
        kw.opened(oksana)
        close_kept(oksana, "300")
        log.check(kr.keeping(nina, "movement") and kr.shown_kept(nina, "movement")
                  and kr.keeping(oksana, "count") and kr.shown_kept(oksana, "count"),
                  f"{kyiv_now():%H:%M:%S} kept: «Видачу ще не підтверджено» and «Підрахунок ще не підтверджено» on "
                  f"the pages: {[('Ніна', kr.keeps(nina)), ('Оксана', kr.keeps(oksana))]}")
        log.check(drawer(server, "What the server holds of the drawer") == {"movements": 0, "closes": 2},
                  "the server holds neither: two closes, no movement")

        # --- part 3: going back whole --------------------------------------------
        log.write(f"\n# Part 3. Going back whole on the same server to the night {night}, at main's code, the block "
                  "as printed")
        shutil.copy(ksc.open_night(log, owner_pc, collected_dir, night), server.infra / "backups/birka.dump")
        server.sh(ksc.going_back_whole(srv, new), title="Going back whole, the block (nothing listed at its `# here` "
                                                        "lines: the lost close is the case)", timeout=2400, tail=12)
        restored = state(server, "What the server holds restored")
        log.check(running(server)[0] == new and restored == at_night
                  and drawer(server, "Restored: the drawer") == at_night_drawer,
                  f"the API runs `{new}`; the night's state: the first count alone, no movement")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- case E: the expense ---------------------------------------------------
        log.write("\n# Case E. Ніна's page back on the network")
        sent, told, kept_now = kr.back_on(nina, "Ніна", "movement", log)
        words_e = kw.words(nina)
        log.write(f"\nНіна's page: `{words_e[:900]}`")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/cash/movements" in c) == 1
                  and any(c.endswith(" 404") for c in sent)
                  and drawer(server, "The drawer after Ніна's page")["movements"] == 0,
                  f"her expense sent once and refused (404, the close it names unknown): nothing recorded; sent {sent}")
        log.check("cash-pending" in kept_now and kr.shown_kept(nina, "movement", timeout=5000),
                  "her phone keeps it and waits in MAIN, as owner pack № 93's (а) says now: «Видачу ще не "
                  "підтверджено»")
        checks = kr.pressed(nina, "movement", 3)
        log.write(f"\n«{kr.CHECKS['movement']}» pressed three times, as its words ask: {checks}")
        log.check(len(checks) == 3 and all(any("/cash/movements" in c for c in sent_) for sent_, _ in checks)
                  and "Зверніться до менеджера" in checks[-1][1] and "cash-pending" in kr.keeps(nina),
                  "each check asks again and is refused; from the third, «Зверніться до менеджера»; still kept")
        # Its sections are held while it waits (the third run tapped «Продаж»
        # and found it disabled; third-run.md): read, not tapped.
        held = tabs(nina)
        log.write(f"\nНіна's sections while it waits: {held}\n\nНіна's page: `{kw.words(nina)[:900]}`")
        # The fourth run expected every section but «Каса» unavailable; «Ще»
        # was not (fourth-run.md).
        log.check(held == ["Продаж (недоступно)", "Замовлення (недоступно)", "Каса", "Ще"],
                  f"while it waits, «Продаж» and «Замовлення» of MAIN are unavailable on her phone: {held}")

        # --- case C: the close -----------------------------------------------------
        log.write("\n# Case C. Оксана's page back on the network")
        sent, told, kept_now = kr.back_on(oksana, "Оксана", "count", log)
        words_c = kw.words(oksana)
        log.write(f"\nОксана's page: `{words_c[:900]}`")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/cash/closes" in c) == 1
                  and drawer(server, "The drawer after Оксана's page")["closes"] == 1,
                  f"her close sent once and refused: nothing recorded, the night's first count alone; sent {sent}")
        log.check(not kept_now and "Ваш підрахунок не записано" in words_c,
                  f"her phone lets it go, «… Ваш підрахунок не записано.»; it keeps nothing; it says {told[:3]}")
        again = kcp.count_drawer(oksana, False, "300")
        closes = server.psql("SELECT number || ' ' || business_day || ' ' || counted || ' ' || expected FROM cash_close "
                             "ORDER BY number;", title="MAIN's closes after she closes again")
        log.write(f"\nОксана closes again: `{again[:400]}`\n\nMAIN's closes: `{closes}`")
        log.check("Касу закрито" in again and drawer(server, "The drawer after her close")["closes"] == 2,
                  "she counts again and closes: recorded once, 300, the night's first count before it")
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

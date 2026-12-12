"""«Розмін» and a manager's expense on a past close, each kept on a phone
across going back whole: the gaps the expense and close run the same day left
(kept-expense-close-rehearsal-2026-12-12-report.md, «Not rehearsed»), on the
same server at main's code.

Before the night, MAIN's first count (Оксана) and a close (Віра), each moved
a business day back, as that run did. After it, two managers of MAIN reach
the drawer through «Гроші» › «Каса · …» (a manager's bar has no «Каса»), with
no network:

P. **Олена's 200 for «Витрати», «Коли?» set to «До закриття» the night's
   close.** Typed before the next close: the newest close her screen showed
   (`after_close_id`) and the one it names (`for_close_id`) are both the
   night's. It should be recorded once, against that close. (phones.mjs has
   no select: «Коли?» is set through the page, as a person's choice would
   set it.)
R. **Лариса's «Розмін» of 500, «Внести в касу».** Typed after Оксана's close
   of the day, which going back loses. The movement's refusal for an unknown
   close comes before its command's lookup (`cash/service.py`,
   `record_movement`: `_closes_of`), as the expense's did, so the phone
   should keep it and wait, as owner pack № 93's (а) says now. What it holds
   while it waits is read, not assumed.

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

Usage: rehearse_kept_change_past_close.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import json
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


# The expense and close pair of the same day, and through it the correction
# and expense pair, the 2026-12-12 collect pair and the 2026-12-10 and
# 2026-12-07 kept-work scripts: the project, ports, phones, the night, going
# back, the drawer's count and its day moved back.
kec = _load("kept_expense_close", HERE.parent / "2026-12-12-kept-expense-close/rehearse_kept_expense_close.py")
kce, kcp, ksc, kr, kw, pages = kec.kce, kec.kcp, kec.ksc, kec.kr, kec.kw, kec.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, LARYSA_TG, OLENA_TG = (kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG,
                                                             kr.LARYSA_TG, kr.OLENA_TG)
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, state, running = kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-change-past-close-1212d"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = kcp.WORK = kce.WORK = kec.WORK = WORK
NIGHT, DAY_BACK = ksc.NIGHT, kec.DAY_BACK
NOTE = "фарба для вітрини"
assert kr.HEADINGS["movement"] == "Видачу ще не підтверджено" and kr.PATHS["movement"] == "POST /api/v1/cash/movements"

# Cash put in as a kind of the 2026-12-07 script: the drawer's journal
# (cash/Kept.tsx: «Внесення ще не підтверджено», «Перевірити внесення»).
kr.HEADINGS["change"] = "Внесення ще не підтверджено"
kr.CHECKS["change"] = "Перевірити внесення"
kr.JOURNALS["change"] = "cash-pending"
kr.PATHS["change"] = "POST /api/v1/cash/movements"


def to_drawer(hand: Hand) -> None:
    """«Гроші» › «Каса · …»: a manager's way to the drawer."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("button", starts("Каса · ")))
    hand.see(role("button", "Видати з каси"))


def when(hand: Hand, option: str) -> list[str]:
    """«Коли?» set to `option` through the page, as choosing it would (React's
    own setter, then its change); what it offers and what it shows after."""
    return hand.phones.do("eval", phone=hand.phone, js=(
        "(() => { const sel = [...document.querySelectorAll('select')]"
        ".find(s => (s.closest('label')?.textContent ?? '').includes('Коли?'));"
        " if (!sel) return ['(no «Коли?»)'];"
        f" const opt = [...sel.options].find(o => o.textContent.trim() === {json.dumps(option)});"
        " const offered = [...sel.options].map(o => o.textContent.trim());"
        " if (!opt) return offered.concat(['(not offered)']);"
        " Object.getOwnPropertyDescriptor(HTMLSelectElement.prototype, 'value').set.call(sel, opt.value);"
        " sel.dispatchEvent(new Event('change', { bubbles: true }));"
        " return offered.concat(['→ ' + sel.selectedOptions[0].textContent.trim()]); })()"))


def past_expense(hand: Hand, amount: str, note: str, option: str) -> list[str]:
    """«Видати з каси», «Витрати», the sum on the keys, «На що», «Коли?»;
    «Видати …» pressed with no network."""
    to_drawer(hand)
    hand.tap(role("button", "Видати з каси"))
    out = kw.sheet(hand, "Видати з каси")
    kw.pause()
    hand.tap(out, role("group", "Кому чи на що"), role("button", "Витрати"))
    for key in amount:
        hand.tap(out, css(".keypad"), role("button", key))
    hand.type_in(note, out, label(starts("На що")))
    chosen = when(hand, option)
    hand.offline(on=True)
    hand.tap(out, role("button", starts(f"Видати {amount}")))
    return chosen


def change_in(hand: Hand, amount: str) -> None:
    """«Внести в касу», the sum on the keys, «Внести …» pressed with no
    network."""
    to_drawer(hand)
    hand.tap(role("button", "Внести в касу"))
    put = kw.sheet(hand, "Внести в касу")
    kw.pause()
    for key in amount:
        hand.tap(put, css(".keypad"), role("button", key))
    hand.offline(on=True)
    hand.tap(put, role("button", starts(f"Внести {amount}")))


def drawer(server: Server, title: str) -> list[str]:
    """The drawer's closes, then its movements with the close each names."""
    closes = server.psql("SELECT 'close ' || number || ' ' || to_char(business_day, 'DD.MM') || ' ' || is_opening "
                         "FROM cash_close ORDER BY number;", title=f"{title}: closes").splitlines()
    moved = server.psql("SELECT 'movement ' || m.kind || ' ' || m.amount || ' for ' || coalesce(c.number::text, '-') "
                        "|| ' moved ' || m.moved_to_close FROM cash_movement m "
                        "LEFT JOIN cash_close c ON c.id = m.for_close_id ORDER BY m.amount;",
                        title=f"{title}: movements").splitlines()
    return [r for r in closes + moved if r]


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
    log.write(f"# Rehearsal: «Розмін» and a manager's expense on a past close, kept on phones across going back "
              f"whole\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way "
              "out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on "
              f"127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, opened "
              "without a Telegram version.")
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
        at_night_drawer = drawer(server, "What the night holds")
        pulled = collect(log, srv, server.infra / "backups", collected_dir, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected_dir) and len(at_night_drawer) == 2
                  and not any(r.startswith("movement") for r in at_night_drawer),
                  f"the owner's computer holds {night}: two closes, no movement: {at_night_drawer}")

        # --- part 2: after the night; kept -----------------------------------------
        log.write(f"\n# Part 2. After the night: Олена's 200 «До закриття {night_close}», kept; Оксана closes the "
                  "day, 300; Лариса's «Розмін» of 500, kept")
        kw.opened(olena)
        chosen = past_expense(olena, "200", NOTE, f"До закриття {night_close}")
        log.write(f"\nОлена's «Коли?» offered and chose: {chosen}")
        kw.opened(oksana)
        third = kcp.count_drawer(oksana, False, "300")
        kw.opened(larysa)
        change_in(larysa, "500")
        log.check(chosen[-1] == f"→ До закриття {night_close}" and "Касу закрито" in third,
                  f"Олена's «Коли?» is «До закриття {night_close}»; Оксана's close of the day recorded")
        log.check(kr.keeping(olena, "movement") and kr.shown_kept(olena, "movement")
                  and kr.keeping(larysa, "change") and kr.shown_kept(larysa, "change"),
                  f"{kyiv_now():%H:%M:%S} kept: «Видачу ще не підтверджено» and «Внесення ще не підтверджено» on the "
                  f"pages: {[('Олена', kr.keeps(olena)), ('Лариса', kr.keeps(larysa))]}")
        log.write(f"\nОлена's page: `{kw.words(olena)[:700]}`\n\nЛариса's page: `{kw.words(larysa)[:700]}`")
        now = drawer(server, "What the server holds of the drawer")
        log.check(len(now) == 3 and not any(r.startswith("movement") for r in now),
                  f"the server holds three closes and neither movement: {now}")

        # --- part 3: going back whole --------------------------------------------
        log.write(f"\n# Part 3. Going back whole on the same server to the night {night}, at main's code, the block "
                  "as printed")
        shutil.copy(ksc.open_night(log, owner_pc, collected_dir, night), server.infra / "backups/birka.dump")
        server.sh(ksc.going_back_whole(srv, new), title="Going back whole, the block (nothing listed at its `# here` "
                                                        "lines: the lost close is the case)", timeout=2400, tail=12)
        log.check(running(server)[0] == new and state(server, "What the server holds restored") == at_night
                  and drawer(server, "Restored") == at_night_drawer,
                  f"the API runs `{new}`; the night's state: two closes, no movement; Оксана's close of the day gone")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- case R: «Розмін» ------------------------------------------------------
        log.write("\n# Case R. Лариса's page back on the network: her «Розмін», typed after the close going back lost")
        sent, told, kept_now = kr.back_on(larysa, "Лариса", "change", log)
        words_r = kw.words(larysa)
        log.write(f"\nЛариса's page: `{words_r[:900]}`")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/cash/movements" in c) >= 1
                  and any(c.endswith(" 404") for c in sent)
                  and drawer(server, "After Лариса's page") == at_night_drawer,
                  f"her «Розмін» sent and refused (404, the close it names unknown): nothing recorded; sent {sent}")
        log.check("cash-pending" in kept_now and kr.shown_kept(larysa, "change", timeout=5000),
                  f"her phone keeps it and waits, «Внесення ще не підтверджено», as owner pack № 93's (а) says; it "
                  f"says {told[:3]}")
        checks = kr.pressed(larysa, "change", 3)
        log.write(f"\n«{kr.CHECKS['change']}» pressed three times, as its words ask: {checks}")
        log.check(len(checks) == 3 and all(any("/cash/movements" in c for c in sent_) for sent_, _ in checks)
                  and "Зверніться до менеджера" in checks[-1][1] and "cash-pending" in kr.keeps(larysa),
                  "each check asks again and is refused; by the third, «Зверніться до менеджера»; still kept")
        # What it holds while it waits is read, not assumed.
        log.write(f"\nЛариса's sections while it waits: {kec.tabs(larysa)}\n\nЛариса's page: "
                  f"`{kw.words(larysa)[:900]}`")

        # --- case P: the past close ------------------------------------------------
        log.write(f"\n# Case P. Олена's page back on the network: her 200 «До закриття {night_close}»")
        sent, told, kept_now = kr.back_on(olena, "Олена", "movement", log)
        words_p = kw.words(olena)
        after = drawer(server, "After Олена's page")
        log.write(f"\nОлена's page: `{words_p[:900]}`\n\nThe drawer: {after}")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/cash/movements" in c) == 1
                  and after == at_night_drawer + ["movement EXPENSES 200.00 for 2 moved false"] and not kept_now,
                  f"her expense sent once and recorded once: «Витрати», 200, against the night's close; her phone "
                  "keeps nothing")
        log.check(f"Видачу записано один раз: Витрати, 200,00 грн — до закриття {night_close}" in words_p,
                  f"it says «Видачу записано один раз: Витрати, 200,00 грн — до закриття {night_close}.»")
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

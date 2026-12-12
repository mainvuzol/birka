"""A stock correction and an expense, kept on phones across going back whole:
the pair the run of 2026-12-07 left (kept-work-rest-rehearsal-2026-12-07-
report.md, «Not rehearsed»), on the same server at main's code:

P. **A correction on a model made since the backup.** After the night the
   owner makes «Бернар сірий» and receives three of size 50 into
   «Спільний склад». Лариса, a manager of MAIN, corrects it — one «Втрачено»
   — and presses «Записати» with no network: kept. Going back whole loses
   the model with the day. Back on the network, the correction should be
   sent once and refused, recording nothing (the adjustment's refusals after
   its command's lookup say `recorded: false`, `nothing_recorded`), and her
   phone should let it go with «Коригування не записано…» rather than wait
   in the store as a kept order step does (owner pack № 93).
Q. **An expense.** Ніна, a seller of MAIN, takes 150 out of the drawer for
   «Витрати», «Пакети», and presses «Видати» with no network: kept. The
   drawer's first count is before the night, so the night holds the close
   the expense was typed after. Back on the network, it should be sent once
   and recorded once, with its note and her name.

The server is installed at main, used through the API (the 2026-12-07
script's goods and people), takes a night, and goes back whole to it by the
server runbook's block as printed. Nothing typed since the night is listed
at its `# here` lines: the lost model is the case.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_kept_correction_expense.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The 2026-12-12 collect pair, and through it the 2026-12-10 and 2026-12-07
# kept-work scripts: the project, ports, phones, the night and going back.
kcp = _load("kept_collect_paid", HERE.parent / "2026-12-12-kept-collect-paid/rehearse_kept_collect_paid.py")
ksc, kr, kw, pages = kcp.ksc, kcp.kr, kcp.kw, kcp.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, NINA_TG, LARYSA_TG = (kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG,
                                                             kr.NINA_TG, kr.LARYSA_TG)
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, state, running = kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-correction-expense-1212"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = kcp.WORK = WORK
NIGHT, SHARED, BERNARD = ksc.NIGHT, kr.SHARED, kr.BERNARD
NOTE = "Пакети"

# An expense as a kind of the 2026-12-07 script: the drawer's kept commands
# are in its `cash-pending` journal (cash/Kept.tsx: «Видачу ще не
# підтверджено», «Перевірити видачу»).
kr.HEADINGS["movement"] = "Видачу ще не підтверджено"
kr.CHECKS["movement"] = "Перевірити видачу"
kr.JOURNALS["movement"] = "cash-pending"
kr.PATHS["movement"] = "POST /api/v1/cash/movements"


def expense(hand: Hand, amount: str, note: str) -> None:
    """«Каса» › «Видати з каси», «Витрати», the sum on the keys, «На що»,
    «Видати …» pressed with no network."""
    hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
    hand.tap(role("button", "Видати з каси"))
    out = kw.sheet(hand, "Видати з каси")
    kw.pause()
    hand.tap(out, role("group", "Кому чи на що"), role("button", "Витрати"))
    for key in amount:
        hand.tap(out, css(".keypad"), role("button", key))
    hand.type_in(note, out, label(starts("На що")))
    hand.offline(on=True)
    hand.tap(out, role("button", starts(f"Видати {amount}")))


def counts(server: Server, title: str) -> dict[str, int]:
    rows = server.psql("SELECT 'movements', count(*) FROM cash_movement\n"
                       "UNION ALL SELECT 'bernard', count(*) FROM canonical_concept WHERE name LIKE 'Бернар%';", title=title).splitlines()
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
    log.write(f"# Rehearsal: a stock correction on a model made since the backup, and an expense, kept on phones "
              f"across going back whole\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. "
              f"Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot "
              "token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its "
              "own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed and used; a night ------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`, and used; MAIN's first count; a night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        log.write(f"\nUsed through the API: three models; deliveries into «{SHARED}».")
        phones = Phones(log)
        for key, tg, name in (("larysa", LARYSA_TG, "Лариса"), ("nina", NINA_TG, "Ніна"),
                              ("oksana", SELLER_TG, "Оксана")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        larysa, nina, oksana = hands["larysa"], hands["nina"], hands["oksana"]
        first = kcp.count_drawer(oksana, True, "300")
        log.check("Перший підрахунок записано" in first, f"{kyiv_now():%H:%M} MAIN's first count: 300, by Оксана")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        at_night = state(server, "What the night holds")
        at_night_more = counts(server, "What the night holds: the drawer's movements, «Бернар»")
        pulled = collect(log, srv, server.infra / "backups", collected_dir, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected_dir) and at_night["closes"] == 1
                  and at_night_more == {"movements": 0, "bernard": 0},
                  f"the owner's computer holds {night}: MAIN's first count; no movement of the drawer; no «Бернар»")

        # --- part 2: after the night; kept ------------------------------------------
        log.write("\n# Part 2. After the night: the owner makes «Бернар сірий» and receives three of 50; kept on the "
                  "phones, never sent: Лариса's correction of it, one «Втрачено»; Ніна's 150 for «Витрати»")
        goods.model("Бернар", "сірий", "NUMERIC_EU", ["48", "50"])
        goods.receive("Бернар сірий", "50", 3)
        made = counts(server, "What the server holds after the owner's model")
        kr.correct(larysa, "Бернар", BERNARD, "50", SHARED, 1, offline=True)
        expense(nina, "150", NOTE)
        log.check(made["bernard"] == 1 and goods.held("Бернар сірий", "50") == 3
                  and kr.keeping(larysa, "adjustment") and kr.shown_kept(larysa, "adjustment")
                  and kr.keeping(nina, "movement") and kr.shown_kept(nina, "movement"),
                  f"{kyiv_now():%H:%M:%S} «Бернар сірий» 50 holds 3 on the server; kept: «Коригування ще не "
                  f"підтверджено» and «Видачу ще не підтверджено» on the pages: "
                  f"{[('Лариса', kr.keeps(larysa)), ('Ніна', kr.keeps(nina))]}")
        log.check(state(server, "What the server holds") == kr.more(at_night, receipts=1)
                  and counts(server, "The drawer's movements now")["movements"] == 0,
                  "the server holds neither: one delivery more than the night, no movement of the drawer")

        # --- part 3: going back whole --------------------------------------------
        log.write(f"\n# Part 3. Going back whole on the same server to the night {night}, at main's code, the block "
                  "as printed")
        shutil.copy(ksc.open_night(log, owner_pc, collected_dir, night), server.infra / "backups/birka.dump")
        server.sh(ksc.going_back_whole(srv, new), title="Going back whole, the block (nothing listed at its `# here` "
                                                        "lines: the lost model is the case)", timeout=2400, tail=12)
        restored = state(server, "What the server holds restored")
        log.check(running(server)[0] == new and restored == at_night
                  and counts(server, "Restored: the drawer's movements, «Бернар»") == at_night_more,
                  f"the API runs `{new}`; the night's state: no «Бернар», no movement")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- case P: the correction ------------------------------------------------
        log.write("\n# Case P. Лариса's page back on the network")
        sent, told, kept_now = kr.back_on(larysa, "Лариса", "adjustment", log)
        words_p = kw.words(larysa)
        after_p = state(server, "What the server holds after Лариса's page")
        log.write(f"\nЛариса's page: `{words_p[:700]}`")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/inventory/adjustments" in c) == 1
                  and after_p == at_night and counts(server, "«Бернар» after")["bernard"] == 0,
                  "her correction sent once and refused: the server records nothing, as the night left it")
        log.check(not kept_now and "Коригування не записано" in words_p,
                  "her phone lets it go: «Коригування не записано…»; it keeps nothing")

        # --- case Q: the expense ---------------------------------------------------
        log.write("\n# Case Q. Ніна's page back on the network")
        sent, told, kept_now = kr.back_on(nina, "Ніна", "movement", log)
        moved = owner.get(f"/api/v1/cash/movements?store_id={goods.main}")["items"]
        seen = [(m["kind"], m["direction"], m["amount"], m["note"], m["by"]) for m in moved]
        log.write(f"\nMAIN's movements, as the owner reads them: {seen}")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/cash/movements" in c) == 1 and not kept_now
                  and seen == [("EXPENSES", "OUT", "150.00", NOTE, "Ніна")]
                  and counts(server, "The drawer's movements after")["movements"] == 1,
                  f"her expense sent once and recorded once: 150 out for «Витрати», «{NOTE}», by Ніна; her phone "
                  "keeps nothing")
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

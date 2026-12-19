"""Going back by the code alone across `0040` (the stocktake) with a
stocktake under way: two sentences of the server runbook's «Going back», 1,
read from the code and never rehearsed (the update rehearsal of 2026-12-03
went back across it through the API alone, without Telegram or a phone;
the bot-during-update rehearsal of 2026-12-19, «Not rehearsed»: «going back
by the code alone to a release from before 2026-10-11, which has no
stocktake messages»), the 2026-12-19 pick «Back across 0040»:

S1. **«A finished stocktake's message not yet sent waits until the server is
    upgraded again.»** A stocktake finished on main while Telegram does not
    answer (staging: the stand-in stopped); the server goes back by the code
    alone to main of 2026-10-10 (`50dbac4d`, schema `0038`), and Telegram
    answers again; then forward again by «A new version», with the line for
    a release before 2026-12-14. Whether the old code leaves the message,
    and whether main sends it once after.
S2. **«A count recorded whose answer was lost, resent to the old server, is
    refused and stays kept until the server is upgraded again.»** Лариса's
    count, in a stocktake begun on her phone, recorded and its answer lost;
    her page left open across going back, back on the network on the old
    code; then the app opened again from the bot after the upgrade.

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), every other network internal; test secrets, the
tests' fake bot token. Telegram is the stand-in of 2026-12-07 on the compose
network (`api.telegram.org`, the rehearsal's own authority). The phones:
headless Chromium pages, a Pixel 7's screen in Kyiv's time. Going back skips
the releases between: `50dbac4d` is the newest main before `0040`, as on
2026-12-03.

Usage: rehearse_back_across_0040.py <evidence dir>   (Python 3.10+, httpx, node)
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


# The bot-during-update rehearsal of the same day: the stand-in Telegram, the
# overrides of both networks, the update block and the line before its
# migration; through it the install, the API's client and the pages.
bdu = _load("bot_during_update", HERE.parent / "2026-12-19-bot-during-update/rehearse_bot_during_update.py")
pbg = _load("phones_before_going_back", HERE.parent / "2026-12-19-phones-before-going-back/"
            "rehearse_phones_before_going_back.py")
ond, rcm, ne, kr = bdu.ond, bdu.rcm, bdu.ne, bdu.kr
kw, pages, gbp, bsm = ne.kw, ne.pages, kr.gbp, ne.bsm
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = rcm.Log, rcm.Server, rcm.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG = rcm.REPO, rcm.DOCKER_BIN, rcm.OWNER_TG
READY, running, kyiv_now = rcm.READY, rcm.running, rcm.kyiv_now
LARYSA_TG, OLENA_TG = kr.LARYSA_TG, kr.OLENA_TG
BEIGE = kr.BEIGE
OLD = "50dbac4d"                       # main on 2026-10-10 (#84), schema 0038, as on 2026-12-03
OLD_HEAD, NEW_HEAD = "0038_customer_erasure", "0041_first_days_mark"
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-back-across-0040-1219"
for module in (bdu, pbg, ond, rcm, ne, pages, gbp, kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, bsm, ne.bc.bos, ne.bc,
               ne.kn, ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
# The stand-in's folder, and the overrides that name it, here.
bdu.TG = WORK / "telegram"
OLD_OVERRIDE, MAIN_OVERRIDE = (o.replace(str(kr.HOME / ".cache/birka-runtime/rehearsal-bot-during-update-1219"),
                                         str(WORK)) for o in (bdu.OLD_OVERRIDE, bdu.MAIN_OVERRIDE))
assert str(WORK / "telegram") in OLD_OVERRIDE and str(WORK / "telegram") in MAIN_OVERRIDE
TELEGRAM_UP, TELEGRAM_DOWN, COUNTED = bdu.TELEGRAM_UP, bdu.TELEGRAM_DOWN, bdu.COUNTED
JOURNAL = "stocktake-count-pending"
STATE = ("SELECT 'stocktakes', count(*) FROM stocktake\n"
         "UNION ALL SELECT 'open', count(*) FROM stocktake WHERE finished_at IS NULL\n"
         "UNION ALL SELECT 'counts', count(*) FROM stocktake_count\n"
         "UNION ALL SELECT 'messages', count(*) FROM stocktake_message;")
MESSAGE = ("SELECT m.status, m.attempts, m.sent_at IS NOT NULL, u.telegram_user_id\n"
           "FROM stocktake_message m JOIN app_user u ON u.id = m.user_id;")


def state(server: Server, title: str) -> dict[str, int]:
    rows = server.psql("\\set ON_ERROR_STOP on\n" + STATE, title=title).splitlines()
    return {r.split("|")[0]: int(r.split("|")[1]) for r in rows if r}


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    bdu.telegram_files()
    override = WORK / "override.yml"
    override.write_text(MAIN_OVERRIDE)
    main_commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                                 capture_output=True, text=True, check=True).stdout.strip()
    srv = WORK / "server/srv/birka"
    home = WORK / "server/home"
    home.mkdir(parents=True)
    log.write(f"# Rehearsal: going back by the code alone across `0040` with a stocktake under way\n\n"
              f"Main at `{main_commit}` (`{NEW_HEAD}`), back to `{OLD}` (main on 2026-10-10, `{OLD_HEAD}`) and "
              f"forward again; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on "
              f"127.0.0.1:{HTTP}/{HTTPS}, every other network internal; test secrets, the tests' fake bot token; "
              "Telegram a stand-in on the compose network (`api.telegram.org`, the rehearsal's own authority). "
              f"The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's "
              "screen in Kyiv's time, each with its own storage, opened without a Telegram version; their storage "
              "logged by its keys alone.")
    server = Server(log, srv, override)
    server.shell["HOME"] = str(home)
    phones: Phones | None = None
    try:
        # --- part 1: installed at main ------------------------------------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{main_commit}`")
        kr.install_at(log, server, srv, owner_pc, main_commit)
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        log.check(running(server) == (main_commit, "0041/0041"), f"main runs on `{NEW_HEAD}`")

        # --- part 2: a stocktake finished, its message waiting; another begun, a count kept ------------------------
        log.write("\n# Part 2. Telegram does not answer (staging: the stand-in never started). Олена finishes a "
                  "stocktake of «Спільний склад»; Лариса begins the next on her phone and counts, the answer lost")
        olena = Phone(OLENA_TG, "Олена")
        begun = olena.ok("POST", "/api/v1/stocktakes", {"store_id": goods.main, "location_id": goods.shared},
                         expect=201)
        beige, beige_m = goods.size("Лоран бежевий", "M")
        olena.ok("POST", f"/api/v1/stocktakes/{begun['id']}/counts", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()), "product_variant_id": beige, "size_id": beige_m,
            "counted_quantity": 7, "expected_quantity": 8}, key=True, expect=201)
        olena.ok("POST", f"/api/v1/stocktakes/{begun['id']}/finish", {"store_id": goods.main})
        time.sleep(150)
        waiting = server.psql(MESSAGE, title="Олена's stocktake: the owner's message of it, 2.5 minutes on")
        server.sh("docker compose logs --since 4m backup-watch | grep -iE 'stocktake|telegram|send' | tail -6",
                  title="The watcher meanwhile", release=False, expect=None, tail=6)
        log.check(waiting.startswith("PENDING|") and waiting.endswith(f"|f|{OWNER_TG}") and not bdu.calls(),
                  f"the stocktake finished (shortage 1); its message to the owner waits: `{waiting}`")
        phones = Phones(log)
        phones.do("new", phone="larysa", tg=LARYSA_TG, name="Лариса", version=None)
        larysa = Hand(phones, "larysa")
        kw.opened(larysa)
        kw.begin_stocktake(larysa)
        kw.count_at(larysa, BEIGE, "M", 7, lose=True)
        pbg.lost_then_off(larysa)
        before = state(server, "What the server holds")
        log.write(f"\nЛариса's page: it says {kw.said(larysa)[:6]}")
        log.check(kw.kept(larysa, JOURNAL) and before == {"stocktakes": 2, "open": 1, "counts": 2, "messages": 1},
                  f"Лариса's count of Лоран бежевий M, 7, recorded, its answer lost: her page keeps "
                  f"{kw.keeps(larysa)}, left open, off the network; the server: {before}")

        # --- part 3: back by the code alone across 0040 --------------------------------------------------------------
        log.write(f"\n# Part 3. Going back by the code alone (server runbook, «Going back», 1) to `{OLD}`, across "
                  "`0041`, `0040` and `0039`")
        server.sh(f"git -C {srv} checkout {OLD}", title="The older commit checked out")
        override.write_text(OLD_OVERRIDE)
        log.write("\nStaging: the rehearsal's override for a release before 2026-12-14 (one network).")
        server.sh(f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
                  "docker compose build && docker compose --profile ops build ops\ndocker compose up -d\n" + READY,
                  title="Built, started, ready", timeout=2400, tail=8)
        back = (running(server), bdu.released(server, "backup-watch"))
        held = state(server, "What the old code finds")
        log.check(OLD.startswith(back[0][0]) and back[0][1] == "0038/0041" and OLD.startswith(back[1])
                  and held == before,
                  f"the old code runs (`{back[0][0]}`, its watcher `{back[1]}`) on `{NEW_HEAD}`, the stocktake's "
                  f"three tables left as they were: {held}")

        # S1 on the old code: Telegram answers again.
        server.sh(TELEGRAM_UP, title="Telegram answers again: the stand-in started, on the old release's network",
                  release=False)
        t_tg = time.time()
        # S2 on the old code: Лариса's page, left open, back on the network.
        larysa.calls()
        larysa.offline(on=False)
        resent = gbp.until_sent(larysa, "POST /api/v1/stocktakes/")
        time.sleep(5)
        resent += larysa.calls()
        log.write(f"\nЛариса's page left open, back on the network: it asked {resent[:12]}; it says "
                  f"{kw.said(larysa)[:6]}; keeps {kw.keeps(larysa)}")
        counts_sent = [c for c in resent if c.startswith("POST") and "/counts" in c]
        log.check(counts_sent and not any(c.endswith((" 200", " 201")) for c in counts_sent)
                  and kw.kept(larysa, JOURNAL) and state(server, "The server, her page back") == before,
                  f"her count resent to the old server is refused ({counts_sent}); her page keeps it; nothing "
                  "recorded")
        left = max(0.0, 4 * 60 - (time.time() - t_tg))
        time.sleep(left)
        row = server.psql(MESSAGE, title="The message, the old watcher running 4 minutes with Telegram answering")
        server.sh("docker compose logs --since 5m backup-watch | tail -6", title="The old watcher meanwhile",
                  release=False, expect=None, tail=6)
        log.write(f"\nThe stand-in's calls: {[(c['method'], c.get('chat_id')) for c in bdu.calls()]}")
        log.check(not bdu.messages(0.0, COUNTED) and row.split("|")[:3] == waiting.split("|")[:3],
                  f"the old code leaves the message: 4 minutes with Telegram answering, not sent, its row as it was "
                  f"(`{row}`)")

        # --- part 4: forward again ------------------------------------------------------------------------------------
        log.write(f"\n# Part 4. Forward again from `{OLD}`: «A new version» with the line before its migration for a "
                  "release before 2026-12-14 (its prune left out)")
        lines = bdu.update_block(srv, main_commit)
        move = bdu.move_line()
        server.sh("\n".join(lines[:3]), title="The block's first three lines: the backup, main checked out",
                  timeout=900, tail=6)
        bdu.swap(log, override, MAIN_OVERRIDE, server, "main")
        t_fw = time.time()
        server.sh("\n".join([lines[0], lines[3], lines[4], move, *lines[5:9]]),
                  title="The rest of the block, the database moved before its migration", timeout=2400, tail=10)
        log.check(running(server) == (main_commit, "0041/0041"), f"main runs again on `{NEW_HEAD}`, nothing to "
                                                                 "migrate")
        sent = bdu.wait_messages(t_fw, COUNTED, 1, 10)
        time.sleep(70)
        sent = bdu.messages(0.0, COUNTED)
        row = server.psql(MESSAGE, title="The message, main running")
        log.write(f"\nThe stand-in's messages of the stocktake: {bdu.shown(sent, t_fw)}")
        log.check(len(sent) == 1 and str(sent[0].get("chat_id")) == str(OWNER_TG)
                  # The stand-in keeps the form's fields as sent: "true".
                  and str(sent[0].get("disable_notification")).lower() == "true"
                  and "Нестача: 1 од. (позицій: 1)." in (sent[0].get("text") or "") and row.startswith("SENT|")
                  and row.endswith(f"|t|{OWNER_TG}"),
                  f"main sends the message once, silent, to the owner: `{row}`")

        # S2 after the upgrade: the page left open, then the app opened again from the bot.
        larysa.calls()
        alone = bsm.settled(larysa, JOURNAL)
        log.write(f"\nЛариса's page left open, main answering: settled by itself {alone}; it asked "
                  f"{larysa.calls()[:10]}; it says {kw.said(larysa)[:6]}")
        reopened: tuple[bool, list[str], list[str]] = (alone, [], [])
        if not alone:
            larysa.calls()
            kw.opened(larysa)
            done = bsm.settled(larysa, JOURNAL)
            time.sleep(2)
            reopened = (done, kw.posts(larysa.calls()), kw.said(larysa)[:6])
            log.write(f"\nЛариса's app opened again from the bot: settled {done}; it sent {reopened[1]}; it says "
                      f"{reopened[2]}")
        after = state(server, "What the server holds, upgraded again")
        log.check(reopened[0] and not kw.keeps(larysa) and after == before,
                  f"after the upgrade her count is answered as recorded, once ({'by itself' if alone else 'when the app was opened again'}); "
                  f"her phone keeps nothing; the server: {after}")
        log.write(f"\nEvery call the stand-in recorded: {[(c['method'], c.get('chat_id')) for c in bdu.calls()]}")
        log.write(f"\nThe page's console errors: {larysa.errors()}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        if phones:
            try:
                phones.quit()
            except Exception:  # noqa: BLE001
                pass
        try:
            server.sh("docker compose --profile ops --profile telegram down -v --remove-orphans", title="Removed",
                      expect=None, release=False)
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

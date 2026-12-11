"""Two kept operations the run of 2026-12-07 left (kept-work-rest-rehearsal-
2026-12-07-report.md, «Not rehearsed»), as a pair, across going back whole
on the same server, at main's code:

A. **A drawer count kept past ten minutes.** Оксана's first count of MAIN,
   never sent: her phone has no network when she presses «Так, закрити».
   It goes back on the network more than ten minutes later, after the
   server has gone back. The server refuses it (`COUNT_IS_STALE`); the same
   business day, with the drawer still to close, the page should say to
   count again and close (owner decision 2026-10-21, В3), and a new count
   be recorded.
B. **An order's step other than «Відправлено».** Ніна's «Скасувати
   замовлення» of order A (made before the night), never sent. Back on the
   network after going back, it should be recorded once.

The server is installed at main, used through the API (the 2026-12-07
script's goods, people and order A), takes a night, and goes back whole to
it by the server runbook's block as printed. Nothing changed since the
night but the two kept operations, so nothing is listed at its `# here`
lines.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. Another
rehearsal waits overnight in `birka-edge-check` (58080/58443, phones on
58991), its containers stopped: this one stays out of its project, ports,
volumes and images. The phones are headless Chromium pages, a Pixel 7's
screen in Kyiv's time, each with its own storage, opened without a Telegram
version. Test secrets are made for the run and kept out of the log. This
project's images are removed at the end; the build cache stays.

Usage: rehearse_kept_stale_cancel.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import textwrap
import time
from datetime import timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The 2026-12-07 kept-work script: loading it gives the chain its project
# (`birka-kept-check`), ports and phones' port.
kr = _load("kept_rest", HERE.parent / "2026-12-07-kept-work-rest/rehearse_kept_rest.py")
kw, pages = kr.kw, kr.pages
PROJECT, HTTP, HTTPS, VOLUME, READY, OPS_IMAGE = kr.PROJECT, kr.HTTP, kr.HTTPS, kr.VOLUME, kr.READY, kr.OPS_IMAGE
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, collect, nights = kr.Log, kr.Server, kr.Phone, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, NINA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG, kr.NINA_TG
Phones, Hand, role, label, text = kr.Phones, kr.Hand, kr.role, kr.label, kr.text
said, keeps, kyiv_now, state, running = kr.said, kr.keeps, kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-stale-cancel-1210"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = WORK
RUNBOOK = REPO / ".ai/project-memory/server-runbook.md"
NIGHT = "docker compose --profile ops run --rm ops\ncat backups/last-run.json; echo"
MARCEL = kr.MARCEL


def going_back_whole(srv: Path, commit: str) -> str:
    """The server runbook's going back whole on the same server, as printed,
    for this server (its path, its volume, Caddy's loopback port); its `# here`
    lines left as comments: nothing changed since the night to list."""
    text_ = RUNBOOK.read_text()
    bullet = text_.split("**On the same server**", 1)[1]
    block = textwrap.dedent(bullet.split("```sh\n", 1)[1].split("```", 1)[0])
    return (block.replace("/srv/birka", str(srv))
            .replace("<the previous release commit>", commit)
            .replace("birka_db_data", VOLUME)
            .replace("curl -fsS ", "curl -kfsS ")
            .replace("https://<domain>/", f"https://localhost:{HTTPS}/"))


def open_night(log: Log, owner_pc: Path, collected: Path, night: str) -> Path:
    archive = next(collected.rglob(f"{night}.dump.age"))
    dump = owner_pc / "birka.dump"
    dump.unlink(missing_ok=True)
    opened = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                             f"{owner_pc}:/owner", "--entrypoint", "age", OPS_IMAGE, "--decrypt",
                             "-i", "/owner/birka-backup-key.txt", "-o", "/owner/birka.dump",
                             f"/owner/{archive.relative_to(owner_pc)}"], capture_output=True, text=True)
    digest = subprocess.run(["shasum", "-a", "256", str(dump)], capture_output=True, text=True).stdout.split()[0]
    manifest = json.loads(next(collected.rglob(f"{night}.json")).read_text())
    log.check(opened.returncode == 0 and digest == manifest["archive_sha256"],
              f"restoring for real's steps 1-2: `{night}` opened with the owner's key; its SHA-256 equals "
              "`archive_sha256`")
    return dump


def main() -> int:
    kr.guard()
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(kr.OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: a drawer count kept past ten minutes and an order's cancel kept, across going back "
              f"whole\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out "
              "of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on "
              f"127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, opened "
              "without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed and used ---------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`, and used; a night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        order_a = goods.order("Марсель чорний", "48", "2300.00")
        log.write(f"\nUsed through the API: three models; deliveries into «{kr.SHARED}»; order A of MAIN by «Нова "
                  f"пошта», Марсель 48, {goods.order_status(order_a)}. MAIN's drawer has no count yet.")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        at_night = state(server, "What the night holds")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected), f"the owner's computer holds {night}")

        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("nina", NINA_TG, "Ніна")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana, nina = hands["oksana"], hands["nina"]

        # --- part 2: kept ---------------------------------------------------------
        log.write("\n# Part 2. Kept on the phones, never sent: Оксана's first count of MAIN; Ніна's cancel of "
                  "order A")
        kr.first_count(oksana, "300", offline=True)
        counted_at = kyiv_now()
        kr.cancel_order(nina, "Марсель", offline=True)
        log.check(kr.keeping(oksana, "count") and kr.shown_kept(oksana, "count")
                  and kr.keeping(nina, "cancel") and kr.shown_kept(nina, "cancel"),
                  f"{counted_at:%H:%M:%S} kept: Оксана's first count, 300 («Підрахунок ще не підтверджено»); Ніна's "
                  f"«Скасувати замовлення» of order A («Операцію «Скасувати замовлення» ще не підтверджено»): "
                  f"{[('Оксана', kr.keeps(oksana)), ('Ніна', kr.keeps(nina))]}")
        log.check(state(server, "What the server holds") == at_night and goods.order_status(order_a) == "READY_TO_DISPATCH",
                  "the server holds neither: as the night left it")

        # --- part 3: going back whole --------------------------------------------
        log.write(f"\n# Part 3. Going back whole on the same server to the night {night}, at main's code, the block "
                  "as printed")
        shutil.copy(open_night(log, owner_pc, collected, night), server.infra / "backups/birka.dump")
        server.sh(going_back_whole(srv, new), title="Going back whole, the block (nothing to list at its `# here` "
                                                    "lines)", timeout=2400, tail=12)
        log.check(running(server)[0] == new and state(server, "What the server holds restored") == at_night,
                  f"the API runs `{new}`; the night's state")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- case B: the cancel ------------------------------------------------------
        log.write("\n# Case B. Ніна's page back on the network")
        sent, told, kept_now = kr.back_on(nina, "Ніна", "cancel", log)
        # `dispatched` counts every order no longer ready to dispatch, a
        # cancelled one too (the 2026-12-07 script's STATE); the first run
        # compared it whole and failed on its own count (first-run.md).
        after_cancel = state(server, "What the server holds after Ніна's page")
        log.check(goods.order_status(order_a) == "CANCELLED" and not kept_now
                  and sum(1 for c in sent if "/cancel" in c) == 1
                  and after_cancel == kr.more(at_night, dispatched=1),
                  f"her cancel sent once and recorded: order A {goods.order_status(order_a)}; her phone keeps "
                  "nothing; no order added or lost")

        # --- case A: the count, past ten minutes ---------------------------------
        due = counted_at + timedelta(minutes=10, seconds=30)
        log.write(f"\n# Case A. Оксана's page back on the network at {due:%H:%M:%S}, over ten minutes after her count")
        while kyiv_now() < due:
            time.sleep(5)
        sent, told, kept_now = kr.back_on(oksana, "Оксана", "count", log)
        words = kw.words(oksana)
        log.write(f"\nОксана's page: `{words[:900]}`")
        closes = server.psql("SELECT count(*) FROM cash_close;", title="The closes on the server")
        log.check(any("POST /api/v1/cash/closes" in c for c in sent) and closes == "0" and not kept_now
                  and "Підрахунок не записано — він дійшов надто пізно. Перерахуйте касу ще раз і закрийте." in words,
                  f"her count sent {(kyiv_now() - counted_at).total_seconds():.0f} s after it was taken, refused as "
                  "too late, not recorded, not kept; the page says to count again and close, the drawer still to "
                  "close today (В3)")
        # The refusal leaves her on «Підрахунок каси», its keypad and «Закрити
        # касу» before her, with no menu (the first run looked for one:
        # first-run.md): she counts there again.
        again = kw.count(oksana, role("button", "Закрити касу"))
        oksana.type_in("300", label("Скільки готівки в касі зараз"))
        oksana.tap(role("button", "Закрити касу"))
        asked = role("dialog", kr.starts("Закрити касу: у касі"))
        oksana.settled(asked)
        oksana.tap(asked, role("button", "Так, закрити"))
        oksana.see(text("Перший підрахунок записано"))
        time.sleep(2)
        closes = server.psql("SELECT count(*), bool_and(is_opening), min(counted) FROM cash_close;",
                             title="The closes on the server, after her count again")
        log.check(again == 1 and closes == "1|t|300.00",
                  f"on the same screen she counts again, 300: «Перший підрахунок записано», recorded once: {closes}")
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

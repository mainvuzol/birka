"""Two items of the bot and a new version, never rehearsed (the 2026-12-19
pick «Bot during an update»):

U1. **The bot's message during an update** (update-goback 2026-12-03 and the
    update of 2026-10-09, «Not rehearsed»: each block took seconds, and the
    watcher waits 5 minutes). An update from the release of 2026-10-16
    (`7d6835db`, schema `0040`) to main, the block pasted whole as into a
    terminal, each line run whatever the one before did. From a release
    before 2026-12-14 its migration fails by itself: the database still
    runs on the older release's network (a first run found it). The
    rest runs anyway, and the server runbook says readiness then answers
    `schema` and the bot tells the owner within 5 minutes. Then the
    runbook's new paragraph for such a release, and the bot's «again». The
    last part, forward again with that paragraph's line, shows what the bot
    says of an update that goes right.
U2. **A finished stocktake's message waiting while the old code runs**
    (update-goback 2026-12-03, «Not rehearsed»). On main, Лариса finishes a
    stocktake while Telegram does not answer: the owner's message waits. The
    server goes back by the code alone to `7d6835db`; Telegram answers again;
    does the old watcher send it, once? Then forward again (above).

The bot: the containers sit on internal networks, so Telegram is a stand-in
on them, answering as `api.telegram.org` with a certificate of the
rehearsal's own authority, which the watcher's container trusts beside the
usual ones (a file mounted over certifi's bundle), as on 2026-12-07. The
stand-in records each call: method, chat, text, whether silent. It is
started and stopped on its own (a Compose profile), so "Telegram does not
answer" is the stand-in stopped. When the release changes, its network is
joined again: staging, not the runbook. The administrator's Telegram id is
a test one.

One server; compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the networks internal. Caddy's way out is named
`outside` on both releases, so Compose never has to recreate a network the
other release made. Test secrets are made for the run and kept out of the
log. The image prune of the update block is not run: on this Mac it reaches
other projects' images (rehearsed on an engine of its own on 2026-12-04).

Usage: rehearse_bot_during_update.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import sys
import textwrap
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Pair A of 2026-12-19: through it the install, the night, the owner's
# computer and the API's client of the earlier runs.
ond = _load("older_night_failed_disk", HERE.parent / "2026-12-19-older-night-failed-disk/"
            "rehearse_older_night_failed_disk.py")
rcm, ne, kr = ond.rcm, ond.ne, ond.kr
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643
Log, Server, Phone, nights = rcm.Log, rcm.Server, rcm.Phone, rcm.nights
REPO, DOCKER_BIN, OWNER_TG = rcm.REPO, rcm.DOCKER_BIN, rcm.OWNER_TG
READY, running, kyiv_now = rcm.READY, rcm.running, rcm.kyiv_now
OLD, OLD_HEAD, NEW_HEAD = kr.OLD, kr.OLD_HEAD, kr.NEW_HEAD
assert (OLD, OLD_HEAD, NEW_HEAD) == ("7d6835db", "0040_warehouse_stocktake", "0041_first_days_mark")
LARYSA_TG = kr.LARYSA_TG
ADMIN_TG = 700_000_498
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-bot-during-update-1219"
for module in (ond, rcm, ne, ne.pages, kr.gbp, ne.kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, ne.bsm, ne.bc.bos, ne.bc,
               ne.kn, ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
TG = WORK / "telegram"
CERTIFI = "/usr/local/lib/python3.12/site-packages/certifi/cacert.pem"
SERVER_RUNBOOK = rcm.SERVER_RUNBOOK
# The stand-in of 2026-12-07, as it was written there.
STUB = re.search(r"STUB = r'''(.*?)'''", (HERE.parent / "2026-12-07-drawer-gaps/rehearse_drawer_gaps.py")
                 .read_text(), re.S).group(1)
TELEGRAM_UP = "docker compose --profile telegram up -d telegram"
TELEGRAM_DOWN = "docker compose --profile telegram stop telegram"
PORTS = f"""\
    ports: !override
      - "127.0.0.1:{HTTP}:80"
      - "127.0.0.1:{HTTPS}:443"
      - "127.0.0.1:{HTTPS}:443/udp"
"""
STAND_IN = f"""\
  backup-watch:
    volumes:
      - {TG}/cacert.pem:{CERTIFI}:ro
  telegram:
    image: {PROJECT}-backup-watch
    pull_policy: never
    profiles: [telegram]
    user: "0"
    command: ["python", "/stub/stub.py"]
    volumes:
      - {TG}:/stub
    mem_limit: 128m
"""
# The release of 2026-10-16: one network, `default`.
OLD_OVERRIDE = f"""\
networks:
  default:
    internal: true
  outside: {{}}
services:
  caddy:
    networks: [default, outside]
{PORTS}{STAND_IN}    networks:
      default:
        aliases: [api.telegram.org]
"""
# Main: `edge` and `data` (2026-12-14); the stand-in on `default` too, where
# the old release's watcher looks for it.
MAIN_OVERRIDE = f"""\
networks:
  edge:
    internal: true
  data:
    internal: true
  default:
    internal: true
  outside: {{}}
services:
  caddy:
    networks: [edge, outside]
{PORTS}{STAND_IN}    networks:
      default:
        aliases: [api.telegram.org]
      edge:
        aliases: [api.telegram.org]
"""
BEHIND = "міграцію не виконано"
AGAIN = "Сервер знову відповідає"
COUNTED = "Інвентаризація: склад"


def telegram_files() -> None:
    """The stand-in's authority and certificate, and the bundle the watcher
    trusts: certifi's own with the authority after it (2026-12-07)."""
    TG.mkdir(parents=True)
    (TG / "stub.py").write_text(STUB)
    (TG / "leaf.ext").write_text("subjectAltName=DNS:api.telegram.org\nbasicConstraints=CA:FALSE\n"
                                 "keyUsage=digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\n")
    ssl_ = "/usr/bin/openssl"
    for args in (
        [ssl_, "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "7", "-subj", "/CN=Rehearsal CA",
         "-keyout", "ca.key", "-out", "ca.pem"],
        [ssl_, "req", "-newkey", "rsa:2048", "-nodes", "-subj", "/CN=api.telegram.org", "-keyout", "leaf.key",
         "-out", "leaf.csr"],
        [ssl_, "x509", "-req", "-in", "leaf.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-CAcreateserial",
         "-days", "7", "-extfile", "leaf.ext", "-out", "leaf.pem"],
    ):
        subprocess.run(args, cwd=TG, check=True, capture_output=True)
    bundle = Path(subprocess.run([sys.executable, "-c", "import certifi; print(certifi.where())"],
                                 capture_output=True, text=True, check=True).stdout.strip()).read_text()
    (TG / "cacert.pem").write_text(bundle + "\n" + (TG / "ca.pem").read_text())
    (TG / "calls.jsonl").write_text("")
    for name in ("ca.key", "leaf.csr", "ca.srl"):
        (TG / name).unlink(missing_ok=True)
    TG.chmod(0o777)
    (TG / "calls.jsonl").chmod(0o666)
    (TG / "leaf.key").chmod(0o644)


def calls() -> list[dict]:
    return [json.loads(l) for l in (TG / "calls.jsonl").read_text().splitlines() if l.strip()]


def messages(since: float = 0.0, needle: str = "") -> list[dict]:
    return [c for c in calls() if c["method"] == "sendMessage" and c["at"] >= since and needle in (c.get("text") or "")]


def wait_messages(since: float, needle: str, chats: int, minutes: float) -> list[dict]:
    """Messages since `since` holding `needle`, until `chats` chats have one,
    by the wall clock."""
    until = time.time() + minutes * 60
    while time.time() < until:
        found = messages(since, needle)
        if len({str(m.get("chat_id")) for m in found}) >= chats:
            return found
        time.sleep(10)
    return messages(since, needle)


def shown(found: list[dict], since: float) -> str:
    return "; ".join(f"to {m.get('chat_id')}, {(m['at'] - since) / 60:.1f} min on, silent "
                     f"{m.get('disable_notification')}: «{m.get('text')}»" for m in found) or "none"


def update_block(srv: Path, commit: str) -> list[str]:
    """«A new version»'s block as the server runbook prints it, for this
    server, line by line."""
    part = SERVER_RUNBOOK.read_text().split("## A new version", 1)[1]
    block = textwrap.dedent(part.split("```sh\n", 1)[1].split("```", 1)[0])
    block = (block.replace("/srv/birka", str(srv)).replace("<the new release commit>", commit)
             .replace("curl -fsS ", "curl -kfsS ").replace("https://<domain>/", f"https://localhost:{HTTPS}/"))
    lines = [l for l in block.splitlines() if l.strip()]
    assert len(lines) == 10 and "alembic upgrade head" in lines[5] and "prune" in lines[9], lines
    return lines


def move_line() -> str:
    """The line the server runbook prints for an update from a release
    before 2026-12-14."""
    part = SERVER_RUNBOOK.read_text().split("**From a release before 2026-12-14", 1)[1]
    line = textwrap.dedent(part.split("```sh\n", 1)[1].split("```", 1)[0]).strip()
    assert line.startswith("docker compose up -d --wait db") and "\n" not in line, line
    return line


def swap(log: Log, override: Path, text_: str, server: Server, which: str) -> None:
    """The rehearsal's own file for the release now checked out, and the
    stand-in joined to its network again (staging)."""
    override.write_text(text_)
    log.write(f"\nStaging: the rehearsal's override for {which}; the stand-in Telegram joined to its network again.")
    server.sh(TELEGRAM_UP, title="The stand-in Telegram, on this release's network (staging)", release=False)


def released(server: Server, service: str) -> str:
    return server.sh(f"docker compose exec -T {service} printenv BIRKA_RELEASE", title=f"What `{service}` runs",
                     release=False).stdout.strip()


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    telegram_files()
    override = WORK / "override.yml"
    override.write_text(OLD_OVERRIDE)
    main_commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                                 capture_output=True, text=True, check=True).stdout.strip()
    srv = WORK / "server/srv/birka"
    home = WORK / "server/home"
    home.mkdir(parents=True)
    log.write(f"# Rehearsal: the bot during an update, and a stocktake's message waiting while the old code runs\n\n"
              f"From `{OLD}` (main on 2026-10-16, `{OLD_HEAD}`) to main at `{main_commit}` (`{NEW_HEAD}`); started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{HTTP}/{HTTPS}, "
              "every other network internal; test secrets, the tests' fake bot token; Telegram a stand-in on the "
              f"compose network (`api.telegram.org`, the rehearsal's own authority); the administrator `{ADMIN_TG}`, "
              "a test id.")
    server = Server(log, srv, override)
    server.shell["HOME"] = str(home)
    try:
        lines: list[str] = []
        # --- part 1: the shop on the old release, the bot set up -------------------------------------------
        log.write(f"\n# Part 1. The shop on `{OLD}`; the administrator's id; the stand-in Telegram")
        kr.install_at(log, server, srv, owner_pc, OLD)
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        server.set_env("BIRKA_ADMIN_TELEGRAM_IDS", str(ADMIN_TG))
        server.sh(f"docker compose up -d\n{TELEGRAM_UP}\n{READY}",
                  title="Step 8a: the administrator's id in `.env`, the watcher started again; the stand-in up",
                  timeout=900, tail=8)
        time.sleep(20)
        started = server.sh("docker compose logs backup-watch | grep 'backup_watch.started' | tail -1",
                            title="The watcher's start", release=False, expect=None).stdout
        log.check(OLD.startswith(running(server)[0]) and re.search(r"administrators\W+1\b", started) is not None,
                  f"`{OLD}` runs; its watcher knows one administrator")

        # --- part 2 (U1): the block pasted whole, from before 2026-12-14's networks -------------------------
        log.write("\n# Part 2 (U1). «A new version» pasted whole, as into a terminal: each line runs whatever the "
                  "one before did")
        lines = update_block(srv, main_commit)
        move = move_line()
        log.write(f"\nThe block as printed: {len(lines)} lines; its prune is not run here.")
        server.sh("\n".join(lines[:3]), title="The block's first three lines: the backup, the new release checked out",
                  timeout=900, tail=8)
        swap(log, override, MAIN_OVERRIDE, server, "main")
        pasted = {i: server.sh(f"{lines[0]}\n{lines[i]}", title=f"Pasted, line {i + 1}", timeout=2400, tail=6,
                               expect=None) for i in (4, 5, 6, 7)}
        t_up = time.time()
        ready = server.sh(lines[8].split("#")[0].rstrip().replace("--retry 30", "--retry 3")
                          + ' && echo "exit 0" || echo "exit $?"',
                          title="Pasted, line 9: readiness (three tries here, not thirty)", release=False,
                          expect=None).stdout
        failed = {i: c.returncode for i, c in pasted.items() if c.returncode != 0}
        resolve = "Temporary failure in name resolution"
        log.check(failed.keys() == {5, 6} and resolve in pasted[5].stdout and resolve in pasted[6].stdout,
                  f"the migration and the rights fail, neither reaching the database (`{resolve}`), exits {failed}; "
                  "the build and `up -d` hold")
        seen = server.sh(f"curl -ksS https://localhost:{HTTPS}/api/v1/ready; echo", title="Readiness from outside",
                         release=False, expect=None).stdout
        me = owner.call("GET", "/api/v1/me")
        variant, size = goods.size("Лоран шоколад", "L")
        sale = owner.call("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()), "payment_method": "CASH",
            "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "2000.00"}]}, key=True)
        log.write(f"\nMeanwhile, the owner: `GET /api/v1/me` {me.status_code}; a sale {sale.status_code} "
                  f"`{sale.text[:200]}`")
        behind = wait_messages(t_up, BEHIND, 2, 10)
        log.write(f"\nThe stand-in's messages since `up -d`: {shown(messages(t_up), t_up)}")
        chats = {str(m.get("chat_id")) for m in behind}
        first = min((m["at"] for m in behind), default=0.0) - t_up
        log.check(running(server) == (main_commit, "0041/0040") and "exit 0" not in ready and '"schema"' in seen
                  and chats == {str(OWNER_TG), str(ADMIN_TG)}
                  and all(m.get("text") == "⚠️ База не оновлена до цієї версії застосунку: міграцію не виконано. "
                          "Продавці продають на папері." for m in behind) and len(behind) == 2
                  and 4.5 * 60 <= first <= 8 * 60,
                  f"main runs on `{OLD_HEAD}`: the block's readiness line fails ({ready.strip().splitlines()[-1]}), "
                  f"readiness says `schema`; the owner and the administrator each told once, {first / 60:.1f} "
                  f"minutes after `up -d`: {shown(behind, t_up)}")
        server.sh("docker compose logs --since 15m backup-watch | grep -E 'server_trouble|incident|telegram' | tail -8",
                  title="The watcher's lines", release=False, expect=None, tail=8)
        log.write("\nThe administrator reads the error, and the runbook's paragraph for a release before "
                  "2026-12-14: the database moved, then the block again from the migration.")
        server.sh("\n".join([lines[0], move, *lines[5:9]]),
                  title="The paragraph's line, then the block from its migration", timeout=900, tail=10)
        t_fix = time.time()
        again = wait_messages(t_fix, AGAIN, 2, 5)
        log.check(running(server) == (main_commit, "0041/0041")
                  and {str(m.get("chat_id")) for m in again} == {str(OWNER_TG), str(ADMIN_TG)} and len(again) == 2,
                  f"main runs on `{NEW_HEAD}`; each told again once: {shown(again, t_fix)}")

        # --- part 3 (U2): a stocktake's message waiting across going back ---------------------------------------
        log.write("\n# Part 3 (U2). On main, Лариса finishes a stocktake while Telegram does not answer; the "
                  "server goes back by the code alone")
        larysa = Phone(LARYSA_TG, "Лариса")
        begun = larysa.ok("POST", "/api/v1/stocktakes", {"store_id": goods.main, "location_id": goods.shared},
                          expect=201)
        beige, beige_m = goods.size("Лоран бежевий", "M")
        larysa.ok("POST", f"/api/v1/stocktakes/{begun['id']}/counts", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()), "product_variant_id": beige, "size_id": beige_m,
            "counted_quantity": 7, "expected_quantity": 8}, key=True, expect=201)
        server.sh(TELEGRAM_DOWN, title="Telegram stops answering: the stand-in stopped", release=False)
        t_down = time.time()
        larysa.ok("POST", f"/api/v1/stocktakes/{begun['id']}/finish", {"store_id": goods.main})
        time.sleep(150)
        waiting = server.psql("SELECT status, attempts, left(coalesce(last_error, ''), 80), u.telegram_user_id\n"
                              "FROM stocktake_message m JOIN app_user u ON u.id = m.user_id;",
                              title="The owner's message of it, 2.5 minutes on")
        server.sh("docker compose logs --since 4m backup-watch | grep -iE 'stocktake|telegram|unsent|send' | tail -6",
                  title="The watcher meanwhile", release=False, expect=None, tail=6)
        log.check(waiting.startswith("PENDING|") and waiting.endswith(f"|{OWNER_TG}") and not messages(t_down),
                  f"the stocktake finished (shortage 1); its message to the owner waits: `{waiting}`")
        log.write("\nGoing back by the code alone (server runbook, «Going back», 1): the previous commit checked "
                  "out, exported, built, `up -d`, readiness.")
        server.sh(f"git -C {srv} checkout {OLD}", title="The previous commit checked out")
        override.write_text(OLD_OVERRIDE)
        log.write("\nStaging: the rehearsal's override for the old release (the stand-in stays stopped).")
        server.sh(f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
                  "docker compose build && docker compose --profile ops build ops\ndocker compose up -d\n" + READY,
                  title="Built, started, ready", timeout=2400, tail=8)
        back = (running(server), released(server, "backup-watch"))
        time.sleep(30)
        still = server.psql("SELECT status FROM stocktake_message;", title="The message, the old watcher running")
        server.sh(TELEGRAM_UP, title="Telegram answers again: the stand-in started, on the old release's network",
                  release=False)
        t_tg = time.time()
        sent = wait_messages(t_tg, COUNTED, 1, 4)
        time.sleep(70)
        sent = messages(0.0, COUNTED)
        row = server.psql("SELECT status, attempts, sent_at IS NOT NULL FROM stocktake_message;",
                          title="The message, Telegram answering")
        log.write(f"\nThe stand-in's messages of the stocktake: {shown(sent, t_tg)}")
        log.check(OLD.startswith(back[0][0]) and back[0][1] == "0040/0041" and OLD.startswith(back[1])
                  and still == "PENDING" and len(sent) == 1 and str(sent[0].get("chat_id")) == str(OWNER_TG)
                  and "Нестача: 1 од. (позицій: 1)." in (sent[0].get("text") or "")
                  and row.startswith("SENT|") and row.endswith("|t"),
                  f"the old code (`{back[0][0]}` on `0041`, its watcher `{back[1]}`) sends the message main wrote, "
                  f"once, to the owner, once Telegram answers: `{row}`")

        # --- part 4: forward again, the block with the paragraph's line ---------------------------------------------
        log.write("\n# Part 4. Forward again from `7d6835db`: «A new version» with the paragraph's line before its "
                  "migration (its prune left out)")
        server.sh("\n".join(lines[:3]), title="The block's first three lines", timeout=900, tail=6)
        swap(log, override, MAIN_OVERRIDE, server, "main")
        t_fw = time.time()
        server.sh("\n".join([lines[0], lines[3], lines[4], move, *lines[5:9]]),
                  title="The rest of the block, the database moved before its migration", timeout=2400, tail=10)
        took = time.time() - t_fw
        time.sleep(7 * 60)
        quiet = messages(t_fw)
        log.check(running(server) == (main_commit, "0041/0041") and not quiet and len(messages(0.0, COUNTED)) == 1,
                  f"main again on `{NEW_HEAD}`, the block {took:.0f} s; in the 7 minutes after it the bot said "
                  f"nothing ({shown(quiet, t_fw)}), and the stocktake's message was not sent again")
        log.write(f"\nEvery call the stand-in recorded: {[(c['method'], c.get('chat_id')) for c in calls()]}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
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

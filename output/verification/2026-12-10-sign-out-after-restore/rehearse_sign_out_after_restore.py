"""The sign-out fix of PR #276 (`2e5978d`), end to end, as a pair:

A. **Going back whole on the same server at main's code**, a person whose
   phones were lost twice since the night, each signed out: restoring's
   step 8 as now printed, one sign-out made again for her, ends every
   phone signed in before it, those since the night too. She signs in
   again.
B. **Going back whole to the release before the fix (`55ab96c`)**, after
   an update to main and sign-outs made on main: step 8 as now printed for
   that release, each `people.signed_out` line made again, one by one,
   with that release's `scripts.people`.

The server is installed at `55ab96c`, takes a night, and is updated to
main by the runbook's block (whose first line backs it up: the backup
case B goes back to). On main, Ніна's first phone (signed in on the old
release) is lost and signed out; a night (case A's); then her next two
phones are lost and signed out; she holds a fourth. Case A goes back to
main's night; since it, one sign-out is made at step 8 and her fifth phone
signs in. Case B goes back from there to the update's backup and the old
code.

Then, for case B only, what the old release's sign-out cannot reach is
tried by hand: the person's number raised in `psql` as main's code raises
it (an observation, not a step of any runbook).

Compose project `birka-restore-check`, Caddy on this Mac's loopback
(58180/58543), nothing else published. The owner's backup key is made with
the ops image already on this Mac (`birka-edge-check-ops`, `--network
none`). The phones are the API through Caddy, signed in as Telegram signs
them, with the tests' fake bot token. Test secrets are made for the run and
kept out of the log. This project's images are removed at the end; the
build cache stays.

Usage: rehearse_sign_out_after_restore.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The 2026-12-07 restore rehearsal's helpers (and through it, 2026-12-06's
# and the install's), with this project and its ports.
gaps = _load("restore_gaps", HERE.parent / "2026-12-07-restore-gaps/rehearse_restore_gaps.py")
deeper, install = gaps.deeper, gaps.install
PROJECT, HTTP, HTTPS, OVERRIDE, VOLUME, READY = (gaps.PROJECT, gaps.HTTP, gaps.HTTPS, gaps.OVERRIDE, gaps.VOLUME,
                                                 gaps.READY)
assert PROJECT == "birka-restore-check" and HTTPS == 58543
Log, Server, Phone, collect, nights = gaps.Log, gaps.Server, gaps.Phone, gaps.collect, gaps.nights
REPO, DOCKER_BIN, BOT_TOKEN, OWNER_TG, NINA_TG = gaps.REPO, gaps.DOCKER_BIN, gaps.BOT_TOKEN, gaps.OWNER_TG, gaps.NINA_TG
SEED, grant, people, LIST, ACCESS = gaps.SEED, gaps.grant, gaps.people, gaps.LIST, gaps.ACCESS
running, taken_at, open_night, way_three, epochs, NIGHT, HEAD = (gaps.running, gaps.taken_at, gaps.open_night,
                                                                 gaps.way_three, gaps.epochs, gaps.NIGHT, gaps.HEAD)
OLD = "55ab96c"   # main before the fix, #275
WORK = gaps.HOME / ".cache/birka-runtime/rehearsal-sign-out-after-restore-1210"
deeper.WORK = gaps.WORK = WORK
CLOCK_FLOOR = 20_000_000   # seconds since 2026-01-01 pass this on 2026-08-21: main's numbers are above it


def me(phone: Phone) -> int:
    return phone.call("GET", "/api/v1/me").status_code


def answers(phones: dict[str, Phone]) -> dict[str, int]:
    return {k: me(p) for k, p in phones.items()}


def signed_out_lines(listing: str) -> list[int]:
    """Step 8's listing: the `session_epoch` each `people.signed_out` line names (the number after it)."""
    return [json.loads(l.split("|", 3)[3])["session_epoch"] for l in listing.splitlines()
            if "|people.signed_out|" in l]


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    srv = WORK / "server/srv/birka"
    server: Server | None = Server(log, srv, override)
    assert server.shell["COMPOSE_PROJECT_NAME"] == PROJECT and f":{HTTPS}:" in OVERRIDE and "58443" not in OVERRIDE
    log.write(f"# Rehearsal: one sign-out made again after going back whole, at main `{new}` and at `{OLD}`\n\n"
              f"Started {time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose project `{PROJECT}`, Caddy on loopback "
              f"{HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of the compose network but "
              "Caddy's loopback.")
    try:
        # --- part 1: installed at the old release ------------------------------
        log.write(f"\n# Part 1. Installed at `{OLD}` (main before the fix), Ніна a seller of MAIN; a night")
        keygen = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age-keygen", "birka-edge-check-ops",
                                 "-o", "/owner/birka-backup-key.txt"], capture_output=True, text=True, check=True)
        recipient = next(l.split(": ", 1)[1].strip() for l in (keygen.stderr + keygen.stdout).splitlines()
                         if "public key:" in l.lower())
        log.secrets.append(next(l for l in (owner_pc / "birka-backup-key.txt").read_text().splitlines()
                                if l.startswith("AGE-SECRET-KEY")))
        subprocess.run(["git", "clone", "-q", str(REPO), str(srv)], check=True)
        subprocess.run(["git", "-C", str(srv), "checkout", "-q", "--detach", OLD], check=True)
        server.sh("cp .env.example .env && chmod 600 .env", title="Install step 2: .env from the example", release=False)
        made = {k: server.sh(f"openssl rand -base64 {n}", title=f"{k}: `openssl rand -base64 {n}`", release=False,
                             tail=0).stdout.strip()
                for k, n in (("POSTGRES_PASSWORD", 32), ("BIRKA_APP_DB_PASSWORD", 32), ("BIRKA_SESSION_SECRET", 48))}
        log.secrets.extend(made.values())
        for key, value in {"BIRKA_APP_ENV": "production", "BIRKA_DOMAIN": "localhost", **made,
                           "BIRKA_TELEGRAM_BOT_TOKEN": BOT_TOKEN, "BIRKA_BACKUP_AGE_RECIPIENTS": recipient,
                           "BIRKA_SENTRY_DSN": ""}.items():
            server.set_env(key, value)
        server.sh("docker compose build\n"
                  "docker compose --profile ops build ops\n"
                  "docker compose up -d --wait db\n"
                  "docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
                  "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role\n"
                  "mkdir -p backups\n"
                  "docker compose up -d\n"
                  f"{READY}",
                  title=f"Install steps 3, 4 and 8's directory, at `{OLD}`", timeout=2400, tail=12)
        log.check(running(server) == (OLD, f"{HEAD}/{HEAD}"), f"the API runs `{OLD}` on schema `{HEAD}`")
        server.sh(SEED + "\n" + grant(NINA_TG, "--store MAIN", "SELLER", "Ніна") + "\n" + LIST,
                  title="Install steps 6 and 7: the owner and the places; Ніна, a seller of MAIN")
        phones = {"1": Phone(NINA_TG, "Ніна")}
        server.sh(NIGHT, title="A night at the old release (cron's command, by hand)")
        log.check(phones["1"].signed_in == 200 and me(phones["1"]) == 200
                  and epochs(server, NINA_TG)[NINA_TG] == 0,
                  "Ніна's first phone signed in on the old release; her number 0")

        # --- part 2: the update to main ------------------------------------------
        log.write(f"\n# Part 2. «A new version»: the update to main, `{new}`, by the runbook's block")
        deeper.update(server, new, title=f"The update to `{new}`, its block (its first line backs up the state being "
                                         "left)")
        update_night = nights(server.infra / "backups")[-1]
        log.check(running(server) == (new, f"{HEAD}/{HEAD}") and me(phones["1"]) == 200,
                  f"the API runs `{new}`; Ніна's first phone still works; the update's backup is {update_night}")

        # --- part 3: on main, her phones lost --------------------------------------
        log.write("\n# Part 3. On main: Ніна's first phone lost; a night; her next two lost; she holds a "
                  "fourth")
        time.sleep(2)
        server.sh(people("sign-out", NINA_TG), title="Her first phone lost: signed out (on main)")
        e1 = epochs(server, NINA_TG)[NINA_TG]
        phones["2"] = Phone(NINA_TG, "Ніна")
        server.sh(NIGHT, title="A night at main (cron's command, by hand)")
        main_night = nights(server.infra / "backups")[-1]
        time.sleep(2)
        server.sh(people("sign-out", NINA_TG), title="Her second phone lost: signed out")
        e2 = epochs(server, NINA_TG)[NINA_TG]
        phones["3"] = Phone(NINA_TG, "Ніна")
        time.sleep(2)
        server.sh(people("sign-out", NINA_TG), title="Her third phone lost too: signed out")
        e3 = epochs(server, NINA_TG)[NINA_TG]
        phones["4"] = Phone(NINA_TG, "Ніна")
        seen = answers(phones)
        log.write(f"\nHer number after each sign-out on main: {e1}, {e2}, {e3}. Her phones answer {seen}.")
        log.check(seen == {"1": 401, "2": 401, "3": 401, "4": 200} and CLOCK_FLOOR < e1 < e2 < e3,
                  "on main each sign-out raises her number to the clock's seconds, each above the last; the three "
                  "lost phones refused, the fourth works")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the nights")
        log.check(pulled.returncode == 0 and {update_night, main_night} <= set(nights(collected)),
                  f"the owner's computer holds the update's backup {update_night} and main's night {main_night}")

        # --- case A: going back whole at main's code ------------------------------
        log.write(f"\n# Case A. Going back whole on the same server to main's night {main_night}, at main's code; "
                  "step 8 as printed now: one sign-out made again for each person a line names")
        shutil.copy(open_night(log, owner_pc, collected, main_night), server.infra / "backups/birka.dump")
        parts = way_three(srv, new)
        log.check(len(parts) == 3, f"the block has its two `# here` lines ({len(parts)} parts)")
        server.sh(parts[0], title="The block to its first `# here`", timeout=2400, tail=12)
        listing = server.psql(ACCESS.format(taken=taken_at(main_night)),
                              title="Here, while the database can still be read: step 8's query, with the night's time")
        lines = signed_out_lines(listing)
        log.check(lines == [e2, e3], f"step 8 lists two `people.signed_out` lines for Ніна since the night, each "
                                     f"naming her number after it: {lines}")
        server.sh(parts[1], title="The block to its second `# here`: the database removed, restored, its rights",
                  timeout=1200, tail=12)
        restored = epochs(server, NINA_TG)[NINA_TG]
        server.sh(people("sign-out", NINA_TG) + "\n" + LIST,
                  title="Here, before the API starts: step 8's people: Ніна signed out once, as step 8 now says")
        e4 = epochs(server, NINA_TG)[NINA_TG]
        server.sh(parts[2], title="The block's end: start, readiness", timeout=600, tail=6)
        log.check(running(server) == (new, f"{HEAD}/{HEAD}"), f"the API runs `{new}` on schema `{HEAD}`")
        seen = answers(phones)
        phones["5"] = Phone(NINA_TG, "Ніна")
        log.write(f"\nHer number: the night's {restored} on the restored database; {e4} after the one sign-out. Her "
                  f"phones answer {seen}; a new sign-in {phones['5'].signed_in}.")
        log.check(restored == e1 and e4 > e3 and seen == {"1": 401, "2": 401, "3": 401, "4": 401}
                  and phones["5"].signed_in == 200 and me(phones["5"]) == 200,
                  "case A: one sign-out made again ends every phone signed in before it, those since the night too; "
                  "she signs in again at once")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")
        time.sleep(2)
        server.sh(people("sign-out", NINA_TG), title="On the restored server her fourth phone is found lost after "
                                                    "all: signed out (on main)")
        e5 = epochs(server, NINA_TG)[NINA_TG]
        phones["6"] = Phone(NINA_TG, "Ніна")
        log.check(me(phones["5"]) == 401 and me(phones["6"]) == 200 and e5 > e4,
                  "her fifth phone refused, she holds a sixth")

        # --- case B: going back whole to the old release --------------------------
        log.write(f"\n# Case B. Going back whole on the same server to the update's backup {update_night}, at "
                  f"`{OLD}`'s code; step 8 as printed now for a release from before 2026-12-10: each line made "
                  "again, one by one")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the nights")
        shutil.copy(open_night(log, owner_pc, collected, update_night), server.infra / "backups/birka.dump")
        parts = way_three(srv, OLD)
        server.sh(parts[0], title="The block to its first `# here`", timeout=2400, tail=12)
        listing = server.psql(ACCESS.format(taken=taken_at(update_night)),
                              title="Here: step 8's query, with the update's backup's time")
        lines = signed_out_lines(listing)
        log.write(f"\nStep 8's `people.signed_out` lines since the update's backup name the numbers {lines}.")
        server.sh(parts[1], title="The block to its second `# here`: the database removed, restored, its rights",
                  timeout=1200, tail=12)
        restored = epochs(server, NINA_TG)[NINA_TG]
        server.sh("\n".join([people("sign-out", NINA_TG)] * len(lines) + [LIST]),
                  title=f"Here, before the API starts: each `people.signed_out` line made again, one by one "
                        f"({len(lines)}), with `{OLD}`'s `scripts.people`")
        made_again = epochs(server, NINA_TG)[NINA_TG]
        server.sh(parts[2], title="The block's end: start, readiness", timeout=600, tail=6)
        log.check(running(server) == (OLD, f"{HEAD}/{HEAD}"), f"the API runs `{OLD}` on schema `{HEAD}`")
        seen = answers(phones)
        log.write(f"\nHer number: {restored} on the restored database; {made_again} after the {len(lines)} sign-outs "
                  f"made again. Her phones answer {seen} (1-5 lost, 6 hers).")
        log.check(restored == 0 and lines == [e1, e4, e5] and all(seen[k] == 401 for k in ("1", "2", "3", "4", "5")),
                  "case B: on the old release, each line made again ends every lost phone")
        reaching = {k: v for k, v in seen.items() if v == 200 and k != "6"}
        if reaching:
            log.write(f"\n**Lost phones that still work: {sorted(reaching)}.** Each signed in after a sign-out made "
                      f"on main, so its sign-in carries a number of the clock's seconds (above {CLOCK_FLOOR}); "
                      f"`{OLD}`'s sign-out raises the restored number by one, to {made_again}.")

        log.write("\n## What reaches them on the old release (an observation, not a runbook step)")
        server.psql(f"UPDATE app_user SET session_epoch = greatest(session_epoch + 1, floor(extract(epoch FROM "
                    f"now() - timestamptz '2026-01-01 00:00:00+00'))::int) WHERE telegram_user_id = {NINA_TG} "
                    "RETURNING session_epoch;",
                    title="Her number raised in `psql` as main's code raises it")
        seen = answers(phones)
        phones["7"] = Phone(NINA_TG, "Ніна")
        log.write(f"\nHer phones answer {seen}; a new sign-in {phones['7'].signed_in}.")
        log.check(all(v == 401 for v in seen.values()) and phones["7"].signed_in == 200 and me(phones["7"]) == 200,
                  "raised to the clock's seconds, every phone of hers is refused, and she signs in again on the old "
                  "release")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        if server is not None:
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

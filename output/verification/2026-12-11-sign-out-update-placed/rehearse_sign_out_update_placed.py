"""Restoring's step 8 for the code of a release up to `55ab96c`, as #277
placed it, and for two people (sign-out-after-restore-rehearsal-2026-12-10-
report.md, «Not rehearsed»: the `UPDATE` was run there with the server up,
for one person):

A. **The `UPDATE` as printed, before the API starts.** Going back whole to
   `55ab96c` after the update, the runbook's own `UPDATE` (read from
   `backup-restore-runbook.md`, `<each one signed out>` filled in) is run
   at the block's second `# here`, once, for both people, before the
   server starts. From the server's first answer every phone of theirs
   should be refused, the lost ones and those they hold; each signs in
   again at once.
B. **Step 8's check.** Then, in the same `psql`, step 8's `SELECT`: each
   person's number should be at least the `session_epoch` their last
   `people.signed_out` line names.

The server is installed at `55ab96c` with Ніна and Віра, sellers of MAIN,
takes a night and is updated to main by the runbook's block (its first
line backs it up: the backup going back goes to). On main Ніна's phones
are lost twice and Віра's once, each signed out; each holds the phone
signed in after.

Compose project `birka-restore-check`, Caddy on this Mac's loopback
(58180/58543), nothing else published. The phones are the API through
Caddy, signed in as Telegram signs them, with the tests' fake bot token.
Test secrets are made for the run and kept out of the log. This project's
images are removed at the end; the build cache stays.

Usage: rehearse_sign_out_update_placed.py <evidence dir>   (Python 3.10+, httpx)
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


# The 2026-12-10 pair, and through it the 2026-12-07 restore rehearsal's
# helpers, with this project and its ports.
soar = _load("sign_out_after_restore",
             HERE.parent / "2026-12-10-sign-out-after-restore/rehearse_sign_out_after_restore.py")
gaps, deeper = soar.gaps, soar.deeper
PROJECT, HTTP, HTTPS, OVERRIDE, READY = gaps.PROJECT, gaps.HTTP, gaps.HTTPS, gaps.OVERRIDE, gaps.READY
assert PROJECT == "birka-restore-check" and HTTPS == 58543
Log, Server, Phone, collect, nights = gaps.Log, gaps.Server, gaps.Phone, gaps.collect, gaps.nights
REPO, DOCKER_BIN, BOT_TOKEN, NINA_TG, VIRA_TG = gaps.REPO, gaps.DOCKER_BIN, gaps.BOT_TOKEN, gaps.NINA_TG, gaps.VIRA_TG
SEED, grant, people, LIST, ACCESS = gaps.SEED, gaps.grant, gaps.people, gaps.LIST, gaps.ACCESS
running, taken_at, open_night, way_three, epochs, NIGHT, HEAD = (gaps.running, gaps.taken_at, gaps.open_night,
                                                                 gaps.way_three, gaps.epochs, gaps.NIGHT, gaps.HEAD)
OLD, CLOCK_FLOOR, me, answers = soar.OLD, soar.CLOCK_FLOOR, soar.me, soar.answers
WORK = gaps.HOME / ".cache/birka-runtime/rehearsal-sign-out-update-placed-1211"
deeper.WORK = gaps.WORK = soar.WORK = WORK
RESTORE_RUNBOOK = REPO / ".ai/project-memory/backup-restore-runbook.md"
WHO = {NINA_TG: "Ніна", VIRA_TG: "Віра"}


def step_8_sql() -> tuple[str, str]:
    """Restoring's step 8 as printed: the `UPDATE` for the code of a release
    up to `55ab96c`, and the `SELECT` that checks it, each a ```sql block."""
    blocks = [b.split("```", 1)[0] for b in RESTORE_RUNBOOK.read_text().split("```sql\n")[1:]]
    update = next(b for b in blocks if b.lstrip().startswith("UPDATE app_user"))
    check = next(b for b in blocks if b.lstrip().startswith("SELECT telegram_user_id, session_epoch FROM app_user"))
    return tuple(" ".join(l.strip() for l in b.strip().splitlines()) for b in (update, check))


def last_lines(listing: str) -> dict[int, int]:
    """Step 8's listing: for each person a `people.signed_out` line names, the
    `session_epoch` their last line names (the number after it)."""
    last: dict[int, int] = {}
    for line in listing.splitlines():
        if "|people.signed_out|" in line:
            after = json.loads(line.split("|", 3)[3])
            last[int(after["telegram_user_id"])] = int(after["session_epoch"])
    return last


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
    update_sql, check_sql = step_8_sql()
    signed_out = f"{NINA_TG}, {VIRA_TG}"
    srv = WORK / "server/srv/birka"
    server: Server | None = Server(log, srv, override)
    log.write(f"# Rehearsal: restoring's step 8 at `{OLD}`, its `UPDATE` placed before the API starts, for two "
              f"people\n\nStarted {time.strftime('%Y-%m-%d %H:%M:%S %Z')}, main at `{new}`. Compose project "
              f"`{PROJECT}`, Caddy on loopback {HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of "
              "the compose network but Caddy's loopback.\n\nStep 8's two statements, as printed in "
              f"`backup-restore-runbook.md`:\n\n```sql\n{update_sql}\n{check_sql}\n```")
    try:
        # --- part 1: installed at the old release ------------------------------
        log.write(f"\n# Part 1. Installed at `{OLD}`; Ніна and Віра, sellers of MAIN; a night")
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
        server.sh(SEED + "\n" + grant(NINA_TG, "--store MAIN", "SELLER", "Ніна") + "\n"
                  + grant(VIRA_TG, "--store MAIN", "SELLER", "Віра") + "\n" + LIST,
                  title="Install steps 6 and 7: the owner and the places; Ніна and Віра, sellers of MAIN")
        phones = {"Ніна 1": Phone(NINA_TG, "Ніна"), "Віра 1": Phone(VIRA_TG, "Віра")}
        server.sh(NIGHT, title="A night at the old release (cron's command, by hand)")
        log.check(all(p.signed_in == 200 for p in phones.values()) and set(answers(phones).values()) == {200},
                  "each signed in on the old release")

        # --- part 2: the update to main ------------------------------------------
        log.write(f"\n# Part 2. The update to main, `{new}`, by the runbook's block")
        deeper.update(server, new, title=f"The update to `{new}`, its block (its first line backs up the state being "
                                         "left)")
        update_night = nights(server.infra / "backups")[-1]
        log.check(running(server) == (new, f"{HEAD}/{HEAD}") and set(answers(phones).values()) == {200},
                  f"the API runs `{new}`; both phones still work; the update's backup is {update_night}")

        # --- part 3: on main, phones lost ------------------------------------------
        log.write("\n# Part 3. On main: Ніна's phone lost, then her next; Віра's lost once; each holds the next")
        for who, tg, phone in (("Ніна", NINA_TG, "Ніна 2"), ("Віра", VIRA_TG, "Віра 2"), ("Ніна", NINA_TG, "Ніна 3")):
            time.sleep(2)
            server.sh(people("sign-out", tg), title=f"{who}'s phone lost: signed out (on main)")
            phones[phone] = Phone(tg, who)
        seen = answers(phones)
        numbers = epochs(server, NINA_TG, VIRA_TG)
        log.write(f"\nTheir numbers on main: {numbers}. Their phones answer {seen}.")
        log.check(seen == {"Ніна 1": 401, "Віра 1": 401, "Ніна 2": 401, "Віра 2": 200, "Ніна 3": 200}
                  and all(n > CLOCK_FLOOR for n in numbers.values()),
                  "on main each sign-out raises the number to the clock's seconds; the lost phones refused, each "
                  "holds the next")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the nights")
        log.check(pulled.returncode == 0 and update_night in nights(collected),
                  f"the owner's computer holds the update's backup {update_night}")

        # --- going back whole to the old release --------------------------------------
        log.write(f"\n# Part 4. Going back whole on the same server to the update's backup {update_night}, at "
                  f"`{OLD}`'s code; step 8 as printed for that code")
        shutil.copy(open_night(log, owner_pc, collected, update_night), server.infra / "backups/birka.dump")
        parts = way_three(srv, OLD)
        log.check(len(parts) == 3, f"the block has its two `# here` lines ({len(parts)} parts)")
        server.sh(parts[0], title="The block to its first `# here`", timeout=2400, tail=12)
        listing = server.psql(ACCESS.format(taken=taken_at(update_night)),
                              title="Here, while the database can still be read: step 8's query, with the backup's "
                                    "time")
        last = last_lines(listing)
        log.write(f"\nThe last `people.signed_out` line of each person names: {last}")
        server.sh(parts[1], title="The block to its second `# here`: the database removed, restored, its rights",
                  timeout=1200, tail=12)
        restored = epochs(server, NINA_TG, VIRA_TG)
        raised = server.psql(update_sql.replace("<each one signed out>", signed_out) + "\n" + "SELECT 'raised';",
                             title="Here, before the API starts: step 8's `UPDATE`, as printed, once, for both")
        checked = server.psql(check_sql.replace("<each one signed out>", signed_out),
                              title="Step 8's check, in the same `psql`")
        now = {int(l.split("|")[0]): int(l.split("|")[1]) for l in checked.splitlines() if "|" in l}
        log.write(f"\nRestored: {restored}. Step 8's check after the `UPDATE`: {now}.")
        log.check("UPDATE 2" in raised or raised.endswith("raised"),
                  f"the `UPDATE` ran before the API, for both people: `{raised}`")
        server.sh(parts[2], title="The block's end: start, readiness", timeout=600, tail=6)
        log.check(running(server) == (OLD, f"{HEAD}/{HEAD}"), f"the API runs `{OLD}` on schema `{HEAD}`")

        # --- case A ----------------------------------------------------------------
        log.write("\n# Case A. Their phones, from the server's first answer")
        seen = answers(phones)
        again = {"Ніна 4": Phone(NINA_TG, "Ніна"), "Віра 3": Phone(VIRA_TG, "Віра")}
        log.write(f"\nTheir phones answer {seen}; new sign-ins {({k: p.signed_in for k, p in again.items()})}, "
                  f"then {answers(again)}.")
        log.check(set(seen.values()) == {401} and {p.signed_in for p in again.values()} == {200}
                  and set(answers(again).values()) == {200},
                  "case A: from the server's first answer every phone of both is refused, the three lost and the "
                  "two they held; each signs in again at once, on the old release")

        # --- case B ----------------------------------------------------------------
        log.write("\n# Case B. Step 8's check")
        log.check(set(last) == {NINA_TG, VIRA_TG} and all(now.get(tg, 0) >= n for tg, n in last.items())
                  and all(now[tg] > restored[tg] for tg in now),
                  f"case B: each person's number ({now}) is at least the one their last line names ({last}), and "
                  f"above the restored one ({restored})")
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

"""Mistakes with the owner's key (the 2026-12-19 rehearsal of a copy damaged
otherwise, «Not rehearsed»: «A key copied wrong, or the public key mistyped
in `.env`: only a lost key was tried»), the 2026-12-19 pick «Key mistakes»:

K1. **The public key mistyped in `.env`** (backup runbook, setting it up,
    2). Two ways: a character short, which the night's own check refuses
    before anything is written; and a character changed, which has the
    shape of a key but not its checksum, so only `age` refuses it, after
    the copy is made and drilled. What the night does, what it leaves on
    the server's disk, what the collector and the owner's «Резервні копії»
    status say.
K2. **Someone else's public key** in `.env`, a real one: every night holds,
    and only the owner, opening a night, can tell. Then the owner's own key
    back, and the night opened once on the owner's computer, as a check.
K3. **The owner's key file copied wrong** (setting it up, 1: «Keep the key
    file in the password manager, and print it or copy it to a USB
    stick»): a character changed, and the key's own line missing. What
    `age` says at restoring for real's step 2.

The mistakes are the rehearsal's own (staging): `.env` edited, the key file
edited, a second key made with `age-keygen` as «the administrator's».

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
owner's computer is a folder on this Mac; `age` runs in the ops image.

Usage: rehearse_key_mistakes.py <evidence dir>   (Python 3.10+, httpx)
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


cdo = _load("copy_damaged_otherwise", HERE.parent / "2026-12-19-copy-damaged-otherwise/"
            "rehearse_copy_damaged_otherwise.py")
obd = _load("older_night_big_dump", HERE.parent / "2026-12-19-older-night-big-dump/"
            "rehearse_older_night_big_dump.py")
ond, rcm, ne, kr, ksc = cdo.ond, cdo.rcm, cdo.ne, cdo.kr, cdo.ksc
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643
Log, Server, collect, nights = rcm.Log, rcm.Server, rcm.collect, rcm.nights
REPO, DOCKER_BIN, OPS_IMAGE = rcm.REPO, rcm.DOCKER_BIN, kr.OPS_IMAGE
running, kyiv_now = rcm.running, rcm.kyiv_now
age_open, said, NO_IDENTITY = cdo.age_open, cdo.said, cdo.NO_IDENTITY
STATUS = obd.STATUS
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-key-mistakes-1219"
for module in (cdo, obd, ond, rcm, ne, ne.pages, kr.gbp, ne.kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, ne.bsm, ne.bc.bos,
               ne.bc, ne.kn, ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
KEY = "BIRKA_BACKUP_AGE_RECIPIENTS"
# The night by hand, its own exit kept (the earlier runs' `NIGHT` ends with `cat`).
# The server's shell stops at a failing line (`set -e`): the exit taken in a list.
NIGHT = ("docker compose --profile ops run --rm ops && code=0 || code=$?\necho \"the night exited $code\"\n"
         "cat backups/last-run.json; echo")
ALPHABET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


def keygen(owner_pc: Path, name: str) -> str:
    """A key made as setting it up, 1 makes it; its public half."""
    made = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v", f"{owner_pc}:/owner",
                           "--entrypoint", "age-keygen", OPS_IMAGE, "-o", f"/owner/{name}"],
                          capture_output=True, text=True, check=True)
    return next(l.split(": ", 1)[1].strip() for l in (made.stderr + made.stdout).splitlines()
                if "public key:" in l.lower())


def last_run(server: Server) -> dict:
    return json.loads((server.infra / "backups/last-run.json").read_text())


def state(server: Server) -> str:
    """The watcher's `--status` (exit 1 unless OK, by design)."""
    done = server.sh(STATUS, title="What the watcher says («Резервні копії»'s state)", release=False, tail=20,
                     expect=None)
    return json.loads(next(l for l in done.stdout.splitlines() if l.startswith("{"))).get("state", "")


def told(server: Server) -> list[str]:
    """What the owner has been queued about the backups, by kind."""
    return server.psql("SELECT kind || ' | ' || status || ' | ' || replace(text, E'\\n', ' / ') FROM "
                       "backup_alert ORDER BY kind, key;", title="The owner's backup messages").splitlines()


def look(server: Server) -> None:
    """The watcher's next look, without waiting its 10 minutes."""
    server.sh("docker compose restart backup-watch && sleep 20 && docker compose logs --since 30s backup-watch "
              "| grep -E 'told|backup_watch' | tail -5", title="The watcher's next look (started again)",
              release=False, expect=None, tail=8)


def night(server: Server, title: str) -> tuple[int, dict]:
    done = server.sh(NIGHT, title=title, timeout=900, tail=40)
    code = int(next(l for l in done.stdout.splitlines() if l.startswith("the night exited")).split()[-1])
    return code, last_run(server)


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    here = owner_pc / "birka-backups"
    here.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(rcm.OVERRIDE)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    for line in (f"{KEY}=age1…the owner's public key…",
                 "Keep the key file in the password manager, and print it or copy it to a USB stick kept somewhere "
                 "else.", "age --decrypt -i birka-backup-key.txt -o birka.dump birka-<time>.dump.age"):
        ond.printed(line)
    log.write(f"# Rehearsal: mistakes with the owner's key — the public key mistyped or someone else's on the server, "
              f"the key file copied wrong\n\nMain, `{commit}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose "
              f"project `{PROJECT}`, Caddy on 127.0.0.1:{HTTP}/{HTTPS}; `edge` and `data` internal; test secrets. The "
              "owner's computer is a folder on this Mac; `age` runs in the ops image. Public keys are logged (not "
              "secret); no private key is.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    backups = server.infra / "backups"
    try:
        # --- part 1: installed; a night collected and opened ------------------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{commit}`; a night, collected, opened with the owner's key")
        kr.install_at(log, server, srv, owner_pc, commit)
        kr.seed(server)
        owners = server.env_value(KEY)
        code, n1_run = night(server, "A night (cron's command, by hand)")
        n1 = nights(backups)[-1]
        collect(log, srv, backups, here, f"The owner's computer collects `{n1}`")
        ksc.open_night(log, owner_pc, here, n1)
        (owner_pc / "birka.dump").unlink()
        log.check(running(server)[0] == commit and code == 0 and n1_run["ok"] is True,
                  f"the API runs `{commit}`; `{n1}` held and opens with the owner's key (`{owners[:12]}…`)")

        # --- part 2 (K1): the public key mistyped ------------------------------------------------------------------
        log.write("\n# Part 2 (K1). The public key mistyped in `.env`: first a character short, then a character "
                  "changed")
        server.set_env(KEY, owners[:-1])
        log.write(f"\n`.env`: `{KEY}={owners[:-1]}` (a character short).")
        files = sorted(p.name for p in backups.iterdir())
        code, run_a = night(server, "The night, the key a character short")
        look(server)
        said_a, told_a = state(server), told(server)
        log.check(code == 2 and run_a == n1_run and sorted(p.name for p in backups.iterdir()) == files
                  and said_a == "OK" and not told_a,
                  f"the night refuses the key before it starts (exit {code}): nothing written, `last-run.json` still "
                  f"the night before's; the watcher says `{said_a}` and the owner is told nothing")
        server.psql("UPDATE backup_run SET started_at = started_at - interval '27 hours', finished_at = finished_at - "
                    "interval '27 hours' WHERE finished_at = (SELECT max(finished_at) FROM backup_run);\n"
                    "SELECT finished_at FROM backup_run ORDER BY finished_at DESC LIMIT 1;",
                    title="Staging: the next day — the last night recorded moved 27 hours back")
        code_a2, _ = night(server, "The next night, the key still a character short")
        look(server)
        said_a2, told_a2 = state(server), told(server)
        log.check(code_a2 == 2 and said_a2 == "OVERDUE" and any(t.startswith("OVERDUE | ") for t in told_a2),
                  f"only when the last night recorded is 26 hours old does the watcher say `{said_a2}`; the owner is "
                  f"told: {told_a2}")

        i = ALPHABET.index(owners[-1])
        changed = owners[:-1] + ALPHABET[(i + 1) % len(ALPHABET)]
        server.set_env(KEY, changed)
        log.write(f"\n`.env`: `{KEY}={changed}` (its last character changed: a key's shape, not its checksum).")
        code, run_b = night(server, "The night, a character of the key changed")
        n2 = run_b.get("archive", "").removesuffix(".dump")
        server.sh(f"ls -l backups/{n2}*", title="What it left on the server's disk", release=False)
        took = collect(log, srv, backups, here, "The owner's computer runs its collector")
        look(server)
        said_b, told_b = state(server), [t for t in told(server) if t.startswith("FAILED | ")]
        plain = backups / f"{n2}.dump"
        detail = " ".join(p.get("detail", "") for p in run_b.get("problems", []))
        log.check(code == 1 and run_b.get("ok") is False and "encryption failed, the plaintext is kept" in detail
                  and plain.exists() and oct(plain.stat().st_mode & 0o777) == "0o600"
                  and not (backups / f"{n2}.dump.age").exists() and said_b == "FAILED" and told_b,
                  f"the night is made and drilled, then fails at `age` (exit {code}): «{detail[:220]}»; its plaintext "
                  f"copy stays on the server, `-rw-------`, beside no encrypted one; the watcher says `{said_b}`, "
                  f"and the owner is told: {told_b}")
        brought = sorted(p.name for p in here.glob(f"{n2}*"))
        picked = ond.newest_ok(here)
        log.write(f"\nOn the owner's computer, of `{n2}`: {brought}. Restoring for real, step 1, as printed, picks "
                  f"`{picked}`.")
        log.check(took.returncode == 0 and "damaged or missing" in took.stdout and not (here / f"{n2}.dump.age").exists()
                  and picked == n2,
                  f"the collector brings its manifest and drill report and says nothing (exit {took.returncode}); "
                  f"step 1, as printed, picks `{n2}`, its drill `\"ok\": true`, whose archive was never made")
        server.set_env(KEY, owners)
        code, n3_run = night(server, "The owner's key back; the night by hand")
        n3 = nights(backups)[-1]
        server.sh(f"ls -l backups/{n2}* || true", title=f"`{n2}`'s plaintext after a good night", release=False,
                  expect=None)
        log.write(f"\nAfter a good night `{n2}`'s plaintext is still there: {plain.exists()} (the night's files are "
                  "kept as every night's are: 7 days).")
        collect(log, srv, backups, here, f"The owner's computer collects `{n3}`")
        ksc.open_night(log, owner_pc, here, n3)
        (owner_pc / "birka.dump").unlink()

        # --- part 3 (K2): someone else's key ---------------------------------------------------------------------------
        log.write("\n# Part 3 (K2). Someone else's public key in `.env` (staging: a second key, «the administrator's»)")
        theirs = keygen(WORK, "administrators-key.txt")
        server.set_env(KEY, theirs)
        log.write(f"\n`.env`: `{KEY}={theirs}`.")
        code, n4_run = night(server, "The night, someone else's key")
        n4 = nights(backups)[-1]
        quiet = collect(log, srv, backups, here, f"The owner's computer collects `{n4}`")
        said_c = state(server)
        refused = age_open(owner_pc, here / f"{n4}.dump.age")
        log.write(f"\nRestoring for real, step 2, on `{n4}` with the owner's key: `age` exits {refused.returncode}: "
                  f"`{said(refused)}`")
        (owner_pc / "birka.dump").unlink(missing_ok=True)
        log.check(code == 0 and n4_run["ok"] is True and quiet.returncode == 0 and refused.returncode != 0
                  and NO_IDENTITY in refused.stderr and said_c == "OK",
                  f"every check holds — the night, its drill, the collector, the watcher (`{said_c}`) — and only the "
                  "owner's key, opening it, "
                  f"says «{NO_IDENTITY}»")
        server.set_env(KEY, owners)
        code, n5_run = night(server, "The owner's key back; the first night under it by hand")
        n5 = nights(backups)[-1]
        collect(log, srv, backups, here, f"The owner's computer collects `{n5}`")
        ksc.open_night(log, owner_pc, here, n5)
        (owner_pc / "birka.dump").unlink()
        log.check(code == 0 and n5_run["ok"] is True, f"with the owner's key back, `{n5}` opens on the owner's "
                                                       "computer: the check that tells the key is the owner's")

        # --- part 4 (K3): the key file copied wrong ----------------------------------------------------------------
        log.write("\n# Part 4 (K3). The owner's key file copied wrong")
        key = owner_pc / "birka-backup-key.txt"
        good = key.read_text()
        secret = next(l for l in good.splitlines() if l.startswith("AGE-SECRET-KEY-"))
        words = {}
        bad_char = secret[:-2] + ("Q" if secret[-2] != "Q" else "P") + secret[-1]
        for name, text in (("a character changed", good.replace(secret, bad_char)),
                           ("its key line missing", "\n".join(l for l in good.splitlines()
                                                              if not l.startswith("AGE-SECRET-KEY-")) + "\n")):
            key.write_text(text)
            done = age_open(owner_pc, here / f"{n5}.dump.age")
            words[name] = (done.returncode, said(done))
            log.write(f"\nThe key file, {name}: `age` exits {done.returncode}: `{said(done)}`")
            (owner_pc / "birka.dump").unlink(missing_ok=True)
        key.write_text(good)
        ksc.open_night(log, owner_pc, here, n5)
        (owner_pc / "birka.dump").unlink()
        log.check(all(c != 0 and NO_IDENTITY not in w and "payload chunk" not in w for c, w in words.values()),
                  "a key file copied wrong is refused in words of its own, not a damaged copy's nor a lost key's: "
                  + "; ".join(f"{k}: «{w.splitlines()[0]}»" for k, (_, w) in words.items())
                  + "; the right copy opens it")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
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

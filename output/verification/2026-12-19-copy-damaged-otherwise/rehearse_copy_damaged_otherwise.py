"""A copy on the owner's computer damaged or missing, and nights encrypted
to a key the owner no longer has (the 2026-12-19 rehearsal of an older night
from five years of data, «Not rehearsed»: «A copy damaged otherwise:
missing, opened with the wrong key, or damaged on the server»), the
2026-12-19 pick «Copy damaged otherwise»:

C1. **The collector's «DAMAGED OR MISSING».** The backup runbook says what
    it means and what to do: «that archive does not match its manifest, and
    is never collected again on its own. Delete that night's files here
    (`birka-<time>.*`) and run again: it is collected again while the
    server still has it.» No rehearsal ran it. Here: a copy damaged here
    (4 KiB of it zeroed, as a disk fault would; staging); a copy missing
    here; and one missing here whose night the server no longer has
    (staging: its files deleted on the server, as its prune deletes them).
C2. **A key the owner no longer has.** The owner's key lost (staging: its
    file deleted), a new one made by the backup runbook's setting-up step 1
    and put on the server by its step 2. Restoring for real's steps 1 and 2
    before any night under the new key, and after the night step 2 takes by
    hand. The runbooks say nothing of a new key.

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
owner's computer is a folder on this Mac; `age` runs in the ops image (no
installs on this Mac), as before.

Usage: rehearse_copy_damaged_otherwise.py <evidence dir>   (Python 3.10+, httpx)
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


# Pair A of 2026-12-19: the runbooks as printed, restoring for real's step 1;
# through it the install, the night, the owner's computer.
ond = _load("older_night_failed_disk", HERE.parent / "2026-12-19-older-night-failed-disk/"
            "rehearse_older_night_failed_disk.py")
rcm, ne, kr, ksc = ond.rcm, ond.ne, ond.kr, ond.ksc
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643
Log, Server, collect, nights = rcm.Log, rcm.Server, rcm.collect, rcm.nights
REPO, DOCKER_BIN, NIGHT = rcm.REPO, rcm.DOCKER_BIN, rcm.NIGHT
running, kyiv_now = rcm.running, rcm.kyiv_now
OPS_IMAGE = kr.OPS_IMAGE
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-copy-damaged-otherwise-1219"
for module in (ond, rcm, ne, ne.pages, kr.gbp, ne.kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, ne.bsm, ne.bc.bos, ne.bc,
               ne.kn, ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
DAMAGED = "DAMAGED OR MISSING"
RECIPE = ("`DAMAGED OR MISSING: …dump.age`: that archive does not match its manifest, and is never collected again "
          "on its own. Delete that night's files here (`birka-<time>.*`) and run again: it is collected again while "
          "the server still has it.")
FIRST_NIGHT = "docker compose --profile ops run --rm ops          # the first night, by hand"
NO_IDENTITY = "no identity matched any of the recipients"


def zero_middle(path: Path) -> None:
    """4 KiB in the middle of the file zeroed, as a disk fault would."""
    size = path.stat().st_size
    with path.open("r+b") as f:
        f.seek(size // 2)
        f.write(b"\0" * 4096)


def age_open(owner_pc: Path, archive: Path) -> subprocess.CompletedProcess[str]:
    """Restoring for real's step 2 with the key the owner has now."""
    return subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v", f"{owner_pc}:/owner",
                           "--entrypoint", "age", OPS_IMAGE, "--decrypt", "-i", "/owner/birka-backup-key.txt", "-o",
                           "/owner/birka.dump", f"/owner/{archive.relative_to(owner_pc)}"],
                          capture_output=True, text=True)


def said(done: subprocess.CompletedProcess[str]) -> str:
    return (done.stdout + done.stderr).strip()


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
    for line in (RECIPE, FIRST_NIGHT, "1. Pick the newest night whose `birka-<time>.drill.json` says `\"ok\": true`.",
                 "age --decrypt -i birka-backup-key.txt -o birka.dump birka-<time>.dump.age"):
        ond.printed(line)
    log.write(f"# Rehearsal: a copy damaged or missing on the owner's computer, and nights encrypted to a key the "
              f"owner no longer has\n\nMain, `{commit}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{HTTP}/{HTTPS}; `edge` and `data` internal; test secrets. The "
              "owner's computer is a folder on this Mac; `age` runs in the ops image.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    backups = server.infra / "backups"
    try:
        # --- part 1: installed; a night collected ------------------------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{commit}`; a night, collected")
        kr.install_at(log, server, srv, owner_pc, commit)
        kr.seed(server)
        server.sh(NIGHT, title="A night (cron's command, by hand)", timeout=900)
        n1 = nights(backups)[-1]
        first = collect(log, srv, backups, here, f"The owner's computer collects `{n1}`")
        log.check(running(server)[0] == commit and first.returncode == 0 and n1 in nights(here)
                  and "0 damaged or missing" in first.stdout,
                  f"the API runs `{commit}`; `{n1}` collected, whole")

        # --- part 2 (C1): a copy damaged here ------------------------------------------------------------------
        log.write(f"\n# Part 2 (C1). `{n1}`'s copy damaged on the owner's computer (staging: 4 KiB of it zeroed); "
                  "the collector run twice; then the runbook's line")
        archive = here / f"{n1}.dump.age"
        zero_middle(archive)
        runs = [collect(log, srv, backups, here, f"The collector, run {i} after the damage") for i in (1, 2)]
        log.check(all(r.returncode != 0 and f"{DAMAGED}: {archive}" in r.stderr
                      and "0 encrypted backups here are whole; 1 damaged or missing" in r.stdout for r in runs),
                  f"each run says `{DAMAGED}` of it and exits {[r.returncode for r in runs]}: it is not collected "
                  "again on its own")
        deleted = sorted(p.name for p in here.glob(f"{n1}.*"))
        for p in here.glob(f"{n1}.*"):
            p.unlink()
        log.write(f"\nAs the runbook says: «Delete that night's files here (`birka-<time>.*`) and run again»: "
                  f"{deleted}")
        again = collect(log, srv, backups, here, "The collector, run again")
        log.check(again.returncode == 0 and "1 encrypted backups here are whole; 0 damaged or missing" in again.stdout,
                  f"collected again, whole (exit {again.returncode})")
        ksc.open_night(log, owner_pc, here, n1)
        (owner_pc / "birka.dump").unlink()

        # --- part 3 (C1): a copy missing here; one missing whose night the server no longer has -----------------------
        log.write(f"\n# Part 3 (C1). `{n1}`'s archive missing on the owner's computer, its manifest and drill report "
                  "there; then another night missing here and gone from the server")
        archive.unlink()
        back = collect(log, srv, backups, here, f"The collector, `{n1}.dump.age` missing here")
        log.check(back.returncode == 0 and DAMAGED not in back.stderr and archive.exists()
                  and "1 encrypted backups here are whole; 0 damaged or missing" in back.stdout,
                  f"a copy missing here is collected again on its own while the server has it: exit "
                  f"{back.returncode}, nothing said of it")
        server.sh(NIGHT, title="Another night (cron's command, by hand)", timeout=900)
        n2 = nights(backups)[-1]
        collect(log, srv, backups, here, f"The owner's computer collects `{n2}`")
        server.sh(f"rm backups/{n2}.*", title=f"Staging: `{n2}` gone from the server, all its files, as its prune "
                                              "deletes a night", release=False)
        gone = here / f"{n2}.dump.age"
        gone.unlink()
        runs = [collect(log, srv, backups, here, f"The collector, `{n2}.dump.age` missing here and on the server, run "
                                                 f"{i}") for i in (1, 2)]
        for p in here.glob(f"{n2}.*"):
            p.unlink()
        cleared = collect(log, srv, backups, here, f"The runbook's line: `{n2}`'s files deleted here, run again")
        log.check(all(r.returncode != 0 and f"{DAMAGED}: {gone}" in r.stderr for r in runs)
                  and cleared.returncode == 0 and "0 damaged or missing" in cleared.stdout and n2 not in nights(here),
                  f"missing here and on the server, each run says `{DAMAGED}` of it and exits "
                  f"{[r.returncode for r in runs]}; with its files here deleted the run is clean (exit "
                  f"{cleared.returncode}) and the night is gone")

        # --- part 4 (C2): a new key ---------------------------------------------------------------------------------
        log.write("\n# Part 4 (C2). The owner's key lost (staging: its file deleted); a new one made and put on the "
                  "server, as setting up steps 1 and 2 say")
        (owner_pc / "birka-backup-key.txt").unlink()
        keygen = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age-keygen", OPS_IMAGE,
                                 "-o", "/owner/birka-backup-key.txt"], capture_output=True, text=True, check=True)
        recipient = next(l.split(": ", 1)[1].strip() for l in (keygen.stderr + keygen.stdout).splitlines()
                         if "public key:" in l.lower())
        server.set_env("BIRKA_BACKUP_AGE_RECIPIENTS", recipient)
        log.write("\nSetting up step 1, `age-keygen -o birka-backup-key.txt`, on the owner's computer; step 2, the "
                  "new public key as `BIRKA_BACKUP_AGE_RECIPIENTS` in `infra/.env` (a public key: not secret).")
        picked = ond.newest_ok(here)
        refused = age_open(owner_pc, here / f"{picked}.dump.age")
        drill = ond.night_files(here, picked)[1]
        log.write(f"\nRestoring for real, step 1, before any night under the new key: `{picked}` (its drill "
                  f"`\"ok\": {str(drill.get('ok')).lower()}`). Step 2 with the key the owner has: `age` exits "
                  f"{refused.returncode}: `{said(refused)}`")
        log.check(picked == n1 and refused.returncode != 0 and NO_IDENTITY in refused.stderr
                  and drill.get("ok") is True,
                  f"until a night under the new key, the newest night, its drill ok, cannot be opened: `age` says "
                  f"«{NO_IDENTITY}»")
        (owner_pc / "birka.dump").unlink(missing_ok=True)
        server.sh(f"{FIRST_NIGHT.split('#')[0].strip()}\ncat backups/last-run.json; echo",
                  title="Setting up step 2: the first night under the new key, by hand", timeout=900, tail=6)
        n3 = nights(backups)[-1]
        took = collect(log, srv, backups, here, f"The owner's computer collects `{n3}`")
        picked = ond.newest_ok(here)
        log.check(took.returncode == 0 and picked == n3, f"restoring for real's step 1 now picks `{n3}`")
        ksc.open_night(log, owner_pc, here, n3)
        old = age_open(owner_pc, here / f"{n1}.dump.age")
        log.write(f"\nThe night before the new key, `{n1}`, with the new key: `age` exits {old.returncode}: "
                  f"`{said(old)}`")
        (owner_pc / "birka.dump").unlink(missing_ok=True)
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

"""A night's archive damaged on the server after its night (the 2026-12-19
rehearsal of a copy damaged otherwise, «Not rehearsed»: «The server's own
copy damaged after its night: not tried»), the 2026-12-19 pick «Server
copy damaged»:

S1. **Damaged on the server after the owner's computer has it.** Nothing on
    the server reads an archive again after its night: no check there sees
    it. The owner's copy is whole; the collector never fetches a night it
    has.
S2. **Damaged on the server before the owner's computer collects it.** The
    collector fetches it damaged and says `DAMAGED OR MISSING`. The backup
    runbook's recipe: «Delete that night's files here (`birka-<time>.*`)
    and run again: it is collected again while the server still has it.»
    Collected again, it is the same damaged file. Whether the recipe ends
    it; what restoring for real's steps 1-2 take meanwhile; whether the
    next night's whole copy clears the line; and the server's copy deleted
    by the administrator, then the night's files here.

The damage (staging): 4 KiB in the middle of the archive zeroed, as a disk
fault would, on the server's disk.

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
owner's computer is a folder on this Mac; `age` runs in the ops image.

Usage: rehearse_server_copy_damaged.py <evidence dir>   (Python 3.10+, httpx)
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


# The same day's rehearsal of a copy damaged on the owner's computer: its
# damage, its `age`; through it the install, the night, the owner's computer.
cdo = _load("copy_damaged_otherwise", HERE.parent / "2026-12-19-copy-damaged-otherwise/"
            "rehearse_copy_damaged_otherwise.py")
ond, rcm, ne, kr, ksc = cdo.ond, cdo.rcm, cdo.ne, cdo.kr, cdo.ksc
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643
Log, Server, collect, nights = rcm.Log, rcm.Server, rcm.collect, rcm.nights
REPO, DOCKER_BIN, NIGHT = rcm.REPO, rcm.DOCKER_BIN, rcm.NIGHT
running, kyiv_now = rcm.running, rcm.kyiv_now
DAMAGED, zero_middle, age_open, said = cdo.DAMAGED, cdo.zero_middle, cdo.age_open, cdo.said
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-server-copy-damaged-1219"
for module in (cdo, ond, rcm, ne, ne.pages, kr.gbp, ne.kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, ne.bsm, ne.bc.bos, ne.bc,
               ne.kn, ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
RECIPE = "Delete that night's files here (`birka-<time>.*`) and run again: it is collected again while the server still has it."
STEP_2 = "If `age` ends with `age: error: failed to decrypt and authenticate payload chunk`, or the sum differs, the copy on this computer is damaged. Take the night before it whose drill says `\"ok\": true`"
CHUNK = "failed to decrypt and authenticate payload chunk"


def night(log: Log, server: Server, title: str) -> str:
    server.sh(NIGHT, title=title, timeout=900)
    return nights(server.infra / "backups")[-1]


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
    for line in (RECIPE, STEP_2, "1. Pick the newest night whose `birka-<time>.drill.json` says `\"ok\": true`."):
        ond.printed(line)
    log.write(f"# Rehearsal: a night's archive damaged on the server after its night\n\nMain, `{commit}`; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{HTTP}/{HTTPS}; "
              "`edge` and `data` internal; test secrets. The owner's computer is a folder on this Mac; `age` runs in "
              "the ops image. The damage (staging): 4 KiB in the middle of an archive zeroed on the server's disk, "
              "as a disk fault would.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    backups = server.infra / "backups"
    try:
        # --- part 1: installed; a night collected ------------------------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{commit}`; a night, collected")
        kr.install_at(log, server, srv, owner_pc, commit)
        kr.seed(server)
        n1 = night(log, server, "A night (cron's command, by hand)")
        first = collect(log, srv, backups, here, f"The owner's computer collects `{n1}`")
        log.check(running(server)[0] == commit and first.returncode == 0 and n1 in nights(here),
                  f"the API runs `{commit}`; `{n1}` collected, whole")

        # --- part 2 (S1): damaged on the server after the owner's computer has it ---------------------------------
        log.write(f"\n# Part 2 (S1). `{n1}`'s archive damaged on the server, the owner's computer having it")
        zero_middle(backups / f"{n1}.dump.age")
        server.sh(f"ls -l backups/{n1}.*; shasum -a 256 backups/{n1}.dump.age; "
                  f"grep encrypted_sha256 backups/{n1}.json", title="On the server: the night's files, its archive's "
                                                                     "sum and the one its manifest recorded",
                  release=False)
        quiet = collect(log, srv, backups, here, "The collector, the server's copy damaged")
        ksc.open_night(log, owner_pc, here, n1)
        (owner_pc / "birka.dump").unlink()
        log.check(quiet.returncode == 0 and DAMAGED not in quiet.stderr
                  and "1 encrypted backups here are whole; 0 damaged or missing" in quiet.stdout,
                  "the owner's copy stays whole and opens; the collector says nothing of the server's: it never "
                  "fetches a night it has")

        # --- part 3 (S2): damaged on the server before the owner's computer collects it ----------------------------
        log.write("\n# Part 3 (S2). The next night's archive damaged on the server before the owner's computer "
                  "collects it; the runbook's recipe")
        n2 = night(log, server, "The next night (cron's command, by hand)")
        zero_middle(backups / f"{n2}.dump.age")
        damaged = here / f"{n2}.dump.age"
        caught = collect(log, srv, backups, here, f"The owner's computer collects `{n2}`")
        tries = []
        for i in (1, 2):
            for p in here.glob(f"{n2}.*"):
                p.unlink()
            tries.append(collect(log, srv, backups, here, f"The recipe, {i}: `{n2}`'s files deleted here, run again"))
        log.check(caught.returncode != 0 and f"{DAMAGED}: {damaged}" in caught.stderr
                  and all(t.returncode != 0 and f"{DAMAGED}: {damaged}" in t.stderr for t in tries),
                  f"it arrives damaged and is said (exit {caught.returncode}); the recipe fetches the same damaged "
                  f"file each time, and the line comes back: exits {[t.returncode for t in tries]}")

        picked = ond.newest_ok(here)
        refused = age_open(owner_pc, here / f"{picked}.dump.age")
        log.write(f"\nRestoring for real meanwhile: step 1 picks `{picked}` (its drill `\"ok\": true` here); step 2: "
                  f"`age` exits {refused.returncode}: `{said(refused)}`")
        (owner_pc / "birka.dump").unlink(missing_ok=True)
        before = [n for n in sorted(nights(here)) if n < picked][-1]
        ksc.open_night(log, owner_pc, here, before)
        (owner_pc / "birka.dump").unlink()
        log.check(picked == n2 and refused.returncode != 0 and CHUNK in refused.stderr and before == n1,
                  f"step 1 picks the damaged night; step 2 refuses it with the runbook's words; the night before, "
                  f"`{n1}`, opens, as step 2 says")

        n3 = night(log, server, "The night after (cron's command, by hand)")
        after = collect(log, srv, backups, here, f"The owner's computer collects `{n3}`")
        log.check(after.returncode != 0 and f"{DAMAGED}: {damaged}" in after.stderr and n3 in nights(here)
                  and "2 encrypted backups here are whole; 1 damaged or missing" in after.stdout,
                  f"the next night arrives whole, and every run still fails on `{n2}` (exit {after.returncode}) "
                  "while the server keeps its damaged copy")

        server.sh(f"ls backups/{n2}.*\nrm backups/{n2}.*", title=f"The administrator deletes `{n2}`'s files on the "
                                                                    "server", release=False)
        for p in here.glob(f"{n2}.*"):
            p.unlink()
        cleared = collect(log, srv, backups, here, f"`{n2}`'s files deleted here too, run again")
        night_4 = night(log, server, "The next night, after it (cron's command, by hand)")
        clean = collect(log, srv, backups, here, f"The owner's computer collects `{night_4}`")
        server.sh("cat backups/last-run.json; echo; ls backups", title="On the server: the last night, the files",
                  release=False, tail=12)
        log.check(cleared.returncode == 0 and clean.returncode == 0 and n2 not in nights(here)
                  and "3 encrypted backups here are whole; 0 damaged or missing" in clean.stdout,
                  f"with its files deleted on the server and here, the runs are clean (exits {cleared.returncode}, "
                  f"{clean.returncode}); `{n2}` is gone from both; the nights before and after it are whole")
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

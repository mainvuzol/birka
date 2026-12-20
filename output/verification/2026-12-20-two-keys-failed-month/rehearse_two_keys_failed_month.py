"""Two keys, and a month's first night failed at encryption (the 2026-12-19
rehearsal of mistakes with the owner's key, «Not rehearsed»: «Two
recipients in `.env` (the owner's and another's): not tried» and «The
failed night's files leaving: read from the code (`nightly_backup.py`,
`to_keep`), not waited for», fixed later by PR #316), the 2026-12-20 pick
«Backups: two keys, failed month»:

T1. **Two public keys in `.env`**, the owner's and another's («the
    administrator's», a key made as setting it up, 1 makes one). The
    variable is plural and the night splits it on commas and spaces
    (`recipients_from`); the runbook shows one key. Written both ways — a
    comma, then a space, unquoted, as a person types it — each night is
    made, its manifest names both keys, the owner's computer collects it,
    and each key opens it alone.
T2. **A month's first night failed at encryption leaves after its 7 days.**
    Since PR #316 a month keeps its first night encrypted and proven; one
    that failed at encryption has a drill that passed but only a plaintext
    the owner's computer never collects, and is kept as every night is, 7
    days. Three nights are made and their clock moved back (staging: their
    files renamed to earlier times, the times inside their manifests with
    them): the month before's first, failed at encryption; its second,
    encrypted; and one failed at encryption 3 days ago. The next good night
    deletes the first, keeps the second as its month's, and keeps the one
    of 3 days ago.

The code is main's with the night's re-check of its earlier copies applied
(`kept-recheck.patch`, not yet committed), in a throwaway clone: each night
here also reads every earlier night again, two-key, renamed and failed ones
included. The user's checkout is not touched.

One server, compose project `birka-kept-check`, `edge` and `data` internal,
Caddy on this Mac's loopback (58280/58643); test secrets. The owner's
computer is a folder on this Mac; `age` runs in the ops image. Public keys
are logged (not secret); no private key is.

Usage: rehearse_two_keys_failed_month.py <evidence dir> [--patch <file>]   (Python 3.10+, httpx)
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import shutil
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Mistakes with the owner's key, 2026-12-19: its nights by hand, the
# watcher's state and messages, a key made; through it the server and the
# owner's computer.
km = _load("key_mistakes", HERE.parent / "2026-12-19-key-mistakes/rehearse_key_mistakes.py")
cdo, obd, ond, rcm, ne, kr, ksc = km.cdo, km.obd, km.ond, km.rcm, km.ne, km.kr, km.ksc
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643
Log, Server, collect, nights = rcm.Log, rcm.Server, rcm.collect, rcm.nights
REPO, DOCKER_BIN, OPS_IMAGE = rcm.REPO, rcm.DOCKER_BIN, kr.OPS_IMAGE
running, kyiv_now = rcm.running, rcm.kyiv_now
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-two-keys-failed-month-1220"
for module in (km, cdo, obd, ond, rcm, ne, ne.pages, kr.gbp, ne.kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, ne.bsm,
               ne.bc.bos, ne.bc, ne.kn, ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
KEY = km.KEY
night, state, told, look, keygen = km.night, km.state, km.told, km.look, km.keygen


def patched(patch: Path, log: Log) -> str:
    """A throwaway clone of main with `patch` applied and committed there,
    installed from instead of the user's checkout; its commit."""
    clone = WORK / "patched"
    base = subprocess.run(["git", "-C", str(REPO), "rev-parse", "main"], capture_output=True, text=True,
                          check=True).stdout.strip()
    subprocess.run(["git", "clone", "-q", str(REPO), str(clone)], check=True)
    subprocess.run(["git", "-C", str(clone), "checkout", "-q", "--detach", base], check=True)
    subprocess.run(["git", "-C", str(clone), "apply", str(patch)], check=True)
    subprocess.run(["git", "-C", str(clone), "-c", "user.name=rehearsal", "-c", "user.email=rehearsal@localhost",
                    "commit", "-qam", f"rehearsal: {patch.name}"], check=True)
    commit = subprocess.run(["git", "-C", str(clone), "rev-parse", "--short", "HEAD"], capture_output=True,
                            text=True, check=True).stdout.strip()
    kr.install_at.__globals__["REPO"] = clone
    digest = hashlib.sha256(patch.read_bytes()).hexdigest()[:16]
    log.write(f"\nThe change: `{patch.name}` (sha256 {digest}…) applied on main `{base[:7]}` in a throwaway clone and "
              f"committed there as `{commit}`; installed from it.")
    return commit


def opened_with(owner_pc: Path, key: str, archive: Path) -> tuple[int, str, str]:
    """Restoring for real's step 2 with `key`, a key file on the owner's
    computer: `age`'s exit, its words, and the opened archive's SHA-256."""
    dump = owner_pc / "birka.dump"
    dump.unlink(missing_ok=True)
    done = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v", f"{owner_pc}:/owner",
                           "--entrypoint", "age", OPS_IMAGE, "--decrypt", "-i", f"/owner/{key}", "-o",
                           "/owner/birka.dump", f"/owner/{archive.relative_to(owner_pc)}"],
                          capture_output=True, text=True)
    digest = hashlib.sha256(dump.read_bytes()).hexdigest() if done.returncode == 0 and dump.exists() else ""
    dump.unlink(missing_ok=True)
    return done.returncode, (done.stdout + done.stderr).strip(), digest


def moved(backups: Path, stem: str, to: datetime) -> str:
    """A night's clock moved back (staging): its files renamed to `to`, and
    its time inside its manifest and drill report with them."""
    new = f"birka-{to:%Y%m%dT%H%M%SZ}"
    for path in sorted(backups.glob(f"{stem}.*")):
        target = backups / path.name.replace(stem, new)
        path.rename(target)
        if target.suffix == ".json":
            # Written in place: the file keeps its owner and mode.
            target.write_text(target.read_text().replace(stem, new))
    return new


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    patch = Path(sys.argv[sys.argv.index("--patch") + 1]).resolve() if "--patch" in sys.argv else None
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
                 "age --decrypt -i birka-backup-key.txt -o birka.dump birka-<time>.dump.age"):
        ond.printed(line)
    log.write("# Rehearsal: two keys, and a month's first night failed at encryption\n\n"
              f"Main, `{commit}`{', with the re-check of earlier copies applied' if patch else ''}; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{HTTP}/{HTTPS}; "
              "`edge` and `data` internal; test secrets. The owner's computer is a folder on this Mac; `age` runs in "
              "the ops image. Public keys are logged (not secret); no private key is.")
    if patch:
        commit = patched(patch, log)
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    backups = server.infra / "backups"
    try:
        # --- part 1: installed; a night with the owner's key --------------------------------------------------------
        log.write(f"\n# Part 1. Installed at `{commit}`; a night with the owner's key, collected and opened")
        kr.install_at(log, server, srv, owner_pc, commit)
        kr.seed(server)
        owners = server.env_value(KEY)
        code, first = night(server, "A night (cron's command, by hand)")
        n1 = nights(backups)[-1]
        collect(log, srv, backups, here, f"The owner's computer collects `{n1}`")
        c, words, digest = opened_with(owner_pc, "birka-backup-key.txt", next(here.rglob(f"{n1}.dump.age")))
        manifest = json.loads(next(here.rglob(f"{n1}.json")).read_text())
        log.check(running(server)[0] == commit and code == 0 and first["ok"] is True and c == 0
                  and digest == manifest["archive_sha256"],
                  f"the API runs `{commit}`; `{n1}` held and opens with the owner's key (`{owners[:12]}…`), its SHA-256 "
                  "as its manifest says")

        # --- part 2 (T1): two keys --------------------------------------------------------------------------------
        log.write("\n# Part 2 (T1). Two public keys in `.env`: the owner's and «the administrator's»")
        theirs = keygen(owner_pc, "administrators-key.txt")
        by_form: dict[str, dict] = {}
        for form, value in (("a comma", f"{owners},{theirs}"), ("a space", f"{owners} {theirs}")):
            server.set_env(KEY, value)
            log.write(f"\n`.env`, {form}: `{KEY}={value}`")
            code, run_ = night(server, f"The night, two keys with {form}")
            n = nights(backups)[-1]
            took = collect(log, srv, backups, here, f"The owner's computer collects `{n}`")
            look(server)
            said_ = state(server)
            sealed = next(here.rglob(f"{n}.dump.age"), None)
            manifest = json.loads(next(here.rglob(f"{n}.json")).read_text()) if sealed else {}
            opened = {key: opened_with(owner_pc, key, sealed) if sealed else (None, "not collected", "")
                      for key in ("birka-backup-key.txt", "administrators-key.txt")}
            for key, (c, words, digest) in opened.items():
                log.write(f"\n`{n}` with `{key}`: `age` exits {c}{f': `{words}`' if words else ''}; SHA-256 "
                          f"{'as its manifest says' if digest and digest == manifest.get('archive_sha256') else digest}")
            by_form[form] = {
                "held": code == 0 and run_.get("ok") is True and said_ == "OK" and took.returncode == 0,
                "recipients": manifest.get("recipients"),
                "both open": all(c == 0 and d == manifest.get("archive_sha256") for c, _, d in opened.values()),
                "night": n, "code": code, "problems": run_.get("problems"), "state": said_,
                "checked": run_.get("earlier_checked"),
            }
            log.write(f"\n{form}: {by_form[form]}")
        log.check(all(f["held"] and f["recipients"] == [owners, theirs] and f["both open"] for f in by_form.values()),
                  "T1: with two keys in `.env`, by a comma and by a space, each night held (the watcher `OK`), its "
                  "manifest names both, and each key opens it alone: "
                  + "; ".join(f"{k}: night `{f['night']}`, exit {f['code']}, recipients {f['recipients']}, both open "
                              f"{f['both open']}" for k, f in by_form.items()))

        # --- part 3 (T2): a month's first night failed at encryption ---------------------------------------------
        log.write("\n# Part 3 (T2). A month's first night failed at encryption, its clock moved back (staging)")
        server.set_env(KEY, owners)
        i = km.ALPHABET.index(owners[-1])
        changed = owners[:-1] + km.ALPHABET[(i + 1) % len(km.ALPHABET)]
        made: dict[str, str] = {}
        for name, key in (("failed", changed), ("sealed", owners), ("failed lately", changed)):
            server.set_env(KEY, key)
            code, run_ = night(server, f"A night to be moved back: {name}")
            made[name] = run_["archive"].split(".dump")[0]
            log.write(f"\n`{made[name]}` ({name}): exit {code}, problems "
                      f"{[p['step'] for p in run_.get('problems', [])]}")
        server.set_env(KEY, owners)
        now = datetime.now(UTC)
        first_of_last = (now.replace(day=1) - timedelta(days=1)).replace(day=1, hour=1, minute=0, second=0,
                                                                         microsecond=0)
        to = {"failed": first_of_last, "sealed": first_of_last + timedelta(days=1),
              "failed lately": (now - timedelta(days=3)).replace(microsecond=0)}
        stems = {name: moved(backups, made[name], to[name]) for name in made}
        server.sh("ls -l backups/ | grep birka-", title="The server's backups, the three nights moved back",
                  release=False)
        before = sorted(p.name for p in backups.iterdir() if p.name.startswith(stems["failed"]))
        code, good = night(server, "The next night, the owner's key")
        look(server)
        said_ = state(server)
        server.sh("ls -l backups/ | grep birka-", title="The server's backups after it", release=False)
        left = {name: sorted(p.name for p in backups.iterdir() if p.name.startswith(stem))
                for name, stem in stems.items()}
        log.write(f"\nThe night's `pruned`: {good.get('pruned')}\n\nLeft of the nights moved back: {left}")
        log.check(code == 0 and good.get("ok") is True and said_ == "OK"
                  and sorted(good.get("pruned") or []) == before and not left["failed"]
                  and f"{stems['sealed']}.dump.age" in left["sealed"]
                  and f"{stems['failed lately']}.dump" in left["failed lately"],
                  f"T2: the next good night (exit {code}, the watcher `{said_}`) deleted the month before's first "
                  f"night, failed at encryption, `{stems['failed']}` ({before}); kept its second, encrypted, as the "
                  f"month's (`{stems['sealed']}`); and kept the one failed at encryption 3 days ago "
                  f"(`{stems['failed lately']}`, its plaintext with it) for its 7 days; it read {good.get('earlier_checked')} "
                  f"earlier nights again, problems {good.get('problems')}")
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

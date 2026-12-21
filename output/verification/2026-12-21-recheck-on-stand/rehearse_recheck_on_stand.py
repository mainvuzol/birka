"""The night's re-check of the copies it keeps, on a stand (PR #322, merged
2026-12-20, tested then only against a database: «Not rehearsed» in the
two-keys report names the re-check only as applied, never finding
anything), the 2026-12-21 pick «Re-check on a stand»:

R1. **A kept copy damaged on the server.** Three good nights, the second
    collected by the owner's computer; the first then moved 100 days back
    (staging), past its 7 days and its month's 3 months, so only a failed
    night would keep it. Then one byte of the first night's archive changed on the
    server's disk. The next night fails (`kept_damaged`, the first night
    named), its own copy made, proven and kept, and nothing deleted, the
    old night included. What the owner hears is read where it is said: the
    watcher's state, the bot's queued message, «Резервні копії» through the
    API and on the owner's phone. The owner's computer runs its collector.
    A second night fails the same way. Then the administrator deletes that
    night's files, as the runbook says; the next night holds and deletes
    the old night.
R2. **A kept copy gone from the server**, its manifest left: the second
    night's archive deleted alone. The next night fails, naming it
    `missing`; the administrator deletes the rest of that night; the next
    night holds.

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643), the phones' server on
58992; test secrets. The owner's computer is a folder on this Mac; `age`
runs in the ops image. The owner's phone: a headless Chromium page, a Pixel
7's screen in Kyiv's time. Public keys are logged (not secret); no private
key is.

Usage: rehearse_recheck_on_stand.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Two keys and a failed month, 2026-12-20: a night's clock moved back;
# through it the key mistakes' nights by hand, the watcher's state and
# messages, the server and the owner's computer.
tk = _load("two_keys_failed_month", HERE.parent / "2026-12-20-two-keys-failed-month/"
           "rehearse_two_keys_failed_month.py")
km = tk.km
cdo, obd, ond, rcm, ne, kr, ksc = km.cdo, km.obd, km.ond, km.rcm, km.ne, km.kr, km.ksc
kw, pages = ne.kw, ne.pages
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, collect, nights = rcm.Log, rcm.Server, rcm.collect, rcm.nights
REPO, DOCKER_BIN = rcm.REPO, rcm.DOCKER_BIN
running, kyiv_now = rcm.running, rcm.kyiv_now
Phone, Phones, Hand, OWNER_TG, MAIN_DOOR = kr.Phone, kr.Phones, kr.Hand, kr.OWNER_TG, kr.MAIN_DOOR
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-recheck-on-stand-1221"
for module in (tk, km, cdo, obd, ond, rcm, ne, pages, kr.gbp, kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, ne.bsm,
               ne.bc.bos, ne.bc, ne.kn, ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
night, state, told, look, moved = km.night, km.state, km.told, km.look, tk.moved
KYIV = ZoneInfo("Europe/Kyiv")
# The owner's words (`backups/status.py`, `damaged_text`; owner pack № 112).
DAMAGED = "на сервері пошкоджена: з неї вже не відновитися. Видаліть її з сервера за інструкцією з резервних копій."


def taken(stem: str) -> datetime:
    return datetime.strptime(stem.removeprefix("birka-"), "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC)


def files(backups: Path, stem: str) -> list[str]:
    return sorted(p.name for p in backups.iterdir() if p.name.startswith(f"{stem}."))


def heard(owner: Phone) -> dict:
    """«Резервні копії» as the owner's app reads it."""
    backups = owner.get("/api/v1/backups")
    latest, good = backups.get("latest") or {}, backups.get("last_good") or {}
    return {"state": backups.get("state"), "latest ok": latest.get("ok"), "reasons": latest.get("reasons"),
            "last good": good.get("archive")}


def screen(hand: Hand) -> str:
    """«Ще» › «Резервні копії» on the owner's phone, its words."""
    kw.opened(hand, MAIN_DOOR)
    kw.more_row(hand, "Резервні копії")
    hand.see(kr.role("heading", "Резервні копії"), timeout=20000)
    kw.pause()
    return " ".join(kw.words(hand).split())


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
    log.write("# Rehearsal: the night's re-check of its kept copies, on a stand\n\n"
              f"Main, `{commit}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on "
              f"127.0.0.1:{HTTP}/{HTTPS}; `edge` and `data` internal; test secrets. The owner's computer is a folder "
              f"on this Mac; `age` runs in the ops image. The owner's phone: a headless Chromium page (`phones.mjs`, "
              f"on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, opened without a Telegram "
              "version. Public keys are logged (not secret); no private key is.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    backups = server.infra / "backups"
    phones: Phones | None = None
    try:
        # --- part 1: installed; two good nights and an old one -------------------------------------------------------
        log.write(f"\n# Part 1. Installed at `{commit}`; three good nights, the second collected")
        kr.install_at(log, server, srv, owner_pc, commit)
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        code_old, _ = night(server, "A night to be moved back 100 days")
        old = nights(backups)[-1]
        code_1, first = night(server, "A good night, to be collected")
        n1 = nights(backups)[-1]
        took_1 = collect(log, srv, backups, here, f"The owner's computer collects `{n1}`")
        code_2, second = night(server, "Another good night")
        n2 = nights(backups)[-1]
        log.write(f"\nThe nights: old `{old}` (exit {code_old}), first `{n1}` (exit {code_1}, checked "
                  f"{first.get('earlier_checked')}), second `{n2}` (exit {code_2}, checked {second.get('earlier_checked')})")
        log.check(running(server)[0] == commit and code_old == 0 and code_1 == 0 and code_2 == 0
                  and took_1.returncode == 0 and second.get("problems") == [] and second.get("earlier_checked") == 2,
                  f"the API runs `{commit}`; three good nights (`{old}`; `{n1}`, collected; and `{n2}`, which read 2 "
                  "earlier nights again and found nothing wrong)")

        phones = Phones(log)
        phones.do("new", phone="owner", tg=OWNER_TG, name="Власниця", version=None)
        hand = Hand(phones, "owner")

        # --- part 2 (R1): the first night's archive damaged on the server ------------------------------------------
        old = moved(backups, old, (datetime.now(UTC) - timedelta(days=100)).replace(microsecond=0))
        log.write(f"\n# Part 2 (R1). The first night moved 100 days back, `{old}`; one byte of `{n1}.dump.age` "
                  "changed on the server's disk")
        archive = backups / f"{n1}.dump.age"
        data = bytearray(archive.read_bytes())
        data[len(data) // 2] ^= 0xFF
        # Written in place: the file keeps its owner and mode.
        archive.write_bytes(bytes(data))
        code_3, third = night(server, "The next night")
        n3 = nights(backups)[-1]
        look(server)
        said_3 = state(server)
        heard_3 = heard(owner)
        told_3 = [t for t in told(server) if t.startswith("FAILED | ")]
        day = taken(n1).astimezone(KYIV).strftime("%d.%m.%Y")
        words = f"Копія за {day} {DAMAGED}"
        seen = screen(hand)
        log.write(f"\nThe night: exit {code_3}, problems {third.get('problems')}, checked "
                  f"{third.get('earlier_checked')}, pruned {third.get('pruned')}; its own: `{n3}` "
                  f"{files(backups, n3)}, drill {(third.get('drill') or {}).get('ok')}.\n\nThe watcher: `{said_3}`. "
                  f"«Резервні копії» through the API: {heard_3}.\n\nThe bot's queued message: {told_3}.\n\n"
                  f"The owner's phone, «Ще» › «Резервні копії»: `{seen[:1200]}`")
        problems = third.get("problems") or []
        log.check(code_3 == 1 and [p.get("step") for p in problems] == ["kept_damaged"]
                  and problems[0].get("nights") == [taken(n1).isoformat()]
                  and f"{n1}.dump.age" in problems[0].get("detail", "")
                  and f"{n3}.dump.age" in files(backups, n3) and (third.get("drill") or {}).get("ok") is True
                  and third.get("pruned") == [] and files(backups, old),
                  f"the next night failed (exit {code_3}), `kept_damaged` naming `{n1}` "
                  f"({problems[0].get('detail') if problems else None}); its own copy `{n3}` made, proven and kept; "
                  f"nothing deleted, the night 100 days old `{old}` kept")
        log.check(said_3 == "FAILED" and words in (heard_3.get("reasons") or [])
                  and heard_3.get("last good") == f"{n2}.dump.age"
                  and any(words in t for t in told_3) and words in seen,
                  f"the owner hears it that night, in Kyiv's date: «{words}» — the watcher `{said_3}`, «Резервні "
                  f"копії» through the API (last good `{heard_3.get('last good')}`), the bot's queued message, and "
                  f"the owner's phone (shown: {words in seen})")

        took_3 = collect(log, srv, backups, here, "The owner's computer collects, the server's copy damaged")
        here_n1 = next(here.rglob(f"{n1}.dump.age"), None)
        log.write(f"\nThe collector: exit {took_3.returncode}; `{n1}` here: {here_n1 is not None}")
        code_4, fourth = night(server, "Another night, nothing done yet")
        n4 = nights(backups)[-1]
        log.write(f"\n`{n4}`: exit {code_4}, problems {[p.get('step') for p in fourth.get('problems', [])]}, "
                  f"pruned {fourth.get('pruned')}")
        gone, old_files = files(backups, n1), files(backups, old)
        server.sh(f"rm backups/{n1}.*\nls backups/ | grep -c birka- || true",
                  title="The administrator deletes that night's files (runbook: `rm …/backups/birka-<time>.*`)",
                  release=False)
        code_5, fifth = night(server, "The next night")
        look(server)
        said_5 = state(server)
        heard_5 = heard(owner)
        log.write(f"\nDeleted: {gone}. The next night: exit {code_5}, problems {fifth.get('problems')}, checked "
                  f"{fifth.get('earlier_checked')}, pruned {fifth.get('pruned')}. The watcher `{said_5}`; the API "
                  f"{heard_5}")
        log.check(code_4 == 1 and [p.get("step") for p in fourth.get("problems", [])] == ["kept_damaged"]
                  and fourth.get("pruned") == [] and code_5 == 0 and fifth.get("problems") == []
                  and sorted(fifth.get("pruned") or []) == old_files and old_files and not files(backups, old)
                  and said_5 == "OK" and heard_5.get("reasons") == [],
                  f"another night failed the same way, deleting nothing; once the administrator deleted `{n1}`'s "
                  f"files, the next night held (exit {code_5}, the watcher `{said_5}`) and deleted the night 100 days "
                  f"old ({fifth.get('pruned')}); the owner's computer meanwhile kept its whole copy of `{n1}` "
                  f"({here_n1 is not None})")

        # --- part 3 (R2): the second night's archive gone, its manifest left ---------------------------------------
        log.write(f"\n# Part 3 (R2). `{n2}.dump.age` deleted alone on the server, its manifest left")
        (backups / f"{n2}.dump.age").unlink()
        code_6, sixth = night(server, "The next night")
        look(server)
        said_6 = state(server)
        heard_6 = heard(owner)
        problems = sixth.get("problems") or []
        log.write(f"\nThe night: exit {code_6}, problems {problems}, pruned {sixth.get('pruned')}. The watcher "
                  f"`{said_6}`; the API {heard_6}")
        server.sh(f"rm backups/{n2}.*", title="The administrator deletes the rest of that night", release=False)
        code_7, seventh = night(server, "The next night")
        log.check(code_6 == 1 and [p.get("step") for p in problems] == ["kept_damaged"]
                  and problems[0].get("nights") == [taken(n2).isoformat()]
                  and f"{n2}.dump.age: missing" in problems[0].get("detail", "")
                  and said_6 == "FAILED" and any(DAMAGED in r for r in heard_6.get("reasons") or [])
                  and code_7 == 0 and seventh.get("problems") == [],
                  f"with `{n2}`'s archive gone the next night failed, naming it missing "
                  f"({problems[0].get('detail') if problems else None}), the owner told the same words; once the "
                  f"rest of that night was deleted the next night held (exit {code_7})")
        log.write(f"\nThe page's console errors: {hand.errors()}")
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

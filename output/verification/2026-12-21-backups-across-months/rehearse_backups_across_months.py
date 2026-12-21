"""Backups across months, by the clock (the owner's keeping, 2026-09-30:
every night 7 days, each month's first night 3 months; rehearsed before
only with nights' files renamed to earlier times, the server's clock
today's: two-keys report, «Not rehearsed»: «Months of real time»), the
2026-12-21 pick «Backups across months»:

M1. **Across a month's end.** Nights on 30 and 31 January, 1 and 2
    February, then 10 February. Nothing leaves while every night is within
    7 days. On 10 February the nights of 31 January and 2 February leave;
    30 January stays as January's copy, 1 February as February's, and the
    first night, of December, as December's.
M2. **A month's copy leaves after its 3 months, by the clock alone.** The
    day before December's copy (today's first night) is 3 months old, it is
    kept; the day after, it leaves (20 and 22 March, for a first night on
    21 December). On 2 May January's and February's leave; March's first
    night stays.

The server's clock is not moved: each night runs under a clock of its own
(libfaketime, `FAKETIME=@<time>`, in a layer added over this stand's ops
image for the rehearsal alone), so its name, its manifest, its record and
its keeping all read that time, as a night run then would. The database,
the API and the watcher keep today's clock. The first night runs on
today's.

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets.

Usage: rehearse_backups_across_months.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import calendar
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


# Two keys and a failed month, 2026-12-20: through it the key mistakes'
# nights by hand, the watcher's state, the server.
tk = _load("two_keys_failed_month", HERE.parent / "2026-12-20-two-keys-failed-month/"
           "rehearse_two_keys_failed_month.py")
km = tk.km
cdo, obd, ond, rcm, ne, kr, ksc = km.cdo, km.obd, km.ond, km.rcm, km.ne, km.kr, km.ksc
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643
Log, Server, nights = rcm.Log, rcm.Server, rcm.nights
REPO, DOCKER_BIN, OPS_IMAGE = rcm.REPO, rcm.DOCKER_BIN, kr.OPS_IMAGE
assert OPS_IMAGE == f"{PROJECT}-ops"
running, kyiv_now = rcm.running, rcm.kyiv_now
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-backups-across-months-1221"
for module in (tk, km, cdo, obd, ond, rcm, ne, ne.pages, kr.gbp, ne.kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, ne.bsm,
               ne.bc.bos, ne.bc, ne.kn, ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
night, state, look = km.night, km.state, km.look
FAKETIME = "/usr/local/lib/libfaketime.so.1"
# The ops image with libfaketime, under the same name, for this stand
# alone: `docker compose run` takes the image as it is tagged.
LAYER = f"""docker build -q -t {OPS_IMAGE} - <<'EOF'
FROM {OPS_IMAGE}
USER root
RUN apt-get update \\
 && apt-get install -y --no-install-recommends libfaketime \\
 && rm -rf /var/lib/apt/lists/* \\
 && ln -s "$(dpkg -L libfaketime | grep '/libfaketime.so.1$' | head -1)" {FAKETIME}
USER birka
EOF"""
OPS_AT = ("docker compose --profile ops run --rm -e LD_PRELOAD={lib} -e FAKETIME_DONT_FAKE_MONOTONIC=1 "
          "-e 'FAKETIME=@{at}'")


def months_after(moment: datetime, months: int) -> datetime:
    """`nightly_backup.months_before`, forward."""
    month = moment.month + months
    year = moment.year + (month - 1) // 12
    month = (month - 1) % 12 + 1
    return moment.replace(year=year, month=month, day=min(moment.day, calendar.monthrange(year, month)[1]))


def nights_at(today: str) -> list[tuple[str, list[str]]]:
    """The nights, UTC, at 01:00 as a night runs, and what each is expected
    to delete, by the night it was: M1's fixed; M2's the day before and the
    day after today's first night is 3 months old."""
    first = datetime.strptime(today.removeprefix("birka-"), "%Y%m%dT%H%M%SZ").replace(tzinfo=UTC)
    three = months_after(first, 3)
    kept_on, gone_on = (three - timedelta(days=1)).date(), (three + timedelta(days=1)).date()
    return [
        ("2027-01-30 01:00:00", []),
        ("2027-01-31 01:00:00", []),
        ("2027-02-01 01:00:00", []),
        ("2027-02-02 01:00:00", []),
        ("2027-02-10 01:00:00", ["2027-01-31", "2027-02-02"]),
        (f"{kept_on} 01:00:00", ["2027-02-10"]),
        (f"{gone_on} 01:00:00", ["today"]),
        ("2027-05-02 01:00:00", ["2027-01-30", "2027-02-01", str(gone_on)]),
    ]


def night_at(server: Server, at: str) -> tuple[int, dict]:
    command = (f"{OPS_AT.format(lib=FAKETIME, at=at)} ops && code=0 || code=$?\n"
               "echo \"the night exited $code\"\ncat backups/last-run.json; echo")
    done = server.sh(command, title=f"The night of {at} UTC (its own clock)", timeout=900, tail=40)
    code = int(next(l for l in done.stdout.splitlines() if l.startswith("the night exited")).split()[-1])
    return code, json.loads((server.infra / "backups/last-run.json").read_text())


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(rcm.OVERRIDE)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    log.write("# Rehearsal: backups across months, by the clock\n\n"
              f"Main, `{commit}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on "
              f"127.0.0.1:{HTTP}/{HTTPS}; `edge` and `data` internal; test secrets. Each night after the first runs "
              "under a clock of its own (libfaketime in a layer over this stand's ops image); the server's clock, "
              "the database's and the watcher's are today's.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    backups = server.infra / "backups"
    try:
        # --- part 1: installed; the first night, today; the ops image with a clock of its own ------------------------
        log.write(f"\n# Part 1. Installed at `{commit}`; the first night, today; a clock of its own for the others")
        kr.install_at(log, server, srv, owner_pc, commit)
        kr.seed(server)
        code_0, first = night(server, "The first night, today")
        today = nights(backups)[-1]
        server.sh(LAYER, title="The ops image with libfaketime (this stand only)", timeout=900, release=False)
        probe = server.sh(f"{OPS_AT.format(lib=FAKETIME, at='2027-01-30 01:00:00')} --entrypoint python ops -c "
                          "\"import datetime; print(datetime.datetime.now(datetime.UTC).isoformat())\"",
                          title="The clock a night would read", release=False, tail=5)
        log.check(running(server)[0] == commit and code_0 == 0 and first.get("ok") is True
                  and "2027-01-30T01:00" in probe.stdout,
                  f"the API runs `{commit}`; the first night, today (`{today}`), held; a night run with "
                  f"`FAKETIME=@2027-01-30 01:00:00` reads `{probe.stdout.strip().splitlines()[-1][:40]}`")

        # --- parts 2 and 3: the nights, each on its own clock ---------------------------------------------------------
        stem_of = {"today": today}
        results: list[dict] = []
        plan = nights_at(today)
        march = plan[5][0][:10]
        assert plan[5][0] < plan[6][0] < "2027-05-02" and march.startswith("2027-03"), plan
        for i, (at, leaving) in enumerate(plan):
            if i == 5:
                log.write(f"\n# Part 3 (M2). A month's copy after its 3 months: {plan[5][0][:10]}, "
                          f"{plan[6][0][:10]}, 2 May")
            elif i == 0:
                log.write("\n# Part 2 (M1). Across a month's end: 30 January to 2 February, then 10 February")
            before = {p.name for p in backups.iterdir() if p.name.startswith("birka-")}
            code, run_ = night_at(server, at)
            stem = run_.get("archive", "").split(".dump")[0]
            stem_of[at[:10]] = stem
            expected = sorted(f for day in leaving for f in before if f.startswith(f"{stem_of[day]}."))
            pruned = sorted(run_.get("pruned") or [])
            left = sorted(p.name for p in backups.iterdir() if p.name.endswith((".dump.age", ".dump")))
            results.append({"at": at, "code": code, "ok": run_.get("ok"), "stem": stem, "pruned": pruned,
                            "expected": expected, "problems": run_.get("problems"),
                            "checked": run_.get("earlier_checked")})
            log.write(f"\n{at}: `{stem}`, exit {code}, problems {run_.get('problems')}, read again "
                      f"{run_.get('earlier_checked')}; pruned {pruned} (expected {expected}).\n\nArchives left: {left}")
            if i == 4:
                m1 = results[:]
                log.check(all(r["code"] == 0 and r["ok"] is True and r["pruned"] == r["expected"] for r in m1)
                          and all(f"{stem_of[d]}.dump.age" in left for d in ("today", "2027-01-30", "2027-02-01")),
                          "M1: across a month's end nothing left while every night was within 7 days; on 10 February "
                          f"the nights of 31 January and 2 February left ({results[-1]['pruned']}); 30 January stays "
                          f"as January's copy, 1 February as February's, and today's (`{today}`) as December's")
        m2 = results[5:]
        kept_on_20 = f"{today}.dump.age" not in m2[0]["pruned"] and m2[0]["code"] == 0
        log.check(all(r["code"] == 0 and r["ok"] is True and r["pruned"] == r["expected"] for r in m2)
                  and kept_on_20 and f"{stem_of[march]}.dump.age" in left,
                  f"M2: on {march} December's copy (`{today}`) was kept, its 3 months not over; on "
                  f"{plan[6][0][:10]} it left ({m2[1]['pruned']}); on 2 May January's and February's left with "
                  f"{plan[6][0][:10]}'s ({m2[2]['pruned']}); March's first (`{stem_of[march]}`) stays")
        look(server)
        log.write(f"\nThe watcher, on today's clock, after the nights of 2027: `{state(server)}`")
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

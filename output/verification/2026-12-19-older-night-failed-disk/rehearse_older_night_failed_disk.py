"""Two restores not rehearsed before (2026-12-19, pair A of the sweep of
2026-12-19):

1. **An older night onto newer code.** Restoring for real's step 3 allows
   the code of a release newer than the night ("step 5 brings the copy up
   to it"); every restore since 2026-10-09 was at the night's own release
   or going back. Here the shop runs `7d6835db` (main on 2026-10-16, schema
   `0040`), its night is taken and collected, the server is lost, and a new
   one at main (`0041`) is restored from that night by the backup runbook's
   steps 3-6 as printed: step 5 migrates it. Then the new server's own
   first night (step 9), whose drill reads the migrated data.
2. **A failed disk that leaves the database's container restarting over a
   broken data directory** (restore-gaps, 2026-12-07, removed the container
   with its volume instead). On that new server, after its night: the
   database stopped, as a reboot stops it; a file of its data directory
   overwritten with zeros (`global/pg_control`), as a failed disk leaves
   it; started again, as the server's start starts it. The administrator's
   checks as "When the server does not answer" prints them; the watcher's
   words; then going back whole on the same server from the owner's newest
   night, by the server runbook's block.

The shop: the owner sells on credit to Марта Давня, 2 000, 500 paid now; 300
more paid (1 200 owed). A coat sold for cash and returned. The night. On the
new server 200 paid (1 000), a sale; its night. 100 paid after it (900) and
a sale: lost with the disk.

Everything runs in the Compose project `birka-kept-check`, one server at a
time, Caddy on this Mac's loopback (58280/58643): the old release with its
own override (one network, internal), main with the two networks of
2026-12-14 made internal. Nothing reaches Telegram. Test secrets are made
for the run and kept out of the log. This project's images are removed at
the end; the build cache stays.

Usage: rehearse_older_night_failed_disk.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import time
import uuid
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The latest restore rehearsal: the runbooks as printed, the copy line, and
# through it the install, the night, the owner's computer and the API's client.
rcm = _load("restore_copy_moved", HERE.parent / "2026-12-15-restore-copy-moved/rehearse_restore_copy_moved.py")
ne, kr, ksc = rcm.ne, rcm.kr, rcm.ksc
PROJECT, HTTP, HTTPS, VOLUME = rcm.PROJECT, rcm.HTTP, rcm.HTTPS, rcm.VOLUME
assert PROJECT == "birka-kept-check" and HTTPS == 58643
Log, Server, Phone, collect, nights = rcm.Log, rcm.Server, rcm.Phone, rcm.collect, rcm.nights
REPO, DOCKER_BIN, OWNER_TG = rcm.REPO, rcm.DOCKER_BIN, rcm.OWNER_TG
NIGHT, READY, running, kyiv_now = rcm.NIGHT, rcm.READY, rcm.running, rcm.kyiv_now
OLD, OLD_HEAD, NEW_HEAD = kr.OLD, kr.OLD_HEAD, kr.NEW_HEAD
assert (OLD, OLD_HEAD, NEW_HEAD) == ("7d6835db", "0040_warehouse_stocktake", "0041_first_days_mark")
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-older-night-1219"
for module in (rcm, ne, ne.pages, kr.gbp, ne.kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, ne.bsm, ne.bc.bos, ne.bc, ne.kn,
               ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
BACKUP_RUNBOOK, SERVER_RUNBOOK = rcm.BACKUP_RUNBOOK, rcm.SERVER_RUNBOOK
DEBTOR, DEBTOR_PHONE = "Марта Давня", "0671110019"
STATUS = "docker compose run --rm backup-watch python -m scripts.backup_watch --status"
# What 0041 adds a column to, and how many rows carry its mark.
MARKS = ("SELECT 'sale', count(*), count(*) FILTER (WHERE outage_first_days) FROM sale\n"
         "UNION ALL SELECT 'refund', count(*), count(*) FILTER (WHERE outage_first_days) FROM refund\n"
         "UNION ALL SELECT 'credit_entry', count(*), count(*) FILTER (WHERE outage_first_days) FROM credit_entry;")
COUNTS = ("SELECT 'sale', count(*) FROM sale UNION ALL SELECT 'refund', count(*) FROM refund\n"
          "UNION ALL SELECT 'credit_entry', count(*) FROM credit_entry;")


def printed(text: str) -> None:
    """Every line this rehearsal takes from the runbooks is still printed there."""
    flat = " ".join((BACKUP_RUNBOOK.read_text() + SERVER_RUNBOOK.read_text()).split())
    assert " ".join(text.split()) in flat, f"no longer printed: {text}"


def json_of(path: Path) -> dict:
    return json.loads(path.read_text())


def night_files(where: Path, night: str) -> tuple[dict, dict]:
    return json_of(next(where.rglob(f"{night}.json"))), json_of(next(where.rglob(f"{night}.drill.json")))


def rows(server: Server, sql: str, title: str) -> dict[str, tuple[int, ...]]:
    out = server.psql("\\set ON_ERROR_STOP on\n" + sql, title=title).splitlines()
    return {r.split("|")[0]: tuple(int(v) for v in r.split("|")[1:]) for r in out if r}


class Shop:
    """What the owner does through the API, on whichever server runs."""

    def __init__(self, goods) -> None:
        self.goods = goods
        self.credit: str | None = None

    @property
    def owner(self) -> Phone:
        return Phone(OWNER_TG, "Власниця")

    def sell(self, model: str, code: str, price: str, *, credit: dict | None = None) -> dict:
        variant, size = self.goods.size(model, code)
        body = {"store_id": self.goods.main, "command_id": str(uuid.uuid4()),
                "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": self.goods.shared,
                           "quantity": 1, "unit_price": price}], "payment_method": "CASH"}
        if credit:
            body["credit"] = credit
        return self.owner.ok("POST", "/api/v1/sales", body, key=True, expect=201)

    def give_back(self, sale: dict) -> dict:
        return self.owner.ok("POST", f"/api/v1/sales/{sale['id']}/refunds", {
            "command_id": str(uuid.uuid4()), "payment_method": "CASH",
            "lines": [{"sale_item_id": sale["items"][0]["id"], "quantity": 1, "restock": True,
                       "condition": "INTACT"}]}, key=True, expect=201)

    def owed(self) -> Decimal:
        return Decimal(self.owner.get(f"/api/v1/credits/{self.credit}")["owed"])

    def pay(self, amount: str) -> None:
        self.owner.ok("POST", f"/api/v1/credits/{self.credit}/payments",
                      {"command_id": str(uuid.uuid4()), "amount": amount, "payment_method": "CASH"}, expect=201)


def newest_ok(where: Path) -> str:
    """Restoring for real's step 1: the newest night whose drill says ok."""
    return [n for n in nights(where) if night_files(where, n)[1].get("ok") is True][-1]


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    old_override, new_override = WORK / "override-old.yml", WORK / "override.yml"
    old_override.write_text(kr.OVERRIDE)
    new_override.write_text(rcm.OVERRIDE)
    main_commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                                 capture_output=True, text=True, check=True).stdout.strip()
    remote = rcm.copy_line()
    for line in (STATUS, "or a newer one: step 5 brings the copy up to it",
                 "docker compose ps db", "docker compose logs --since 15m db", "df -h /",
                 "No `db` line in `docker compose ps` and no `birka_db_data` in `docker volume ls`: the database is "
                 "gone with its disk"):
        printed(line)
    log.write(f"# Rehearsal: an older night onto newer code, and a failed disk that leaves the database restarting\n\n"
              f"From `{OLD}` (main on 2026-10-16, schema `{OLD_HEAD}`) to main at `{main_commit}` (`{NEW_HEAD}`); "
              f"started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, one server at a time, Caddy "
              f"on 127.0.0.1:{HTTP}/{HTTPS}; every network internal but Caddy's loopback; test secrets, the tests' "
              f"fake bot token. Each server's shell has a home of its own. The copy line both runbooks print, its "
              f"remote half run on the server: `{remote}`.")
    srv, home = WORK / "server/srv/birka", WORK / "server/home"
    home.mkdir(parents=True)
    server = Server(log, srv, old_override)
    server.shell["HOME"] = str(home)
    servers: list[Server] = [server]
    try:
        # --- part 1: the old release, the shop, its night ---------------------------------------------
        log.write(f"\n# Part 1. The shop on `{OLD}`, schema `{OLD_HEAD}`; its night")
        kr.install_at(log, server, srv, owner_pc, OLD)
        release, schemas = running(server)
        log.check(OLD.startswith(release) and schemas == "0040/0040",
                  f"the API runs `{release}` (`{OLD}`) on schema `{OLD_HEAD}`")
        kr.seed(server)
        goods = kr.make_goods(Phone(OWNER_TG, "Власниця"), server)
        shop = Shop(goods)
        shop.credit = shop.sell("Лоран шоколад", "L", "2000.00", credit={
            "customer_name": DEBTOR, "customer_phone": DEBTOR_PHONE, "paid_now": "500.00"})["credit"]["credit_id"]
        shop.pay("300.00")
        coat = shop.sell("Лоран бежевий", "M", "1850.00")
        shop.give_back(coat)
        before = rows(server, COUNTS, "What the old release holds of the three tables `0041` changes")
        log.check(shop.owed() == 1200 and before == {"sale": (2,), "refund": (1,), "credit_entry": (2,)},
                  f"on `{OLD}`: {DEBTOR} owes {shop.owed()}; sales, returns and debt entries {before}")
        server.sh(NIGHT, title=f"The night on `{OLD}` (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the night")
        manifest, drill = night_files(collected, night)
        log.check(pulled.returncode == 0 and manifest.get("alembic_revision") == OLD_HEAD and drill.get("ok") is True,
                  f"the owner's computer holds `{night}`: its manifest names `{manifest.get('alembic_revision')}`, its drill "
                  f"ok: {drill.get('ok')}")

        # --- part 2: the server lost; a new one at main, restored from that night ------------------------
        log.write(f"\n# Part 2. The server lost; a new one at main, `{main_commit}`, restored from the `{OLD_HEAD}` "
                  "night by the backup runbook's steps 3-6")
        env = owner_pc / "password-manager.env"
        shutil.copy(srv / "infra/.env", env)
        log.secrets.extend(line.split("=", 1)[1] for line in env.read_text().splitlines()
                           if line.split("=", 1)[0] in ("POSTGRES_PASSWORD", "BIRKA_APP_DB_PASSWORD",
                                                        "BIRKA_SESSION_SECRET") and "=" in line)
        server.sh("docker compose --profile ops down -v --remove-orphans", title="The old server is lost, its "
                                                                            "volumes too")
        servers.remove(server)
        new, new_home = WORK / "new-server/srv/birka", WORK / "new-server/home"
        new_home.mkdir(parents=True)
        subprocess.run(["git", "clone", "-q", str(REPO), str(new)], check=True)
        subprocess.run(["git", "-C", str(new), "checkout", "-q", "--detach", main_commit], check=True)
        server = Server(log, new, new_override)
        server.shell["HOME"] = str(new_home)
        servers.append(server)
        shutil.copy(env, server.infra / ".env")
        (server.infra / ".env").chmod(0o600)
        missing = sorted({l.split("=", 1)[0] for l in (server.infra / ".env.example").read_text().splitlines()
                          if "=" in l and not l.startswith("#")}
                         - {l.split("=", 1)[0] for l in env.read_text().splitlines() if "=" in l})
        log.write(f"\nStep 3: main's code, a release newer than the night; the `.env` from the password manager, "
                  f"written for `{OLD}`, in `infra/`. Keys main's example has that it lacks: {missing or 'none'}.")
        steps = rcm.restoring_for_real(new)
        dump = ksc.open_night(log, owner_pc, collected, night)
        rcm.the_copy(log, server, new_home, remote, dump, "Step 3, the copy, from the owner's computer")
        server.sh(steps["3"], title="Step 3: build at main, and the database alone", release=False, timeout=2400,
                  tail=6)
        server.sh(steps["4"], title="Step 4: the restore of the `0040` night", timeout=600)
        schema = server.psql("SELECT version_num FROM alembic_version;", title="The schema the restore brought")
        log.check(schema == OLD_HEAD, f"after step 4 the schema is the night's: `{schema}`")
        migrated = server.sh(steps["5"], title="Step 5: the schema brought up to the code, and the app's role",
                             timeout=600)
        log.check(f"Running upgrade {OLD_HEAD} -> {NEW_HEAD}" in migrated.stdout,
                  f"step 5 ran `{OLD_HEAD} -> {NEW_HEAD}`")
        checked = server.sh("docker compose --profile ops run --rm --no-deps ops alembic check",
                            title="The migrated schema against main's models", expect=None)
        log.check(checked.returncode == 0 and "No new upgrade operations detected" in checked.stdout,
                  "`alembic check`: no difference between the migrated schema and main's models")
        server.sh(f"docker compose up -d\n{READY}", title="Step 6: started (no people to make again)", timeout=600)
        log.check(running(server) == (main_commit, "0041/0041"), f"`{main_commit}` runs on `{NEW_HEAD}`")
        marks = rows(server, MARKS, "The three tables: rows, and rows with `0041`'s mark")
        log.check(shop.owed() == 1200 and marks == {"sale": (2, 0), "refund": (1, 0), "credit_entry": (2, 0)},
                  f"restored and migrated: {DEBTOR} owes {shop.owed()}; rows and marked rows {marks}")
        shop.pay("200.00")
        shop.sell("Лоран шоколад", "M", "1900.00")
        after = rows(server, COUNTS, "After a payment and a sale on main")
        log.check(shop.owed() == 1000 and after == {"sale": (3,), "refund": (1,), "credit_entry": (3,)},
                  f"main writes on the migrated tables: {DEBTOR} owes {shop.owed()}; {after}")
        server.sh("rm ~/birka.dump", title="Step 6: «on the server (`rm ~/birka.dump`)»")
        dump.unlink()

        log.write("\n## Step 9: backups on the new server")
        server.sh(f"{STATUS}; echo \"exit $?\"", title="Before a night runs here", expect=None)
        server.sh(f"mkdir -p backups\n{NIGHT}", title="The new server's first night", timeout=900)
        night2 = nights(server.infra / "backups")[-1]
        status = server.sh(STATUS, title="`--status`, as step 9 prints it", expect=None)
        pulled = collect(log, new, server.infra / "backups", collected, "The owner's computer, pointed at the new "
                                                                        "server, collects")
        manifest2, drill2 = night_files(collected, night2)
        log.check(pulled.returncode == 0 and manifest2.get("alembic_revision") == NEW_HEAD and drill2.get("ok") is True
                  and status.returncode == 0 and "OK" in status.stdout,
                  f"the first night on the migrated data, `{night2}`: manifest `{manifest2.get('alembic_revision')}`, drill "
                  f"ok: {drill2.get('ok')} ({', '.join(str(c.get('name', '?')) for c in drill2.get('checks', []))}); status exit "
                  f"{status.returncode}")

        # --- part 3: the disk fails under the database -------------------------------------------------
        log.write("\n# Part 3. The disk fails under the database: its container restarting over a broken data "
                  "directory")
        shop.pay("100.00")
        shop.sell("Лоран шоколад", "M", "1900.00")
        log.check(shop.owed() == 900, f"after the night 100 paid and a sale: {DEBTOR} owes {shop.owed()}")
        image = server.sh("docker inspect -f '{{.Config.Image}}' $(docker compose ps -q db)",
                          title="The database's image", release=False).stdout.strip()
        server.sh("docker compose stop db", title="The database stopped, as the server's reboot stops it",
                  release=False)
        server.sh(f"docker run --rm --network none -v {VOLUME}:/data --entrypoint sh {image} -c "
                  "'ls -l /data/global/pg_control && dd if=/dev/zero of=/data/global/pg_control bs=8192 count=1 "
                  "conv=notrunc 2>&1 && od -An -tx1 -N16 /data/global/pg_control'",
                  title="The failed disk: `global/pg_control` of the data directory overwritten with zeros",
                  release=False)
        broke = time.monotonic()
        server.sh("docker compose start db", title="The database started, as the server's start starts it",
                  release=False, expect=None)
        time.sleep(45)
        seen = server.sh("docker compose ps\n"
                         "echo '--- ps db'; docker compose ps db\n"
                         "echo '--- ps -a db'; docker compose ps -a db\n"
                         f"echo '--- ready'; curl -ksS https://localhost:{HTTPS}/api/v1/ready; echo\n"
                         "echo '--- api'; docker compose logs --since 15m api | tail -4\n"
                         "echo '--- db'; docker compose logs --since 15m db | tail -6\n"
                         "echo '--- disk'; df -h /\n"
                         "echo '--- volumes'; docker volume ls",
                         title="The administrator's checks 1-4 (\"When the server does not answer\"), and the "
                               "table's: `docker compose ps db`, the database's log, the disk, `docker volume ls`",
                         release=False, expect=None, tail=60).stdout
        listed = seen.split("--- ps db", 1)[0]
        log.check("not_ready" in seen and "database" in seen.split("--- ready", 1)[1].split("--- api", 1)[0],
                  "readiness from outside: not ready, `database`")
        log.check(VOLUME in seen.split("--- volumes", 1)[1],
                  f"the volume is there: `{VOLUME}` in `docker volume ls`")
        # Its SERVICE column, not NAME (the first run read NAME, and said no).
        db_rows = [" ".join(l.split()) for l in listed.splitlines()[1:] if " db " in f" {' '.join(l.split())} "]
        log.check(any("Restarting" in r for r in db_rows),
                  f"`docker compose ps` lists `db`, restarting: {[r.split(' db ', 1)[-1] for r in db_rows]}")
        while time.monotonic() - broke < 7 * 60:
            time.sleep(15)
        server.sh("docker compose logs --since 10m backup-watch | grep -E 'server_trouble|telegram|chat_' | tail -8",
                  title="The watcher, 7 minutes after the disk failed", release=False, expect=None, tail=8)

        # --- part 4: going back whole on the same server ---------------------------------------------------
        log.write("\n# Part 4. Going back whole on the same server, by the server runbook's block")
        chosen = newest_ok(collected)
        log.check(chosen == night2, f"restoring for real's step 1 on the owner's computer: the newest night whose "
                                    f"drill says ok is `{chosen}`")
        dump = ksc.open_night(log, owner_pc, collected, chosen)
        rcm.the_copy(log, server, new_home, remote, dump, "The copy, from the owner's computer")
        parts = rcm.going_back(new, main_commit)
        lines = parts[0].strip().splitlines()
        assert lines[1].startswith("docker compose --profile ops run --rm ops"), lines
        kept = sorted(p.name for p in (server.infra / "backups").iterdir())
        first = server.sh("\n".join(lines[:2]), title="The block's first line, as printed: «the state being left, "
                                                      "kept too»", expect=None, timeout=900, tail=12)
        made = sorted(set(p.name for p in (server.infra / "backups").iterdir()) - set(kept))
        log.write(f"\nIt exited {first.returncode}; new in `backups/`: {made or 'nothing'}; `last-run.json` says ok: "
                  f"{json_of(server.infra / 'backups/last-run.json').get('ok')}.")
        server.sh("\n".join([lines[0], *lines[2:]]), title="The block to its first `# here`, its first line left "
                                                           "out", timeout=2400, tail=12)
        server.sh("docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -At -c \"SELECT 1\"'",
                  title="At its first `# here`: can the database still be read?", release=False, expect=None)
        server.sh(parts[1], title="The block, to its second `# here`: the database removed, restored from "
                                  "`~/birka.dump`, its rights", timeout=2400, tail=12)
        server.sh(parts[2], title="The block, its end: started", timeout=600, tail=6)
        after = rows(server, COUNTS, "What the restored database holds")
        log.check(running(server) == (main_commit, "0041/0041") and shop.owed() == 1000
                  and after == {"sale": (3,), "refund": (1,), "credit_entry": (3,)},
                  f"gone back: `{main_commit}` on `{NEW_HEAD}`; {DEBTOR} owes {shop.owed()}, the 100 and the sale "
                  f"lost with the disk; {after}")
        server.sh("docker compose ps --format '{{.Service}} {{.State}} {{.Status}}'", title="Every service",
                  release=False)
        server.sh("rm ~/birka.dump", title="«Delete `birka.dump`, here (`rm ~/birka.dump`)»")
        dump.unlink()
        time.sleep(150)
        server.sh("docker compose logs --since 4m backup-watch | grep -E 'server_trouble|telegram|started' | tail -8",
                  title="The watcher, started again by the block, 2.5 minutes on", release=False, expect=None, tail=8)
        server.sh(f"{STATUS}; echo \"exit $?\"", title="Restoring for real's step 9: before a night runs here",
                  expect=None)
        server.sh(NIGHT, title="The first night here", timeout=900)
        status = server.sh(STATUS, title="`--status`", expect=None)
        log.check(status.returncode == 0 and "OK" in status.stdout, f"the night held; status exit {status.returncode}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        for each in servers:
            try:
                each.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None)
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

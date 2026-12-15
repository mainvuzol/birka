"""The restore lines that moved on 2026-12-14, rehearsed as printed: the
night's plaintext copy put on the server as a file only its administrator
reads, never in `backups/`, which the owner's computer collects from
(security review 2026-12-14, INFRA-1). Two ways use it:

1. **Going back whole on the same server** — the server runbook's block,
   read from it as it prints it, cut at its two `# here` lines.
2. **Restoring for real onto a new server** — the backup runbook's steps
   3-6, their commands read from it.

Each way, the copy is made with the line the runbooks print for it, run as
its remote half on the server (`umask 077 && cat > ~/birka.dump`, fed from
the owner's computer); the `ssh` hop itself is not rehearsed: one machine.
Each server has a home of its own, so `~` is the server's, not this Mac's.

Checked each way: the copy is the administrator's alone from its first
byte (`-rw-------`) and is the only one on the server; the restore reads
it from there; nothing plaintext in `backups/` nor in what the owner's
computer collects; `rm ~/birka.dump` leaves none.

The shop: the owner sells on credit to Ганна Платна, 2 000, 500 paid now —
1 500 owed at the night. After the night 300 is paid (1 200), lost by going
back (1 500 again); then 200 (1 300), lost by the new server (1 500).

Everything runs in the Compose project `birka-kept-check`, one server at a
time, Caddy on this Mac's loopback (58280/58643), at main's code. The two
networks of 2026-12-14 are made internal here: no way out but Caddy's
loopback, so nothing reaches Telegram. Test secrets are made for the run
and kept out of the log. This project's images are removed at the end; the
build cache stays.

Usage: rehearse_restore_copy_moved.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import importlib.util
import re
import shutil
import stat
import subprocess
import sys
import textwrap
import uuid
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The latest restore rehearsal, and through it the install, the night, the
# owner's computer and the API's client.
ne = _load("restore_new_env", HERE.parent / "2026-12-13-restore-new-env/rehearse_restore_new_env.py")
kr, ksc = ne.kr, ne.ksc
PROJECT, HTTP, HTTPS = kr.PROJECT, kr.HTTP, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643
Log, Server, Phone, collect, nights = ne.Log, ne.Server, ne.Phone, ne.collect, ne.nights
REPO, DOCKER_BIN, OWNER_TG = ne.REPO, ne.DOCKER_BIN, ne.OWNER_TG
NIGHT, READY, running, kyiv_now = ne.NIGHT, ne.READY, ne.running, ne.kyiv_now
DEBTOR, DEBTOR_PHONE = ne.DEBTOR, ne.DEBTOR_PHONE
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-copy-moved-1215"
for module in (ne, ne.pages, kr.gbp, ne.kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, ne.bsm, ne.bc.bos, ne.bc, ne.kn,
               ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
SERVER_RUNBOOK = REPO / ".ai/project-memory/server-runbook.md"
BACKUP_RUNBOOK = REPO / ".ai/project-memory/backup-restore-runbook.md"
VOLUME = f"{PROJECT}_db_data"

OVERRIDE = f"""\
# The rehearsal's own, for the two networks of 2026-12-14: no way out of
# them but Caddy's loopback ports.
networks:
  edge:
    internal: true
  data:
    internal: true
  outside: {{}}
services:
  caddy:
    networks: [edge, outside]
    ports: !override
      - "127.0.0.1:{HTTP}:80"
      - "127.0.0.1:{HTTPS}:443"
      - "127.0.0.1:{HTTPS}:443/udp"
"""


# --- the runbooks, as printed -------------------------------------------------


def copy_line() -> str:
    """The remote half of the copy both runbooks print: the backup runbook's
    own block, and the server runbook's line, the same command."""
    printed = re.search(r"```sh\n\s*ssh <you>@<server> '(.+?)' < birka\.dump\n\s*```", BACKUP_RUNBOOK.read_text())
    assert printed, "the backup runbook prints no copy line"
    remote = printed.group(1)
    flat = " ".join(SERVER_RUNBOOK.read_text().split())
    assert f"`ssh <you>@<server> '{remote}' < birka.dump`" in flat, "the server runbook prints another copy line"
    return remote


def going_back(srv: Path, commit: str) -> list[str]:
    """Going back 3, on the same server: the block as the server runbook
    prints it, for this server (its path, its volume, Caddy's loopback
    port), cut at its two `# here` lines."""
    bullet = SERVER_RUNBOOK.read_text().split("**On the same server**", 1)[1]
    block = textwrap.dedent(bullet.split("```sh\n", 1)[1].split("```", 1)[0])
    block = (block.replace("/srv/birka", str(srv))
             .replace("<the previous release commit>", commit)
             .replace("birka_db_data", VOLUME)
             .replace("curl -fsS ", "curl -kfsS ")
             .replace("https://<domain>/", f"https://localhost:{HTTPS}/"))
    parts, current = [], []
    for line in block.splitlines():
        if line.startswith("# here"):
            parts.append("\n".join(current))
            current = []
        else:
            current.append(line)
    parts.append("\n".join(current))
    return parts


def restoring_for_real(srv: Path) -> dict[str, str]:
    """Restoring for real's steps 3, 4 and 5: their commands as the backup
    runbook prints them, for this server's path."""
    text = BACKUP_RUNBOOK.read_text()
    steps = text.split("3. Prepare the new server", 1)[1].split("6. **Step 8's people first.**", 1)[0]
    blocks = [textwrap.dedent(b.split("```", 1)[0]) for b in steps.split("```sh\n")[1:]]
    assert len(blocks) == 4 and blocks[0].startswith("ssh <you>@<server>"), blocks
    return {name: block.replace("/srv/birka", str(srv)).strip()
            for name, block in zip(("copy", "3", "4", "5"), blocks)}


# --- what is checked ----------------------------------------------------------


def the_copy(log: Log, server: Server, home: Path, remote: str, dump: Path, title: str) -> bool:
    """The copy line's remote half, run on the server and fed the owner's
    file; then what the server holds."""
    server.sh(f"{remote} < {dump}", title=title, release=False)
    copy = home / "birka.dump"
    mode = stat.filemode(copy.stat().st_mode) if copy.exists() else "none"
    same = copy.exists() and copy.read_bytes() == dump.read_bytes()
    others = sorted(str(p.relative_to(server.srv.parent.parent)) for p in server.srv.parent.parent.rglob("*.dump")
                    if p != copy)
    held = mode == "-rw-------" and same and not others
    log.check(held, f"`~/birka.dump` is {mode}, the owner's file byte for byte: {same}; other plaintext copies on "
                    f"the server: {others or 'none'}")
    return held


def nothing_plain(log: Log, server: Server, owner_pc: Path, collected: Path, title: str) -> bool:
    backups = server.infra / "backups"
    in_backups = sorted(p.name for p in backups.glob("*.dump")) if backups.exists() else []
    if backups.exists():
        collect(log, server.srv, backups, collected, title)
    plain = sorted(p.name for p in collected.rglob("*.dump"))
    return log.check(not in_backups and not plain,
                     f"nothing plaintext in `backups/` ({in_backups or 'none'}) nor among what the owner's computer "
                     f"collects ({plain or 'none'})")


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(OVERRIDE)
    main_commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                                 capture_output=True, text=True, check=True).stdout.strip()
    remote = copy_line()
    log.write(f"# Rehearsal: the restore lines that moved on 2026-12-14, as printed\n\nMain, `{main_commit}`; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, one server at a time, Caddy on "
              f"127.0.0.1:{HTTP}/{HTTPS}; `edge` and `data` internal; test secrets, the tests' fake bot token. Each "
              f"server's shell has a home of its own. The copy line both runbooks print, its remote half run on the "
              f"server: `{remote}`.")
    srv = WORK / "server/srv/birka"
    home = WORK / "server/home"
    home.mkdir(parents=True)
    server = Server(log, srv, override)
    server.shell["HOME"] = str(home)
    servers: list[Server] = [server]
    try:
        # --- part 1: installed; Ганна's debt; the night -----------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{main_commit}`; {DEBTOR}'s debt; the night")
        kr.install_at(log, server, srv, owner_pc, main_commit)
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран шоколад", "L", 2)
        choc, choc_l = goods.size("Лоран шоколад", "L")
        credit = owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": choc, "size_id": choc_l, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "2000.00"}], "payment_method": "CASH",
            "credit": {"customer_name": DEBTOR, "customer_phone": DEBTOR_PHONE, "paid_now": "500.00"}},
            key=True, expect=201)["credit"]["credit_id"]

        def owed() -> Decimal:
            return Decimal(Phone(OWNER_TG, "Власниця").get(f"/api/v1/credits/{credit}")["owed"])

        def pay(amount: str) -> None:
            Phone(OWNER_TG, "Власниця").ok("POST", f"/api/v1/credits/{credit}/payments",
                                           {"command_id": str(uuid.uuid4()), "amount": amount,
                                            "payment_method": "CASH"}, expect=201)

        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected) and owed() == 1500,
                  f"the owner's computer holds {night}: {DEBTOR} owes 1 500")
        pay("300.00")
        log.check(owed() == 1200, f"after the night 300 paid: {DEBTOR} owes {owed()}")

        # --- part 2: going back whole on the same server ------------------------------------------------
        log.write("\n# Part 2. Going back whole on the same server, by the server runbook's block")
        dump = ksc.open_night(log, owner_pc, collected, night)
        the_copy(log, server, home, remote, dump, "The copy, from the owner's computer: the line's remote half")
        parts = going_back(srv, main_commit)
        log.check(len(parts) == 3 and parts[2].count("< ~/birka.dump") == 0 and "< ~/birka.dump" in parts[1],
                  f"the block has its two `# here` lines ({len(parts)} parts) and restores from `~/birka.dump`")
        server.sh(parts[0], title="Going back 3, the block to its first `# here`", timeout=2400, tail=12)
        log.write("\nAt its first `# here`: nothing was erased or changed in access since the night; the queries "
                  "are the earlier rehearsals' (2026-12-06), not repeated.")
        server.sh(parts[1], title="The block, to its second `# here`: the database removed, restored from "
                                  "`~/birka.dump`, its rights", timeout=2400, tail=12)
        server.sh(parts[2], title="The block, its end: started", timeout=600, tail=6)
        log.check(running(server)[0] == main_commit and owed() == 1500,
                  f"gone back: `{main_commit}` runs; {DEBTOR} owes {owed()}, the 300 lost with the night")
        nothing_plain(log, server, owner_pc, collected, "The owner's computer collects after going back")
        server.sh("rm ~/birka.dump", title="«Delete `birka.dump`, here (`rm ~/birka.dump`)»")
        dump.unlink()
        log.check(not (home / "birka.dump").exists() and not dump.exists(),
                  "no `birka.dump` on the server nor on the owner's computer")
        pay("200.00")
        log.check(owed() == 1300, f"after going back 200 paid: {DEBTOR} owes {owed()}")

        # --- part 3: restoring for real onto a new server ---------------------------------------------
        log.write("\n# Part 3. The server lost; restoring for real onto a new one, by the backup runbook's steps 3-6")
        env = owner_pc / "password-manager.env"
        shutil.copy(srv / "infra/.env", env)
        log.secrets.extend(line.split("=", 1)[1] for line in env.read_text().splitlines()
                           if line.split("=", 1)[0] in ("POSTGRES_PASSWORD", "BIRKA_APP_DB_PASSWORD",
                                                        "BIRKA_SESSION_SECRET") and "=" in line)
        server.sh("docker compose --profile ops down -v --remove-orphans", title="The old server is lost, "
                                                                            "its volumes too")
        servers.remove(server)
        new = WORK / "new-server/srv/birka"
        new_home = WORK / "new-server/home"
        new_home.mkdir(parents=True)
        subprocess.run(["git", "clone", "-q", str(REPO), str(new)], check=True)
        subprocess.run(["git", "-C", str(new), "checkout", "-q", "--detach", main_commit], check=True)
        server = Server(log, new, override)
        server.shell["HOME"] = str(new_home)
        servers.append(server)
        shutil.copy(env, server.infra / ".env")
        (server.infra / ".env").chmod(0o600)
        log.write("\nStep 3: the code at the release the shop ran, the `.env` from the password manager in `infra/`.")
        steps = restoring_for_real(new)
        log.check(steps["copy"] == f"ssh <you>@<server> '{remote}' < birka.dump" and "< ~/birka.dump" in steps["4"],
                  "the backup runbook's step 3 prints the copy line; its step 4 restores from `~/birka.dump`")
        dump = ksc.open_night(log, owner_pc, collected, night)
        the_copy(log, server, new_home, remote, dump, "Step 3, the copy, from the owner's computer: the line's "
                                                      "remote half")
        server.sh(steps["3"], title="Step 3: build, and the database alone", release=False, timeout=2400, tail=6)
        # The administrator's session keeps step 3's `export` (Server.release).
        server.sh(steps["4"], title="Step 4: the restore, from `~/birka.dump`", timeout=600)
        server.sh(steps["5"], title="Step 5: the schema and the app's role", timeout=600)
        server.sh(f"docker compose up -d\n{READY}", title="Step 6: started (no people to make again)", timeout=600)
        log.check(running(server)[0] == main_commit and owed() == 1500,
                  f"restored: `{main_commit}` runs; {DEBTOR} owes {owed()}, the 200 lost with the old server")
        nothing_plain(log, server, owner_pc, collected, "The owner's computer collects from the new server")
        server.sh("rm ~/birka.dump", title="Step 6: «on the server (`rm ~/birka.dump`)»")
        dump.unlink()
        log.check(not (new_home / "birka.dump").exists() and not dump.exists(),
                  "no `birka.dump` on the new server nor on the owner's computer")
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

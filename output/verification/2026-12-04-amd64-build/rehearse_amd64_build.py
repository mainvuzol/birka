"""The first install built from nothing for linux/amd64, an update with its
image prune, and going back after the prune — rehearsed on 2026-12-04 with
the server runbook as it stands at main.

The build-from-nothing rehearsal of 2026-12-04 built on this Mac's own
architecture, arm64; a server is most likely amd64. Every rehearsal so far
left out the update's last line, `docker image prune -f && docker builder
prune -f --filter until=720h`: on this Mac it would delete other projects'
images. And none has counted what an install, an update and going back
pull from Docker Hub, whose anonymous pulls are limited per address.

This runs on a Docker engine of its own, `docker:dind` (pinned by its
digest) as a container of the Compose project `birka-edge-check` in this
Mac's Docker, every image in it amd64 under Docker's emulation
(`DOCKER_DEFAULT_PLATFORM=linux/amd64`). The Mac's own images are not used
by it, pruned or changed. In the engine, as written in the runbook:

1. **The install from nothing at main**: steps 2-4, each command alone and
   timed; every image checked to be amd64; steps 6-7, the owner and two
   sellers; the API used.
2. **Going back by the code alone** to the release of 2026-10-16
   (`7d6835db`), so the next update has an old release to leave.
3. **A new version, the block whole, its prune run**: what it deletes, what
   stays, the disk before and after.
4. **After the backup the update took**: Оксана's sign-ins ended
   (`scripts.people sign-out`, a lost phone), Дарина taken out of `MAIN`,
   the second store blocked by the owner.
5. **Going back whole after the prune**, on the same server: the old
   release built again with its images pruned; then whether the sign-out,
   the removal and the block still stand.
6. **Fixed forward** with the update's block whole, its prune again.

Docker Hub's anonymous pull count is read before and after each part
(`ratelimitpreview/test`, whose HEAD does not count as a pull). Inside the
engine the compose network is internal and Caddy alone listens; the engine
publishes Caddy's ports on this Mac's loopback (58080/58443) only, for the
phones' sign-ins. Test secrets are made for the run and kept out of the log.

Usage: rehearse_amd64_build.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import importlib.util
import json
import re
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

import httpx

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


build = _load("build_from_nothing", HERE.parent / "2026-12-04-build-from-nothing/rehearse_build_from_nothing.py")
install = build.install
Log, Phone, collect, nights = install.Log, install.Phone, install.collect, install.nights
FreshServer, docker, pins, DIND, ENGINE, OLD = (build.FreshServer, build.docker, build.pins, build.DIND,
                                                build.ENGINE, build.OLD)
REPO, HOME, DOCKER_BIN, PROJECT = install.REPO, install.HOME, install.DOCKER_BIN, install.PROJECT
HTTP, HTTPS, BOT_TOKEN, OWNER_TG = install.HTTP, install.HTTPS, install.BOT_TOKEN, install.OWNER_TG
OKSANA_TG, DARYNA_TG = 700_000_402, 700_000_406
WORK = HOME / ".cache/birka-runtime/rehearsal-amd64-1204"
build.WORK = WORK
PLATFORM = "linux/amd64"
VOLUME = f"{PROJECT}_db_data"   # birka_db_data on a server (`name: birka`)
READY = f"curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:{HTTPS}/api/v1/ready; echo"
IMAGES = ("birka-edge-check-api", "birka-edge-check-web", "birka-edge-check-backup-watch", "birka-edge-check-ops")
UPDATE = (
    "docker compose --profile ops run --rm ops                 # a backup now, before anything changes\n"
    "git -C /srv/birka fetch && git -C /srv/birka checkout {to}\n"
    "export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)\n"
    "docker compose build && docker compose --profile ops build ops\n"
    "docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here\n"
    "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too\n"
    "docker compose up -d\n"
    f"{READY}\n"
    "docker image prune -f && docker builder prune -f --filter until=720h   # what the old images left")
# Restoring's step 7, its first query, and its like for access: who was
# given or lost a role, turned off or signed out, and which store changed,
# since the night restored.
ACCESS = ("SELECT a.created_at, a.action, s.name AS store_changed, a.after\n"
          "FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id\n"
          "WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '{taken}'\n"
          "ORDER BY a.created_at;")

# Inside the engine Caddy listens on all of the engine's addresses: the
# engine publishes them on this Mac's loopback alone.
OVERRIDE = f"""\
# The rehearsal's own: no way out of the compose network but Caddy's ports,
# which the engine publishes on this Mac's loopback only.
networks:
  default:
    internal: true
  edge: {{}}
services:
  caddy:
    networks: [default, edge]
    ports: !override
      - "{HTTP}:80"
      - "{HTTPS}:443"
      - "{HTTPS}:443/udp"
"""


def hub() -> tuple[str, str]:
    """Docker Hub's anonymous pull limit and what is left of it, for this
    address: a token for `ratelimitpreview/test` and a HEAD of its manifest,
    which is not a pull. The address itself is not logged."""
    try:
        with httpx.Client(timeout=30) as client:
            token = client.get("https://auth.docker.io/token", params={
                "service": "registry.docker.io", "scope": "repository:ratelimitpreview/test:pull"}).json()["token"]
            head = client.head("https://registry-1.docker.io/v2/ratelimitpreview/test/manifests/latest",
                               headers={"Authorization": f"Bearer {token}"})
    except (httpx.HTTPError, KeyError, ValueError) as error:
        return f"unread ({type(error).__name__})", "unread"
    return head.headers.get("ratelimit-limit", "not given"), head.headers.get("ratelimit-remaining", "not given")


def left(remaining: str) -> int | None:
    try:
        return int(remaining.split(";")[0])
    except ValueError:
        return None


class Pulls:
    """Docker Hub's count, read at each mark: what each part pulled."""

    def __init__(self, log: Log) -> None:
        self.log = log
        self.marks: list[tuple[str, str, str]] = []

    def mark(self, what: str) -> None:
        limit, remaining = hub()
        self.marks.append((what, limit, remaining))
        before = left(self.marks[-2][2]) if len(self.marks) > 1 else None
        now = left(remaining)
        spent = f"; {before - now} counted since the last mark" if before is not None and now is not None else ""
        self.log.write(f"\nDocker Hub, {what}: limit `{limit}`, left `{remaining}`{spent}.")

    def table(self) -> str:
        rows = ["| Mark | Limit | Left | Counted since the mark before |", "|---|---|---|---|"]
        for i, (what, limit, remaining) in enumerate(self.marks):
            before = left(self.marks[i - 1][2]) if i else None
            now = left(remaining)
            rows.append(f"| {what} | `{limit}` | `{remaining}` | "
                        f"{before - now if before is not None and now is not None else '—'} |")
        return "\n".join(rows)


def arch(server: FreshServer, title: str) -> str:
    return server.sh("for i in " + " ".join(IMAGES) + "; do\n"
                     "  echo \"$i $(docker image inspect --format '{{.Os}}/{{.Architecture}}' $i)\"\n"
                     "done\n"
                     "docker compose exec -T api uname -m\n"
                     "docker compose exec -T db uname -m", title=title, release=False).stdout


def running(server: FreshServer) -> tuple[str, str]:
    said = server.sh("docker compose exec -T api printenv BIRKA_RELEASE\n"
                     "docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -At "
                     "-c \"SELECT version_num FROM alembic_version\"'",
                     title="What the API runs, and the schema", release=False).stdout.split()
    return said[0], said[-1]


def disk(server: FreshServer, title: str) -> str:
    return server.sh("echo \"images: $(docker images -q | wc -l), dangling: $(docker images -qf dangling=true | wc -l)\"\n"
                     "docker images --format '{{.Repository}}:{{.Tag}} {{.ID}} {{.Size}}'\n"
                     "docker system df --format '{{.Type}}: {{.TotalCount}} ({{.Size}}, reclaimable {{.Reclaimable}})'",
                     title=title, release=False, tail=40).stdout


def block(owner: Phone, store_id: str) -> str:
    """The owner blocks a store, as «Магазини» does; its state after."""
    answer = owner.call("POST", f"/api/v1/stores/{store_id}/state",
                        {"command_id": str(uuid.uuid4()), "state": "BLOCKED", "reason": "Репетиція: після копії"})
    return answer.json().get("state", str(answer.status_code)) if answer.status_code == 200 else str(answer.status_code)


def store_state(owner: Phone, code: str) -> str:
    return next(s["state"] for s in owner.get("/api/v1/stores") if s["code"] == code)


def people(command: str, person: int, where: str = "") -> str:
    return ("docker compose run --rm --no-deps api python -m scripts.people " + command + " \\\n"
            f"  --approved-by {OWNER_TG} --telegram-user-id {person}" + (f" {where}" if where else ""))


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    collected = owner_pc / "birka-backups"
    override = WORK / "override.yml"
    override.write_text(OVERRIDE)
    srv = WORK / "server/srv/birka"
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    had_dind = docker("image", "inspect", DIND, check=False).returncode == 0
    mac_images = docker("images", "--format", "{{.Repository}}:{{.Tag}} {{.ID}}").stdout.split("\n")
    log.write(f"# Rehearsal: the install built from nothing for linux/amd64, an update with its prune, and going "
              f"back after it\n\nMain at `{commit}`; started {time.strftime('%Y-%m-%d %H:%M:%S %Z')}. The new server: "
              f"`{DIND}` as the container `{ENGINE}` (Compose project `{PROJECT}`), its own Docker engine with "
              f"nothing pulled or built, every image in it `{PLATFORM}` under emulation; this Mac's Docker "
              f"{docker('version', '--format', '{{.Server.Version}}').stdout.strip()} on "
              f"{docker('info', '--format', '{{.Architecture}}').stdout.strip()}. Test secrets, the tests' fake bot "
              "token; inside the server, no way out of the compose network but Caddy's ports, published on this "
              "Mac's loopback only.")
    log.write(f"\nThis Mac's images before: {len([l for l in mac_images if l])}; the dind image "
              f"{'already here' if had_dind else 'not here: pulled for this run, removed after'}.")
    pinned = pins()
    log.write("\nThe pins, as the repository names them:\n\n" + "\n".join(f"- `{n}@{d}`" for n, d in pinned.items()))
    pulls = Pulls(log)
    server: FreshServer | None = None
    try:
        pulls.mark("before anything")
        keygen = docker("run", "--rm", "--network", "none", "-v", f"{owner_pc}:/owner", "--entrypoint", "age-keygen",
                        "birka-edge-check-ops", "-o", "/owner/birka-backup-key.txt")
        recipient = next(l.split(": ", 1)[1].strip() for l in (keygen.stderr + keygen.stdout).splitlines()
                         if "public key:" in l.lower())
        log.secrets.append(next(l for l in (owner_pc / "birka-backup-key.txt").read_text().splitlines()
                                if l.startswith("AGE-SECRET-KEY")))

        # --- 1. the install from nothing, amd64 --------------------------------
        log.write("\n# Part 1. The install from nothing at main, every image amd64\n\n`git clone` of this checkout "
                  f"stands for the clone from GitHub into /srv/birka (mounted into the server); `git checkout {commit}`.")
        subprocess.run(["git", "clone", "-q", str(REPO), str(srv)], check=True)
        subprocess.run(["git", "-C", str(srv), "checkout", "-q", "--detach", commit], check=True)
        # The clone's origin is this checkout's path on the Mac, which the
        # engine cannot see: its history, read-only, at /srv/origin.git, so the
        # update's `git fetch` reads it as a server reads GitHub.
        subprocess.run(["git", "-C", str(srv), "remote", "set-url", "origin", "/srv/origin.git"], check=True)
        log.write("\nThe clone's origin is this checkout's history, mounted read-only into the server at "
                  "/srv/origin.git, for the update's `git fetch`.")
        started = time.monotonic()
        docker("run", "-d", "--privileged", "--name", ENGINE, "--label", f"com.docker.compose.project={PROJECT}",
               "-e", "DOCKER_TLS_CERTDIR=", "-e", f"DOCKER_DEFAULT_PLATFORM={PLATFORM}",
               "-p", f"127.0.0.1:{HTTP}:{HTTP}", "-p", f"127.0.0.1:{HTTPS}:{HTTPS}",
               "-v", f"{srv}:/srv/birka", "-v", f"{override}:/srv/override.yml:ro",
               "-v", f"{REPO / '.git'}:/srv/origin.git:ro", DIND, timeout=1800)
        log.write(f"\nThe server started ({time.monotonic() - started:.0f} s).")
        for _ in range(60):
            if docker("exec", ENGINE, "docker", "info", check=False).returncode == 0:
                break
            time.sleep(1)
        server = FreshServer(log, srv, override, out)
        server.sh("apk add --no-cache git curl openssl > /dev/null\n"
                  "git config --global --add safe.directory /srv/birka\n"
                  "git config --global --add safe.directory /srv/origin.git\n"
                  "docker version --format 'Docker {{.Server.Version}}'\n"
                  "docker compose version\n"
                  "docker info --format '{{.Architecture}}, storage: {{.Driver}}'\n"
                  "echo \"DOCKER_DEFAULT_PLATFORM=$DOCKER_DEFAULT_PLATFORM\"",
                  title="The server's own: git, curl and openssl; its Docker; the platform every command asks for",
                  release=False)
        empty = server.sh("echo \"images: $(docker images -aq | wc -l)\"\n"
                          "docker system df --format '{{.Type}}: {{.TotalCount}} ({{.Size}})'",
                          title="Nothing pulled or built yet", release=False)
        log.check("images: 0" in empty.stdout and "Build Cache: 0" in empty.stdout,
                  "the server's Docker holds no image and no build cache")
        alpine = next(f"{n}@{d}" for n, d in pinned.items() if n.startswith("alpine"))
        emulated = server.sh(f"docker run --rm {alpine} uname -m",
                             title="amd64 under emulation: the pinned Alpine (the ops image's base) runs here",
                             release=False)
        log.check(emulated.stdout.strip().splitlines()[-1] == "x86_64",
                  "an amd64 container runs on this arm64 engine: `uname -m` says x86_64")
        pulls.mark("after the server's engine started and ran the pinned Alpine")
        server.sh("cp .env.example .env && chmod 600 .env", title="2. .env from the example", release=False)
        made = {k: server.sh(f"openssl rand -base64 {n}", title=f"2. {k}: `openssl rand -base64 {n}`",
                             release=False, tail=0).stdout.strip()
                for k, n in (("POSTGRES_PASSWORD", 32), ("BIRKA_APP_DB_PASSWORD", 32), ("BIRKA_SESSION_SECRET", 48))}
        log.secrets.extend(made.values())
        for key, value in {"BIRKA_APP_ENV": "production", "BIRKA_DOMAIN": "localhost", **made,
                           "BIRKA_TELEGRAM_BOT_TOKEN": BOT_TOKEN, "BIRKA_BACKUP_AGE_RECIPIENTS": recipient,
                           "BIRKA_SENTRY_DSN": ""}.items():
            server.set_env(key, value)
        server.sh("docker compose build", title="3. `docker compose build`: web, api, backup-watch",
                  timeout=5400, tail=12, keep="build-main.log")
        server.sh("docker compose --profile ops build ops", title="3. `docker compose --profile ops build ops`",
                  timeout=5400, tail=12, keep="build-ops-main.log")
        server.sh("docker compose up -d --wait db", title="3. `docker compose up -d --wait db`: PostgreSQL pulled",
                  timeout=1800, tail=12)
        migrated = server.sh(
            "docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
            "docker compose --profile ops run --rm --no-deps ops alembic check\n"
            "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role",
            title="3. Migration, check, the app's role", timeout=1800, tail=12)
        log.check("No new upgrade operations detected." in migrated.stdout and "birka_app: created" in migrated.stdout,
                  "`alembic check` finds nothing; `scripts.app_role` creates birka_app")
        server.sh("mkdir -p backups   # `&& sudo chown 10001 backups` on a server; Docker Desktop's sharing "
                  "needs none", title="8. The backups' directory", release=False)
        server.sh("docker compose up -d", title="4. `docker compose up -d`: Caddy pulled", timeout=1800, tail=12)
        checked = server.sh(
            f"curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:{HTTPS}/api/v1/health; echo\n"
            f"curl -kfsS https://localhost:{HTTPS}/api/v1/ready; echo",
            title="4. The health and readiness checks (`-k`: the local certificate)")
        log.check('"status":"ok"' in checked.stdout and '"status":"ready"' in checked.stdout,
                  "healthy and ready")
        platforms = arch(server, "Every image the server built, its platform; the API's and the database's machine")
        log.check(all(f"{i} linux/amd64" in platforms for i in IMAGES) and platforms.count("x86_64") == 2,
                  "every image built is linux/amd64; the API and PostgreSQL run as x86_64")
        held = server.sh("docker images --digests --format '{{.Repository}}:{{.Tag}} {{.Digest}} {{.Size}}'",
                         title="What the server pulled, by digest", release=False, tail=40)
        log.check(all(d in held.stdout for n, d in pinned.items() if n.startswith(("postgres", "caddy"))),
                  "PostgreSQL and Caddy held by their pinned digests")
        pulls.mark("after the install from nothing")
        server.sh("docker compose run --rm --no-deps api python -m scripts.seed_organization \\\n"
                  f"  --telegram-user-id {OWNER_TG} --owner-name \"Власниця\" --org-name \"Репетиція\" \\\n"
                  "  --main-name \"Магазин на Ринку\" --second-name \"Магазин у ТЦ\"\n"
                  + people("grant", OKSANA_TG, "--store MAIN --role SELLER --name \"Оксана\"") + "\n"
                  + people("grant", DARYNA_TG, "--store MAIN --role SELLER --name \"Дарина\""),
                  title="6-7. The owner and the places; Оксана and Дарина, sellers of MAIN")
        owner = Phone(OWNER_TG, "Власниця")
        stores = {s["code"]: s["id"] for s in owner.get("/api/v1/me")["stores"]}
        made_model = owner.call("POST", "/api/v1/catalog/products", {
            "store_id": stores["MAIN"], "concept": "Лоран шоколад", "variant": {"color": "шоколад"},
            "sizes": [{"system": "ALPHA", "code": c} for c in ("M", "L")]}, key=True)
        log.check(owner.signed_in == 200 and made_model.status_code == 201,
                  f"the owner signs in through Caddy on this Mac's loopback and adds a model on the amd64 API "
                  f"({owner.signed_in}, {made_model.status_code})")

        # --- 2. back by the code alone, so there is an old release ------------
        log.write(f"\n# Part 2. Going back by the code alone to `{OLD}`, so an update has an old release to leave")
        server.sh(f"git -C /srv/birka checkout -q {OLD}\n"
                  "export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)\n"
                  "docker compose build && docker compose --profile ops build ops\n"
                  "docker compose up -d\n"
                  f"{READY}",
                  title=f"Going back, 1: the code alone, to `{OLD}` (its own locks, amd64)", timeout=5400, tail=12,
                  release=False, keep="build-old.log")
        log.check(running(server)[0] == OLD, f"the API runs `{OLD}`")
        pulls.mark(f"after `{OLD}` was built")

        # --- 3. a new version, the prune run ------------------------------------
        log.write("\n# Part 3. A new version, the block whole, its prune run")
        before = disk(server, "The server's images and disk before the update")
        nights_before = set(nights(server.infra / "backups"))
        updated = server.sh(UPDATE.format(to=commit), title=f"A new version, `{OLD}` → `{commit}`, the block whole",
                            timeout=5400, tail=40, release=False, keep="update-prune.log")
        after = disk(server, "The server's images and disk after it")
        taken = sorted(set(nights(server.infra / "backups")) - nights_before)
        dangling_after = after.splitlines()[0]
        cache_before, cache_after = (next(l for l in d.splitlines() if l.startswith("Build Cache:"))
                                     for d in (before, after))
        reclaimed = re.findall(r"Total reclaimed space: (\S+)", updated.stdout)
        log.check(running(server) == (commit, "0041_first_days_mark") and "dangling: 0" in dangling_after
                  and reclaimed and taken,
                  f"the API runs `{commit}`; the update's backup `{taken[:1]}`; the prune ran: the rebuilt images "
                  f"replaced the old ones and left none dangling (`{before.splitlines()[0]}` → `{dangling_after}`), "
                  f"so the image prune deleted nothing ({reclaimed[:1]}); the build cache, none of it 30 days old, "
                  f"stays (`{cache_before}` → `{cache_after}`)")
        log.check(all(d in after for n, d in pinned.items() if n.startswith(("postgres", "caddy")))
                  or all(n.split(":")[0] in after for n in pinned if n.startswith(("postgres", "caddy"))),
                  "PostgreSQL and Caddy, in use, stay")
        pulls.mark("after the update and its prune")

        # --- 4. after the backup: a sign-out and a removal ---------------------
        log.write("\n# Part 4. After the backup the update took: a lost phone's sign-ins ended, a seller taken out, "
                  "a store blocked")
        night = taken[0]
        manifest = json.loads((server.infra / f"backups/{night}.json").read_text())
        oksana = Phone(OKSANA_TG, "Оксана")
        daryna = Phone(DARYNA_TG, "Дарина")
        log.check(oksana.signed_in == 200 and daryna.signed_in == 200
                  and oksana.call("GET", "/api/v1/me").status_code == 200,
                  "Оксана's phone and Дарина's signed in, after the backup")
        server.sh(people("sign-out", OKSANA_TG) + "\n" + people("remove", DARYNA_TG, "--store MAIN"),
                  title="Оксана's phone lost: every sign-in of Оксана's ended; Дарина taken out of MAIN, the last store Дарина had")
        lost_phone = oksana.call("GET", "/api/v1/me")
        daryna_again = Phone(DARYNA_TG, "Дарина")
        log.check(lost_phone.status_code == 401 and daryna_again.signed_in != 200,
                  f"the lost phone's token is refused ({lost_phone.status_code}); Дарина cannot sign in "
                  f"({daryna_again.signed_in})")
        blocked = block(owner, stores["SECOND"])
        log.check(blocked == "BLOCKED", "the owner blocks «Магазин у ТЦ» (`POST /stores/{id}/state`, what "
                  f"«Магазини» sends): {blocked}")

        # --- 5. going back whole, after the prune --------------------------------
        log.write(f"\n# Part 5. Going back whole, after the prune: the backup `{night}`, on the same server")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the nights")
        archive = next(collected.rglob(f"{night}.dump.age"))
        opened = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age", "birka-edge-check-ops", "--decrypt",
                                 "-i", "/owner/birka-backup-key.txt", "-o", "/owner/birka.dump",
                                 f"/owner/{archive.relative_to(owner_pc)}"], capture_output=True, text=True)
        digest = subprocess.run(["shasum", "-a", "256", str(owner_pc / "birka.dump")], capture_output=True,
                                text=True).stdout.split()[0]
        log.check(pulled.returncode == 0 and opened.returncode == 0 and digest == manifest["archive_sha256"]
                  and manifest.get("alembic_revision") == "0041_first_days_mark",
                  f"restoring for real's steps 1-2: collected, opened with the owner's key, its SHA-256 equals "
                  f"`archive_sha256`; it names `{manifest.get('alembic_revision')}`")
        shutil.copy(owner_pc / "birka.dump", server.infra / "backups/birka.dump")
        stamp = night.removeprefix("birka-")
        when = f"{stamp[0:4]}-{stamp[4:6]}-{stamp[6:8]} {stamp[9:11]}:{stamp[11:13]}:{stamp[13:15]}+00"
        changed = server.psql(ACCESS.format(taken=when), title="Access changed since the backup, listed while the "
                              "database being left can be read (proposed beside restoring's step 7)")
        log.check("people.signed_out" in changed and "people.removed" in changed and str(OKSANA_TG) in changed
                  and str(DARYNA_TG) in changed and "store.blocked|Магазин у ТЦ" in changed,
                  "the audit log names the three changes since the backup: Оксана's sign-out, Дарина's removal, "
                  "«Магазин у ТЦ» blocked, by its name")
        whole = server.sh(
            "docker compose --profile ops run --rm ops       # the state being left, kept too\n"
            f"git -C /srv/birka checkout -q {OLD}   # the code the backup was taken with\n"
            "export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)\n"
            "docker compose build && docker compose --profile ops build ops\n"
            "docker compose stop api backup-watch            # nothing writes while the database goes back\n"
            f"docker compose rm -sf db && docker volume rm {VOLUME}   # birka_db_data on a server\n"
            "docker compose up -d --wait db\n"
            "docker compose exec -T db sh -c 'pg_restore --username=\"$POSTGRES_USER\" --dbname=\"$POSTGRES_DB\" "
            "--exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump\n"
            "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no "
            "rights\n"
            "docker compose up -d\n"
            f"{READY}",
            title="Going back, 3, on the same server (server runbook), the block, after the update's prune",
            timeout=5400, tail=16, release=False, keep="goback-whole.log")
        log.check(running(server) == (OLD, "0041_first_days_mark"),
                  f"the API runs `{OLD}` on the backup's schema, `0041` (the code alone had left it there)")
        steps = set(re.findall(r"^#(\d+) \[[^\]]+\] RUN ", whole.stdout, re.M))
        cached = set(re.findall(r"^#(\d+) CACHED", whole.stdout, re.M))
        log.check(bool(steps) and steps <= cached,
                  f"the previous release built again from the build cache the prune kept: each of its {len(steps)} "
                  f"RUN steps CACHED ({whole.took:.0f} s for the whole block)")
        pulls.mark("after going back whole")
        back_phone = oksana.call("GET", "/api/v1/me")
        daryna_back = Phone(DARYNA_TG, "Дарина")
        second = store_state(owner, "SECOND")
        log.write(f"\nThe lost phone's token after the restore: {back_phone.status_code}; Дарина signing in: "
                  f"{daryna_back.signed_in}; «Магазин у ТЦ»: {second}.")
        log.check(back_phone.status_code == 200 and daryna_back.signed_in == 200 and second == "ACTIVE",
                  "the restore brings back what the backup held: the lost phone's sign-in works again, Дарина "
                  "signs in again, and «Магазин у ТЦ» trades again — the three changes since the backup are undone")
        server.sh(people("sign-out", OKSANA_TG) + "\n" + people("remove", DARYNA_TG, "--store MAIN"),
                  title="Each change listed, made again with the owner's word: the people's two")
        again = block(owner, stores["SECOND"])
        log.check(oksana.call("GET", "/api/v1/me").status_code == 401 and Phone(DARYNA_TG, "Дарина").signed_in != 200
                  and again == "BLOCKED",
                  f"made again: the lost phone refused, Дарина out, «Магазин у ТЦ» blocked on «Магазини» ({again})")
        (owner_pc / "birka.dump").unlink()
        server.sh("rm backups/birka.dump", title="birka.dump deleted", release=False)

        # --- 6. fixed forward, the prune again -----------------------------------
        log.write("\n# Part 6. Fixed forward, the block whole, its prune again")
        server.sh(UPDATE.format(to=commit), title=f"A new version, `{OLD}` → `{commit}`, the block whole",
                  timeout=5400, tail=24, release=False, keep="update-again.log")
        final = disk(server, "The server's images and disk at the end")
        log.check(running(server) == (commit, "0041_first_days_mark") and "dangling: 0" in final.splitlines()[0],
                  f"the API runs `{commit}`; nothing dangling (`{final.splitlines()[0]}`)")
        pulls.mark("at the end")
        log.write("\n## Docker Hub's count, at each mark\n\n" + pulls.table())
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        try:
            docker("rm", "-f", "-v", ENGINE, check=False, timeout=300)
            if not had_dind:
                docker("image", "rm", DIND, check=False)
            after_mac = docker("images", "--format", "{{.Repository}}:{{.Tag}} {{.ID}}").stdout.split("\n")
            log.write(f"\nRemoved: the server, its engine's volume and everything in it"
                      f"{', and the dind image' if not had_dind else ''}.")
            log.check(sorted(after_mac) == sorted(mac_images), "this Mac's images exactly as before")
            shutil.rmtree(WORK, ignore_errors=True)
        except Exception as error:  # noqa: BLE001
            log.write(f"\nCould not remove: {error!r}")
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

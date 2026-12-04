"""The first install built from nothing, rehearsed on 2026-12-04 with the
server runbook as it stands at main.

Every rehearsal so far built from Docker's cache on this Mac, each build in
seconds. Their reports listed "the build from Docker Hub" as not rehearsed:
a new server has nothing cached, and pulls every base image by its digest
from Docker Hub, every library from PyPI and npm. This runs install steps
1-4 on a Docker engine of its own that has never pulled or built anything:
`docker:dind` (pinned by its digest) as a container of the Compose project
`birka-edge-check` in this Mac's Docker, the clone mounted at /srv/birka.
The Mac's own images are not used, pruned or changed.

1. **The new server**: its own Docker, nothing in it; git, curl and openssl,
   as a server has them.
2. **Step 2**: `.env` from the example, the secrets made on the server.
3. **Step 3**, each command alone and timed: the builds pull the pinned
   bases and install the locks; `up -d --wait db` pulls PostgreSQL;
   migration, check, the app's role.
4. **Step 4**: `up -d` pulls Caddy; the runbook's health and readiness
   checks.
5. **What was fetched**: each pinned digest, as the server now holds it.
6. **The release of 2026-10-16** (`7d6835db`) built on the same server: its
   own locks, as going back would fetch them.

Inside the new server, as in every rehearsal, the compose network is
internal and Caddy alone listens, on the server's loopback (58080/58443).
The builds and pulls reach the internet, as a server's do. Test secrets are
made for the run and kept out of the log. The install rehearsal's script
(2026-12-03) gives the log and the server's shell.

Usage: rehearse_build_from_nothing.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import importlib.util
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "install_rehearsal", HERE.parent / "2026-12-03-install-restore-rehearsal/rehearse_install_restore.py")
install = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(install)

Log, Server = install.Log, install.Server
REPO, HOME, DOCKER_BIN, PROJECT, HTTPS = install.REPO, install.HOME, install.DOCKER_BIN, install.PROJECT, install.HTTPS
BOT_TOKEN = install.BOT_TOKEN
WORK = HOME / ".cache/birka-runtime/rehearsal-fresh-1204"
DIND = "docker:29-dind@sha256:788c403e819858c41171119a6fa32ac79431d3ea5b50596a9712a5a7db5a1679"
ENGINE = f"{PROJECT}-fresh-server"
OLD = "7d6835db"  # main on 2026-10-16 (#93), the phone rehearsal's old release


def docker(*args: str, check: bool = True, timeout: int = 900) -> subprocess.CompletedProcess[str]:
    """This Mac's Docker."""
    return subprocess.run([str(DOCKER_BIN / "docker"), *args], capture_output=True, text=True, check=check,
                          timeout=timeout)


class FreshServer(Server):
    """The new server: a Docker engine of its own in a container, the clone
    at /srv/birka, the shell in its infra/."""

    def __init__(self, log: Log, srv: Path, override: Path, out: Path) -> None:
        super().__init__(log, srv, override)
        self.out = out

    @property
    def release(self) -> str:
        return "export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)\n"

    def sh(self, command: str, *, title: str, expect: int | None = 0, timeout: int = 1200,
           tail: int = 30, release: bool = True, keep: str | None = None) -> subprocess.CompletedProcess[str]:
        full = (self.release if release else "") + command
        started = time.monotonic()
        try:
            done = subprocess.run(
                [str(DOCKER_BIN / "docker"), "exec", "-i", "-w", "/srv/birka/infra",
                 "-e", f"COMPOSE_PROJECT_NAME={PROJECT}", "-e", "COMPOSE_FILE=docker-compose.yml:/srv/override.yml",
                 ENGINE, "/bin/sh", "-e", "-c", full],
                stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                timeout=timeout)
            done.stderr = ""
        except subprocess.TimeoutExpired:
            done = subprocess.CompletedProcess(full, 124, "", f"(still running after {timeout} s: stopped)")
        took = time.monotonic() - started
        held = expect is None or done.returncode == expect
        output = "\n".join((done.stdout + done.stderr).strip().splitlines()[-tail:]) if tail else "(not logged)"
        if keep:  # the whole output, beside the log
            (self.out / keep).write_text(self.log.clean(done.stdout + done.stderr))
        verdict = "ran" if expect is None else "held" if held else "DID NOT HOLD"
        whole = f" The whole output: [{keep}]({keep})." if keep else ""
        self.log.write(f"\n**{title}** — {verdict} (exit {done.returncode}, {took:.1f} s).{whole}\n\n"
                       f"```sh\n{command}\n```\n\n```\n{output}\n```")
        done.took = took  # type: ignore[attr-defined]
        if not held:
            raise RuntimeError(f"{title} exited {done.returncode}")
        return done


def pins() -> dict[str, str]:
    """Each image the server is built from or runs, as the repository pins it."""
    found: dict[str, str] = {}
    for path in ("infra/docker-compose.yml", "backend/Dockerfile", "frontend/Dockerfile"):
        for name, digest in re.findall(r"(?:image:|FROM)\s+([\w./-]+:[\w.-]+)@(sha256:[0-9a-f]{64})",
                                       (REPO / path).read_text()):
            found[name] = digest
    return found


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(install.OVERRIDE)
    srv = WORK / "server/srv/birka"
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    had_dind = docker("image", "inspect", DIND, check=False).returncode == 0
    mac_images = docker("images", "--format", "{{.Repository}}:{{.Tag}} {{.ID}}").stdout.split("\n")
    log.write(f"# Rehearsal: the first install, built from nothing\n\nMain at `{commit}`; started "
              f"{time.strftime('%Y-%m-%d %H:%M:%S %Z')}. The new server: `{DIND}` as the container `{ENGINE}` "
              f"(Compose project `{PROJECT}`), its own Docker engine with nothing pulled or built; this Mac's "
              f"Docker {docker('version', '--format', '{{.Server.Version}}').stdout.strip()} on "
              f"{docker('info', '--format', '{{.Architecture}}').stdout.strip()}. Test secrets, the tests' fake bot "
              "token; inside the server, no way out of the compose network but Caddy's loopback.")
    log.write(f"\nThis Mac's images before: {len([l for l in mac_images if l])}; the dind image "
              f"{'already here' if had_dind else 'not here: pulled for this run, removed after'}.")
    pinned = pins()
    log.write("\nThe pins, as the repository names them:\n\n" + "\n".join(f"- `{n}@{d}`" for n, d in pinned.items()))
    server: FreshServer | None = None
    try:
        # The owner's key on the owner's computer, as in every rehearsal.
        keygen = docker("run", "--rm", "--network", "none", "-v", f"{owner_pc}:/owner", "--entrypoint", "age-keygen",
                        "birka-edge-check-ops", "-o", "/owner/birka-backup-key.txt")
        recipient = next(l.split(": ", 1)[1].strip() for l in (keygen.stderr + keygen.stdout).splitlines()
                         if "public key:" in l.lower())
        log.secrets.append(next(l for l in (owner_pc / "birka-backup-key.txt").read_text().splitlines()
                                if l.startswith("AGE-SECRET-KEY")))

        # --- 1. the new server, and the code -------------------------------
        log.write("\n## 1. The new server, and the code\n\n`git clone` of this checkout stands for the clone from "
                  f"GitHub into /srv/birka (mounted into the server); `git checkout {commit}`.")
        subprocess.run(["git", "clone", "-q", str(REPO), str(srv)], check=True)
        subprocess.run(["git", "-C", str(srv), "checkout", "-q", "--detach", commit], check=True)
        pulled = time.monotonic()
        docker("run", "-d", "--privileged", "--name", ENGINE, "--label", f"com.docker.compose.project={PROJECT}",
               "-e", "DOCKER_TLS_CERTDIR=", "-v", f"{srv}:/srv/birka", "-v", f"{override}:/srv/override.yml:ro",
               DIND, timeout=1800)
        log.write(f"\nThe server started ({time.monotonic() - pulled:.0f} s, its image pulled by this Mac's Docker).")
        for _ in range(60):
            if docker("exec", ENGINE, "docker", "info", check=False).returncode == 0:
                break
            time.sleep(1)
        server = FreshServer(log, srv, override, out)
        server.sh("apk add --no-cache git curl openssl > /dev/null\n"
                  "git config --global --add safe.directory /srv/birka\n"
                  "docker version --format 'Docker {{.Server.Version}}'\n"
                  "docker compose version\n"
                  "docker info --format '{{.Architecture}}, storage: {{.Driver}}'",
                  title="The server's own: git, curl and openssl, as a server has them; its Docker", release=False)
        empty = server.sh("echo \"images: $(docker images -aq | wc -l)\"\n"
                          "docker system df --format '{{.Type}}: {{.TotalCount}} ({{.Size}})'",
                          title="Nothing pulled or built yet", release=False)
        log.check("images: 0" in empty.stdout and "Images: 0" in empty.stdout and "Build Cache: 0" in empty.stdout,
                  "the server's Docker holds no image and no build cache")

        # --- 2. the settings --------------------------------------------------
        log.write("\n## 2. The settings")
        server.sh("cp .env.example .env && chmod 600 .env", title="2. .env from the example", release=False)
        made = {k: server.sh(f"openssl rand -base64 {n}", title=f"2. {k}: `openssl rand -base64 {n}`",
                             release=False, tail=0).stdout.strip()
                for k, n in (("POSTGRES_PASSWORD", 32), ("BIRKA_APP_DB_PASSWORD", 32), ("BIRKA_SESSION_SECRET", 48))}
        log.secrets.extend(made.values())
        for key, value in {"BIRKA_APP_ENV": "production", "BIRKA_DOMAIN": "localhost", **made,
                           "BIRKA_TELEGRAM_BOT_TOKEN": BOT_TOKEN, "BIRKA_BACKUP_AGE_RECIPIENTS": recipient,
                           "BIRKA_SENTRY_DSN": ""}.items():
            server.set_env(key, value)

        # --- 3. build, and the database --------------------------------------
        log.write("\n## 3. Build, and the database — each command alone, timed")
        built = server.sh("docker compose build", title="3. `docker compose build`: web, api, backup-watch",
                          timeout=3600, tail=12, keep="build-main.log")
        ops = server.sh("docker compose --profile ops build ops", title="3. `docker compose --profile ops build ops`",
                        timeout=3600, tail=12, keep="build-ops-main.log")
        everything = built.stdout + ops.stdout
        bases = {n: d for n, d in pinned.items() if not n.startswith(("postgres", "caddy"))}
        log.check(all(f"FROM docker.io/library/{n}@{d}" in everything for n, d in bases.items())
                  and everything.count("extracting sha256:") >= 3,
                  "each base pulled by its pinned digest and unpacked: "
                  + ", ".join(f"`{n}`" for n in bases))
        log.check("No broken requirements found." in everything and "--require-hashes" in everything
                  and re.search(r"added \d+ packages", everything) is not None,
                  "the API's libraries installed from the lock, each file checked against its hash (`pip check`: "
                  "no broken requirements); the bundle's packages by `npm ci`")
        server.sh("docker compose up -d --wait db", title="3. `docker compose up -d --wait db`: PostgreSQL pulled",
                  timeout=1800, tail=12, keep="pull-db.log")
        migrated = server.sh(
            "docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
            "docker compose --profile ops run --rm --no-deps ops alembic check\n"
            "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role",
            title="3. Migration, check, the app's role", timeout=1200, tail=12)
        log.check("No new upgrade operations detected." in migrated.stdout and "birka_app: created" in migrated.stdout,
                  "`alembic check` finds nothing; `scripts.app_role` creates birka_app")

        # --- 4. start it -------------------------------------------------------
        log.write("\n## 4. Start it")
        server.sh("docker compose up -d", title="4. `docker compose up -d`: Caddy pulled", timeout=1800, tail=12,
                  keep="pull-up.log")
        checked = server.sh(
            f"curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:{HTTPS}/api/v1/health; echo\n"
            f"curl -kfsS https://localhost:{HTTPS}/api/v1/ready; echo",
            title="4. The health and readiness checks (`-k`: the local certificate; the server's loopback port)")
        log.check('"status":"ok"' in checked.stdout and '"environment":"production"' in checked.stdout
                  and '"status":"ready"' in checked.stdout, "healthy, in production, and ready")
        log.check(server.who("api") == "birka_app False", "the API connects as birka_app, no superuser")

        # --- 5. what was fetched ---------------------------------------------
        log.write("\n## 5. What the server fetched")
        held = server.sh("docker images --digests --format '{{.Repository}}:{{.Tag}} {{.Digest}} {{.Size}}'\n"
                         "docker system df", title="The server's images and cache now", release=False, tail=40)
        log.check(all(d in held.stdout for n, d in pinned.items() if n.startswith(("postgres", "caddy"))),
                  "PostgreSQL and Caddy held by their pinned digests")
        served = server.sh("docker compose exec -T api printenv BIRKA_RELEASE", title="What the API runs")
        log.check(served.stdout.strip() == commit, f"the API runs `{commit}`")

        # --- 6. the release of 2026-10-16 on the same server ---------------
        log.write(f"\n## 6. The release of 2026-10-16, `{OLD}`, built on the same server\n\nIts Dockerfiles and "
                  "pins are main's; its locks are older. Going back to it would fetch them.")
        old = server.sh(f"git -C /srv/birka checkout -q {OLD}\n"
                        "export BIRKA_RELEASE=$(git -C /srv/birka rev-parse --short HEAD)\n"
                        "docker compose build\n"
                        "docker compose --profile ops build ops",
                        title=f"`{OLD}`: the build, as going back by the code alone builds it", timeout=3600,
                        tail=12, release=False, keep="build-old.log")
        log.check("No broken requirements found." in old.stdout and re.search(r"added \d+ packages", old.stdout)
                  is not None, f"`{OLD}`'s own locks installed: the API's libraries by hash, the bundle's packages")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        try:
            docker("rm", "-f", "-v", ENGINE, check=False, timeout=300)
            if not had_dind:
                docker("image", "rm", DIND, check=False)
            after = docker("images", "--format", "{{.Repository}}:{{.Tag}} {{.ID}}").stdout.split("\n")
            log.write(f"\nRemoved: the server, its engine's volume and everything in it"
                      f"{', and the dind image' if not had_dind else ''}.")
            log.check(sorted(after) == sorted(mac_images), "this Mac's images exactly as before")
            shutil.rmtree(WORK, ignore_errors=True)
        except Exception as error:  # noqa: BLE001
            log.write(f"\nCould not remove: {error!r}")
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

"""The Ukrainian page followed as it is written: every block below is read
from `.ai/project-memory/server-update-uk.md`, by its heading, and run in the
page's order on a shop with data.

`page`: a new version, back by code alone, a new version again, back by code
and schema. `copy`: a copy opened with the owner's key, everything back on
the same server (3б), then on a new one (3а), each with a lost phone and a
customer erased after the copy.

What is put in the blocks' place holders, and what stands in for a server:
- `/srv/birka` is a clone; the domain is `localhost` with Caddy's own
  certificate (`curl -k`); the volume carries this stand's project name;
- the prune is left out (this Mac holds other projects' images), as are
  `sudo chown` (Docker Desktop maps the owner) and `--no-cache` (CI's fresh
  build does it);
- the copy goes over by the page's own remote half, without `ssh`.

The two commits have the same schema (`0041`), so the downgrade is asked for
the revision the page finds and has nothing to undo.

Usage: rehearse_update_guide_uk.py page|copy <evidence file>
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import time
from datetime import UTC, datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "across_images", HERE.parent / "2026-12-22-update-across-images/rehearse_update_across_images.py")
across = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(across)
install = across.install
Phone, Shop, Rehearsal = across.Phone, across.Shop, across.Rehearsal
OWNER_TG, SELLER_TG, HTTPS = across.OWNER_TG, across.SELLER_TG, across.HTTPS
across.WORK = WORK = Path.home() / ".cache/birka-runtime/rehearsal-guide-1222"
OLD, NEW = "5a07375", "5427c94"
PAGE = (install.REPO / ".ai/project-memory/server-update-uk.md").read_text()
LATE_TG = 700000403


def blocks(heading: str, kind: str = "sh") -> list[str]:
    """The page's blocks under one heading, up to the next of any level."""
    start = PAGE.index(f"\n{heading}\n") + len(heading) + 2
    after = re.search(r"^#+ ", PAGE[start:], re.M)
    part = PAGE[start : start + after.start()] if after else PAGE[start:]
    found = re.findall(r"^( *)```(\w+)\n(.*?)^ *```$", part, re.M | re.S)
    return ["\n".join(line.removeprefix(pad) for line in text.rstrip("\n").split("\n"))
            for pad, language, text in found if language == kind]


def filled(block: str, given: dict[str, str]) -> str:
    """`час_копії` stands for `<час копії>`; two underscores, for a comma."""
    for name, value in given.items():
        for held in (name, name.replace("__", ", ").replace("_", " ")):
            block = block.replace(f"<{held}>", value)
    return block


class Guide:
    def __init__(self, r: Rehearsal) -> None:
        self.r, self.log = r, r.log
        self.ran: list[str] = []

    @property
    def server(self) -> install.Server:
        return self.r.server

    def typed(self, block: str, **given: str) -> str:
        text = filled(block, given)
        text = (text.replace("/srv/birka", str(self.server.srv)).replace("https://<домен>", f"https://localhost:{HTTPS}")
                .replace("curl -fsS", "curl -kfsS").replace("birka_db_data", f"{install.PROJECT}_db_data"))
        lines = [line for line in text.split("\n") if "docker image prune" not in line]
        text = "\n".join(line.replace(" && sudo chown 10001 backups", "") for line in lines)
        left = re.findall(r"<[^<>\n]*[^\W\d_][^<>\n]*>", text.replace("<<'SQL'", ""))
        assert not left, f"nothing given for {left}"
        return text

    def follow(self, block: str, title: str, **given: str) -> str:
        self.ran.append(block)
        return self.server.sh(self.typed(block, **given), title=title, timeout=2400, tail=16).stdout

    def ask(self, block: str, title: str, **given: str) -> str:
        """An SQL block, in the `psql` the page opens."""
        self.ran.append(block)
        return self.server.psql(filled(block, given).replace(", …", ""), title=title)


def page(g: Guide) -> None:
    r, log = g.r, g.log
    r.installed(OLD)
    before = r.state()
    update, rules, again, _tools = blocks("## 1. Нова версія")

    log.write(f"\n# 1. Нова версія: `{OLD}` → `{NEW}`")
    g.follow(update, "Блок «Нова версія»", коміт_нового_релізу=NEW)
    log.check(_running(g) == NEW, f"the release that runs is `{NEW}`")
    log.check(r.state() == before, "nothing lost")
    log.check(g.follow(rules, "Правила впорядкування").strip().splitlines()[-1] == "t", "the question answers `t`")
    g.follow(again, "Індекси заново (не було потреби, але блок має працювати)")
    g.server.wait_ready()
    log.check(g.follow(rules, "Правила впорядкування ще раз").strip().splitlines()[-1] == "t", "`t` after it too")
    r.sell("on the new version")
    before = r.state()

    log.write(f"\n# 2. Назад, лише код: `{NEW}` → `{OLD}`")
    [code] = blocks("### Лише код")
    g.follow(code, "Блок «Лише код»", коміт_попереднього_релізу=OLD)
    log.check(_running(g) == OLD, f"the release that runs is `{OLD}`")
    log.check(r.state() == before, "nothing lost")
    r.sell("on the old version")

    log.write("\n# Знову нова версія, тоді назад кодом і схемою")
    g.follow(update, "Блок «Нова версія» ще раз", коміт_нового_релізу=NEW)
    before = r.state()
    revisions, down = blocks("### Код і схема")
    newest = g.follow(revisions, "Де записано міграцію").strip().splitlines()[-1]
    revision = re.search(r'"(\d{4}_\w+)"', newest).group(1)
    log.check(revision == across.HEAD, f"the page's `grep` names the revision: `{revision}`")
    g.follow(down, "Блок «Код і схема»", міграція_попереднього_релізу=revision, коміт_попереднього_релізу=OLD)
    log.check(_running(g) == OLD, f"the release that runs is `{OLD}`")
    log.check(r.state() == before, "nothing lost")
    r.sell("after it")


def _running(g: Guide) -> str:
    return g.server.sh("docker compose exec -T api printenv BIRKA_RELEASE", title="The release that runs").stdout.strip()


def copy(g: Guide) -> None:
    r, log = g.r, g.log
    r.installed(OLD)
    owner_pc = WORK / "owner-pc"
    owner_pc.mkdir()
    made = subprocess.run([across.DOCKER, "run", "--rm", "--network", "none", "--entrypoint", "age-keygen",
                           "birka-edge-check-ops"], capture_output=True, text=True, check=True)
    (owner_pc / "birka-backup-key.txt").write_text(made.stdout)
    log.secrets.append(re.search(r"AGE-SECRET-KEY-\S+", made.stdout).group(0))
    g.server.set_env("BIRKA_BACKUP_AGE_RECIPIENTS", re.search(r"age1[0-9a-z]+", made.stdout + made.stderr).group(0))
    owner = Phone(OWNER_TG, "Власниця")
    shop = Shop(owner)
    paid = owner.ok("POST", "/api/v1/sales", shop.sale_body(r.choc, r.size, credit={
        "customer_name": "Марія Пізня", "customer_phone": "0671110004", "paid_now": "500.00"}), key=True,
        expect=201)["credit"]["credit_id"]
    owner.ok("POST", f"/api/v1/credits/{paid}/payments",
             {"command_id": _id(), "amount": "1000.00", "payment_method": "CASH"}, key=True, expect=201)
    lost_phone = Phone(SELLER_TG, "Оксана")
    at_night = r.state()
    g.server.sh("docker compose --profile ops run --rm ops", title="The night", tail=3)
    night = max(p.name.removesuffix(".dump.age") for p in (g.server.infra / "backups").glob("birka-*.dump.age"))
    after_night = datetime.now(tz=UTC).strftime("%Y-%m-%d %H:%M:%S+00")

    log.write("\n# Після копії: продаж, загублений телефон, нова людина, стерта покупчиня")
    r.sell("after the copy")
    owner.ok("POST", f"/api/v1/credits/{paid}/erase-customer", {})
    sign_out, everyone = [b for b in blocks("### Доступ, змінений після копії") if "scripts.people" in b]
    people = {"Telegram_ID_власника": str(OWNER_TG), "їхній_Telegram_ID": str(SELLER_TG)}
    g.follow(sign_out, "The seller's lost phone", **people)
    g.server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                f"  --approved-by {OWNER_TG} --telegram-user-id {LATE_TG} --store MAIN --role SELLER",
                title="A person given a role", tail=2)
    log.check(lost_phone.call("GET", "/api/v1/me").status_code == 401, "the lost phone is refused, before going back")

    log.write("\n# 3. Відкрити копію, на комп’ютері власника")
    opened, sent = _open_and_send(g, owner_pc, night)
    log.check(opened and sent, "opened by the owner's key, its sum the drilled one's; the server's copy is whole, `600`")

    log.write("\n# 3б. На цьому самому сервері")
    leave, gone, start = blocks("### 3б. На цьому самому сервері")
    g.follow(leave, "Крок 1", коміт_релізу__на_якому_зроблено_копію=OLD)
    changed, erased, names = _asked(g, after_night)
    log.check("people.signed_out" in changed and "people.granted" in changed and paid in erased,
              "step 2's two lists name the sign-out, the new role and the erased customer")
    g.follow(gone, "Крок 3")
    g.follow(sign_out, "Крок 4: загублений телефон", **people)
    listed = g.follow(everyone, "Крок 4: список людей")
    log.check(str(SELLER_TG) in listed and str(LATE_TG) not in listed, "the list is the night's: the new person is not in it")
    g.follow(start, "Крок 5")
    log.check(lost_phone.call("GET", "/api/v1/me").status_code == 401, "the lost phone is refused from the first answer")
    log.check(r.state() == at_night, "stock, sales and the debt are the night's; the sale after it is gone")
    log.check("Марія Пізня" in g.ask(names, "Стерті: імена", credit_id=paid), "the erased name is back")
    again = Phone(OWNER_TG, "Власниця")
    again.ok("POST", f"/api/v1/credits/{paid}/erase-customer", {})
    log.check("Марія Пізня" not in g.ask(names, "Стерті: ще раз", credit_id=paid), "and erased again by the owner")
    r.sell("on the restored server")

    log.write("\n# 3а. На новому сервері")
    old = g.server
    env = (old.infra / ".env").read_text()
    old.sh("docker compose --profile ops down -v --remove-orphans", title="The old server is gone", tail=2)
    override = WORK / "override.yml"
    r.server = new = install.Server(log, WORK / "new-server/srv/birka", override, WORK / "new-server/home")
    subprocess.run(["git", "clone", "-q", str(install.REPO), str(new.srv)], check=True)
    subprocess.run(["git", "-C", str(new.srv), "checkout", "-q", "--detach", OLD], check=True)
    (new.infra / ".env").write_text(env)
    (new.infra / ".env").chmod(0o600)
    opened, sent = _open_and_send(g, owner_pc, night)
    log.check(opened and sent, "the same copy, on the new server")
    build, restore, rights, start, first_night = blocks("### 3а. На новому сервері")
    g.follow(build, "Крок 2")
    said = g.follow(restore, "Крок 3")
    log.check(said.strip() == "", "no line in the answer: it held, as the page says")
    g.follow(rights, "Крок 4")
    g.follow(sign_out, "Крок 5: загублений телефон", **people)
    g.follow(start, "Крок 6")
    log.check(lost_phone.call("GET", "/api/v1/me").status_code == 401, "the lost phone is refused here too")
    log.check(r.state() == at_night, "stock, sales and the debt are the night's")
    r.sell("on the new server")
    said = g.follow(first_night, "Крок 8")
    log.check("OK" in said.strip().splitlines()[-1], "the first night here: `OK`")


def _asked(g: Guide, since: str) -> tuple[str, str, str]:
    [access] = blocks("### Доступ, змінений після копії", "sql")
    erased, names = blocks("### Покупці, стерті після копії", "sql")
    return (g.ask(access, "Крок 2: зміни доступу", час_копії=since), g.ask(erased, "Крок 2: стерті", час_копії=since), names)


def _id() -> str:
    import uuid
    return str(uuid.uuid4())


def _open_and_send(g: Guide, owner_pc: Path, night: str) -> tuple[bool, bool]:
    opening, sending = blocks("### Відкрити копію")
    g.ran += [opening, sending]
    for name in (f"{night}.dump.age", f"{night}.json"):
        if not (owner_pc / name).exists():
            shutil.copy(g.server.infra / "backups" / name, owner_pc / name)
    typed = opening.replace("birka-<час>", night)
    # `age` from the ops image, the owner's folder alone in reach.
    command = typed.splitlines()[0].removeprefix("age ").split()
    done = subprocess.run([across.DOCKER, "run", "--rm", "--network", "none", "-v", f"{owner_pc}:/owner", "-w", "/owner",
                           "--entrypoint", "age", "birka-edge-check-ops", *command], capture_output=True, text=True)
    digest = hashlib.sha256((owner_pc / "birka.dump").read_bytes()).hexdigest()
    same = done.returncode == 0 and digest == json.loads((owner_pc / f"{night}.json").read_text())["archive_sha256"]
    remote = re.search(r"'(.+?)'", sending).group(1)
    with (owner_pc / "birka.dump").open("rb") as dump:
        subprocess.run(["/bin/sh", "-c", remote], env=g.server.shell, stdin=dump, check=True)
    arrived = g.server.home / "birka.dump"
    g.log.write(f"\n```sh\n{typed}\n{sending}\n```\n")
    return same, hashlib.sha256(arrived.read_bytes()).hexdigest() == digest and arrived.stat().st_mode & 0o777 == 0o600


def main() -> int:
    which, out = sys.argv[1], Path(sys.argv[2]).resolve()

    class OneFile(install.Log):
        def write(self, text: str) -> None:
            text = self.clean(text)
            print(text, flush=True)
            self.lines.append(text)
            out.write_text("\n".join(self.lines) + "\n")

    log = OneFile(out.parent)
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(install.OVERRIDE)
    log.write(f"# The Ukrainian page, followed — {which}\n\nStarted {time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Test "
              "secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback.")
    server = install.Server(log, WORK / "server/srv/birka", override, WORK / "server/home")
    guide = Guide(Rehearsal(log, server))
    try:
        {"page": page, "copy": copy}[which](guide)
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        last = guide.server
        if last.srv.exists():
            last.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None, tail=3)
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

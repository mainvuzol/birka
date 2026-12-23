"""Two updates the administrator's page had not been through, its own blocks
followed as printed (`.ai/project-memory/server-update-uk.md`).

`rules`: PostgreSQL's image moves and its sorting rules with it, for real:
from `postgres:17.0-alpine3.19` (ICU 74) to the release's own (ICU 153.136.48
rules). No Ukrainian or Latin letter, digit or everyday sign moved between
the two (compare_rules.py); rare signs did, ₨ and the old Roman ↂ among
them, so models named with one are what the shop is given. A double is let in
under the broken index, and the remedy refuses.

`next`: the release after this one, made here: a migration `0042` that adds a
column. Updated to, back by code alone, forward, back by code and schema with
the revision the page's `grep` finds; then a downgrade that refuses, and an
update whose migration fails.

The stand is 2026-12-22-update-guide-uk's, under a project and ports of its
own, so another stand may run beside it.

Usage: rehearse_harder_updates.py rules|next <evidence file>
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
_spec = importlib.util.spec_from_file_location("guide", HERE.parent / "2026-12-22-update-guide-uk/rehearse_update_guide_uk.py")
guide = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(guide)
across, install = guide.across, guide.install
Phone, Shop = guide.Phone, guide.Shop
PORTS = {str(install.HTTPS): "58444", str(install.HTTP): "58081"}
for was, now in PORTS.items():
    install.OVERRIDE = install.OVERRIDE.replace(f":{was}:", f":{now}:")
    across.READY = across.READY.replace(f":{was}/", f":{now}/")
install.HTTPS = across.HTTPS = guide.HTTPS = 58444
install.PROJECT = "birka-harder-updates"
WORK = guide.WORK = across.WORK = Path.home() / ".cache/birka-runtime/rehearsal-harder-1223"
MAKER = WORK / "releases"
BASE = "d085b0d"
OLD_DB = "postgres:17.0-alpine3.19@sha256:aa2f28a7329c0f47c2f4ffd28a45da5d089485c031534ec3a280d8d112e77e43"
VERSIONS = MAKER / "backend/migrations/versions"
NEXT = '''"""A column more: the next release, as this rehearsal makes it."""

from alembic import op
import sqlalchemy as sa

revision = "0042_next_release"
down_revision = "0041_first_days_mark"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("store", sa.Column("rehearsed_note", sa.String(40), nullable=True))
%s

def downgrade() -> None:
    if op.get_bind().execute(sa.text("SELECT count(*) FROM store WHERE rehearsed_note IS NOT NULL")).scalar():
        raise RuntimeError("0041 cannot hold a store's note: going back would lose it")
    op.drop_column("store", "rehearsed_note")
'''
FULL_READ = "SET enable_indexscan = off; SET enable_indexonlyscan = off; SET enable_bitmapscan = off;"
BY_INDEX = "SET enable_seqscan = off; SET enable_bitmapscan = off;"


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(MAKER), "-c", "user.name=rehearsal", "-c", "user.email=rehearsal@localhost",
                           *args], check=True, capture_output=True, text=True).stdout.strip()


def releases(which: str) -> dict[str, str]:
    """The releases as commits of a clone, which stands for GitHub."""
    subprocess.run(["git", "clone", "-q", str(install.REPO), str(MAKER)], check=True)
    made = {"base": git("rev-parse", "--short", BASE)}
    if which == "rules":
        git("checkout", "-q", "-b", "old-rules", BASE)
        path = MAKER / "infra/docker-compose.yml"
        text, found = re.subn(r"image: postgres:\S+", f"image: {OLD_DB}", path.read_text())
        assert found == 1
        path.write_text(text)
        git("commit", "-qam", "the release before: PostgreSQL 17.0, ICU 74")
        made["old"] = git("rev-parse", "--short", "HEAD")
    else:
        for name, more in (("next", ""), ("broken", '    op.execute("SELECT 1 / 0")\n')):
            git("checkout", "-q", "-b", name, BASE)
            (VERSIONS / "0042_next_release.py").write_text(NEXT % more)
            git("add", "-A")
            git("commit", "-qm", f"the release after: {name}")
            made[name] = git("rev-parse", "--short", "HEAD")
    install.REPO = across.REPO = MAKER
    return made


class Followed(guide.Guide):
    def running(self) -> str:
        return guide._running(self)

    def revision(self) -> str:
        return self.server.psql("SELECT version_num FROM alembic_version;", title="The database's revision")

    def readiness(self) -> str:
        return self.server.sh(f"curl -ks https://localhost:{install.HTTPS}/api/v1/ready; echo", title="Ready?", expect=None
                              ).stdout.strip()

    def broken_indexes(self) -> list[str]:
        said = self.server.sh("docker compose exec -T db sh -c 'pg_amcheck --username=\"$POSTGRES_USER\" "
                              "--install-missing --heapallindexed --parent-check \"$POSTGRES_DB\"' 2>&1 || true",
                              title="Every index against its table (`pg_amcheck`)").stdout
        self.server.psql("DROP EXTENSION IF EXISTS amcheck;", title="The checking tool taken out again")
        return sorted(set(re.findall(r'btree index "[^"]*?\.([^".]+)"', said)))


def rules(g: Followed, made: dict[str, str]) -> None:
    r, log, server = g.r, g.log, None
    old, new = made["old"], made["base"]
    r.installed(old)
    server = g.server
    owner = Phone(install.OWNER_TG, "Власниця")
    shop = Shop(owner)

    def model(name: str):
        return owner.call("POST", "/api/v1/catalog/products", {
            "store_id": shop.store, "concept": name, "variant": {"color": "графіт"},
            "sizes": [{"system": "ALPHA", "code": "M"}]}, key=True)

    for name in ("Лоран 1", "Лоран 9", "Лоран ↂ", "Лоран ↀ", "Лоран ₨"):
        log.check(model(name).status_code == 201, f"a model «{name}» made on the old release")
    before = r.state()
    log.check(g.broken_indexes() == [], "every index holds on the old release")

    update, question, remedy, _ = guide.blocks("## 1. Нова версія")
    log.write(f"\n# The image moves, its sorting rules with it: `{old}` → `{new}`")
    g.follow(update, "Блок «Нова версія»", коміт_нового_релізу=new)
    log.check(g.running() == new and r.state() == before, "updated; stock, sales and the debt as they were")
    kept, has = r.sorting()
    log.check(kept != has, f"a real move: built by `{kept}`, the image has `{has}`")
    log.check(g.follow(question, "Запитання зі сторінки").strip().splitlines()[-1] == "f", "the page's question answers `f`")
    log.check("ready" in g.readiness() and "not" not in g.readiness(), "and the app says it is ready: nobody is told")
    hurt = g.broken_indexes()
    log.check(bool(hurt), f"indexes that no longer agree with their table: {', '.join(hurt) or 'none'}")
    # As the app asks: its own organization's, which is what the index begins with.
    count = ("SELECT count(*) FROM canonical_concept WHERE organization_id = (SELECT id FROM organization) "
             "AND normalized_name = '{}';")
    seen = {n: [server.psql(f"{how} {count.format(n)}", title=f"«{n}», {word}").splitlines()[-1]
                for how, word in ((BY_INDEX, "by the index"), (FULL_READ, "by reading the table"))]
            for n in ("лоран ₨", "лоран ↀ", "лоран ↂ", "лоран 1", "лоран 9", "лоран шоколад", "лоран ґранатовий")}
    log.write(f"\nFound by the index and in the table: {seen}")
    log.check(any(a != b for a, b in seen.values()), "the index misses a name the table holds")
    log.check(seen["лоран шоколад"] == ["1", "1"] and seen["лоран ґранатовий"] == ["1", "1"], "Ukrainian names are found")

    log.write("\n# A double let in while the index was wrong")
    doubled = next(n for n, (a, b) in seen.items() if a != b)
    server.psql("INSERT INTO canonical_concept SELECT (jsonb_populate_record(c, jsonb_build_object('id', "
                f"gen_random_uuid()))).* FROM canonical_concept c WHERE normalized_name = '{doubled}';",
                title="The same name again, as a screen that asked the index would write it")
    log.check(server.psql(f"{FULL_READ} {count.format(doubled)}", title="In the table").splitlines()[-1] == "2",
              f"«{doubled}» is there twice: the unique index did not refuse it")
    refused = server.sh(g.typed("\n".join(remedy.split("\n")[:-1])), title="The page's remedy, up to its last line", expect=None)
    log.check(refused.returncode != 0 and "could not create unique index" in refused.stdout, "`REINDEX` refuses, as the page says")
    named = re.search(r"DETAIL:\s+Key .*", refused.stdout)
    log.write(f"\nIt names the pair itself: `{named.group(0) if named else 'no'}`")
    log.check(bool(named) and doubled in named.group(0), "its own words name the double")
    kept, has = r.sorting()
    log.check(kept != has, "the version is left as it was, so the question still answers `f`")

    log.write(f"\n# Back to the release before, as the page says: `{new}` → `{old}`")
    [code] = guide.blocks("### Лише код")
    g.follow(code, "Блок «Лише код»", коміт_попереднього_релізу=old)
    kept, has = r.sorting()
    log.check(g.running() == old and kept == has, "the old image, the rules its indexes were built by")
    log.check(g.follow(question, "Запитання зі сторінки, на попередній версії").strip().splitlines()[-1] == "t",
              "the question answers `t` here")
    wrong = g.broken_indexes()
    log.write(f"\nYet what was written by the new rules stands where they put it: {wrong or 'every index holds'}")
    log.check(r.state() == before, "stock, sales and the debt are as they were")
    r.sell("on the release before")
    before = r.state()

    log.write("\n# The two found and told apart, then forward again")
    server.psql(f"{FULL_READ} SELECT id, name, created_at FROM canonical_concept WHERE normalized_name = '{doubled}' "
                "ORDER BY created_at;", title="The two, read past the index")
    server.psql(f"{FULL_READ} DELETE FROM canonical_concept WHERE normalized_name = '{doubled}' AND NOT EXISTS "
                "(SELECT 1 FROM product_family f WHERE f.canonical_concept_id = canonical_concept.id);",
                title="The one nothing points at, taken away")
    g.follow(remedy, "Індекси заново, ще на попередній версії")
    g.server.wait_ready()
    log.check(g.broken_indexes() == [] and all(
        server.psql(f"{BY_INDEX} {count.format(n)}", title=f"«{n}» by the index").splitlines()[-1] == "1" for n in seen),
        "with the double gone the same block is let through on the release before: every index holds, every name is found")
    g.follow(update, "Блок «Нова версія» знову", коміт_нового_релізу=new)
    g.follow(remedy, "Індекси заново")
    g.server.wait_ready()
    log.check(g.follow(question, "Запитання зі сторінки").strip().splitlines()[-1] == "t", "the question answers `t`")
    log.check(g.broken_indexes() == [], "every index holds")
    log.check(all(server.psql(f"{BY_INDEX} {count.format(n)}", title=f"«{n}» by the index").splitlines()[-1] == "1" for n in seen),
              "every name is found by its index")
    log.check(r.state() == before, "nothing lost")
    r.sell("after it")


def after(g: Followed, made: dict[str, str]) -> None:
    r, log = g.r, g.log
    base, new, broken = made["base"], made["next"], made["broken"]
    r.installed(base)
    before = r.state()
    [update, *_] = guide.blocks("## 1. Нова версія")
    [code] = guide.blocks("### Лише код")
    revisions, down = guide.blocks("### Код і схема")

    log.write(f"\n# An update whose migration fails: `{base}` → `{broken}`")
    lines = g.typed(update, коміт_нового_релізу=broken).split("\n")
    stop = next(i for i, line in enumerate(lines) if "alembic upgrade head" in line)
    failed = g.server.sh("\n".join(lines[: stop + 1]), title="Блок «Нова версія», до рядка, де він зупиняється", expect=None,
                         timeout=2400)
    log.check(failed.returncode != 0 and "division by zero" in failed.stdout, "the migration fails, and says why")
    log.check(g.revision() == "0041_first_days_mark", "the database is unchanged")
    log.check(g.running() == base, "the old version runs on")
    r.sell("after the failed update")
    before = r.state()
    g.follow(code, "Повернути код: блок «Лише код»", коміт_попереднього_релізу=base)
    log.check(g.running() == base and r.state() == before, "the code put back; nothing lost")

    log.write(f"\n# The next release, with its migration: `{base}` → `{new}`")
    g.follow(update, "Блок «Нова версія»", коміт_нового_релізу=new)
    log.check(g.running() == new and g.revision() == "0042_next_release", "updated, the schema at `0042`")
    log.check(r.state() == before, "nothing lost")
    r.sell("on the next release")
    before = r.state()

    log.write("\n# Back by the code alone: the schema stays ahead")
    g.follow(code, "Блок «Лише код»", коміт_попереднього_релізу=base)
    log.check(g.running() == base and g.revision() == "0042_next_release", f"`{base}` runs on `0042`")
    said = g.readiness()
    log.check('"ready"' in said, f"and is ready: `{said}`")
    log.check(r.state() == before, "nothing lost")
    r.sell("by the old code on the new schema")
    before = r.state()

    log.write("\n# Forward again, then back by code and schema")
    g.follow(update, "Блок «Нова версія» ще раз", коміт_нового_релізу=new)
    listed = g.follow(revisions, "Де записано міграцію").strip().splitlines()
    log.write(f"\nThe nights beside the copies name: {[re.search(r'\"(\d{4}_\w+)\"', line).group(1) for line in listed]}")
    asked = re.search(r'"(\d{4}_\w+)"', listed[-1]).group(1)
    first = next(re.search(r'"(\d{4}_\w+)"', line).group(1) for line in listed)
    log.write(f"\nThe newest night before this update names `{asked}`: after going back by the code alone the schema had "
              f"stayed at `0042`, so the page's «the newest before the update» is not the old release's own. The old "
              f"release's is `{first}`, from the first update's night.")
    log.check(first == "0041_first_days_mark", "the first update's own night names `0041`")
    g.server.psql("UPDATE store SET rehearsed_note = 'only 0042 holds it' WHERE code = 'MAIN';", title="Something only `0042` holds")
    before = r.state()
    typed = g.typed(down, міграція_попереднього_релізу=first, коміт_попереднього_релізу=base).split("\n")
    stop = next(i for i, line in enumerate(typed) if "alembic downgrade" in line)
    refused = g.server.sh("\n".join(typed[: stop + 1]), title="Блок «Код і схема», до рядка, де він відмовляє", expect=None)
    log.check(refused.returncode != 0 and "going back would lose it" in refused.stdout, "the downgrade refuses, and says why")
    log.check(g.revision() == "0042_next_release" and g.running() == new and r.state() == before,
              "nothing changed: the new version runs on, as the page says")
    r.sell("after the refusal")
    g.server.psql("UPDATE store SET rehearsed_note = NULL;", title="It is let go")
    before = r.state()
    g.follow(down, "Блок «Код і схема»", міграція_попереднього_релізу=first, коміт_попереднього_релізу=base)
    log.check(g.running() == base and g.revision() == "0041_first_days_mark", f"`{base}` on `0041` again")
    log.check(r.state() == before, "nothing lost")
    r.sell("at the end")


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
    made = releases(which)
    override = WORK / "override.yml"
    override.write_text(install.OVERRIDE)
    log.write(f"# A harder update, by the Ukrainian page — {which}\n\nStarted {time.strftime('%Y-%m-%d %H:%M:%S %Z')}. "
              f"Releases: {made}. Test secrets, the tests' fake bot token; no way out but Caddy's loopback.")
    server = install.Server(log, WORK / "server/srv/birka", override, WORK / "server/home")
    # `.env.example`'s own setting for a taken range: another stand holds the default.
    server.shell["BIRKA_EDGE_SUBNET"] = "172.30.54.0/24"
    g = Followed(across.Rehearsal(log, server))
    try:
        {"rules": rules, "next": after}[which](g, made)
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        if server.srv.exists():
            server.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None, tail=3)
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

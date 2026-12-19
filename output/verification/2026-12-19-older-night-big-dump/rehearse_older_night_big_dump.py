"""Two items of restoring, never rehearsed (restore rehearsal 2026-10-09,
«Not rehearsed»: «A copy older than the newest night, and a dump with years
of data. The rehearsal restored one night of a small shop.»), the 2026-12-19
pick «Older night, big dump»:

O1. **A night older than the newest.** Two nights on the server, both
    drilled and collected; on the owner's computer the newest's copy is
    damaged (staging: 4 KiB of it zeroed, as a disk fault would). Restoring
    for real's step 1 picks the newest whose drill says ok, step 2 opens it:
    what happens, and what the runbook says to do then. The night before is
    opened, restored onto a new server at main by steps 3-6 as printed, and
    steps 7's and 8's queries, read on the old database before it goes,
    name what changed since *that* night: a person given a role between the
    two nights, made again at step 6.
O2. **Years of data.** The database grown to five years of two stores
    selling 150 times a day each, before the two nights: how long the
    night takes (`pg_dump`, `age`, the drill's restore and checks), how
    long step 4's restore and step 5 take (step 5 runs `0041`, the shop
    being on the release of 2026-10-16: «A migration on years of data»,
    update rehearsals of 2026-10-09 and 2026-12-03), how big the archive and the
    database are, against the tools' limits (2 h for `pg_dump` and for
    `pg_restore`, 30 min for `age`) and the containers' memory (the
    database 1 GB, `ops` 512 MB). The size is this rehearsal's choice, an
    upper bound for a shop of two stores, not the owner's figure: the
    runbooks give none.

The shop runs the release of 2026-10-16 (`7d6835db`, schema `0040`), as in
pair A of the same day. How the years are made (staging): one day is made
through the API (deliveries of what the day sells, sales in cash and by card at both
stores, debts paid at once in part and paid off later the same day, returns
put back on the rail), and its rows are copied in the database for each of
the 1 824 days before it, every row under new ids, its times and days moved
back a day per copy, the triggers off while copying (`session_replication_
role = replica`). Each copy's deliveries put back what its sales took, so
every key's stock and its ledger agree, as the drill checks (invariant I3).
Drawer closes, expenses, orders, stocktakes and suppliers' invoices are not
in the day: a few rows a day beside its hundreds.

One server, then a new one; compose project `birka-kept-check`, Caddy on
this Mac's loopback (58280/58643), the networks internal. Test secrets made
for the run and kept out of the log.

Usage: rehearse_older_night_big_dump.py <evidence dir> [--days N]   (Python 3.10+, httpx)
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import time
import uuid
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Pair A of 2026-12-19: the install, the night, the owner's computer and
# restoring for real's steps as printed, through the earlier runs.
ond = _load("older_night_failed_disk", HERE.parent / "2026-12-19-older-night-failed-disk/"
            "rehearse_older_night_failed_disk.py")
rcm, ne, kr, ksc = ond.rcm, ond.ne, ond.kr, ond.ksc
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643
Log, Server, Phone, collect, nights = rcm.Log, rcm.Server, rcm.Phone, rcm.collect, rcm.nights
REPO, DOCKER_BIN, OWNER_TG, OPS_IMAGE = rcm.REPO, rcm.DOCKER_BIN, rcm.OWNER_TG, kr.OPS_IMAGE
NIGHT, READY, running, kyiv_now = rcm.NIGHT, rcm.READY, rcm.running, rcm.kyiv_now
STEP_7, STEP_8 = ne.kn.STEP_7, ne.kn.STEP_8
LINA_TG = ne.bsp.LINA_TG
OLD, OLD_HEAD, NEW_HEAD = kr.OLD, kr.OLD_HEAD, kr.NEW_HEAD
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-older-night-big-dump-1219"
for module in (ond, rcm, ne, ne.pages, kr.gbp, ne.kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, ne.bsm, ne.bc.bos, ne.bc,
               ne.kn, ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
GRANT_LINA = ("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
              f"  --approved-by {OWNER_TG} --telegram-user-id {LINA_TG} --store MAIN --role SELLER --name \"Ліна\"")
PEOPLE_LIST = "docker compose run --rm --no-deps api python -m scripts.people list"
STATUS = "docker compose run --rm backup-watch python -m scripts.backup_watch --status"
PER_STORE = 150
KEYS = (("Лоран шоколад", "M"), ("Лоран шоколад", "L"), ("Лоран бежевий", "S"), ("Лоран бежевий", "M"),
        ("Лоран бежевий", "L"), ("Лоран бежевий", "XL"), ("Марсель чорний", "48"), ("Марсель чорний", "50"),
        ("Марсель чорний", "52"))
PRICE = {"Лоран шоколад": "1850.00", "Лоран бежевий": "1900.00", "Марсель чорний": "3000.00"}
# Rows of the day not copied: the watcher's own, the stock's balances (one
# row a key, changed in place), the idempotency records it purges within a
# day, and the bot's outboxes (copied, the watcher would send them).
NOT_COPIED = {"alembic_version", "inventory", "server_watch", "server_incident", "backup_run", "backup_alert",
              "cash_message", "stocktake_message", "idempotency_record"}
LIMITS = {"pg_dump": 2 * 3600, "pg_restore": 2 * 3600, "age": 30 * 60}


def psql_rows(server: Server, sql: str, title: str) -> list[list[str]]:
    return [r.split("|") for r in server.psql("\\set ON_ERROR_STOP on\n" + sql, title=title).splitlines() if r]


def clock(server: Server, title: str) -> str:
    return server.psql("SELECT clock_timestamp();", title=title)


# --- the day ----------------------------------------------------------------------------------------------------------
def paced(phone: Phone, method: str, path: str, body: dict | None = None, *, key: bool = False,
          expect: int = 200) -> dict:
    """One request, waited and sent again while the API's per-person limit
    refuses it (429, nothing recorded): one person sends the whole day."""
    for _ in range(30):
        response = phone.call(method, path, body, key=key)
        if response.status_code != 429:
            break
        time.sleep(float(response.json().get("details", {}).get("retry_after", 1)) + 0.2)
    if response.status_code != expect:
        raise RuntimeError(f"{method} {path}: {response.status_code} {response.text[:400]}")
    return response.json()


def a_day(log: Log, owner: Phone, goods) -> dict[str, int]:
    """One day of both stores through the API: deliveries of what it sells,
    then its sales, returns and debts."""
    plan = []
    for i in range(2 * PER_STORE):
        model, code = KEYS[i % len(KEYS)]
        plan.append({"store": goods.main if i % 2 == 0 else goods.second, "model": model, "code": code,
                     "way": "CARD" if i % 3 == 2 else "CASH", "credit": i % 15 == 7, "back": i % 30 == 10})
    need: dict[tuple[str, str], int] = {}
    for p in plan:
        need[(p["model"], p["code"])] = need.get((p["model"], p["code"]), 0) + (0 if p["back"] else 1)
    for (model, code), n in need.items():
        variant, size = goods.size(model, code)
        paced(owner, "POST", "/api/v1/inventory/receipts", {
            "store_id": goods.main, "location_id": goods.shared, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": variant, "size_id": size, "quantity": n, "acquisition_type": "PURCHASE",
                       "unit_cost": None}], "notes": None}, key=True, expect=201)
    made = {"sales": 0, "credit": 0, "returns": 0, "payments": 0}
    for n, p in enumerate(plan):
        variant, size = goods.size(p["model"], p["code"])
        body = {"store_id": p["store"], "command_id": str(uuid.uuid4()), "payment_method": p["way"],
                "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": goods.shared,
                           "quantity": 1, "unit_price": PRICE[p["model"]]}]}
        if p["credit"]:
            body["credit"] = {"customer_name": f"Покупчиня {n:03d}", "customer_phone": f"067{n:07d}",
                              "paid_now": "500.00"}
        sale = paced(owner, "POST", "/api/v1/sales", body, key=True, expect=201)
        made["sales"] += 1
        if p["credit"]:
            made["credit"] += 1
            credit = sale["credit"]["credit_id"]
            owed = paced(owner, "GET", f"/api/v1/credits/{credit}")["owed"]
            paced(owner, "POST", f"/api/v1/credits/{credit}/payments",
                     {"command_id": str(uuid.uuid4()), "amount": owed, "payment_method": "CASH"}, expect=201)
            made["payments"] += 1
        if p["back"]:
            paced(owner, "POST", f"/api/v1/sales/{sale['id']}/refunds", {
                "command_id": str(uuid.uuid4()), "payment_method": "CASH",
                "lines": [{"sale_item_id": sale["items"][0]["id"], "quantity": 1, "restock": True,
                           "condition": "INTACT"}]}, key=True, expect=201)
            made["returns"] += 1
    log.write(f"\nThe day through the API: {made}; deliveries per key {sorted(need.values())}")
    return made


# --- the years ------------------------------------------------------------------------------------------------------------
def grow_sql(server: Server, t0: str, t1: str, days: int, per: int = 61) -> tuple[str, list[str]]:
    """The SQL that copies the day's rows for each of the `days - 1` days
    before it, read from the database's own catalogue."""
    with_created = {r[0] for r in psql_rows(server, (
        "SELECT c.table_name FROM information_schema.columns c JOIN information_schema.tables t\n"
        "  ON t.table_schema = c.table_schema AND t.table_name = c.table_name AND t.table_type = 'BASE TABLE'\n"
        "WHERE c.table_schema = 'public' AND c.column_name = 'created_at';"), "Tables with `created_at`")}
    counted = psql_rows(server, "\nUNION ALL ".join(
        f"SELECT '{t}', count(*) FROM {t} WHERE created_at BETWEEN '{t0}' AND '{t1}'" for t in sorted(with_created))
        + ";", "The day's rows, table by table")
    created = sorted(t for t, n in counted if int(n) > 0 and t not in NOT_COPIED)
    # A table without `created_at` (a sale's lines, a return's) is the day's
    # through the rows it points at: followed to a fixed point.
    fks = psql_rows(server, (
        "SELECT c.conrelid::regclass::text, c.confrelid::regclass::text, a.attname FROM pg_constraint c\n"
        "CROSS JOIN LATERAL unnest(c.conkey, c.confkey) AS k(child, parent)\n"
        "JOIN pg_attribute a ON a.attrelid = c.conrelid AND a.attnum = k.child\n"
        "JOIN pg_attribute pa ON pa.attrelid = c.confrelid AND pa.attnum = k.parent\n"
        "WHERE c.contype = 'f' AND c.connamespace = 'public'::regnamespace AND pa.attname = 'id';"),
        "Foreign keys to an id")
    through: dict[str, list[tuple[str, str]]] = {}
    tables = list(created)
    grew = True
    while grew:
        grew = False
        for child, parent, column in fks:
            if child not in with_created and child not in NOT_COPIED and parent in tables:
                if (column, parent) not in through.setdefault(child, []):
                    through[child].append((column, parent))
                if child not in tables:
                    tables.append(child)
                    grew = True
    cols = psql_rows(server, (
        "SELECT table_name, column_name, data_type, is_generated, coalesce(column_default, ''), is_identity\n"
        "FROM information_schema.columns WHERE table_schema = 'public' ORDER BY table_name, ordinal_position;"),
        "Every table's columns")
    by_table: dict[str, list[tuple[str, str, bool]]] = {}
    for table, column, kind, generated, default, identity in cols:
        skip = generated == "ALWAYS" or identity == "YES" or default.startswith("nextval(")
        by_table.setdefault(table, []).append((column, kind, skip))
    for t in tables:
        assert ("id", "uuid", False) in by_table[t], f"{t}: no uuid id"
    with_id = sorted(t for t, c in by_table.items() if ("id", "uuid", False) in c)
    window = f"created_at BETWEEN '{t0}' AND '{t1}'"
    setup = ["\\set ON_ERROR_STOP on", "SET session_replication_role = replica;",
             "CREATE TEMP TABLE tpl (tab text, id uuid PRIMARY KEY);"]
    setup += [f"INSERT INTO tpl SELECT '{t}', id FROM {t} WHERE {window};" for t in created]
    setup += [f"INSERT INTO tpl SELECT '{t}', id FROM {t} WHERE "
              + " OR ".join(f"{c} IN (SELECT id FROM tpl WHERE tab = '{p}')" for c, p in through[t]) + ";"
              for t in tables if t not in created]
    setup.append("SELECT tab, count(*) FROM tpl GROUP BY tab ORDER BY tab;")
    setup.append("CREATE TEMP TABLE vals (v uuid);")
    for t in tables:
        for column, kind, skip in by_table[t]:
            if kind == "uuid" and column != "id" and not skip:
                setup.append(f"INSERT INTO vals SELECT DISTINCT {column} FROM {t} "
                             f"WHERE id IN (SELECT id FROM tpl WHERE tab = '{t}') AND {column} IS NOT NULL;")
    setup.append("CREATE TEMP TABLE fixed (v uuid);")
    # A value naming a row that is not the day's (a store, a model, a person) stays.
    setup += [f"INSERT INTO fixed SELECT id FROM {t} WHERE id IN (SELECT v FROM vals) "
              "AND id NOT IN (SELECT id FROM tpl);" for t in with_id]
    setup.append("CREATE TEMP TABLE mapped AS SELECT id AS old FROM tpl UNION "
                 "SELECT v FROM vals WHERE v NOT IN (SELECT v FROM fixed);")
    setup.append("ALTER TABLE mapped ADD PRIMARY KEY (old);")
    setup.append("SELECT 'mapped', count(*) FROM mapped;")

    def insert(t: str) -> str:
        names, exprs = [], []
        for column, kind, skip in by_table[t]:
            if skip:
                continue
            names.append(column)
            if kind == "uuid":
                exprs.append(f"coalesce((SELECT m.new FROM m WHERE m.old = t.{column} AND m.k = g.k), t.{column})")
            elif kind.startswith("timestamp"):
                exprs.append(f"t.{column} - make_interval(days => g.k)")
            elif kind == "date":
                exprs.append(f"t.{column} - g.k")
            else:
                exprs.append(f"t.{column}")
        return (f"INSERT INTO {t} ({', '.join(names)})\nSELECT {', '.join(exprs)}\n"
                f"FROM {t} t CROSS JOIN generate_series(:k1, :k2) AS g(k)\n"
                f"WHERE t.id IN (SELECT id FROM tpl WHERE tab = '{t}');")

    body = []
    for k1 in range(1, days, per):
        k2 = min(k1 + per - 1, days - 1)
        body += [f"\\set k1 {k1}", f"\\set k2 {k2}",
                 "CREATE TEMP TABLE m AS SELECT old, g.k, gen_random_uuid() AS new FROM mapped "
                 "CROSS JOIN generate_series(:k1, :k2) AS g(k);",
                 "ALTER TABLE m ADD PRIMARY KEY (old, k);"]
        body += [insert(t) for t in tables]
        body += ["DROP TABLE m;", f"SELECT 'days', {k2}, clock_timestamp();"]
    body += ["SET session_replication_role = origin;", "ANALYZE;"]
    return "\n".join(setup + body) + "\n", tables


def night_time(night: str) -> str:
    """'<the night restored>' as an administrator types it from the night's name."""
    return datetime.strptime(night.removeprefix("birka-"), "%Y%m%dT%H%M%SZ").strftime("%Y-%m-%d %H:%M:%S+00")


def a_night(log: Log, server: Server, collected: Path, srv: Path, title: str) -> tuple[str, float, dict, dict]:
    started = time.monotonic()
    server.sh(NIGHT, title=title, timeout=4 * 3600, tail=4)
    took = time.monotonic() - started
    night = nights(server.infra / "backups")[-1]
    collect(log, srv, server.infra / "backups", collected, f"The owner's computer collects `{night}`")
    manifest, drill = ond.night_files(collected, night)
    log.write(f"\n`{night}`: {took:.0f} s whole; the archive {manifest.get('archive_bytes', manifest.get('bytes'))} "
              f"bytes; the drill's restore {drill.get('restore_seconds')} s, ok: {drill.get('ok')}")
    return night, took, manifest, drill


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 5 * 365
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
    for line in (GRANT_LINA.split(" \\\n")[0], "docker compose run --rm --no-deps api python -m scripts.people list",
                 "age --decrypt -i birka-backup-key.txt -o birka.dump birka-<time>.dump.age",
                 "shasum -a 256 birka.dump", "1. Pick the newest night whose `birka-<time>.drill.json` says "
                 "`\"ok\": true`."):
        ond.printed(line)
    srv, home = WORK / "server/srv/birka", WORK / "server/home"
    home.mkdir(parents=True)
    log.write(f"# Rehearsal: a night older than the newest, restored from years of data\n\nThe shop on `{OLD}` "
              f"(`{OLD_HEAD}`), restored onto main at `{main_commit}` (`{NEW_HEAD}`); started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on "
              f"127.0.0.1:{HTTP}/{HTTPS}, every other network internal; test secrets, the tests' fake bot token. "
              f"Years: {days} days of two stores, {PER_STORE} sales a day each (this rehearsal's choice).")
    server = Server(log, srv, old_override)
    server.shell["HOME"] = str(home)
    servers = [server]
    try:
        # --- part 1: the shop, one day through the API ---------------------------------------------------------------
        log.write(f"\n# Part 1. The shop on `{OLD}`; one day of both stores through the API")
        kr.install_at(log, server, srv, owner_pc, OLD)
        log.check(running(server) == (OLD[:7], "0040/0040"), f"`{OLD}` runs on `{OLD_HEAD}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        t0 = clock(server, "The day starts (the database's clock)")
        started = time.monotonic()
        made = a_day(log, owner, goods)
        t1 = clock(server, "The day ends")
        log.write(f"\nThe day took {time.monotonic() - started:.0f} s through the API.")

        # --- part 2: the years (staging) ------------------------------------------------------------------------------
        log.write(f"\n# Part 2. The day copied for each of the {days - 1} days before it (staging)")
        sql, tables = grow_sql(server, t0, t1, days)
        script = WORK / "grow.sql"
        script.write_text(sql)
        (out / "grow-head.sql").write_text("\n".join(sql.splitlines()[:60]) + "\n…\n")
        log.write(f"\nThe day's tables copied: {', '.join(tables)}. The SQL's first lines: `grow-head.sql`.")
        started = time.monotonic()
        server.sh("docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -At' < "
                  f"{script}", title="The years copied in", release=False, timeout=4 * 3600, tail=6)
        grew = time.monotonic() - started
        sizes = psql_rows(server, (
            "SELECT 'database', pg_database_size(current_database())\n"
            "UNION ALL SELECT 'sale', count(*) FROM sale UNION ALL SELECT 'sale_item', count(*) FROM sale_item\n"
            "UNION ALL SELECT 'stock_movement', count(*) FROM stock_movement\n"
            "UNION ALL SELECT 'refund', count(*) FROM refund UNION ALL SELECT 'customer_credit', count(*) "
            "FROM customer_credit\nUNION ALL SELECT 'credit_entry', count(*) FROM credit_entry\n"
            "UNION ALL SELECT 'first sale', extract(epoch FROM now() - min(created_at))::bigint / 86400 FROM sale;"),
            "The database grown")
        size = {k: int(v) for k, v in sizes}
        log.check(size["sale"] == made["sales"] * days and size["first sale"] >= days - 1,
                  f"{size['sale']} sales over {size['first sale']} days; {size['database'] / 2**30:.2f} GiB; "
                  f"copied in {grew / 60:.1f} min: {size}")
        server.sh("docker compose restart backup-watch", title="The watcher started again: its hourly erasure of "
                                                                "customers past their term runs at once",
                  release=False)
        time.sleep(90)
        server.sh("docker compose logs backup-watch | grep -E 'customers_erased|error' | tail -4",
                  title="The watcher's erasure", release=False, expect=None, tail=4)

        # --- part 3: two nights, a person given a role between them --------------------------------------------------
        log.write("\n# Part 3. Two nights on the grown database; between them a sale and Ліна given a role; after "
                  "the second, another sale")
        older, took_1, manifest_1, drill_1 = a_night(log, server, collected, srv, "The first night (cron's command)")
        variant, size_m = goods.size("Лоран шоколад", "M")
        goods.receive("Лоран шоколад", "M", 2)
        between = owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()), "payment_method": "CASH",
            "lines": [{"product_variant_id": variant, "size_id": size_m, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "1850.00"}]}, key=True, expect=201)
        server.sh(GRANT_LINA, title="Ліна given a role in MAIN", release=False)
        newest, took_2, manifest_2, drill_2 = a_night(log, server, collected, srv, "The second night")
        after = owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()), "payment_method": "CARD",
            "lines": [{"product_variant_id": variant, "size_id": size_m, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "1850.00"}]}, key=True, expect=201)
        oom = server.sh("docker inspect -f '{{.Name}} {{.State.OOMKilled}} {{.RestartCount}}' "
                        "$(docker compose ps -aq)", title="Killed for memory, restarted?", release=False).stdout
        log.check(drill_1.get("ok") is True and drill_2.get("ok") is True and "true" not in oom
                  and max(took_1, took_2) < LIMITS["pg_dump"],
                  f"both nights held on {size['database'] / 2**30:.2f} GiB: {took_1 / 60:.1f} and {took_2 / 60:.1f} min "
                  f"whole, the drill's restore {drill_1.get('restore_seconds')} and {drill_2.get('restore_seconds')} s; "
                  f"no container killed for memory")
        server.sh("docker compose exec -T db du -sh /var/lib/postgresql/data; du -sh backups", title="On the disk",
                  release=False, tail=4)

        # --- part 4 (O1): the newest copy damaged; steps 1-2 -----------------------------------------------------------
        log.write("\n# Part 4 (O1). On the owner's computer the newest copy is damaged (staging); restoring for real's "
                  "steps 1 and 2")
        archive = next(collected.rglob(f"{newest}.dump.age"))
        with archive.open("r+b") as f:
            f.seek(archive.stat().st_size // 2)
            f.write(bytes(4096))
        log.write(f"\nStaging: 4 KiB in the middle of `{archive.name}` zeroed on the owner's computer.")
        picked = ond.newest_ok(collected)
        opened = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age", OPS_IMAGE, "--decrypt",
                                 "-i", "/owner/birka-backup-key.txt", "-o", "/owner/birka.dump",
                                 f"/owner/{archive.relative_to(owner_pc)}"], capture_output=True, text=True)
        said = (opened.stderr + opened.stdout).strip()
        log.write(f"\nStep 2 on `{picked}`: `age` exits {opened.returncode}: `{said[:300]}`")
        (owner_pc / "birka.dump").unlink(missing_ok=True)
        log.check(picked == newest and opened.returncode != 0,
                  f"step 1 picks `{newest}` (its drill held on the server); step 2 cannot open its damaged copy")
        log.write(f"\nThe runbook says nothing of it. The night before, `{older}`, its drill ok, opened instead.")
        dump = ksc.open_night(log, owner_pc, collected, older)
        since = night_time(older)
        listed = server.psql(STEP_8.format(night=since), title=f"Step 8's query, `<the night restored>` = {since}")
        listed_newest = server.psql(STEP_8.format(night=night_time(newest)),
                                    title="The same with the newest night's time")
        erased = server.psql(STEP_7.format(night=since), title="Step 7's first query, the same night")
        log.check(str(LINA_TG) in listed and str(LINA_TG) not in listed_newest and not erased,
                  "on the old database, step 8's query with the night restored names Ліна's role, given between the "
                  "two nights; with the newest night's time it would not; step 7 lists no erasure on request")

        # --- part 5 (O1, O2): the night before onto a new server ------------------------------------------------------
        log.write(f"\n# Part 5. The server lost; a new one at main restored from `{older}` by steps 3-6 as printed")
        env = owner_pc / "password-manager.env"
        shutil.copy(srv / "infra/.env", env)
        server.sh("docker compose --profile ops down -v --remove-orphans", title="The old server is lost, its volumes "
                                                                                "too", release=False)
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
        steps = rcm.restoring_for_real(new)
        rcm.the_copy(log, server, new_home, remote, dump, "Step 3, the copy, from the owner's computer")
        server.sh(steps["3"], title="Step 3: build, and the database alone", release=False, timeout=2400, tail=6)
        started = time.monotonic()
        server.sh(steps["4"], title=f"Step 4: the restore of `{older}`", timeout=4 * 3600)
        took_4 = time.monotonic() - started
        started = time.monotonic()
        migrated = server.sh(steps["5"], title=f"Step 5: `{OLD_HEAD}` brought up to `{NEW_HEAD}` on years of "
                                               "data, and the app's role", timeout=3600)
        took_5 = time.monotonic() - started
        server.sh(GRANT_LINA, title="Step 6: step 8's people first, Ліна's role made again", release=False)
        started = time.monotonic()
        server.sh(f"docker compose up -d\n{READY}", title="Step 6: started", timeout=900)
        took_6 = time.monotonic() - started
        ids = psql_rows(server, (
            f"SELECT 'between', count(*) FROM sale WHERE id = '{between['id']}'\n"
            f"UNION ALL SELECT 'after', count(*) FROM sale WHERE id = '{after['id']}'\n"
            "UNION ALL SELECT 'sales', count(*) FROM sale;"), "What the restored server holds")
        held = {k: int(v) for k, v in ids}
        people = server.sh(PEOPLE_LIST, title="Who works where", release=False, tail=20).stdout
        owner = Phone(OWNER_TG, "Власниця")
        stock = owner.call("GET", f"/api/v1/inventory?store_id={goods.main}&location_id={goods.shared}")
        log.check(running(server) == (main_commit, "0041/0041") and held == {"between": 0, "after": 0,
                                                                             "sales": size["sale"]}
                  and "Ліна" in people and stock.status_code == 200 and took_4 < LIMITS["pg_restore"]
                  and f"Running upgrade {OLD_HEAD} -> {NEW_HEAD}" in migrated.stdout,
                  f"`{older}` restored onto the new server: its {held['sales']} sales, neither the sale made after it "
                  f"nor the one after the newest night; Ліна made again; the owner reads the stock "
                  f"({stock.status_code}). Step 4 {took_4 / 60:.1f} min, step 5 (`{OLD_HEAD} -> {NEW_HEAD}`) {took_5:.0f} s, "
                  f"step 6 {took_6:.0f} s")
        year = f"date_from={kyiv_now().date().replace(year=kyiv_now().year - 1)}&date_to={kyiv_now().date()}"
        started = time.monotonic()
        report = owner.call("GET", f"/api/v1/reports/sales?{year}")
        log.write(f"\nA reading: the owner's sales report for a year, both stores: {report.status_code} in "
                  f"{time.monotonic() - started:.1f} s.")
        server.sh("rm ~/birka.dump", title="Step 6: «on the server (`rm ~/birka.dump`)»", release=False)
        dump.unlink()
        log.write(f"\n## Figures\n\n| | |\n|---|---|\n| days, sales | {days}, {size['sale']} |\n"
                  f"| the database | {size['database'] / 2**30:.2f} GiB |\n"
                  f"| the archive | {int(manifest_1.get('archive_bytes', manifest_1.get('bytes', 0))) / 2**20:.0f} MiB |\n"
                  f"| a night, whole | {took_1 / 60:.1f} and {took_2 / 60:.1f} min |\n"
                  f"| the drill's restore | {drill_1.get('restore_seconds')} and {drill_2.get('restore_seconds')} s |\n"
                  f"| step 4 | {took_4 / 60:.1f} min |\n| step 5, `0041` with the app's role | {took_5:.0f} s |\n")
        log.write(f"\nThe first night's manifest: `{json.dumps({k: v for k, v in manifest_1.items() if k != 'rows'})[:600]}`")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        for s in servers:
            try:
                s.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None,
                     release=False)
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

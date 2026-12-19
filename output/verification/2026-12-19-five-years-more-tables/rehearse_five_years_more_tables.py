"""Five years of a shop with its drawers closed every evening, orders,
suppliers' invoices and a stocktake, and the owner's screens on them (the
2026-12-19 rehearsal of an older night from five years of data, «Not
rehearsed»: «A real shop's years: one day's pattern, copied; ... no drawer
closes, orders, stocktakes or invoices in the copied days. The year's
report was read once, at that shape.»), the 2026-12-19 pick «Five years,
more tables»:

Y1. **The night on it.** The day of 2026-12-19's five years (both stores
    selling 150 times each, debts, returns) and, beside it, what a shop's
    evening holds: an expense and the drawer's close at each store, an
    order at each store sent and collected, two suppliers' invoices paid at
    MAIN, and a stocktake of «Спільний склад» with nothing short. Copied for
    the 1 824 days before it. Whether the night, its drill (the ledger's
    sums, row counts) and the containers' memory hold.
Y2. **The owner's screens on it**, on a phone's page: «Сьогодні», «Гроші»,
    «Каса», «Замовлення», «Покупці», «Накладні», «Звіт про продажі», each
    timed from the tap until it is drawn; and a year's sales report read
    through the API. No budget is set for them in the docs: the times are
    readings.

How the years are made (staging, as on 2026-12-19): the day made through
the API, then its rows copied for each day before it, under new ids, times
and days moved back a day per copy, the triggers off. So that the copies
agree with each other: the stores' first counts are moved to the day before
(a close is once a business day) and then before the five years; each
evening the owner takes the day's cash («Власнику»), so that every close
finds the float it started from; and the closes' numbers and the drawer
periods every sale, payment, return and movement is stamped with run on,
one a day. Each copy's deliveries put back what its sales took, so the
stock and its ledger agree. The size is this rehearsal's choice, an upper
bound for a shop of two stores, not the owner's figure.

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets.

Usage: rehearse_five_years_more_tables.py <evidence dir> [--days N]   (Python 3.10+, httpx, node)
"""

from __future__ import annotations

import importlib.util
import re
import shutil
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The five-year rehearsal of the same day: its day, its copying and its
# night; through it the install, the owner's computer and the pages.
obd = _load("older_night_big_dump", HERE.parent / "2026-12-19-older-night-big-dump/"
            "rehearse_older_night_big_dump.py")
ond, rcm, ne, kr = obd.ond, obd.rcm, obd.ne, obd.kr
kw, pages = ne.kw, ne.pages
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = rcm.Log, rcm.Server, rcm.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG = rcm.REPO, rcm.DOCKER_BIN, rcm.OWNER_TG
running, kyiv_now = rcm.running, rcm.kyiv_now
role, text, starts = kr.role, kr.text, kr.starts
paced, psql_rows, clock = obd.paced, obd.psql_rows, obd.clock
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-five-years-more-tables-1219"
for module in (obd, ond, rcm, ne, pages, kr.gbp, kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, ne.bsm, ne.bc.bos, ne.bc,
               ne.kn, ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
FLOAT = "1000.00"
SUPPLIER = "Зоря"
SIZE = ("SELECT 'database', pg_database_size(current_database())\n"
        "UNION ALL SELECT 'sale', count(*) FROM sale UNION ALL SELECT 'cash_close', count(*) FROM cash_close\n"
        "UNION ALL SELECT 'cash_movement', count(*) FROM cash_movement\n"
        "UNION ALL SELECT 'customer_order', count(*) FROM customer_order\n"
        "UNION ALL SELECT 'supplier_invoice', count(*) FROM supplier_invoice\n"
        "UNION ALL SELECT 'supplier_invoice_entry', count(*) FROM supplier_invoice_entry\n"
        "UNION ALL SELECT 'stocktake', count(*) FROM stocktake\n"
        "UNION ALL SELECT 'stocktake_count', count(*) FROM stocktake_count\n"
        "UNION ALL SELECT 'stock_movement', count(*) FROM stock_movement\n"
        "UNION ALL SELECT 'closes with a difference', count(*) FROM cash_close WHERE difference <> 0;")


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


# The drawer's own money in its open period, as `period_sums` and
# `expected_cash` count it (cash/service.py), less the last count: what the
# owner takes at the evening so that the close finds the float.
NET = """WITH p AS (SELECT '{store}'::uuid AS st, coalesce(max(number), 0) + 1 AS n FROM cash_close
           WHERE store_id = '{store}')
SELECT coalesce((SELECT sum(s.total) FROM sale s, p WHERE s.store_id = p.st AND s.drawer_period = p.n
                 AND s.status = 'COMPLETED' AND s.payment_method = 'CASH'
                 AND NOT EXISTS (SELECT 1 FROM customer_credit c WHERE c.sale_id = s.id)), 0)
     + coalesce((SELECT sum(e.amount) FROM credit_entry e JOIN customer_credit c ON c.id = e.credit_id, p
                 WHERE e.kind = 'PAYMENT' AND e.drawer_period = p.n AND e.payment_method = 'CASH'
                 AND coalesce(e.taken_at_store_id, c.store_id) = p.st), 0)
     - coalesce((SELECT sum(coalesce(x.cash_back, r.total_amount)) FROM refund r
                 LEFT JOIN credit_entry x ON x.refund_id = r.id, p
                 WHERE r.taken_at_store_id = p.st AND r.drawer_period = p.n AND r.payment_method = 'CASH'), 0)
     + coalesce((SELECT sum(CASE WHEN m.direction = 'IN' THEN m.amount ELSE -m.amount END) FROM cash_movement m, p
                 WHERE m.store_id = p.st AND m.drawer_period = p.n AND m.for_close_id IS NULL), 0);"""


def first_counts(log: Log, server: Server, owner: Phone, goods) -> None:
    """Both drawers' first counts, moved to the day before (staging): a
    close is once a business day."""
    for store in (goods.main, goods.second):
        paced(owner, "POST", "/api/v1/cash/closes", {"store_id": store, "command_id": str(uuid.uuid4()),
                                                     "counted": FLOAT, "counted_at": now_iso(),
                                                     "after_close_id": None}, key=True, expect=201)
    server.psql("\\set ON_ERROR_STOP on\nSET session_replication_role = replica;\n"
                "UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day' "
                "WHERE is_opening;\nSET session_replication_role = origin;\nSELECT number || ' ' || business_day || "
                "' ' || counted FROM cash_close ORDER BY store_id;",
                title="Staging: the first counts moved to the day before")


def evening(log: Log, server: Server, owner: Phone, goods, supplier: str) -> dict[str, int]:
    """Beside the day's sales: an order at each store, sent and collected;
    two invoices paid at MAIN; a stocktake with nothing short; at each
    store an expense, the day's cash handed to the owner and the close."""
    made = {"orders": 0, "invoices": 0, "stocktakes": 0, "expenses": 0, "taken": 0, "closes": 0}
    variant, size = goods.size("Марсель чорний", "50")
    for store in (goods.main, goods.second):
        paced(owner, "POST", "/api/v1/inventory/receipts", {
            "store_id": goods.main, "location_id": goods.shared, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": variant, "size_id": size, "quantity": 1, "acquisition_type": "PURCHASE",
                       "unit_cost": None}], "notes": None}, key=True, expect=201)
        order = paced(owner, "POST", "/api/v1/orders", {
            "store_id": store, "command_id": str(uuid.uuid4()), "destination": "UKRAINE", "carrier": "NOVA_POSHTA",
            "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "3000.00"}]}, key=True, expect=201)
        for action, body in (("dispatch", {"waybill": "20450000000000"}), ("arrive", {}),
                             ("collect", {"payment_method": "CASH"})):
            paced(owner, "POST", f"/api/v1/orders/{order['id']}/{action}", {"command_id": str(uuid.uuid4()), **body},
                  key=True)
        made["orders"] += 1
    for note in ("накладна № 1", "накладна № 2"):
        invoice = paced(owner, "POST", "/api/v1/supplier-invoices", {
            "command_id": str(uuid.uuid4()), "store_id": goods.main, "supplier_id": supplier, "amount": "4000.00",
            "paid_now": "0.00", "note": note}, expect=201)
        paced(owner, "POST", f"/api/v1/supplier-invoices/{invoice['id']}/payments",
              {"command_id": str(uuid.uuid4()), "amount": "4000.00"}, expect=201)
        made["invoices"] += 1
    begun = paced(owner, "POST", "/api/v1/stocktakes", {"store_id": goods.main, "location_id": goods.shared},
                  expect=201)
    positions = paced(owner, "GET", f"/api/v1/stocktakes/{begun['id']}/positions?store_id={goods.main}&limit=100")
    for p in positions["items"]:
        paced(owner, "POST", f"/api/v1/stocktakes/{begun['id']}/counts", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()), "product_variant_id": p["product_variant_id"],
            "size_id": p["size_id"], "counted_quantity": p["quantity"], "expected_quantity": p["quantity"]},
            key=True, expect=201)
    paced(owner, "POST", f"/api/v1/stocktakes/{begun['id']}/finish", {"store_id": goods.main})
    made["stocktakes"] += 1
    for store in (goods.main, goods.second):
        drawer = paced(owner, "GET", f"/api/v1/cash/drawer?store_id={store}")
        last = drawer["last_close"]["id"]
        paced(owner, "POST", "/api/v1/cash/movements", {
            "store_id": store, "command_id": str(uuid.uuid4()), "kind": "EXPENSES", "amount": "150.00",
            "note": "вода й пакети", "after_close_id": last}, key=True, expect=201)
        made["expenses"] += 1
        net = server.psql(NET.format(store=store), title="The drawer's money of the day (a reading)")
        if float(net) > 0:
            paced(owner, "POST", "/api/v1/cash/movements", {
                "store_id": store, "command_id": str(uuid.uuid4()), "kind": "OWNER", "amount": net,
                "note": "виторг дня", "after_close_id": last}, key=True, expect=201)
            made["taken"] += 1
        paced(owner, "POST", "/api/v1/cash/closes", {"store_id": store, "command_id": str(uuid.uuid4()),
                                                     "counted": FLOAT, "counted_at": now_iso(),
                                                     "after_close_id": last}, key=True, expect=201)
        made["closes"] += 1
    log.write(f"\nThe evening through the API: {made}")
    return made


def grow_sql(server: Server, t0: str, t1: str, days: int) -> tuple[str, list[str]]:
    """The 2026-12-19 copying, with the closes' numbers and the drawer
    periods run on, one a day: the day's own moved to the newest, each copy
    `k` days back `k` lower."""
    sql, tables = obd.grow_sql(server, t0, t1, days)
    periods = sorted(t for t, in psql_rows(server, "SELECT table_name FROM information_schema.columns WHERE "
                                                   "table_schema = 'public' AND column_name = 'drawer_period';",
                                           "Tables stamped with a drawer period") if t in tables)
    bump = [f"UPDATE cash_close SET number = number + {days - 1} WHERE id IN (SELECT id FROM tpl WHERE tab = "
            "'cash_close');"]
    bump += [f"UPDATE {t} SET drawer_period = drawer_period + {days - 1} WHERE drawer_period IS NOT NULL AND id IN "
             f"(SELECT id FROM tpl WHERE tab = '{t}');" for t in periods]
    anchor = "SELECT tab, count(*) FROM tpl GROUP BY tab ORDER BY tab;"
    assert sql.count(anchor) == 1 and "cash_close" in tables, tables
    sql = sql.replace(anchor, anchor + "\n" + "\n".join(bump))
    out = []
    for statement in sql.split(";\n"):
        if statement.lstrip().startswith("INSERT INTO cash_close ("):
            statement = re.sub(r"\bt\.number\b", "t.number - g.k", statement)
        if statement.lstrip().startswith("INSERT INTO ") and "drawer_period" in statement.split("\n", 1)[0]:
            statement = re.sub(r"\bt\.drawer_period\b", "t.drawer_period - g.k", statement)
        out.append(statement)
    return ";\n".join(out), tables


def title(name: str) -> list:
    """A screen's own heading (`ScreenHeader`'s level 1)."""
    return ["role", "heading", {"name": starts(name), "level": 1}]


def drawn(hand: Hand, name: str, go) -> tuple[float, bool, list[str]]:
    """A screen, from the tap until its heading shows, nothing on it says it
    is loading and its reads are answered (a second with none after the
    last). The time is the later of its heading and its last answer."""
    hand.calls()
    started = time.monotonic()
    go()
    seen_at, last, calls = None, started, []
    while time.monotonic() - started < 90:
        new, now = hand.calls(), time.monotonic()
        if new:
            calls += new
            last = now
        if seen_at is None and kw.count(hand, title(name)):
            seen_at = now
        if (seen_at and not kw.count(hand, text("Завантажуємо"))
                and (now - last >= 1.0 if calls else now - started >= 3.0)):
            return max(seen_at, last) - started, True, calls
        time.sleep(0.1)
    return time.monotonic() - started, False, calls


def tab(hand: Hand, name: str):
    return lambda: hand.tap(role("navigation", "Розділи"), role("button", name))


def from_money(hand: Hand, *loc: list):
    """«Гроші» first, drawn, untimed; then the row's tap, timed."""
    def prep() -> None:
        hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
        hand.see(title("Гроші"), timeout=60000)
        hand.see(*loc, timeout=60000)
    return prep, lambda: hand.tap(*loc)


def screens(hand: Hand) -> list[tuple[str, str, object, object]]:
    """The owner's screens: what is read, its heading, what comes before
    the timed tap (untimed), the tap."""
    def at(name: str):
        def prep() -> None:
            hand.tap(role("navigation", "Розділи"), role("button", name))
            hand.see(title(name), timeout=60000)
        return prep
    return [
        ("Гроші", "Гроші", at("Сьогодні"), tab(hand, "Гроші")),
        ("Каса · MAIN", "Каса", *from_money(hand, role("navigation", "Гроші"), role("button", starts("Каса · ")),
                                            ["first"])),
        ("Закриття · MAIN", "Закриття", *from_money(hand, role("navigation", "Гроші"),
                                                    role("button", starts("Закриття · ")), ["first"])),
        ("Накладні MAIN", "Накладні", *from_money(hand, role("article", "Ви винні постачальникам"),
                                                  role("button", starts("Накладні магазину")))),
        ("Звіт про продажі", "Звіт про продажі", *from_money(hand, role("button", starts("Звіт про продажі")))),
        ("Покупці («Ще»)", "Покупці", at("Сьогодні"), lambda: kw.more_row(hand, "Покупці")),
        ("Замовлення", "Замовлення", at("Сьогодні"), tab(hand, "Замовлення")),
        ("Сьогодні, again", "Сьогодні", at("Гроші"), tab(hand, "Сьогодні")),
    ]


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 5 * 365
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(rcm.OVERRIDE)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    srv = WORK / "server/srv/birka"
    log.write(f"# Rehearsal: five years with the drawers' closes, orders, invoices and stocktakes, and the owner's "
              f"screens on them\n\nMain, `{commit}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{HTTP}/{HTTPS}; `edge` and `data` internal; test secrets. Years: "
              f"{days} days of two stores, {obd.PER_STORE} sales a day each, and the evening's work (this "
              "rehearsal's choice). The phone: a headless Chromium page, a Pixel 7's screen in Kyiv's time.")
    home = WORK / "server/home"
    home.mkdir(parents=True)
    server = Server(log, srv, override)
    server.shell["HOME"] = str(home)
    phones: Phones | None = None
    try:
        # --- part 1: one day through the API ---------------------------------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{commit}`; both drawers' first counts; one day through the API")
        kr.install_at(log, server, srv, owner_pc, commit)
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        supplier = goods.supplier(SUPPLIER, "0671234569")
        first_counts(log, server, owner, goods)
        t0 = clock(server, "The day starts (the database's clock)")
        started = time.monotonic()
        made = obd.a_day(log, owner, goods)
        made.update(evening(log, server, owner, goods, supplier))
        t1 = clock(server, "The day ends")
        log.write(f"\nThe day took {time.monotonic() - started:.0f} s through the API.")
        closes = server.psql("SELECT number || ' ' || business_day || ' ' || is_opening || ' ' || counted || ' ' || "
                             "coalesce(expected::text, '-') || ' ' || coalesce(difference::text, '-') FROM cash_close "
                             "ORDER BY store_id, number;", title="The closes the day made")
        log.check(made["sales"] == 2 * obd.PER_STORE and made["closes"] == 2 and made["orders"] == 2
                  and [l.split()[-1] for l in closes.splitlines() if l.split()[2] == "false"] == ["0.00", "0.00"],
                  f"the day: {made}; its closes, each counting what it expected: `{closes}`")

        # --- part 2: the years (staging) ------------------------------------------------------------------------------
        log.write(f"\n# Part 2. The day copied for each of the {days - 1} days before it (staging)")
        server.psql("\\set ON_ERROR_STOP on\nSET session_replication_role = replica;\n"
                    f"UPDATE cash_close SET business_day = business_day - {days - 1}, closed_at = closed_at - "
                    f"make_interval(days => {days - 1}) WHERE is_opening;\n"
                    "SET session_replication_role = origin;\nSELECT number || ' ' || business_day || ' ' || "
                    "counted || ' ' || coalesce(difference::text, '-') FROM cash_close ORDER BY store_id, number;",
                    title="Staging: the first counts moved before the five years")
        sql, tables = grow_sql(server, t0, t1, days)
        script = WORK / "grow.sql"
        script.write_text(sql)
        (out / "grow-head.sql").write_text("\n".join(sql.splitlines()[:80]) + "\n…\n")
        started = time.monotonic()
        server.sh("docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -At' < "
                  f"{script}", title="The years copied in", timeout=4 * 3600, tail=6, release=False)
        grew = time.monotonic() - started
        size = {k: int(v) for k, v in psql_rows(server, SIZE, "The database grown")}
        newest = server.psql("SELECT store_id, max(number), min(number) FILTER (WHERE NOT is_opening), count(*) FROM "
                             "cash_close GROUP BY store_id;", title="The closes' numbers")
        log.write(f"\nThe day's tables copied: {', '.join(tables)}. The SQL's first lines: `grow-head.sql`.")
        # Each order collected is a sale of its own: 302 a day.
        log.check(size["sale"] == days * (2 * obd.PER_STORE + made["orders"]) and size["cash_close"] == 2 * (days + 1)
                  and size["customer_order"] == 2 * days and size["stocktake"] == days
                  and size["closes with a difference"] == 0,
                  f"{size['sale']} sales over {days} days, {size['cash_close']} closes, {size['customer_order']} "
                  f"orders, {size['supplier_invoice']} invoices, {size['stocktake']} stocktakes; "
                  f"{size['database'] / 2**30:.2f} GiB; copied in {grew / 60:.1f} min: {size}; numbers `{newest}`")

        # --- part 3 (Y1): the night -----------------------------------------------------------------------------------------
        log.write("\n# Part 3 (Y1). The night on it, as cron runs it")
        server.sh("docker compose restart backup-watch", title="The watcher started again (its erasure runs at "
                                                                "once)", release=False)
        time.sleep(90)
        night, took, manifest, drill = obd.a_night(log, server, collected, srv, "The night (cron's command)")
        oom = server.sh("docker inspect -f '{{.Name}} {{.State.OOMKilled}} {{.RestartCount}}' "
                        "$(docker compose ps -aq)", title="Killed for memory, restarted?", release=False).stdout
        server.sh("docker compose exec -T db du -sh /var/lib/postgresql/data; du -sh backups", title="On the disk",
                  release=False)
        log.check(drill.get("ok") is True and " true " not in oom and all(l.endswith(" 0") for l in oom.splitlines()
                                                                          if l.strip()),
                  f"the night held on {size['database'] / 2**30:.2f} GiB: {took / 60:.1f} min whole, the archive "
                  f"{manifest.get('archive_bytes')} bytes, the drill's restore {drill.get('restore_seconds')} s and "
                  "its checks ok; no container killed for memory")

        # --- part 4 (Y2): the owner's screens ------------------------------------------------------------------------------
        log.write("\n# Part 4 (Y2). The owner's screens on a phone's page, each timed from the tap until drawn")
        phones = Phones(log)
        phones.do("new", phone="owner", tg=OWNER_TG, name="Власниця", version=None)
        her = Hand(phones, "owner")
        readings: list[tuple[str, float, bool, list[str]]] = []
        her.open()
        her.see(role("button", kw.MAIN_DOOR), timeout=60000)
        took_, seen_, calls_ = drawn(her, "Сьогодні", lambda: her.into_store(kw.MAIN_DOOR))
        readings.append(("Сьогодні, the store's door tapped", took_, seen_, calls_))
        for read, name, prep, go in screens(her):
            prep()
            took_, seen_, calls_ = drawn(her, name, go)
            readings.append((read, took_, seen_, calls_))
        for name, took_, seen_, calls_ in readings:
            log.write(f"\n«{name}»: {took_:.1f} s, drawn {seen_}; it asked {calls_[:12]}")
        year = f"date_from={kyiv_now().date().replace(year=kyiv_now().year - 1)}&date_to={kyiv_now().date()}"
        api: dict[str, tuple[int, float]] = {}
        for label_, path in (("a year's sales report, both stores", f"/api/v1/reports/sales?{year}"),
                             ("five years' sales report, both stores (at most 366 days, `MAX_DAYS`: refused)",
                              f"/api/v1/reports/sales?date_from={kyiv_now().date().replace(year=kyiv_now().year - 5)}"
                              f"&date_to={kyiv_now().date()}"),
                             ("MAIN's closes, first page", f"/api/v1/cash/closes?store_id={goods.main}"),
                             ("MAIN's debts' summary", f"/api/v1/credits/summary?store_id={goods.main}")):
            t = time.monotonic()
            r = owner.call("GET", path)
            api[label_] = (r.status_code, time.monotonic() - t)
            log.write(f"\nA reading through the API, {label_}: {r.status_code} in {api[label_][1]:.2f} s")
        errors = her.errors()
        failed = [c for _, _, _, calls_ in readings for c in calls_ if re.search(r" ([45]\d\d|failed .*)$", c)]
        log.check(all(s for _, _, s, _ in readings) and not failed,
                  "every screen drew its five years, nothing loading left, no request refused or failed: "
                  + "; ".join(f"«{n}» {t:.1f} s" for n, t, _, _ in readings) + f"; console errors {errors}")
        log.write("\n## Figures\n\n| | |\n|---|---|\n"
                  f"| days, sales | {days}, {size['sale']} |\n| closes, orders, invoices, stocktakes | "
                  f"{size['cash_close']}, {size['customer_order']}, {size['supplier_invoice']}, {size['stocktake']} |\n"
                  f"| the database | {size['database'] / 2**30:.2f} GiB |\n| the archive | "
                  f"{int(manifest.get('archive_bytes', 0)) / 2**20:.0f} MiB |\n| the night, whole | {took / 60:.1f} min |\n"
                  f"| the drill's restore | {drill.get('restore_seconds')} s |\n"
                  + "".join(f"| «{n}» | {t:.1f} s |\n" for n, t, _, _ in readings)
                  + "".join(f"| {k} (API) | {s}, {t:.2f} s |\n" for k, (s, t) in api.items()))
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        if phones:
            try:
                phones.quit()
            except Exception:  # noqa: BLE001
                pass
        try:
            server.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None,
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

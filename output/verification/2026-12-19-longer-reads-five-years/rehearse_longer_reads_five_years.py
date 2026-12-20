"""The owner's longer reads on five years of a shop (the 2026-12-19
rehearsal of five years with more tables, «Not rehearsed»: «The report's
period chosen on the screen ... «Інвентаризація»'s list of 1 825 stocktakes
and a debt's history: not opened»), the 2026-12-19 pick «Longer reads on 5
years»:

L1. **The sales report with a year chosen on the screen**: «Інші дні», a
    year's days, «Показати»; then its «Моделі» and «Продажі й повернення».
L2. **«Інвентаризація»** of «Спільний склад», whose stocktakes number one a
    day for the five years.
L3. **A customer's debts and their history**: «Покупці» › «Сплачені», one
    customer's card, one of their debts. In these years each debtor of a
    day comes back every day, so each has one debt a day, all paid.

Each timed on a phone's page from the tap until it is drawn: its heading
or list shown, nothing on it saying it loads, no request of the page's
still open, and a second with no answer after the last. The phone gives up
on a read after 20 s (`api.ts`). No budget is set for these in the docs:
the times are readings. The same reads through the API, with their sizes.

The years are made as the same day's rehearsal of five years with more
tables made them (staging): the day through the API, its rows copied for
the 1 824 days before it. The size is that rehearsal's choice, an upper
bound for a shop of two stores, not the owner's figure. No night here.

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets.

Usage: rehearse_longer_reads_five_years.py <evidence dir> [--days N]   (Python 3.10+, httpx, node)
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


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The same day's five years with more tables: its day, its evening, its
# copying; through it the install and the pages.
fym = _load("five_years_more_tables", HERE.parent / "2026-12-19-five-years-more-tables/"
            "rehearse_five_years_more_tables.py")
obd, ond, rcm, ne, kr, kw = fym.obd, fym.ond, fym.rcm, fym.ne, fym.kr, fym.kw
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643
Log, Server, Phone, Phones, Hand = rcm.Log, rcm.Server, rcm.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG = rcm.REPO, rcm.DOCKER_BIN, rcm.OWNER_TG
running, kyiv_now = rcm.running, rcm.kyiv_now
role, text, starts = kr.role, kr.text, kr.starts
label, css = kr.gbp.label, kr.gbp.css
psql_rows, clock, title = obd.psql_rows, obd.clock, fym.title
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-longer-reads-five-years-1219"
for module in (fym, obd, ond, rcm, ne, ne.pages, kr.gbp, kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, ne.bsm, ne.bc.bos, ne.bc,
               ne.kn, ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
SHARED = "Спільний склад"
GIVES_UP = 20.0
BUSY = ("Завантажуємо", "Рахуємо")
# Requests the page has open, counted where the app calls `fetch`.
INFLIGHT = ("(() => { if (!window.__inflight) { window.__inflight = { n: 0 }; const f = window.fetch.bind(window); "
            "window.fetch = (...a) => { window.__inflight.n++; return f(...a).finally(() => { window.__inflight.n--; "
            "}); }; } return window.__inflight.n; })()")
REFUSED = re.compile(r" ([45]\d\d|failed .*)$")


def ready(hand: Hand, go, *loc: list, limit: float = 120) -> tuple[float, bool, list[str]]:
    """From the tap until `loc` shows, nothing says it loads, no request is
    open and a second passed with no answer after the last; or a request
    refused or failed, the page quiet. The time is the later of `loc` shown
    and the last answer."""
    hand.eval(js=INFLIGHT)
    hand.calls()
    started = time.monotonic()
    go()
    seen_at, last, calls = None, started, []
    while time.monotonic() - started < limit:
        new, now = hand.calls(), time.monotonic()
        if new:
            calls += new
            last = now
        open_ = hand.eval(js=INFLIGHT)
        if seen_at is None and kw.count(hand, *loc):
            seen_at = now
        quiet = open_ == 0 and now - last >= 1.0 and now - started >= 1.0
        if quiet and any(REFUSED.search(c) for c in calls):
            return now - started, False, calls
        # Its own words alone: «Як рахуємо», a row of the report, is not
        # «Рахуємо…» (the trial's).
        if seen_at and quiet and not any(kw.count(hand, text(starts(b))) for b in BUSY):
            return max(seen_at, last) - started, True, calls
        time.sleep(0.1)
    return time.monotonic() - started, False, calls


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 5 * 365
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(rcm.OVERRIDE)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    srv = WORK / "server/srv/birka"
    log.write(f"# Rehearsal: the owner's longer reads on five years — a year's report chosen on the screen, "
              f"«Інвентаризація», a customer's debts and their history\n\nMain, `{commit}`; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{HTTP}/{HTTPS}; "
              f"`edge` and `data` internal; test secrets. Years: {days} days of two stores, {obd.PER_STORE} sales a "
              "day each, and the evening's work, as the same day's five years with more tables (this rehearsal's "
              "choice). The phone: a headless Chromium page, a Pixel 7's screen in Kyiv's time.")
    home = WORK / "server/home"
    home.mkdir(parents=True)
    server = Server(log, srv, override)
    server.shell["HOME"] = str(home)
    phones: Phones | None = None
    try:
        # --- part 1: one day through the API; the years (staging) ---------------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{commit}`; one day through the API, copied for the {days - 1} days "
                  "before it (staging)")
        kr.install_at(log, server, srv, owner_pc, commit)
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        supplier = goods.supplier(fym.SUPPLIER, "0671234569")
        fym.first_counts(log, server, owner, goods)
        t0 = clock(server, "The day starts (the database's clock)")
        made = obd.a_day(log, owner, goods)
        made.update(fym.evening(log, server, owner, goods, supplier))
        t1 = clock(server, "The day ends")
        server.psql("\\set ON_ERROR_STOP on\nSET session_replication_role = replica;\n"
                    f"UPDATE cash_close SET business_day = business_day - {days - 1}, closed_at = closed_at - "
                    f"make_interval(days => {days - 1}) WHERE is_opening;\n"
                    "SET session_replication_role = origin;\nSELECT count(*) FROM cash_close WHERE is_opening;",
                    title="Staging: the first counts moved before the five years")
        sql, tables = fym.grow_sql(server, t0, t1, days)
        script = WORK / "grow.sql"
        script.write_text(sql)
        started = time.monotonic()
        server.sh("docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -At' < "
                  f"{script}", title="The years copied in", timeout=4 * 3600, tail=6, release=False)
        grew = time.monotonic() - started
        size = {k: int(v) for k, v in psql_rows(server, fym.SIZE, "The database grown")}
        debts = psql_rows(server, "WITH per AS (SELECT store_id, phone_digits, count(*) AS k, count(*) FILTER (WHERE "
                                  "status = 'SETTLED') AS paid FROM customer_credit GROUP BY 1, 2) SELECT s.name, "
                                  "count(*), sum(k), sum(paid), max(k) FROM per JOIN store s ON s.id = per.store_id "
                                  "GROUP BY s.name ORDER BY s.name;",
                          "The debts by store: customers, debts, paid, most debts of one customer")
        log.write(f"\nThe debts by store (store, customers, debts, paid, most of one customer): {debts}")
        log.check(size["sale"] == days * (2 * obd.PER_STORE + made["orders"]) and size["stocktake"] == days
                  and size["closes with a difference"] == 0,
                  f"{size['sale']} sales over {days} days, {size['stocktake']} stocktakes of «{SHARED}», "
                  f"{size['database'] / 2**30:.2f} GiB; copied in {grew / 60:.1f} min")

        today = kyiv_now().date()
        year_from = today.replace(year=today.year - 1)
        main_debtor = psql_rows(server, f"SELECT phone_digits FROM customer_credit WHERE store_id = '{goods.main}' "
                                        "GROUP BY phone_digits ORDER BY count(*) DESC, phone_digits LIMIT 1;",
                                "MAIN's customer with the most debts")[0][0]
        settled_page = (f"/api/v1/credits/customers?store_id={goods.main}&limit=20&offset=0&status=SETTLED")

        def through_api(label_: str, path: str) -> tuple[int, float, int]:
            t = time.monotonic()
            r = owner.call("GET", path)
            got = (r.status_code, time.monotonic() - t, len(r.content))
            log.write(f"\nThrough the API, {label_}: {got[0]} in {got[1]:.2f} s, {got[2] / 2**20:.1f} MiB"
                      + ("" if got[0] < 500 else f": `{r.text[:300]}`"))
            return got

        # The first run read the years before the watcher had erased the
        # names of debts paid more than a year before, which a server does
        # every hour (ADR-0015): «Сплачені» then held every day's debts of
        # the five years (rehearsal-first-run.md). Read once so, then erased.
        unerased = through_api("MAIN's «Сплачені», first page, before the year's erasure", settled_page)
        server.sh("docker compose logs --since 5m api 2>&1 | grep -iE 'error|timeout|exception' | cut -c1-600 "
                  "| tail -8", title="The API's errors meanwhile", release=False, expect=None, tail=10)
        server.sh("docker compose restart backup-watch", title="The watcher started again (its erasure runs at once)",
                  release=False)
        for _ in range(90):
            done = server.sh("docker compose logs --since 20m backup-watch 2>&1 | grep -c customers_erased || true",
                             title="The erasure, done?", release=False, tail=0).stdout.strip()
            if done and done != "0":
                break
            time.sleep(10)
        erased = psql_rows(server, "WITH per AS (SELECT store_id, phone_digits, count(*) AS k FROM customer_credit "
                                   "WHERE customer_erased_at IS NULL GROUP BY 1, 2) SELECT s.name, (SELECT count(*) "
                                   "FROM customer_credit c WHERE c.store_id = s.id AND c.customer_erased_at IS NOT "
                                   "NULL), count(per.*), coalesce(sum(per.k), 0), coalesce(max(per.k), 0) FROM store "
                                   "s LEFT JOIN per ON per.store_id = s.id GROUP BY s.id, s.name ORDER BY s.name;",
                           "After the erasure: erased, customers named, their debts, most of one customer")
        log.write(f"\nAfter the erasure (store, debts erased, customers named, their debts, most of one): {erased}")
        api: dict[str, tuple[int, float, int]] = {"MAIN's «Сплачені», first page, before the erasure": unerased}
        for label_, path in (
                ("a year's sales report", f"/api/v1/reports/sales?date_from={year_from}&date_to={today}"),
                ("a year's models, MAIN", f"/api/v1/reports/sales/models?date_from={year_from}&date_to={today}"
                                          f"&store_id={goods.main}"),
                ("MAIN's stocktakes of «Спільний склад»", f"/api/v1/stocktakes?store_id={goods.main}"
                                                          f"&location_id={goods.shared}"),
                ("MAIN's «Сплачені», first page", settled_page),
                ("one customer's card at MAIN", f"/api/v1/credits/customers?store_id={goods.main}&limit=5"
                                                f"&query={main_debtor}")):
            api[label_] = through_api(label_, path)

        # --- part 2: the owner's longer reads -------------------------------------------------------------------------
        log.write("\n# Part 2. The owner's longer reads on a phone's page, each timed from the tap until drawn")
        # The owner's requests, the years' day made through the API with
        # them, refill at 300 a minute (ADR-0020): a minute first, or the
        # page's reads are refused 429 (the trial's).
        log.write("\nA minute's wait, the owner's requests refilling (300 a minute, ADR-0020).")
        time.sleep(65)
        phones = Phones(log)
        phones.do("new", phone="owner", tg=OWNER_TG, name="Власниця", version=None)
        her = Hand(phones, "owner")
        her.open()
        her.see(role("button", kw.MAIN_DOOR), timeout=60000)
        her.into_store(kw.MAIN_DOOR)
        her.see(title("Сьогодні"), timeout=60000)
        readings: list[tuple[str, float, bool, list[str]]] = []

        def reading(name: str, go, *loc: list) -> bool:
            took, ok, calls = ready(her, go, *loc)
            readings.append((name, took, ok, calls))
            log.write(f"\n«{name}»: {took:.1f} s, drawn {ok}; it asked {calls[:12]}")
            if not ok:
                log.write(f"\nWhat it shows:\n\n```\n{her.screen()[:1500]}\n```")
            return ok

        # L1: a year's report, chosen on the screen.
        her.tap(role("navigation", "Розділи"), role("button", "Гроші"))
        her.see(title("Гроші"), timeout=60000)
        reading("Звіт про продажі (today)", lambda: her.tap(role("button", starts("Звіт про продажі"))),
                title("Звіт про продажі"))
        her.tap(role("button", "Інші дні"))
        sheet = kw.sheet(her, "Інші дні")
        her.type_in(str(year_from), sheet, label("Від"))
        her.type_in(str(today), sheet, label("До"))
        reading(f"Звіт про продажі, {year_from} – {today}", lambda: her.tap(sheet, role("button", "Показати")),
                css(".report-days"), ["filter", {"hasText": "Змінити"}])
        shown = her.text(loc=[css(".report-days")])
        log.write(f"\nThe period on the screen: «{shown}»")
        reading("Моделі, the year", lambda: her.tap(role("button", "Моделі")), title("Моделі"))
        her.tap(role("button", "Назад до «Звіт про продажі»"))
        ready(her, lambda: None, title("Звіт про продажі"))
        reading("Продажі й повернення, the year", lambda: her.tap(role("button", "Продажі й повернення")),
                title("Продажі й повернення"))

        # L2: «Інвентаризація» of the shared warehouse.
        her.tap(role("navigation", "Розділи"), role("button", "Сьогодні"))
        her.see(title("Сьогодні"), timeout=60000)
        reading("Інвентаризація («Ще»)", lambda: kw.more_row(her, "Інвентаризація"), title("Інвентаризація"))
        if kw.count(her, role("group", "Склад")):
            reading(f"Інвентаризація, «{SHARED}» chosen",
                    lambda: her.tap(role("group", "Склад"), role("button", SHARED)),
                    role("region", "Інвентаризація складу"))
        past = kw.count(her, role("region", "Інвентаризація складу"), role("listitem"))
        log.write(f"\n«Інвентаризація складу» shows {past} rows.")

        # L3: a customer's debts and their history.
        her.tap(role("navigation", "Розділи"), role("button", "Сьогодні"))
        her.see(title("Сьогодні"), timeout=60000)
        reading("Покупці («Ще»)", lambda: kw.more_row(her, "Покупці"), title("Покупці"))
        reading("Покупці › Сплачені",
                lambda: her.tap(role("group", "Які борги показати"), role("button", "Сплачені")),
                css(".credits-block [role=listitem] button"))
        settled = kw.count(her, css(".credits-block [role=listitem] button"))
        log.write(f"\n«Сплачені» shows {settled} customers.")
        if not settled:
            # The list not drawn: the customer found by their phone, as the
            # owner would, «Сплачені» still pressed.
            her.type_in(main_debtor, role("searchbox", "Ім’я або телефон"))
            reading("Покупці › Сплачені, one phone searched",
                    lambda: her.phones.do("press", phone=her.phone, loc=[role("searchbox", "Ім’я або телефон")],
                                          key="Enter"),
                    css(".credits-block [role=listitem] button"))
            settled = kw.count(her, css(".credits-block [role=listitem] button"))
            log.write(f"\nSearched, «Сплачені» shows {settled} customers.")
        if settled:
            reading("A customer's card", lambda: her.tap(css(".credits-block [role=listitem] button"), ["first"]),
                    role("list", "Історія покупця"))
            reading("One of their debts", lambda: her.tap(role("button", starts("Відкрити борг: ")), ["first"]),
                    role("list", "Історія боргу"))
        errors = her.errors()

        server.sh("docker compose logs --since 10m api 2>&1 | grep -iE 'error|timeout|exception' | cut -c1-600 "
                  "| tail -8", title="The API's errors while the phone read", release=False, expect=None, tail=10)

        by = {n: (t, ok) for n, t, ok, _ in readings}
        year = [n for n in by if n.startswith(("Звіт про продажі, ", "Моделі", "Продажі й"))]
        log.check(len(year) == 3 and all(by[n][1] and by[n][0] < GIVES_UP for n in year),
                  "L1: a year chosen on the screen, its report, «Моделі» and «Продажі й повернення» drawn within the "
                  "phone's 20 s, nothing refused: " + "; ".join(f"«{n}» {by[n][0]:.1f} s" for n in year))
        stock = [n for n in by if n.startswith("Інвентаризація")]
        log.check(stock and all(by[n][1] and by[n][0] < GIVES_UP for n in stock) and 0 < past <= 20,
                  f"L2: «Інвентаризація» of {size['stocktake']} stocktakes drawn, {past} of them listed: "
                  + "; ".join(f"«{n}» {by[n][0]:.1f} s" for n in stock))
        debt = [n for n in by if n.startswith(("Покупці", "A customer", "One of"))]
        log.check(len(debt) >= 4 and all(by[n][1] and by[n][0] < GIVES_UP for n in debt),
                  "L3: «Сплачені», a customer's card and one debt drawn within the phone's 20 s, nothing refused or "
                  "failed: " + "; ".join(f"«{n}» {by[n][0]:.1f} s, drawn {by[n][1]}" for n in debt)
                  + f"; console errors {errors}")
        log.write("\n## Figures\n\n| | |\n|---|---|\n"
                  f"| days, sales | {days}, {size['sale']} |\n| stocktakes | {size['stocktake']} |\n"
                  f"| the database | {size['database'] / 2**30:.2f} GiB |\n"
                  + "".join(f"| «{n}» | {t:.1f} s{'' if ok else ', not drawn'} |\n" for n, t, ok, _ in readings)
                  + "".join(f"| {k} (API) | {s}, {t:.2f} s, {b / 2**20:.1f} MiB |\n" for k, (s, t, b) in api.items()))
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

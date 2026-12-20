"""«Показати ще» over five years (the 2026-12-19 rehearsal of the owner's
longer reads, «Not rehearsed»: ««+ ще 17» and «Показати ще» on these
screens: not pressed»; the 2026-12-20 written-off rehearsal, «Not
rehearsed»: ««Показати ще» on «Списані»: the older erased debts on later
pages, not pressed»), the 2026-12-20 pick «Five years: «Показати ще»»:

S1. **The pages pressed.** With names erased as a server erases them, each
    erased debt is a row of its own after the customers still named
    (`credit/service.py`, `_GROUP`): MAIN's «Списані» holds 2 named
    customers and some 1 460 erased debts, «Сплачені» 10 and some 14 600.
    On the phone «Показати ще» is pressed down MAIN's «Списані» until it is
    gone, and 25 times down «Сплачені»; each press timed until its rows are
    drawn. «Інвентаризація»'s «+ ще 17» pressed. Through the API every page
    of both is read: each debt is on one page, once, and the last page says
    there is none after it. The first run (`rehearsal-first-run.md`) stopped
    there: the API refused «Сплачені»'s page at offset 10 020 (`le=10_000`),
    a reading the walk took for a stop. Since, a page refused ends the walk
    as it would end «Показати ще», and is said.
S2. **The app shown again** with 26 pages of «Сплачені» read (opened again,
    the list is the one read before, every page read again; topped up to 26
    pages). The phone
    reads a list again when it is shown again (`main.tsx`,
    `refetchOnWindowFocus`), every page read so far, one after another;
    «Показати ще» takes no tap meanwhile (`ListMore`, `held`). Timed until
    the last is answered, the rows kept in place.

A year chosen as the report's period on the screen was in the same pick;
it was rehearsed on 2026-12-19 (0.5 s, the longer reads), so it is not
read again here.

Each screen timed on the phone's page from the tap until it is drawn, as
the 2026-12-19 longer reads timed them. No budget is set for these in the
docs beyond the phone's own 20 s: the times are readings.

The years are made as the 2026-12-20 written-off rehearsal made them
(staging): one day through the API with its write-offs, copied for the
1 824 days before it; then the watcher's erasure, as a server's hourly one.

One server, compose project `birka-kept-check`, `edge` and `data` internal,
Caddy on this Mac's loopback (58280/58643); test secrets.

Usage: rehearse_show_more_five_years.py <evidence dir> [--days N]   (Python 3.10+, httpx, node)
"""

from __future__ import annotations

import importlib.util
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


# The written-off debts over five years, 2026-12-20: its day's write-offs;
# through it the longer reads' timing and the five years' day and copying.
wo = _load("written_off_over_years", HERE.parent / "2026-12-20-written-off-over-years/"
           "rehearse_written_off_over_years.py")
lr, fym, obd, rcm, kr, kw = wo.lr, wo.fym, wo.obd, wo.rcm, wo.kr, wo.kw
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643
Log, Server, Phone, Phones, Hand = rcm.Log, rcm.Server, rcm.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG = rcm.REPO, rcm.DOCKER_BIN, rcm.OWNER_TG
kyiv_now = rcm.kyiv_now
role, starts, css = kr.role, kr.starts, kr.gbp.css
psql_rows, clock, title, ready, paced = obd.psql_rows, obd.clock, fym.title, lr.ready, obd.paced
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-show-more-five-years-1220"
for module in (wo, lr, fym, obd, lr.ond, rcm, lr.ne, lr.ne.pages, kr.gbp, kw, kr, lr.ne.bs.asp.ksc, lr.ne.bs,
               lr.ne.bsp, lr.ne.bsm, lr.ne.bc.bos, lr.ne.bc, lr.ne.kn, lr.ne.rf, lr.ne.rs, lr.ne.rk):
    module.WORK = WORK
GIVES_UP = lr.GIVES_UP
PAGE = 20  # the phone's page of customers (`Credits.tsx`, `pageSize`)
SETTLED_PRESSES = 25
SHARED = "Спільний склад"
# The app hidden, then shown again, as Telegram does when the owner comes
# back to it from another app: the event the phone's reads listen for.
SHOWN_AGAIN = ("(() => { for (const state of ['hidden', 'visible']) { Object.defineProperty(document, "
               "'visibilityState', { configurable: true, get: () => state }); Object.defineProperty(document, "
               "'hidden', { configurable: true, get: () => state === 'hidden' }); document.dispatchEvent(new "
               "Event('visibilitychange', { bubbles: true })); } return document.visibilityState; })()")
# Every URL the page fetched since the last time asked, its query with it
# (the driver's calls keep the path alone).
URLS = ("(() => { if (!window.__urls) { window.__urls = []; const f = window.fetch.bind(window); window.fetch = "
        "(...a) => { window.__urls.push(String(a[0] instanceof Request ? a[0].url : a[0])); return f(...a); }; } "
        "return window.__urls.splice(0); })()")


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
    log.write("# Rehearsal: «Показати ще» over five years — the customers' pages pressed, and the app shown again"
              f"\n\nMain, `{commit}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy "
              f"on 127.0.0.1:{HTTP}/{HTTPS}; `edge` and `data` internal; test secrets. Years: {days} days of two "
              f"stores, {obd.PER_STORE} sales a day each, the evening's work, and {wo.WRITTEN_OFF} written-off "
              "customers a store a day, as the written-off rehearsal of the same day (this rehearsal's choice). The "
              "phone: a headless Chromium page, a Pixel 7's screen in Kyiv's time.")
    home = WORK / "server/home"
    home.mkdir(parents=True)
    server = Server(log, srv, override)
    server.shell["HOME"] = str(home)
    phones: Phones | None = None
    try:
        # --- part 1: one day through the API; the years (staging); the erasure -------------------------------------
        log.write(f"\n# Part 1. Installed at `{commit}`; one day through the API, copied for the {days - 1} days "
                  "before it (staging); the watcher's erasure")
        kr.install_at(log, server, srv, owner_pc, commit)
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        supplier = goods.supplier(fym.SUPPLIER, "0671234569")
        fym.first_counts(log, server, owner, goods)
        t0 = clock(server, "The day starts (the database's clock)")
        made = obd.a_day(log, owner, goods)
        # Before the evening, so its closes count their cash.
        made["written off"] = wo.write_offs(log, owner, goods)
        made.update(fym.evening(log, server, owner, goods, supplier))
        t1 = clock(server, "The day ends")
        server.psql("\\set ON_ERROR_STOP on\nSET session_replication_role = replica;\n"
                    f"UPDATE cash_close SET business_day = business_day - {days - 1}, closed_at = closed_at - "
                    f"make_interval(days => {days - 1}) WHERE is_opening;\n"
                    "SET session_replication_role = origin;\nSELECT count(*) FROM cash_close WHERE is_opening;",
                    title="Staging: the first counts moved before the five years")
        sql, _ = fym.grow_sql(server, t0, t1, days)
        script = WORK / "grow.sql"
        script.write_text(sql)
        started = time.monotonic()
        server.sh("docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -At' < "
                  f"{script}", title="The years copied in", timeout=4 * 3600, tail=6, release=False)
        grew = time.monotonic() - started
        size = {k: int(v) for k, v in psql_rows(server, fym.SIZE, "The database grown")}
        log.check(size["sale"] == days * (2 * obd.PER_STORE + made["orders"] + 2 * wo.WRITTEN_OFF)
                  and size["closes with a difference"] == 0,
                  f"{size['sale']} sales over {days} days, {size['database'] / 2**30:.2f} GiB; copied in "
                  f"{grew / 60:.1f} min")
        server.sh("docker compose restart backup-watch", title="The watcher started again (its erasure runs at once)",
                  release=False)
        for _ in range(90):
            done = server.sh("docker compose logs --since 20m backup-watch 2>&1 | grep -c customers_erased || true",
                             title="The erasure, done?", release=False, tail=0).stdout.strip()
            if done and done != "0":
                break
            time.sleep(10)
        # A page's rows: a customer still named is one, each erased debt is one.
        groups = {
            (code, status): (int(named), int(erased))
            for code, status, named, erased in psql_rows(server, (
                "SELECT s.code, c.status, count(DISTINCT c.phone_digits) FILTER (WHERE c.customer_erased_at IS "
                "NULL), count(*) FILTER (WHERE c.customer_erased_at IS NOT NULL) FROM customer_credit c JOIN store "
                "s ON s.id = c.store_id WHERE c.status IN ('SETTLED', 'WRITTEN_OFF') GROUP BY s.code, c.status "
                "ORDER BY s.code, c.status;"),
                "After the erasure, by store and status: customers still named, debts erased")
        }
        log.write(f"\nAfter the erasure (store, status → customers named, debts erased): {groups}")
        main_code = next(code for code, _ in groups if code.upper().startswith("MAIN"))

        # --- part 2 (S1, the API): every page of MAIN's «Списані» and «Сплачені» -----------------------------------
        log.write("\n# Part 2 (S1). Through the API: every page of MAIN's «Списані» and «Сплачені», 20 rows a page")
        walked: dict[str, dict] = {}
        for status in ("WRITTEN_OFF", "SETTLED"):
            seen: list[str] = []
            times: list[float] = []
            offset, refused = 0, None
            while True:
                t = time.monotonic()
                try:
                    page = paced(owner, "GET", f"/api/v1/credits/customers?store_id={goods.main}&limit={PAGE}"
                                               f"&offset={offset}&status={status}")
                except RuntimeError as error:
                    # A page the API refuses: a reading, and the walk ends
                    # there, as «Показати ще» would.
                    refused = (offset, str(error)[-320:])
                    log.write(f"\n{status}: the page at offset {offset} refused: `{refused[1]}`")
                    break
                times.append(time.monotonic() - t)
                # A row is a customer's phone, or its one erased debt's id.
                seen += [c["phone_digits"] or f"erased:{c['credits'][0]['id']}" for c in page["items"]]
                if not page["has_more"]:
                    break
                offset += PAGE
            named, erased = groups[(main_code, status)]
            walked[status] = {"rows": len(seen), "once": len(set(seen)) == len(seen), "pages": len(times),
                              "slowest": max(times), "deepest": times[-1], "first": times[0],
                              "expected": named + erased, "refused": refused,
                              "named": sum(1 for row in seen if not row.startswith("erased:")), "named_expected": named}
            log.write(f"\n{status}: {len(times)} pages, {len(seen)} rows ({len(set(seen))} different), expected "
                      f"{named} named + {erased} erased; first page {times[0]:.2f} s, the deepest "
                      f"{times[-1]:.2f} s, the slowest {max(times):.2f} s (page {times.index(max(times)) + 1})")
        log.check(all(w["once"] and w["named"] == w["named_expected"] for w in walked.values())
                  and walked["WRITTEN_OFF"]["rows"] == walked["WRITTEN_OFF"]["expected"]
                  and walked["WRITTEN_OFF"]["refused"] is None,
                  "S1 (API): each row read is on one page, once; every named customer reached; «Списані» whole: "
                  + "; ".join(f"{s}: {w['rows']} rows in {w['pages']} pages, the slowest {w['slowest']:.2f} s, the "
                              f"deepest {w['deepest']:.2f} s" for s, w in walked.items()))
        settled_walk = walked["SETTLED"]
        log.check(settled_walk["rows"] == settled_walk["expected"] and settled_walk["refused"] is None,
                  f"S1 (API): «Сплачені» reached whole through its pages: {settled_walk['rows']} of "
                  f"{settled_walk['expected']} rows"
                  + (f"; the page at offset {settled_walk['refused'][0]} refused: `{settled_walk['refused'][1]}`"
                     if settled_walk["refused"] else ""))
        log.write("\nA minute's wait, the owner's requests refilling (300 a minute, ADR-0020).")
        time.sleep(65)

        # --- part 3 (S1, the phone): «Показати ще» pressed ---------------------------------------------------------
        log.write("\n# Part 3 (S1). On the phone: «Показати ще» down MAIN's «Списані» to its end, 25 times down "
                  "«Сплачені»; «+ ще 17» on «Інвентаризація»")
        phones = Phones(log)
        phones.do("new", phone="owner", tg=OWNER_TG, name="Власниця", version=None)
        her = Hand(phones, "owner")
        her.open()
        her.see(role("button", kw.MAIN_DOOR), timeout=60000)
        her.into_store(kw.MAIN_DOOR)
        her.see(title("Сьогодні"), timeout=60000)
        readings: list[tuple[str, float, bool]] = []

        def reading(name: str, go, *loc: list) -> bool:
            took, ok, calls = ready(her, go, *loc)
            readings.append((name, took, ok))
            log.write(f"\n«{name}»: {took:.1f} s, drawn {ok}; it asked {calls[:6]}")
            if not ok:
                log.write(f"\nWhat it shows:\n\n```\n{her.screen()[:1500]}\n```")
            return ok

        main_block = [css(".credits-block"), ["first"]]
        rows_of_main = [*main_block, css("[role=listitem] button")]
        more_of_main = [*main_block, role("button", "Показати ще")]
        shown_by = role("group", "Які борги показати")

        def pressed(status_name: str, presses: int | None) -> dict:
            """«Показати ще» under MAIN's block pressed `presses` times, or
            until it is gone; each press timed until its page's first row
            is drawn."""
            took: list[float] = []
            drawn = True
            while (presses is None or len(took) < presses) and kw.count(her, *more_of_main):
                want = PAGE * (len(took) + 1)
                t, ok, _ = ready(her, lambda: her.tap(*more_of_main), *rows_of_main, ["nth", want])
                took.append(t)
                if not ok:
                    drawn = False
                    log.write(f"\n«{status_name}», press {len(took)}: not drawn in {t:.1f} s:\n\n```\n"
                              f"{her.screen()[:1200]}\n```")
                    break
            rows = kw.count(her, *rows_of_main)
            got = {"presses": len(took), "rows": rows, "drawn": drawn, "slowest": max(took, default=0.0),
                   "last": took[-1] if took else 0.0, "first": took[0] if took else 0.0,
                   "more left": bool(kw.count(her, *more_of_main))}
            log.write(f"\n«{status_name}»: {len(took)} presses, {rows} rows in MAIN's block; the first press "
                      f"{got['first']:.1f} s, the last {got['last']:.1f} s, the slowest {got['slowest']:.1f} s; "
                      f"«Показати ще» still there: {got['more left']}")
            for k, t in enumerate(took, 1):
                if k in (1, 2, 5, 10, 25, 50) or k == len(took):
                    readings.append((f"{status_name}, press {k}", t, True))
            return got

        reading("Покупці («Ще»)", lambda: kw.more_row(her, "Покупці"), title("Покупці"))
        reading("Списані", lambda: her.tap(shown_by, role("button", "Списані")), *rows_of_main)
        written = pressed("Списані", None)
        reading("Сплачені", lambda: her.tap(shown_by, role("button", "Сплачені")), *rows_of_main)
        settled = pressed("Сплачені", SETTLED_PRESSES)
        her_errors = her.errors()

        her.tap(role("navigation", "Розділи"), role("button", "Сьогодні"))
        her.see(title("Сьогодні"), timeout=60000)
        reading("Інвентаризація («Ще»)", lambda: kw.more_row(her, "Інвентаризація"), title("Інвентаризація"))
        if kw.count(her, role("group", "Склад")):
            reading(f"Інвентаризація, «{SHARED}» chosen",
                    lambda: her.tap(role("group", "Склад"), role("button", SHARED)),
                    role("list", "Попередні інвентаризації"))
        history = role("list", "Попередні інвентаризації")
        folded = kw.count(her, history, role("listitem"))
        unfold = role("button", starts("+ ще "))
        unfold_words = her.phones.do("text", phone=her.phone, loc=[unfold]) if kw.count(her, unfold) else ""
        reading(f"Інвентаризація, «{unfold_words.strip()}» pressed", lambda: her.tap(unfold), history,
                role("listitem"), ["nth", 19])
        unfolded = kw.count(her, history, role("listitem"))
        log.write(f"\n«Попередні інвентаризації»: {folded} rows, «{unfold_words.strip()}»; pressed, {unfolded} rows; "
                  f"«+ ще» still there: {bool(kw.count(her, unfold))}")
        named_w, erased_w = groups[(main_code, "WRITTEN_OFF")]
        log.check(written["drawn"] and settled["drawn"]
                  and written["rows"] == named_w + erased_w and not written["more left"]
                  and settled["presses"] == SETTLED_PRESSES and settled["rows"] == PAGE * (SETTLED_PRESSES + 1)
                  and written["slowest"] < GIVES_UP and settled["slowest"] < GIVES_UP
                  and folded == 3 and unfold_words.strip() == "+ ще 17" and unfolded == 20,
                  f"S1 (the phone): «Списані» pressed to its end, {written['presses']} presses, {written['rows']} rows "
                  f"(the last press {written['last']:.1f} s, the slowest {written['slowest']:.1f} s), «Показати ще» "
                  f"gone; «Сплачені» pressed {settled['presses']} times, {settled['rows']} rows (the last press "
                  f"{settled['last']:.1f} s, the slowest {settled['slowest']:.1f} s); «Інвентаризація» {folded} rows "
                  f"and «{unfold_words.strip()}», pressed {unfolded}; console errors {her_errors}")

        # --- part 4 (S2): the app shown again with 26 pages of «Сплачені» read ------------------------------------
        log.write("\n# Part 4 (S2). The app shown again with 26 pages of «Сплачені» read")
        her.tap(role("navigation", "Розділи"), role("button", "Сьогодні"))
        her.see(title("Сьогодні"), timeout=60000)
        reading("Покупці («Ще»), again", lambda: kw.more_row(her, "Покупці"), title("Покупці"))
        reading("Сплачені, again", lambda: her.tap(shown_by, role("button", "Сплачені")), *rows_of_main)
        # Opened again within minutes, the list is the one read before, all
        # its pages read again (the second run, `rehearsal-second-run.md`,
        # pressed 25 more on top of them): topped up to 26 pages if fewer.
        restored = kw.count(her, *rows_of_main)
        log.write(f"\n«Сплачені» opened again shows {restored} rows in MAIN's block, as read before.")
        again = pressed("Сплачені, again", max(0, SETTLED_PRESSES - (restored // PAGE - 1)))
        before_rows = kw.count(her, *rows_of_main)
        log.write("\nA minute's wait, the owner's requests refilling (300 a minute, ADR-0020).")
        time.sleep(65)
        her.eval(js=lr.INFLIGHT)
        her.eval(js=URLS)
        her.calls()
        t = time.monotonic()
        state = her.eval(js=SHOWN_AGAIN)
        held_seen, kept_rows, asked, last_answer = False, before_rows, [], t
        while time.monotonic() - t < 120:
            new = her.calls()
            if new:
                asked += new
                last_answer = time.monotonic()
            if kw.count(her, *main_block, css("button.list-more[disabled]")):
                held_seen = True
            kept_rows = min(kept_rows, kw.count(her, *rows_of_main))
            if her.eval(js=lr.INFLIGHT) == 0 and time.monotonic() - last_answer >= 1.0 and time.monotonic() - t > 1.0:
                break
            time.sleep(0.05)
        read_again = last_answer - t
        urls = her.eval(js=URLS)
        main_pages = [u for u in urls if "/credits/customers?" in u and f"store_id={goods.main}" in u
                      and "status=SETTLED" in u]
        offsets = sorted(int(u.split("offset=")[1].split("&")[0]) for u in main_pages)
        after_rows = kw.count(her, *rows_of_main)
        log.write(f"\nShown again (visibilityState {state}): it asked {len(asked)} times, {len(main_pages)} of them "
                  f"MAIN's «Сплачені» pages (offsets {offsets[:3]} … {offsets[-2:]}); the last answered after "
                  f"{read_again:.1f} s; «Показати ще» held "
                  f"meanwhile: {held_seen}; the fewest rows seen meanwhile {kept_rows}, after {after_rows}.\n\n"
                  f"Its first asks: {asked[:8]}")
        readings.append(("Сплачені, 26 pages, the app shown again", read_again, True))
        errors = her.errors()
        server.sh("docker compose logs --since 30m api 2>&1 | grep -iE 'error|timeout|exception' | cut -c1-600 "
                  "| tail -8", title="The API's errors while the phone read", release=False, expect=None, tail=10)
        log.check(again["rows"] == PAGE * (SETTLED_PRESSES + 1)
                  and offsets == [PAGE * k for k in range(SETTLED_PRESSES + 1)]
                  and kept_rows == before_rows == after_rows and read_again < GIVES_UP,
                  f"S2: shown again with {SETTLED_PRESSES + 1} pages of «Сплачені» read, the phone read all "
                  f"{len(main_pages)} again in {read_again:.1f} s, the rows kept in place ({kept_rows} at the fewest, "
                  f"{after_rows} after), «Показати ще» held meanwhile: {held_seen}; console errors {errors}")
        log.write("\n## Figures\n\n| | |\n|---|---|\n"
                  f"| days, sales | {days}, {size['sale']} |\n| the database | {size['database'] / 2**30:.2f} GiB |\n"
                  + "".join(f"| «{n}» | {t_:.1f} s{'' if ok else ', not drawn'} |\n" for n, t_, ok in readings)
                  + "".join(f"| {s} through the API | {w['pages']} pages, {w['rows']} rows; the first "
                            f"{w['first']:.2f} s, the deepest {w['deepest']:.2f} s, the slowest {w['slowest']:.2f} s |\n"
                            for s, w in walked.items()))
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

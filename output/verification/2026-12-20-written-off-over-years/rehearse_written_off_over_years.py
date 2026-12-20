"""Written-off debts over five years, and the customers' pages before the
names are erased (the 2026-12-19 rehearsal of the owner's longer reads on
five years, «Not rehearsed»: ««Списані» over years: a written-off debt keeps
its customer 3 years. The rehearsal wrote none off»), the 2026-12-20 pick
«Two more rehearsals»:

W1. **«Списані» over years.** Each day two customers at each store buy on
    credit and the owner writes the rest off, with a reason. After the
    watcher's erasure: a debt written off more than 3 years before reads
    «Покупця стерто» and its reason is gone; one written off since keeps
    its customer and its reason (owner decision 2026-10-09; ADR-0015). The
    owner's «Покупці» › «Списані», a customer's card and one debt, each
    timed on the phone.
W2. **«Сплачені» and «Списані» before the erasure**: a server whose watcher
    stopped for years, every debt of five years still named. On 2026-12-19
    MAIN's «Сплачені» so failed after 14-19 s (`500`: asyncpg's 32 767
    arguments, fixed by PR #317), and the phone gave up at 20 s. Each
    page's debts then cost a few queries apiece (`credit/service.py`,
    `view`). Read now through the API and on the phone.

Run twice: at main, and with `--patch` at main with the fix that loads a
page's debts in a few queries (`fix/credits-page-few-queries`, not yet
committed), applied in a throwaway clone. The user's checkout is not
touched.

Each screen timed on the phone's page from the tap until it is drawn, as
the 2026-12-19 longer reads timed them. No budget is set for these in the
docs beyond the phone's own 20 s: the times are readings.

The years are made as the 2026-12-19 five years with more tables made them
(staging): one day through the API, copied for the 1 824 days before it.
The two written-off customers a store a day are this rehearsal's choice, an
upper bound, not the owner's figure.

One server, compose project `birka-kept-check`, `edge` and `data` internal,
Caddy on this Mac's loopback (58280/58643); test secrets.

Usage: rehearse_written_off_over_years.py <evidence dir> [--days N] [--patch <file>]   (Python 3.10+, httpx, node)
"""

from __future__ import annotations

import hashlib
import importlib.util
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The owner's longer reads on five years, 2026-12-19: its timing; through it
# the five years' day, evening and copying, the install and the pages.
lr = _load("longer_reads_five_years", HERE.parent / "2026-12-19-longer-reads-five-years/"
           "rehearse_longer_reads_five_years.py")
fym, obd, rcm, kr, kw = lr.fym, lr.obd, lr.rcm, lr.kr, lr.kw
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643
Log, Server, Phone, Phones, Hand = rcm.Log, rcm.Server, rcm.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG = rcm.REPO, rcm.DOCKER_BIN, rcm.OWNER_TG
running, kyiv_now = rcm.running, rcm.kyiv_now
role, starts, css = kr.role, kr.starts, kr.gbp.css
psql_rows, clock, title, ready, paced = obd.psql_rows, obd.clock, fym.title, lr.ready, obd.paced
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-written-off-over-years-1220"
for module in (lr, fym, obd, lr.ond, rcm, lr.ne, lr.ne.pages, kr.gbp, kw, kr, lr.ne.bs.asp.ksc, lr.ne.bs, lr.ne.bsp,
               lr.ne.bsm, lr.ne.bc.bos, lr.ne.bc, lr.ne.kn, lr.ne.rf, lr.ne.rs, lr.ne.rk):
    module.WORK = WORK
GIVES_UP = lr.GIVES_UP
WRITTEN_OFF = 2  # customers a store a day whose debt is written off
WHY = "Не відповідає на дзвінки"
MODEL, SIZE = "Марсель чорний", "50"


def patched(patch: Path, log: Log) -> str:
    """A throwaway clone of main with `patch` applied and committed there,
    installed from instead of the user's checkout; its commit."""
    clone = WORK / "patched"
    base = subprocess.run(["git", "-C", str(REPO), "rev-parse", "main"], capture_output=True, text=True,
                          check=True).stdout.strip()
    subprocess.run(["git", "clone", "-q", str(REPO), str(clone)], check=True)
    subprocess.run(["git", "-C", str(clone), "checkout", "-q", "--detach", base], check=True)
    subprocess.run(["git", "-C", str(clone), "apply", str(patch)], check=True)
    subprocess.run(["git", "-C", str(clone), "-c", "user.name=rehearsal", "-c", "user.email=rehearsal@localhost",
                    "commit", "-qam", f"rehearsal: {patch.name}"], check=True)
    commit = subprocess.run(["git", "-C", str(clone), "rev-parse", "--short", "HEAD"], capture_output=True,
                            text=True, check=True).stdout.strip()
    kr.install_at.__globals__["REPO"] = clone
    digest = hashlib.sha256(patch.read_bytes()).hexdigest()[:16]
    log.write(f"\nThe fix: `{patch.name}` (sha256 {digest}…) applied on main `{base[:7]}` in a throwaway clone and "
              f"committed there as `{commit}`; installed from it.")
    return commit


def write_offs(log: Log, owner: Phone, goods) -> int:
    """The day's written-off debts: at each store `WRITTEN_OFF` customers buy
    a coat on credit, pay 500 and the owner writes the rest off."""
    variant, size = goods.size(MODEL, SIZE)
    paced(owner, "POST", "/api/v1/inventory/receipts", {
        "store_id": goods.main, "location_id": goods.shared, "command_id": str(uuid.uuid4()),
        "lines": [{"product_variant_id": variant, "size_id": size, "quantity": 2 * WRITTEN_OFF,
                   "acquisition_type": "PURCHASE", "unit_cost": None}], "notes": None}, key=True, expect=201)
    made = 0
    for s, store in enumerate((goods.main, goods.second)):
        for j in range(WRITTEN_OFF):
            sale = paced(owner, "POST", "/api/v1/sales", {
                "store_id": store, "command_id": str(uuid.uuid4()), "payment_method": "CASH",
                "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": goods.shared,
                           "quantity": 1, "unit_price": obd.PRICE[MODEL]}],
                "credit": {"customer_name": f"Боржниця {s}{j}", "customer_phone": f"0675{s}{j:05d}",
                           "paid_now": "500.00"}}, key=True, expect=201)
            paced(owner, "POST", f"/api/v1/credits/{sale['credit']['credit_id']}/write-off",
                  {"command_id": str(uuid.uuid4()), "reason": WHY})
            made += 1
    log.write(f"\nThe day's write-offs through the API: {made} debts, {WRITTEN_OFF} customers a store, each paid 500 "
              f"of {obd.PRICE[MODEL]} and the rest written off: «{WHY}»")
    return made


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    days = int(sys.argv[sys.argv.index("--days") + 1]) if "--days" in sys.argv else 5 * 365
    patch = Path(sys.argv[sys.argv.index("--patch") + 1]).resolve() if "--patch" in sys.argv else None
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(rcm.OVERRIDE)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    srv = WORK / "server/srv/birka"
    log.write("# Rehearsal: written-off debts over five years, and the customers' pages before the names are erased"
              f"\n\nMain, `{commit}`{', with the fix applied' if patch else ''}; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{HTTP}/{HTTPS}; "
              f"`edge` and `data` internal; test secrets. Years: {days} days of two stores, {obd.PER_STORE} sales a "
              f"day each, the evening's work, and {WRITTEN_OFF} written-off customers a store a day (this "
              "rehearsal's choice). The phone: a headless Chromium page, a Pixel 7's screen in Kyiv's time.")
    if patch:
        commit = patched(patch, log)
    home = WORK / "server/home"
    home.mkdir(parents=True)
    server = Server(log, srv, override)
    server.shell["HOME"] = str(home)
    phones: Phones | None = None
    try:
        # --- part 1: one day through the API; the years (staging) ---------------------------------------------------
        log.write(f"\n# Part 1. Installed at `{commit}`; one day through the API, copied for the {days - 1} days "
                  "before it (staging)")
        kr.install_at(log, server, srv, owner_pc, commit)
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        supplier = goods.supplier(fym.SUPPLIER, "0671234569")
        fym.first_counts(log, server, owner, goods)
        t0 = clock(server, "The day starts (the database's clock)")
        made = obd.a_day(log, owner, goods)
        # Before the evening, so its closes count their cash.
        made["written off"] = write_offs(log, owner, goods)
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
        debts = psql_rows(server, "SELECT s.code, count(*) FILTER (WHERE c.status = 'SETTLED'), count(*) FILTER "
                                  "(WHERE c.status = 'WRITTEN_OFF'), count(DISTINCT c.phone_digits) FILTER (WHERE "
                                  "c.status = 'WRITTEN_OFF') FROM customer_credit c JOIN store s ON s.id = c.store_id "
                                  "GROUP BY s.code ORDER BY s.code;",
                          "The debts by store: paid, written off, written-off customers")
        log.write(f"\nThe debts by store (store, paid, written off, written-off customers): {debts}")
        log.check(size["sale"] == days * (2 * obd.PER_STORE + made["orders"] + 2 * WRITTEN_OFF)
                  and size["closes with a difference"] == 0
                  and all(int(w) == days * WRITTEN_OFF and int(c) == WRITTEN_OFF for _, _, w, c in debts),
                  f"{size['sale']} sales over {days} days, {days * WRITTEN_OFF} debts written off at each store by "
                  f"{WRITTEN_OFF} customers, {size['database'] / 2**30:.2f} GiB; copied in {grew / 60:.1f} min")

        settled_page = f"/api/v1/credits/customers?store_id={goods.main}&limit=20&offset=0&status=SETTLED"
        written_page = f"/api/v1/credits/customers?store_id={goods.main}&limit=20&offset=0&status=WRITTEN_OFF"
        api: dict[str, tuple[int, float, int]] = {}

        def through_api(label_: str, path: str) -> tuple[int, float, int]:
            t = time.monotonic()
            try:
                r = owner.call("GET", path)
            except Exception as error:  # noqa: BLE001
                # No answer within the client's 60 s: a reading, not a stop.
                got = (0, time.monotonic() - t, 0)
                log.write(f"\nThrough the API, {label_}: no answer in {got[1]:.2f} s: {error!r}"[:400])
                api[label_] = got
                return got
            got = (r.status_code, time.monotonic() - t, len(r.content))
            listed = (sum(len(c["credits"]) for c in r.json()["items"]) if r.status_code == 200 else 0)
            log.write(f"\nThrough the API, {label_}: {got[0]} in {got[1]:.2f} s, {got[2] / 2**20:.1f} MiB, "
                      f"{listed} debts" + ("" if got[0] < 500 else f": `{r.text[:300]}`"))
            api[label_] = got
            return got

        # --- part 2 (W2): before the erasure ----------------------------------------------------------------------------
        log.write("\n# Part 2 (W2). Before the erasure: every debt of the years still named")
        through_api("MAIN's «Сплачені», before the erasure", settled_page)
        through_api("MAIN's «Списані», before the erasure", written_page)
        server.sh("docker compose logs --since 5m api 2>&1 | grep -iE 'error|timeout|exception' | cut -c1-600 "
                  "| tail -8", title="The API's errors meanwhile", release=False, expect=None, tail=10)
        # The owner's requests refill at 300 a minute (ADR-0020).
        log.write("\nA minute's wait, the owner's requests refilling (300 a minute, ADR-0020).")
        time.sleep(65)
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
            log.write(f"\n«{name}»: {took:.1f} s, drawn {ok}; it asked {calls[:12]}")
            if not ok:
                log.write(f"\nWhat it shows:\n\n```\n{her.screen()[:1500]}\n```")
            return ok

        listed = css(".credits-block [role=listitem] button")
        shown_by = role("group", "Які борги показати")
        reading("Покупці («Ще»), before the erasure", lambda: kw.more_row(her, "Покупці"), title("Покупці"))
        reading("Сплачені, before the erasure", lambda: her.tap(shown_by, role("button", "Сплачені")), listed)
        reading("Списані, before the erasure", lambda: her.tap(shown_by, role("button", "Списані")), listed)
        before = [r for r in readings if r[0].startswith(("Сплачені", "Списані"))]
        log.check(len(before) == 2 and all(ok and took < GIVES_UP for _, took, ok in before)
                  and all(api[k][0] == 200 for k in api),
                  "W2: before the erasure «Сплачені» and «Списані» drawn on the phone within its 20 s, both pages "
                  "answered by the API: " + "; ".join(f"«{n}» {t:.1f} s" for n, t, _ in before) + "; API "
                  + "; ".join(f"{k}: {s} in {t:.2f} s" for k, (s, t, _) in api.items()))

        # --- part 3 (W1): the erasure; «Списані» over years --------------------------------------------------------
        log.write("\n# Part 3 (W1). The watcher started again (its erasure runs at once); «Списані» over years")
        server.sh("docker compose restart backup-watch", title="The watcher started again (its erasure runs at once)",
                  release=False)
        for _ in range(90):
            done = server.sh("docker compose logs --since 20m backup-watch 2>&1 | grep -c customers_erased || true",
                             title="The erasure, done?", release=False, tail=0).stdout.strip()
            if done and done != "0":
                break
            time.sleep(10)
        terms = psql_rows(server, (
            "SELECT s.code,\n"
            "  count(*) FILTER (WHERE c.customer_erased_at IS NOT NULL),\n"
            "  count(*) FILTER (WHERE c.customer_erased_at IS NULL),\n"
            "  coalesce(bool_and(c.closed_at <= now() - interval '3 years') FILTER (WHERE c.customer_erased_at IS NOT "
            "NULL), true),\n"
            "  coalesce(bool_and(c.closed_at > now() - interval '3 years' AND c.customer_name IS NOT NULL) FILTER "
            "(WHERE c.customer_erased_at IS NULL), true),\n"
            "  count(e.id) FILTER (WHERE c.customer_erased_at IS NOT NULL AND e.note IS NOT NULL),\n"
            "  count(e.id) FILTER (WHERE c.customer_erased_at IS NULL AND e.note = '" + WHY + "')\n"
            "FROM customer_credit c JOIN store s ON s.id = c.store_id\n"
            "LEFT JOIN credit_entry e ON e.credit_id = c.id AND e.kind = 'WRITE_OFF'\n"
            "WHERE c.status = 'WRITTEN_OFF' GROUP BY s.code ORDER BY s.code;"),
            "Written off, after the erasure: erased, named, erased all past 3 years, named all within, erased "
            "reasons left, named reasons kept")
        log.write(f"\nWritten off, after the erasure (store, erased, named, erased all past 3 years, named all within "
                  f"3 years, reasons left on erased, reasons kept on named): {terms}")
        paid = psql_rows(server, "SELECT s.code, count(*) FILTER (WHERE c.customer_erased_at IS NOT NULL), count(*) "
                                 "FILTER (WHERE c.customer_erased_at IS NULL) FROM customer_credit c JOIN store s ON "
                                 "s.id = c.store_id WHERE c.status = 'SETTLED' GROUP BY s.code ORDER BY s.code;",
                         "Paid, after the erasure: erased, named")
        log.write(f"\nPaid, after the erasure (store, erased, named): {paid}")
        through_api("MAIN's «Списані», after the erasure", written_page)
        through_api("MAIN's «Сплачені», after the erasure", settled_page)

        her.tap(role("navigation", "Розділи"), role("button", "Сьогодні"))
        her.see(title("Сьогодні"), timeout=60000)
        reading("Покупці («Ще»)", lambda: kw.more_row(her, "Покупці"), title("Покупці"))
        reading("Списані", lambda: her.tap(shown_by, role("button", "Списані")), listed)
        # A debt erased reads «Покупця стерто», a row of its own after the
        # customers still named (`_GROUP`).
        rows = kw.count(her, listed)
        page = kw.words(her)
        named = sorted({n[:2] for n in page.split("Боржниця ")[1:]})
        erased_rows = page.count("Покупця стерто")
        log.write(f"\n«Списані» shows {rows} rows: named «Боржниця» {named}; «Покупця стерто» {erased_rows} times")
        if named:
            reading("A written-off customer's card", lambda: her.tap(listed, ["first"]),
                    role("list", "Історія покупця"))
            reading("One of their debts", lambda: her.tap(role("button", starts("Відкрити борг: ")), ["first"]),
                    role("list", "Історія боргу"))
            why_shown = WHY in kw.words(her)
            log.write(f"\nThe debt's history shows its reason «{WHY}»: {why_shown}")
        else:
            why_shown = False
        errors = her.errors()
        server.sh("docker compose logs --since 10m api 2>&1 | grep -iE 'error|timeout|exception' | cut -c1-600 "
                  "| tail -8", title="The API's errors while the phone read", release=False, expect=None, tail=10)
        kept_years = 3 * 365
        after = [r for r in readings if not r[0].endswith("before the erasure")]
        log.check(len(terms) == 2
                  and all(int(e) > 0 and abs(int(n) - kept_years * WRITTEN_OFF) <= 2 * WRITTEN_OFF and old and new
                          and int(left) == 0 and int(kept) == int(n) for _, e, n, old, new, left, kept in terms)
                  and named == [f"{s}{j}" for s in range(2) for j in range(WRITTEN_OFF)] and why_shown
                  and all(ok and took < GIVES_UP for _, took, ok in after),
                  "W1: a debt written off more than 3 years before is erased with its reason; one written off since "
                  "keeps its customer and reason; «Списані» lists both stores' written-off customers by name, "
                  f"{erased_rows} erased debts after them; a card and a debt with its reason drawn within the phone's "
                  "20 s: "
                  + "; ".join(f"«{n}» {t:.1f} s" for n, t, _ in after) + f"; console errors {errors}")
        log.write("\n## Figures\n\n| | |\n|---|---|\n"
                  f"| days, sales | {days}, {size['sale']} |\n| the database | {size['database'] / 2**30:.2f} GiB |\n"
                  + "".join(f"| «{n}» | {t:.1f} s{'' if ok else ', not drawn'} |\n" for n, t, ok in readings)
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

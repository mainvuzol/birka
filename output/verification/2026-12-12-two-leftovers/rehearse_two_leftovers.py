"""Two leftovers of the runs earlier the same day, on one server at main's
code:

F. **«Завершити» after the app is opened again as a seller**
   (role-leftovers-rehearsal-2026-12-12-report.md, «Not rehearsed»). Ліна, a
   manager of SECOND, begins a stocktake of its own warehouse and counts both
   positions; the owner makes her a seller; she opens the app again. The page
   left open had still offered «Завершити», refused when pressed. Opened
   again, the app reads her rights: a stocktake is opened by whoever may read
   and correct the stock (`App.tsx`, `canStocktake`: `inventory:view` and
   `inventory:adjust`), and a seller may not correct it. What her «Ще» and
   her screens offer is read, not assumed.
I. **A supplier's invoice kept with something paid at once, across going
   back whole** (kept-invoices-rehearsal-2026-12-12-report.md, «Not
   rehearsed»: only nothing paid was run). The owner adds «Зоря» to MAIN
   before the night. After it, Олена, a manager of MAIN, records an invoice
   of 4 000 on «Зоря», 1 000 «Сплачено одразу», with no network. Going back
   whole keeps the supplier. It should be recorded once, with its 1 000:
   3 000 owed.

A supplier's kept operations are checked by their button alone (G11): back
on the network, the page sends nothing by itself until its «Перевірити
результат накладної» is pressed, as its words ask.

The server is installed at main, used through the API (the 2026-12-07
script's people), takes a night, and goes back whole to it by the server
runbook's block as printed. Nothing typed since the night is listed at its
`# here` lines.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_two_leftovers.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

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


# The invoices' pair of the same day, and through it the correction and
# expense pair, the 2026-12-12 collect pair and the 2026-12-10, 2026-12-07 and
# 2026-12-05 kept-work scripts: the project, ports, phones, the night, going
# back, the invoice as a kind. The stocktake's steps are the role leftovers'
# of that afternoon, copied here so one chain of scripts is loaded.
ki = _load("kept_invoices", HERE.parent / "2026-12-12-kept-invoices/rehearse_kept_invoices.py")
kce, kcp, ksc, kr, kw, pages = ki.kce, ki.kcp, ki.ksc, ki.kr, ki.kw, ki.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
assert kr.HEADINGS["invoice"] == "Накладну ще не підтверджено" and "invoice" in kr.BUTTON_ALONE
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, OLENA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.OLENA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, state, running = kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-two-leftovers-1212d"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = kcp.WORK = kce.WORK = ki.WORK = WORK
NIGHT = ksc.NIGHT
LINA_TG = 700_000_405   # the second store's manager of the 2026-12-03 rehearsals
CHILD, MARCEL, HELD = "Власний склад другого магазину", "Марсель чорний чорний", "Зоря"


def people(server: Server, args: str, title: str) -> None:
    server.sh(f"docker compose run --rm --no-deps api python -m scripts.people {args} --approved-by {OWNER_TG}",
              title=title)


def stock(server: Server, title: str) -> str:
    return server.psql("SELECT sz.code || ':' || sum(b.quantity) FROM inventory b "
                       "JOIN size sz ON sz.id = b.size_id JOIN stock_location l ON l.id = b.location_id "
                       "WHERE l.code = 'BOOTSTRAP-CHILD' GROUP BY sz.code ORDER BY sz.code;", title=title).replace("\n", " ")


def open_stocktakes(server: Server) -> int:
    return int(server.psql("SELECT count(*) FROM stocktake WHERE finished_at IS NULL;", title="Stocktakes still open"))


def counted(server: Server) -> int:
    return int(server.psql("SELECT count(*) FROM stocktake_count;", title="The stocktake's counts on the server"))


def invoice_paid(hand: Hand, supplier: str, amount: str, paid: str, note: str) -> None:
    """The invoices' pair's steps, with «Сплачено одразу, грн» typed:
    «Гроші» › «Ви винні постачальникам» › «Накладні магазину …», «Записати
    накладну», the supplier, the sum, the part paid, the note; «Записати
    накладну» pressed with no network."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("article", "Ви винні постачальникам"), role("button", starts("Накладні магазину")))
    hand.see(role("heading", "Накладні"))
    hand.tap(css(".screen-title"), role("button", "Записати накладну"))
    hand.see(role("heading", "Нова накладна"))
    hand.tap(role("button", starts("Постачальник ")))
    picking = role("dialog", "Постачальник")
    hand.settled(picking)
    hand.type_in(supplier, picking, role("searchbox", "Пошук постачальника"))
    hand.tap(picking, css(".supplier-row"), ["filter", {"hasText": supplier}])
    hand.type_in(amount, label("Сума за накладною, грн"))
    hand.type_in(paid, label("Сплачено одразу, грн"))
    hand.type_in(note, label(starts("Примітка")))
    hand.offline(on=True)
    hand.tap(css(".order-dock"), role("button", "Записати накладну"))


def invoices(server: Server, title: str) -> list[str]:
    """Each invoice: supplier, sum, status, what its entries took off."""
    return [r for r in server.psql(
        "SELECT s.name || ' ' || i.amount || ' ' || i.status || ' paid ' || coalesce(sum(e.amount), 0) "
        "|| ' entries ' || count(e.id) FROM supplier_invoice i JOIN supplier s ON s.id = i.supplier_id "
        "LEFT JOIN supplier_invoice_entry e ON e.invoice_id = i.id GROUP BY s.name, i.id ORDER BY s.name;",
        title=title).splitlines() if r]


def more_rows(hand: Hand) -> list[str]:
    """«Ще»'s rows, as buttons, each by its name."""
    hand.tap(role("navigation", "Розділи"), role("button", "Ще"))
    hand.see(role("heading", "Ще"))
    time.sleep(2)
    return hand.phones.do("eval", phone=hand.phone, js=(
        "[...document.querySelectorAll('main button')].map(b => (b.getAttribute('aria-label') "
        "?? b.textContent).trim().replace(/\\s+/g, ' ')).filter(Boolean)"))


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected_dir = owner_pc / "birka-backups"
    collected_dir.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(kr.OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: «Завершити» after the app is opened again as a seller, and an invoice kept with "
              f"something paid at once across going back whole\n\nOne server at main, `{new}`; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/"
              f"{HTTPS}; test secrets, the tests' fake bot token; no way out of the compose network but Caddy's "
              f"loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a "
              "Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's goods; «Зоря» -----------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; SECOND's goods in its own warehouse; the owner adds "
                  f"«{HELD}» to MAIN")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        people(server, f"grant --telegram-user-id {LINA_TG} --store SECOND --role MANAGER --name \"Ліна\"",
               "Install step 7 again: Ліна, a manager of SECOND")
        owner, lina_api = Phone(OWNER_TG, "Власниця"), Phone(LINA_TG, "Ліна")
        stores = {s["code"]: s["id"] for s in owner.get("/api/v1/me")["stores"]}
        main_id, second_id = stores["MAIN"], stores["SECOND"]
        child = server.psql("SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';",
                            title="The second store's own warehouse")
        marcel = lina_api.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m, sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        got = lina_api.call("POST", "/api/v1/inventory/receipts", {
            "store_id": second_id, "location_id": child, "command_id": str(uuid.uuid4()), "notes": None,
            "lines": [{"product_variant_id": m, "size_id": sizes[s], "quantity": n, "acquisition_type": "PURCHASE",
                       "unit_cost": None} for s, n in (("50", 3), ("52", 2))]}, key=True)
        owner.ok("POST", "/api/v1/suppliers", {"store_id": main_id, "name": HELD, "phone": "0671234569"}, expect=201)
        at_first = stock(server, "SECOND's own warehouse")
        log.check(got.status_code == 201 and at_first == "50:3 52:2",
                  f"Ліна makes Марсель in SECOND and takes three of 50 and two of 52 into «{CHILD}»: {at_first}; "
                  f"the owner adds «{HELD}» to MAIN")
        phones = Phones(log)
        for key, tg, name in (("lina", LINA_TG, "Ліна"), ("olena", OLENA_TG, "Олена")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        lina, olena = hands["lina"], hands["olena"]

        # --- case F: counted as a manager; opened again as a seller ------------------------
        log.write("\n# Case F. Ліна begins a stocktake of SECOND's own warehouse and counts both positions; the "
                  "owner makes her a seller; she opens the app again")
        kw.opened(lina)
        rows_before = more_rows(lina)
        log.write(f"\nЛіна's «Ще» as a manager: {rows_before}")
        lina.tap(role("button", starts("Інвентаризація")))
        lina.see(role("heading", "Інвентаризація"))
        # The warehouses are read as the screen opens (the role leftovers'
        # steps).
        for _ in range(20):
            if kw.count(lina, role("group", "Склад")) or kw.count(lina, css(".stocktaking-place")):
                break
            time.sleep(0.5)
        if kw.count(lina, role("group", "Склад")):
            lina.tap(role("group", "Склад"), role("button", CHILD))
        lina.tap(role("button", "Почати інвентаризацію"))
        start = kw.sheet(lina, starts("Почати інвентаризацію складу"))
        lina.tap(start, role("button", "Почати"))
        begun = lina.see(role("heading", starts("Інвентаризація · «")))
        kw.count_at(lina, MARCEL, "50", 3)
        kw.pause()
        # The sheet counts on to the next position by itself (the role
        # leftovers' first run).
        on = kw.sheet(lina, None)
        lina.see(on, text(starts("52")), timeout=8000)
        lina.tap(on, role("button", "2"))
        lina.tap(on, role("button", "Записати · 2 шт."))
        kw.pause()
        time.sleep(2)
        log.check(begun and counted(server) == 2 and open_stocktakes(server) == 1,
                  f"{kyiv_now():%H:%M:%S} the stocktake begun on her page; both positions counted and recorded; "
                  f"«Інвентаризація» was in her «Ще»")
        people(server, f"grant --telegram-user-id {LINA_TG} --store SECOND --role SELLER",
               "The owner's word: Ліна a seller of SECOND (a grant takes the old role away)")
        lina.calls()
        kw.opened(lina)
        time.sleep(3)
        opened_on = kw.words(lina)
        log.write(f"\nЛіна's app opened again: `{opened_on[:700]}`; sent {kw.posts(lina.calls())}")
        rows_after = more_rows(lina)
        log.write(f"\nЛіна's «Ще» as a seller: {rows_after}\n\nThe screen: `{kw.words(lina)[:700]}`")
        finish_anywhere = kw.count(lina, role("button", "Завершити"))
        log.check(not any(r.startswith("Інвентаризація") for r in rows_after) and finish_anywhere == 0
                  and "Завершити" not in opened_on,
                  "opened again as a seller, her «Ще» has no «Інвентаризація», and nothing on her screens offers "
                  "«Завершити»")
        log.check(open_stocktakes(server) == 1 and stock(server, "SECOND's own warehouse now") == at_first,
                  "the stocktake stays open on the server, its counts kept; the stock as it was")

        # --- the night -------------------------------------------------------------------
        log.write("\n# Part 2. A night")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        at_night = state(server, "What the night holds")
        pulled = collect(log, srv, server.infra / "backups", collected_dir, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected_dir)
                  and invoices(server, "The night's invoices") == [],
                  f"the owner's computer holds {night}: «{HELD}», no invoice")

        # --- case I: kept with 1 000 paid at once -------------------------------------------
        log.write(f"\n# Case I. After the night, Олена records an invoice of 4 000 on «{HELD}», 1 000 paid at once, "
                  "with no network; going back whole")
        kw.opened(olena)
        invoice_paid(olena, HELD, "4000", "1000", "накладна № 44")
        log.check(kr.keeping(olena, "invoice") and kr.shown_kept(olena, "invoice")
                  and invoices(server, "The invoices now") == [],
                  f"{kyiv_now():%H:%M:%S} kept: «Накладну ще не підтверджено» on Олена's page, {kr.keeps(olena)}; the "
                  "server holds no invoice")
        log.write(f"\nОлена's page: `{kw.words(olena)[:700]}`")
        shutil.copy(ksc.open_night(log, owner_pc, collected_dir, night), server.infra / "backups/birka.dump")
        server.sh(ksc.going_back_whole(srv, new), title="Going back whole, the block (nothing listed at its `# here` "
                                                        "lines)", timeout=2400, tail=12)
        log.check(running(server)[0] == new and state(server, "What the server holds restored") == at_night
                  and invoices(server, "Restored: invoices") == [],
                  f"the API runs `{new}`; the night's state: «{HELD}», no invoice")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")
        sent, told, kept_now = kr.back_on(olena, "Олена", "invoice", log)
        words_i = kw.words(olena)
        recorded = invoices(server, "The invoices after Олена's page")
        log.write(f"\nОлена's page: `{words_i[:900]}`\n\nThe invoices: {recorded}")
        log.check(sum(1 for c in sent if c.startswith("POST /api/v1/supplier-invoices ")) == 1
                  and recorded == [f"{HELD} 4000.00 OPEN paid 1000.00 entries 1"] and not kept_now
                  and "Накладну записано один раз" in words_i,
                  f"her invoice sent once, at her press, and recorded once: 4 000 on «{HELD}», its 1 000 paid at once "
                  "with it, 3 000 owed; «Накладну записано один раз»; her phone keeps nothing")
        log.write(f"\nThe pages' console errors: {({k: h.errors() for k, h in hands.items()})}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        if phones:
            try:
                phones.quit()
            except Exception:  # noqa: BLE001
                pass
        try:
            server.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None)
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

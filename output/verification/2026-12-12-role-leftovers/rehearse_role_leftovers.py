"""What the run of a role changed under kept work left the same day
(role-changed-mid-work-rehearsal-2026-12-12-report.md, «Not rehearsed»), on
phones, at main's code:

F. **«Завершити» pressed by a seller on the stocktake page left open.** Ліна,
   a manager of SECOND, begins a stocktake of SECOND's own warehouse and
   counts both its positions, on the network. The owner makes her a seller
   of SECOND (`scripts.people grant … --role SELLER`). Her page, left open,
   still offers «Завершити», a manager's step (the morning's run saw it).
   She presses it and «Так, завершити». The server should refuse it for the
   right lost, and the stocktake stay open, the stock as it was.
D. **A delivery kept while its person is taken out.** Марко, a seller of
   both stores, records two Марсель 48 into SECOND's own warehouse with no
   network: kept. The owner takes him out of SECOND (`scripts.people
   remove … --store SECOND`). As his order step did on 2026-12-04 and that
   morning, his phone should wait in SECOND — the delivery kept, nothing
   recorded — and SECOND no longer open for him while MAIN does. The owner
   gives SECOND back; reopened there, it should be recorded once.

One server at main, used through the API for the goods (as the phones send
them). Compose project `birka-kept-check`, Caddy on this Mac's loopback
(58280/58643), the phones' server on 58992. The phones are headless
Chromium pages, a Pixel 7's screen in Kyiv's time, each with its own
storage, opened without a Telegram version. Test secrets are made for the
run and kept out of the log. This project's images are removed at the end;
the build cache stays.

Usage: rehearse_role_leftovers.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The morning's role-changed run, and through it the archived store's pages
# and the 2026-12-07 kept-work script: the project, install, people, phones,
# the stocktake's steps and its kind, the people's commands.
rcm = _load("role_changed_mid_work", HERE.parent / "2026-12-12-role-changed-mid-work/rehearse_role_changed_mid_work.py")
asp, kr, kw, pages = rcm.asp, rcm.kr, rcm.kw, rcm.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, MARKO_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.MARKO_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-role-leftovers-1212c"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = asp.ksc.WORK = rcm.WORK = WORK
LINA_TG, SECOND, SECOND_DOOR, CHILD, MARCEL = rcm.LINA_TG, rcm.SECOND, rcm.SECOND_DOOR, rcm.CHILD, rcm.MARCEL
people, counted = rcm.people, rcm.counted


def stock(server: Server, title: str) -> str:
    return server.psql("SELECT sz.code || ':' || sum(b.quantity) FROM inventory b "
                       "JOIN size sz ON sz.id = b.size_id JOIN stock_location l ON l.id = b.location_id "
                       "WHERE l.code = 'BOOTSTRAP-CHILD' GROUP BY sz.code ORDER BY sz.code;", title=title).replace("\n", " ")


def open_stocktakes(server: Server) -> int:
    return int(server.psql("SELECT count(*) FROM stocktake WHERE finished_at IS NULL;", title="Stocktakes still open"))


def receipts(server: Server) -> int:
    return int(server.psql("SELECT count(*) FROM goods_receipt;", title="Deliveries on the server"))


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(kr.OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: «Завершити» pressed by a seller on a stocktake left open, and a delivery kept while its "
              f"person is taken out of SECOND\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} "
              f"Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' "
              "fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium "
              f"pages (`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with "
              "its own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's goods ------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; SECOND's goods in its own warehouse")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        people(server, f"grant --telegram-user-id {LINA_TG} --store SECOND --role MANAGER --name \"Ліна\"",
               "Install step 7 again: Ліна, a manager of SECOND")
        owner, lina_api = Phone(OWNER_TG, "Власниця"), Phone(LINA_TG, "Ліна")
        stores = {s["code"]: s["id"] for s in owner.get("/api/v1/me")["stores"]}
        second_id = stores["SECOND"]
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
        at_first = stock(server, "SECOND's own warehouse")
        log.check(got.status_code == 201 and at_first == "50:3 52:2",
                  f"Ліна makes Марсель in SECOND and takes three of 50 and two of 52 into «{CHILD}»: {at_first}")
        phones = Phones(log)
        for key, tg, name in (("lina", LINA_TG, "Ліна"), ("marko", MARKO_TG, "Марко")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        lina, marko = hands["lina"], hands["marko"]

        # --- case F: Ліна's stocktake counted; she is made a seller; «Завершити» ------
        log.write("\n# Case F. Ліна begins a stocktake of SECOND's own warehouse and counts both positions; the "
                  "owner makes her a seller; she presses «Завершити» on the page left open")
        kw.opened(lina)
        kw.more_row(lina, "Інвентаризація")
        lina.see(role("heading", "Інвентаризація"))
        # The warehouses are read as the screen opens (the morning's second
        # run looked before they were read).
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
        # The sheet counts on to the next position by itself (Stocktake.tsx,
        # `count`): 52 is counted in it (the first run tapped its cell under
        # the sheet; first-run.md).
        on = kw.sheet(lina, None)
        lina.see(on, text(starts("52")), timeout=8000)
        lina.tap(on, role("button", "2"))
        lina.tap(on, role("button", "Записати · 2 шт."))
        kw.pause()
        time.sleep(2)
        log.check(begun and counted(server) == 2 and open_stocktakes(server) == 1,
                  f"{kyiv_now():%H:%M:%S} the stocktake begun on her page; both positions counted and recorded: "
                  "Марсель 50, 3 of 3; 52, 2 of 2")
        people(server, f"grant --telegram-user-id {LINA_TG} --store SECOND --role SELLER",
               "The owner's word: Ліна a seller of SECOND (a grant takes the old role away)")
        offered = kw.count(lina, role("button", "Завершити"))
        log.write(f"\nЛіна's page, left open: `{kw.words(lina)[:700]}`")
        lina.calls()
        lina.tap(role("button", "Завершити"))
        ask = kw.sheet(lina, starts("Завершити інвентаризацію складу"))
        asked = asp.body(lina, ask)
        lina.tap(ask, role("button", "Так, завершити"))
        lina.see(role("alert"), timeout=10000)
        time.sleep(2)
        sent = kw.posts(lina.calls())
        words_f = kw.words(lina)
        after_f = stock(server, "SECOND's own warehouse after her press")
        log.write(f"\nThe sheet: `{asked[:500]}`\n\nHer press sent {sent}; it says {kw.said(lina)[:6]}\n\nHer page: "
                  f"`{words_f[:900]}`")
        log.check(offered == 1 and any(c.startswith("POST /api/v1/stocktakes/") and c.endswith(" 403") for c in sent)
                  and open_stocktakes(server) == 1 and after_f == at_first,
                  f"«Завершити» still offered to her as a seller; pressed and confirmed, it is refused (403): the "
                  f"stocktake stays open, the stock as it was ({after_f}); sent {sent}")
        # The lost right's own words are written for a kept count
        # (inventory/Stocktake.tsx, `countErrorText`); what a refused finish
        # says is read here, not assumed.
        alerts = [a for a in kw.said(lina) if a.startswith("- alert") and len(a) > len("- alert:")]
        log.check(bool(alerts) and kw.count(lina, role("heading", starts("Інвентаризація · «"))),
                  f"her page says it was not done and stays on the stocktake: {alerts}")

        # --- case D: Марко's delivery kept; he is taken out of SECOND -----------------
        log.write("\n# Case D. Марко records two Марсель 48 into SECOND's own warehouse with no network; the owner "
                  "takes him out of SECOND")
        kw.opened(marko, SECOND_DOOR)
        kr.receive(marko, "Марсель", MARCEL, "48", 2, warehouse=CHILD, offline=True)
        log.check(kr.keeping(marko, "receipt") and kr.shown_kept(marko, "receipt") and receipts(server) == 1,
                  f"{kyiv_now():%H:%M:%S} kept: «Приймання ще не підтверджено», {kr.keeps(marko)}; the server holds "
                  "Ліна's delivery alone")
        people(server, f"remove --telegram-user-id {MARKO_TG} --store SECOND",
               "The owner's word: Марко out of SECOND (he stays a seller of MAIN)")
        marko.calls()
        marko.offline(on=False)
        time.sleep(20)
        calls = kw.posts(marko.calls())
        words_d = kw.words(marko)
        log.write(f"\nМарко's page left open, back on the network: sent {calls}; it says {kw.said(marko)[:6]}; keeps "
                  f"{kr.keeps(marko)}\n\nHis page: `{words_d[:700]}`")
        log.check(any(c.startswith("POST /api/v1/inventory/receipts") and c.endswith(" 403") for c in calls)
                  and receipts(server) == 1 and kr.keeping(marko, "receipt")
                  and "Немає доступу до цієї операції або складу" in words_d,
                  "his phone waits: refused (403), «Немає доступу до цієї операції або складу…», the delivery still "
                  "kept; the server records nothing")
        marko.open()
        time.sleep(2)
        door = kw.words(marko)
        offered_second = bool(kw.count(marko, role("button", starts(SECOND))))
        log.write(f"\nHis app opened again: `{door[:500]}`")
        in_main = marko.see(role("navigation", "Розділи"), timeout=10000)
        log.check(not offered_second and in_main and "Магазин на Ринку" in kw.words(marko),
                  "SECOND no longer opens for him: not offered as the app opens; MAIN does")
        people(server, f"grant --telegram-user-id {MARKO_TG} --store SECOND --role SELLER",
               "The owner's word: SECOND given back to Марко")
        marko.calls()
        kw.opened(marko, SECOND_DOOR)
        sent_back: list[str] = []
        for _ in range(40):
            sent_back += marko.calls()
            if any(c.startswith("POST /api/v1/inventory/receipts") for c in sent_back):
                break
            time.sleep(1)
        time.sleep(3)
        words_back = kw.words(marko)
        after_d = stock(server, "SECOND's own warehouse after")
        log.write(f"\nReopened in SECOND: sent {kw.posts(sent_back)}; it says `{words_back[:700]}`")
        log.check(sum(1 for c in sent_back if c.startswith("POST /api/v1/inventory/receipts")) == 1
                  and receipts(server) == 2 and after_d == "48:2 50:3 52:2" and not kr.keeping(marko, "receipt")
                  and "Приймання записано один раз" in words_back,
                  f"given back and reopened there: «Приймання записано один раз»; two Марсель 48 in «{CHILD}» "
                  f"({after_d}); his phone keeps nothing")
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

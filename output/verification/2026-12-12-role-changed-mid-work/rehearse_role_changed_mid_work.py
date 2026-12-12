"""A person's place in SECOND changed while their phone keeps an operation
there: the pair the run of 2026-12-04 left (second-store-deeper-rehearsal-
2026-12-04-report.md, «Not rehearsed»), on phones, at main's code. What the
phone should do is the owner's rule of 2026-12-01 (owner pack, section 2б):

R. **A manager made a seller while her count waits.** Ліна, a manager of
   SECOND, begins a stocktake of SECOND's own warehouse and counts one
   position with no network: kept. A stocktake's count is a manager's right
   (`inventory:adjust`). The owner makes her a seller of SECOND
   (`scripts.people grant … --role SELLER`). Back on the network, Бірка
   should say the count is not recorded, in the words for a right lost, and
   her phone should work again: nothing kept, the till open to her.
S. **A seller taken out of SECOND while an order step waits.** Марко, a
   seller of both stores, presses «Відправлено» on SECOND's order with no
   network: kept. The owner takes him out of SECOND (`scripts.people
   remove … --store SECOND`). His phone should wait in SECOND — the order
   step kept, nothing recorded — and SECOND should no longer open for him,
   while MAIN does.

One server at main, used through the API for the goods (as the phones send
them) and the stocktake's start through Ліна's page. Compose project
`birka-kept-check`, Caddy on this Mac's loopback (58280/58643), the phones'
server on 58992. The phones are headless Chromium pages, a Pixel 7's screen
in Kyiv's time, each with its own storage, opened without a Telegram version.
Test secrets are made for the run and kept out of the log. This project's
images are removed at the end; the build cache stays.

Usage: rehearse_role_changed_mid_work.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The 2026-12-12 archived store's pages, and through it the 2026-12-07
# kept-work script: the project (`birka-kept-check`), install, people and
# phones; Ліна, SECOND's manager.
asp = _load("archived_store_pages", HERE.parent / "2026-12-12-archived-store-pages/rehearse_archived_store_pages.py")
kr, kw, pages = asp.kr, asp.kw, asp.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone = kr.Log, kr.Server, kr.Phone
REPO, DOCKER_BIN, OWNER_TG, MARKO_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.MARKO_TG
Phones, Hand, role, label, text, css, starts = kr.Phones, kr.Hand, kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-role-changed-mid-work-1212"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = asp.ksc.WORK = WORK
LINA_TG, SECOND = asp.LINA_TG, asp.SECOND
SECOND_DOOR, MAIN_DOOR, CHILD = kw.SECOND_DOOR, kw.MAIN_DOOR, kr.CHILD
MARCEL = "Марсель чорний чорний"
body = asp.body

# A stocktake's count as a kind of the 2026-12-07 script (inventory/
# Stocktake.tsx, App.tsx: «Підрахунок ще не підтверджено»).
kr.HEADINGS["stocktake"] = "Підрахунок ще не підтверджено"
kr.CHECKS["stocktake"] = "Перевірити підрахунок"
kr.JOURNALS["stocktake"] = "stocktake-count-pending"
kr.PATHS["stocktake"] = "POST /api/v1/stocktakes/"


def people(server: Server, args: str, title: str) -> None:
    server.sh(f"docker compose run --rm --no-deps api python -m scripts.people {args} --approved-by {OWNER_TG}",
              title=title)


def status_of(server: Server, order: str) -> str:
    """Read in the database: SECOND's order is from its own warehouse, private
    to SECOND, so the network's owner does not read it (2026-12-03; the first
    run stopped on it, first-run.md)."""
    return server.psql(f"SELECT status FROM customer_order WHERE id = '{order}';", title="The order's status")


def counted(server: Server) -> int:
    return int(server.psql("SELECT count(*) FROM stocktake_count;", title="The stocktake's counts on the server"))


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
    log.write(f"# Rehearsal: a person's place in SECOND changed while their phone keeps an operation there\n\n"
              f"One server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way "
              "out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, "
              f"on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, "
              "opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's goods and order ------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; SECOND's goods in its own warehouse, and an order")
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
        order = lina_api.ok("POST", "/api/v1/orders", {
            "store_id": second_id, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": m, "size_id": sizes["52"], "source_location_id": child,
                       "quantity": 1, "unit_price": "2600.00"}],
            "destination": "UKRAINE", "carrier": "NOVA_POSHTA"}, key=True, expect=201)["id"]
        status = status_of(server, order)
        log.check(got.status_code == 201 and status == "READY_TO_DISPATCH",
                  f"Ліна makes Марсель in SECOND and takes three of 50 and two of 52 into «{CHILD}»; an order of "
                  f"SECOND from it, one Марсель 52, 2 600, by «Нова пошта»: {status}")

        phones = Phones(log)
        for key, tg, name in (("lina", LINA_TG, "Ліна"), ("marko", MARKO_TG, "Марко")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        lina, marko = hands["lina"], hands["marko"]

        # --- case R: Ліна's count kept; she is made a seller -------------------------
        log.write("\n# Case R. Ліна begins a stocktake of SECOND's own warehouse and counts Марсель 50 with no "
                  "network; the owner makes her a seller of SECOND")
        kw.opened(lina)
        kw.more_row(lina, "Інвентаризація")
        lina.see(role("heading", "Інвентаризація"))
        # The warehouses are read as the screen opens: two here, none chosen
        # (the second run looked before they were read; second-run.md).
        for _ in range(20):
            if kw.count(lina, role("group", "Склад")) or kw.count(lina, css(".stocktaking-place")):
                break
            time.sleep(0.5)
        if kw.count(lina, role("group", "Склад")):
            lina.tap(role("group", "Склад"), role("button", CHILD))
        if not lina.see(role("button", "Почати інвентаризацію"), timeout=10000):
            log.write(f"\nЛіна's «Інвентаризація»: `{kw.words(lina)[:700]}`")
        lina.tap(role("button", "Почати інвентаризацію"))
        start = kw.sheet(lina, starts("Почати інвентаризацію складу"))
        lina.tap(start, role("button", "Почати"))
        begun = lina.see(role("heading", starts("Інвентаризація · «")))
        kw.count_at(lina, MARCEL, "50", 2, offline=True)
        log.check(begun and kr.keeping(lina, "stocktake") and kr.shown_kept(lina, "stocktake")
                  and counted(server) == 0,
                  f"{kyiv_now():%H:%M:%S} the stocktake begun on her page; her count of Марсель 50 (2 of 3) kept: "
                  f"«Підрахунок ще не підтверджено», {kr.keeps(lina)}; the server holds no count")
        people(server, f"grant --telegram-user-id {LINA_TG} --store SECOND --role SELLER",
               "The owner's word: Ліна a seller of SECOND (a grant takes the old role away)")
        sent, told, kept_now = kr.back_on(lina, "Ліна", "stocktake", log)
        words_r = kw.words(lina)
        log.write(f"\nЛіна's page: `{words_r[:700]}`")
        log.check(sum(1 for c in sent if c.startswith("POST /api/v1/stocktakes/") and "/counts" in c) == 1
                  and counted(server) == 0 and not kept_now
                  and "Підрахунок не записано" in words_r and "немає права" in words_r,
                  "her count sent once and refused: nothing recorded; her phone says «Підрахунок не записано: …» in "
                  "the words for a right lost, and keeps nothing")
        kw.pause()
        # The stocktake's screen has no «Розділи», only its way back (the
        # third run looked for them there; third-run.md).
        for _ in range(3):
            if kw.count(lina, role("navigation", "Розділи")):
                break
            lina.tap(role("button", starts("Назад до")), ["first"])
            kw.pause()
        lina.till()
        sells = lina.see(role("group", "Продаж, повернення або внесок"), timeout=10000)
        log.check(sells, "her phone works again: the till opens to her, a seller of SECOND")

        # --- case S: Марко's order step kept; he is taken out of SECOND --------------
        log.write("\n# Case S. Марко presses «Відправлено» on SECOND's order with no network; the owner takes him "
                  "out of SECOND")
        kw.opened(marko, SECOND_DOOR)
        kr.dispatch(marko, "Марсель", offline=True)
        log.check(kr.keeping(marko, "dispatch") and kr.shown_kept(marko, "dispatch"),
                  f"{kyiv_now():%H:%M:%S} kept: «Операцію «Відправлено» ще не підтверджено», {kr.keeps(marko)}")
        people(server, f"remove --telegram-user-id {MARKO_TG} --store SECOND",
               "The owner's word: Марко out of SECOND (he stays a seller of MAIN)")
        marko.calls()
        marko.offline(on=False)
        time.sleep(20)
        calls = kw.posts(marko.calls())
        words_s = kw.words(marko)
        status = status_of(server, order)
        still = kr.keeps(marko)
        log.write(f"\nМарко's page left open, back on the network: sent {calls}; it says {kw.said(marko)[:6]}; keeps "
                  f"{still}\n\nHis page: `{words_s[:700]}`\n\nThe order, as the server has it: {status}")
        log.check(status == "READY_TO_DISPATCH" and kr.keeping(marko, "dispatch"),
                  "his phone waits: «Відправлено» still kept on it; the server records nothing, the order ready to "
                  "dispatch")
        marko.open()
        time.sleep(2)
        door = kw.words(marko)
        offered_second = bool(kw.count(marko, role("button", starts(SECOND))))
        log.write(f"\nHis app opened again: `{door[:500]}`")
        if kw.count(marko, role("button", starts("Магазин на Ринку"))):
            marko.tap(role("button", starts("Магазин на Ринку")))
        in_main = marko.see(role("navigation", "Розділи"), timeout=10000)
        main_words = kw.words(marko)
        log.write(f"\nIn MAIN: `{main_words[:500]}`")
        log.check(not offered_second and in_main and "Магазин на Ринку" in main_words,
                  "SECOND no longer opens for him: not offered as the app opens; MAIN does")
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

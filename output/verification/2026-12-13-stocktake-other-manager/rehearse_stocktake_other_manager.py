"""A stocktake of SECOND's own warehouse begun by Ліна as its manager, left
open when the owner makes her a seller, then continued and finished by
another manager of SECOND. The item two runs of 2026-12-12 left
(two-leftovers-rehearsal-2026-12-12-report.md and
two-more-leftovers-rehearsal-2026-12-12-report.md, «Not rehearsed»: the
open stocktake finished by another manager of SECOND; the owner did it on
2026-12-04), on one server at main's code.

The rules (ADR-0022; `stocktake/service.py`): a stocktake is started by
whoever may correct the warehouse's stock (`inventory:adjust`); one is open
per warehouse, and whoever starts another while it is open joins it; it is
counted one position at a time, a count that differs applied at once; it is
finished by whoever may count, its sums frozen:

1. Through the API, Ліна, a manager of SECOND, makes «Марсель чорний» and
   takes three of 50 and two of 52 into SECOND's own warehouse. Ярина is
   given a manager's role in SECOND too.
2. On her page, Ліна begins a stocktake of that warehouse and counts
   Марсель 50: 2 of 3.
3. The owner makes Ліна a seller of SECOND.
4. On her page, Ярина opens «Інвентаризація», that warehouse: the open
   stocktake offered? She continues, counts Марсель 52: 2, and finishes.
5. The stocktake as recorded: begun by Ліна, finished by Ярина; Ліна's
   count stands; the sums: two positions counted, one short by one?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_stocktake_other_manager.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# A person's place changed mid-work, of 2026-12-12, and through it the
# archived store's pages and the 2026-12-07 kept-work script: the project,
# install, people and phones; Ліна, SECOND's manager; the stocktake's steps.
rc = _load("role_changed_mid_work", HERE.parent / "2026-12-12-role-changed-mid-work/rehearse_role_changed_mid_work.py")
asp, kr, kw, pages = rc.asp, rc.kr, rc.kw, rc.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-stocktake-other-manager-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = asp.ksc.WORK = rc.WORK = WORK
LINA_TG, CHILD, MARCEL, people = rc.LINA_TG, rc.CHILD, rc.MARCEL, rc.people
YARYNA_TG = 700_000_497


def plain(value: str) -> str:
    return " ".join(value.replace(chr(0xA0), " ").replace(chr(0x202F), " ").split())


def to_stocktake(hand: Hand) -> str:
    """«Ще» › «Інвентаризація», SECOND's own warehouse: its words."""
    kw.more_row(hand, "Інвентаризація")
    hand.see(role("heading", "Інвентаризація"))
    # The warehouses are read as the screen opens (role-changed-mid-work,
    # second-run.md).
    for _ in range(20):
        if kw.count(hand, role("group", "Склад")) or kw.count(hand, css(".stocktaking-place")):
            break
        time.sleep(0.5)
    if kw.count(hand, role("group", "Склад")):
        hand.tap(role("group", "Склад"), role("button", CHILD))
    time.sleep(2)
    kw.pause()
    return plain(kw.words(hand))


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
    log.write(f"# Rehearsal: a stocktake left open when its manager is made a seller, finished by another manager "
              f"of the store\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose "
              f"project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no "
              "way out of the compose network but Caddy's loopback. The phones: headless Chromium pages "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own "
              "storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's goods; two managers ----------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; SECOND's goods in its own warehouse; Ліна and Ярина "
                  "managers of SECOND")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        people(server, f"grant --telegram-user-id {LINA_TG} --store SECOND --role MANAGER --name \"Ліна\"",
               "Install step 7 again: Ліна, a manager of SECOND")
        people(server, f"grant --telegram-user-id {YARYNA_TG} --store SECOND --role MANAGER --name \"Ярина\"",
               "Install step 7 again: Ярина, a manager of SECOND")
        owner, lina_api = Phone(OWNER_TG, "Власниця"), Phone(LINA_TG, "Ліна")
        second_id = {s["code"]: s["id"] for s in owner.get("/api/v1/me")["stores"]}["SECOND"]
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
        log.check(got.status_code == 201,
                  f"Ліна makes Марсель in SECOND and takes three of 50 and two of 52 into «{CHILD}»")

        # --- part 2: Ліна begins and counts -------------------------------------------------------
        log.write("\n# Part 2. Ліна begins a stocktake of SECOND's own warehouse and counts Марсель 50: 2 of 3")
        phones = Phones(log)
        for key, tg, name in (("lina", LINA_TG, "Ліна"), ("yaryna", YARYNA_TG, "Ярина")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        lina, yaryna = hands["lina"], hands["yaryna"]
        kw.opened(lina)
        to_stocktake(lina)
        lina.tap(role("button", "Почати інвентаризацію"))
        start = kw.sheet(lina, starts("Почати інвентаризацію складу"))
        lina.tap(start, role("button", "Почати"))
        begun = lina.see(role("heading", starts("Інвентаризація · «")))
        lina.calls()
        kw.count_at(lina, MARCEL, "50", 2)
        time.sleep(3)
        posted = kw.posts(lina.calls())
        log.write(f"\nЛіна's page sent {posted}")
        log.check(begun and sum(1 for c in posted if "/counts" in c and c.endswith(" 201")) == 1
                  and rc.counted(server) == 1,
                  f"{kyiv_now():%H:%M:%S} the stocktake begun on her page; her count of Марсель 50 (2 of 3) recorded")

        # --- part 3: Ліна made a seller -------------------------------------------------------------
        log.write("\n# Part 3. The owner makes Ліна a seller of SECOND")
        people(server, f"grant --telegram-user-id {LINA_TG} --store SECOND --role SELLER",
               "The owner's word: Ліна a seller of SECOND (a grant takes the old role away)")
        open_now = server.psql("SELECT count(*) FROM stocktake WHERE finished_at IS NULL;",
                               title="Stocktakes open")
        log.check(open_now == "1", "the stocktake stays open")

        # --- part 4: Ярина continues and finishes -----------------------------------------------------
        log.write("\n# Part 4. Ярина opens «Інвентаризація», SECOND's own warehouse; continues, counts Марсель 52: 2, "
                  "and finishes")
        kw.opened(yaryna)
        offered = to_stocktake(yaryna)
        log.write(f"\nЯрина's «Інвентаризація»: `{offered[:700]}`")
        go_on = kw.count(yaryna, role("button", "Продовжити")) > 0
        if go_on:
            yaryna.tap(role("button", "Продовжити"))
        joined = yaryna.see(role("heading", starts("Інвентаризація · «")), timeout=10000)
        joined_words = plain(kw.words(yaryna))
        log.write(f"\nThe stocktake on her page: `{joined_words[:700]}`")
        log.check(go_on and joined, "the open stocktake offered to Ярина («Продовжити») and opened")
        yaryna.calls()
        kw.count_at(yaryna, MARCEL, "52", 2)
        time.sleep(3)
        yaryna.tap(role("button", "Завершити"))
        finish = kw.sheet(yaryna, starts("Завершити інвентаризацію складу"))
        asked = plain(yaryna.phones.do("text", phone=yaryna.phone, loc=[finish]))
        yaryna.tap(finish, role("button", "Так, завершити"))
        yaryna.see(role("region", "Інвентаризацію завершено"))
        kw.pause()
        result = plain(kw.words(yaryna))
        posted = kw.posts(yaryna.calls())
        log.write(f"\nIt sent {posted}\n\nAsked before finishing: `{asked[:500]}`\n\nThe result: `{result[:900]}`")
        log.check(sum(1 for c in posted if "/counts" in c and c.endswith(" 201")) == 1
                  and sum(1 for c in posted if c.endswith("/finish 200")) == 1
                  and "Інвентаризацію завершено" in result,
                  "Ярина's count of Марсель 52 recorded once; she finished it: «Інвентаризацію завершено»")

        # --- part 5: the stocktake as recorded ------------------------------------------------------------
        log.write("\n# Part 5. The stocktake as recorded")
        recorded = server.psql(
            "SELECT us.display_name || ' / ' || uf.display_name || ' / ' || st.counted_positions || ' counted, ' || "
            "st.unchecked_positions || ' unchecked, ' || st.shortage_units || ' short in ' || st.shortage_positions "
            "|| ', ' || st.surplus_units || ' over' FROM stocktake st JOIN app_user us ON us.id = st.started_by_user_id "
            "JOIN app_user uf ON uf.id = st.finished_by_user_id;",
            title="The stocktake: begun by, finished by, its frozen sums")
        counts = server.psql(
            "SELECT string_agg(u.display_name || ' ' || c.counted_quantity, ', ' ORDER BY c.created_at) "
            "FROM stocktake_count c JOIN app_user u ON u.id = c.counted_by_user_id;",
            title="Its counts, by whom")
        log.write(f"\nThe stocktake: `{recorded}`; its counts: `{counts}`")
        log.check(recorded == "Ліна / Ярина / 2 counted, 0 unchecked, 1 short in 1, 0 over"
                  and counts == "Ліна 2, Ярина 2",
                  "begun by Ліна, finished by Ярина; Ліна's count made before her change stands beside Ярина's; two "
                  "positions counted, one short by one")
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

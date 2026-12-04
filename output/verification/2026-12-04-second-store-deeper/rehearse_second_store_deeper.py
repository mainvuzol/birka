"""The second store, deeper, rehearsed on 2026-12-04 with the server runbook
as it stands at main.

The rehearsal of 2026-12-03 took the install past the main store: the seed
with `--with-child-warehouse` added later, the people, both warehouses'
lists, a sale and a delivery at the child's own warehouse. It listed as not
rehearsed: a role in `SECOND` taken away while a kept operation waits, on
the real server; at the child's warehouse a stocktake, returns, the money's
close and the reports, transfers and orders; a store that stops trading
while its list waits; the flag on the seed's first run; a seller of every
store. This installs one server from main (steps 1-4, as written), then:

1. **Step 6 with the flag on its first run**, and step 7: the owner's own
   role in `SECOND`, a manager of `SECOND` alone, a seller of `SECOND`
   alone, a seller of both stores, a manager of every store who also sells
   in `SECOND`, a seller of every store.
2. **The shared warehouse's list, its store blocked**: started through
   `SECOND`, which the owner then blocks. Through `MAIN` it is only
   rejected; a new list through `MAIN` is approved.
3. **The child's warehouse's list, its store blocked**: nobody reaches it
   until `SECOND` trades again; then it is approved.
4. **At the child's warehouse**: deliveries, a stocktake, sales, a seller of
   every store refused, transfers both ways, an order, returns through
   `SECOND` and through `MAIN`, the drawer's opening close, the reports.
5. **A role in `SECOND` taken away while a kept sale waits**, on real pages
   of the app: three phones keep a sale from the child's warehouse, each
   person is taken out of `SECOND`, and each phone resends. Two are given
   `SECOND` back.

Everything runs in the Compose project `birka-edge-check`, Caddy on this
Mac's loopback (58080/58443) and nothing else published; the containers sit
on an internal network. The phones are headless Chromium pages (the phone
rehearsal's `phones.mjs`, 2026-12-04). Test secrets are made for the run and
kept out of the log. The install, second-store and phone rehearsals' scripts
give the log, the server's shell, the signed sign-in, the install's steps
1-4 and the phones.

Usage: rehearse_second_store_deeper.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


second = _load("second_store_rehearsal", HERE.parent / "2026-12-03-second-store-rehearsal/rehearse_second_store.py")
pages = _load("phone_rehearsal", HERE.parent / "2026-12-04-phone-going-back/rehearse_phone_going_back.py")
install = second.install

Log, Server, Phone = install.Log, install.Server, install.Phone
REPO, HOME, PROJECT, KYIV = install.REPO, install.HOME, install.PROJECT, install.KYIV
OWNER_TG, SELLER_TG, FILE_1 = install.OWNER_TG, install.SELLER_TG, install.FILE_1
TETIANA_TG, HALYNA_TG, LINA_TG = second.TETIANA_TG, second.HALYNA_TG, second.LINA_TG
MARKO_TG = 700_000_408
SEED, CHILD_FILE = second.SEED, second.CHILD_FILE
grant, refusal, Place, stores_of, warehouses = second.grant, second.refusal, second.Place, second.stores_of, second.warehouses
sold, answer_all, approve = second.sold, second.answer_all, second.approve
Phones, Hand, role, label, text, css, starts = pages.Phones, pages.Hand, pages.role, pages.label, pages.text, pages.css, pages.starts
PAY = pages.PAY
WORK = HOME / ".cache/birka-runtime/rehearsal-second-deeper-1204"
pages.WORK = WORK  # the phones' own log goes beside this run's
SECOND_DOOR = "Магазин у ТЦ SECOND"


def remove(person: int, where: str) -> str:
    return ("docker compose run --rm --no-deps api python -m scripts.people remove \\\n"
            f"  --approved-by {OWNER_TG} --telegram-user-id {person} \\\n  {where}")


def code(response) -> str:
    """A refusal as `status CODE reason`, for the log; a success's status."""
    if response.status_code < 300:
        return str(response.status_code)
    try:
        body = response.json()
    except ValueError:
        return f"{response.status_code} {response.text[:120]}"
    detail = body.get("error", body) if isinstance(body, dict) else {}
    if not isinstance(detail, dict):
        return str(response.status_code)
    details = detail.get("details") or {}
    extra = {k: details[k] for k in ("reason", "recorded", "state") if k in details}
    return " ".join(str(x) for x in (response.status_code, detail.get("code"), json.dumps(extra, ensure_ascii=False)
                                     if extra else None) if x)


def stock(phone: Phone, place, variant: str, size: str) -> tuple[int, int]:
    """On hand and reserved, of one model's size, in one warehouse."""
    items = phone.get(f"/api/v1/catalog/stock-options?store_id={place.store}&location_id={place.warehouse}")["items"]
    for item in items:
        if item["product_variant_id"] == variant and item["size_id"] == size:
            return item["quantity"], item["reserved_quantity"]
    return 0, 0


def state(owner: Phone, store: str, to: str, reason: str):
    return owner.call("POST", f"/api/v1/stores/{store}/state",
                      {"command_id": str(uuid.uuid4()), "state": to, "reason": reason})


def refund(phone: Phone, sale: dict, *, through: str | None = None, location: str | None = None):
    line = {"sale_item_id": sale["items"][0]["id"], "quantity": 1, "restock": True, "condition": "INTACT"}
    if location:
        line["location_id"] = location
    body = {"command_id": str(uuid.uuid4()), "payment_method": "CASH", "lines": [line]}
    if through:
        body["store_id"] = through
    return phone.call("POST", f"/api/v1/sales/{sale['id']}/refunds", body, key=True)


def read(phone: Phone, path: str):
    """What someone reads, or the refusal, for what is only logged."""
    response = phone.call("GET", path)
    return response.json() if response.status_code == 200 else code(response)


def child_sale(hand: Hand, variant: str, size: str, child: str, price: str, *, offline: bool = False) -> None:
    """A cash sale at the till, the size taken from the child's warehouse."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
    hand.tap(css(f'button.size-cell[data-stock="{variant}:{size}"][data-location="{child}"]'))
    hand.settled(role("dialog", "Кошик"))
    hand.type_in(price, role("dialog", "Кошик"), label("Ціна, грн"))
    hand.tap(role("dialog", "Кошик"), role("button", "Готово"))
    if offline:
        hand.offline(on=True)
    hand.tap(PAY, role("button", "Готівка"))


def resent(hand: Hand, *, timeout: int = 75) -> list[str]:
    """The phone's calls until it has resent its kept sale."""
    calls: list[str] = []
    for _ in range(timeout):
        calls += hand.calls()
        if any(c.startswith("POST /api/v1/sales") for c in calls):
            time.sleep(2)
            return calls + hand.calls()
        time.sleep(1)
    return calls


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(install.OVERRIDE)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: the second store, deeper\n\nMain at `{commit}`; started "
              f"{time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose project `{PROJECT}`; test secrets, the tests' fake "
              "bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium "
              "pages (`phones.mjs` of the phone rehearsal), a Pixel 7's screen in Kyiv's time, each with its own "
              "storage.")
    server: Server | None = None
    phones: Phones | None = None
    try:
        server = second.install_server(log, WORK / "server/srv/birka", override, commit, owner_pc)

        def sales_count() -> int:
            return int(server.psql("SELECT count(*) FROM sale;", title="Every sale"))

        # --- part 1: step 6 with the flag on its first run, step 7 ----------
        log.write("\n# Part 1. Step 6 with `--with-child-warehouse` on its first run; step 7")
        server.sh(SEED + " \\\n  --with-child-warehouse", title="6. The seed, its first run, with the flag")
        rows = server.psql("SELECT l.code || ' ' || coalesce(s.code, '-') FROM stock_location l LEFT JOIN store s "
                           "ON s.id = l.managing_store_id ORDER BY l.code;",
                           title="The warehouses, and the store each is controlled by").splitlines()
        log.check(len(rows) == 4 and "BOOTSTRAP-CHILD SECOND" in rows and "BOOTSTRAP-SHARED -" in rows,
                  f"the first run makes the shared warehouse, each store's «Брак», and the child's own, controlled "
                  f"by SECOND: {rows}")
        owner = Phone(OWNER_TG, "Власниця")
        ids = stores_of(owner)
        main_id, second_id = ids["MAIN"], ids["SECOND"]
        shared_id = warehouses(owner, main_id)["BOOTSTRAP-SHARED"]["id"]
        child_id = server.psql("SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';",
                               title="The child's warehouse")
        log.check("BOOTSTRAP-CHILD" not in warehouses(owner, second_id),
                  "the owner, with the network's role alone, is not offered it")
        shared_main, shared_second = Place(main_id, shared_id), Place(second_id, shared_id)
        child = Place(second_id, child_id)
        server.sh(grant(OWNER_TG, "--store SECOND", "OWNER") + "\n"
                  + grant(LINA_TG, "--store SECOND", "MANAGER", "Ліна") + "\n"
                  + grant(TETIANA_TG, "--store SECOND", "SELLER", "Тетяна") + "\n"
                  + grant(MARKO_TG, "--store SECOND", "SELLER", "Марко") + "\n"
                  + grant(MARKO_TG, "--store MAIN", "SELLER") + "\n"
                  + grant(HALYNA_TG, "--all-stores", "MANAGER", "Галина") + "\n"
                  + grant(HALYNA_TG, "--store SECOND", "SELLER") + "\n"
                  + grant(SELLER_TG, "--all-stores", "SELLER", "Оксана") + "\n"
                  "docker compose run --rm --no-deps api python -m scripts.people list",
                  title="7. The owner's own role in SECOND; a manager of SECOND; a seller of SECOND; a seller of "
                        "both; a manager of every store who also sells in SECOND; a seller of every store")
        lina, tetiana, marko = Phone(LINA_TG, "Ліна"), Phone(TETIANA_TG, "Тетяна"), Phone(MARKO_TG, "Марко")
        halyna, oksana = Phone(HALYNA_TG, "Галина"), Phone(SELLER_TG, "Оксана")
        offered = {name: "BOOTSTRAP-CHILD" in warehouses(p, second_id)
                   for name, p in (("the owner", owner), ("Ліна", lina), ("Тетяна", tetiana), ("Марко", marko),
                                   ("Галина", halyna), ("Оксана", oksana))}
        log.check(offered == {"the owner": True, "Ліна": True, "Тетяна": True, "Марко": True, "Галина": True,
                              "Оксана": False},
                  f"SECOND offers its own warehouse to whoever holds a role in SECOND itself, a role in every "
                  f"store added or not; not to Оксана, a seller of every store: {offered}")

        # --- part 2: the shared warehouse's list, its store blocked ---------
        log.write("\n# Part 2. The shared warehouse's list, its store blocked (runbook: «The store that started "
                  "the list stops trading»)")
        models: dict[str, tuple[str, dict[str, str]]] = {}
        for colour, sizes in (("шоколад", ["M", "L"]), ("бежевий", ["S", "M", "L", "XL"])):
            body = owner.ok("POST", "/api/v1/catalog/products", {
                "store_id": main_id, "concept": f"Лоран {colour}", "variant": {"color": colour},
                "sizes": [{"system": "ALPHA", "code": c} for c in sizes]}, key=True, expect=201)
            models[colour] = (body["product_variant_id"], {s["code"]: s["size_id"] for s in body["sizes"]})
        choc, choc_sizes = models["шоколад"]
        beige, beige_sizes = models["бежевий"]
        shared_answers = {
            "Лоран шоколад M 3 шт 1850": {"allocations": [{"product_variant_id": choc, "size_id": choc_sizes["M"],
                                                           "quantity": 3}], "quantity_basis": "STATED"},
            "Лоран бежевий S-1 M-2 L-1": {"allocations": [{"product_variant_id": beige, "size_id": beige_sizes[c],
                                                           "quantity": n} for c, n in (("S", 1), ("M", 2), ("L", 1))],
                                          "quantity_basis": "STATED_BY_SIZE"},
            "Разом 7 шт": {"skip_reason": "Підсумок сторінки, не товар"},
        }
        first = lina.ok("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "location_id": shared_id,
            "file": FILE_1, "file_name": "zoshyt-1.json"}, expect=201)["snapshot_id"]
        log.write("\nЛіна starts the shared warehouse's list through SECOND (zoshyt-1.json).")
        blocked = state(owner, second_id, "BLOCKED", "Репетиція: магазин зупинено")
        log.check(blocked.status_code == 200 and blocked.json()["state"] == "BLOCKED",
                  f"the owner blocks SECOND ({code(blocked)})")
        seen = halyna.get(f"/api/v1/snapshots/{first}?store_id={main_id}")
        line = halyna.get(f"/api/v1/snapshots/{first}/lines?limit=100&store_id={main_id}")["items"][0]
        answered = halyna.call("PUT", f"/api/v1/snapshots/{first}/lines/{line['line_no']}?store_id={main_id}",
                               shared_answers[line["raw_text"]])
        approved = approve(owner, first, via=main_id)
        log.check(seen.get("store_state") == "BLOCKED"
                  and all(r.status_code == 409 and "LIST_STORE_NOT_TRADING" in refusal(r) for r in (answered, approved)),
                  f"through MAIN the list reads its store as blocked ({seen.get('store_state')}); it is not answered "
                  f"(Галина: {code(answered)}) nor approved (the owner: {code(approved)})")
        no_sale = sold(tetiana, shared_second.sale(choc, choc_sizes["M"]))
        no_read = lina.call("GET", f"/api/v1/snapshots/{first}?store_id={second_id}")
        log.check(no_sale.status_code == 403 and "STORE_NOT_TRADING" in refusal(no_sale),
                  f"SECOND does nothing meanwhile: Тетяна's sale {code(no_sale)}; Ліна, through SECOND, reads the "
                  f"list: {code(no_read)}")
        rejected = halyna.call("POST", f"/api/v1/snapshots/{first}/reject?store_id={main_id}",
                               {"reason": "Магазин у ТЦ зупинено; список почнемо через Ринок"})
        log.check(rejected.status_code == 200 and rejected.json().get("status") == "REJECTED",
                  f"1. Галина, a manager of every store, rejects it through MAIN, saying why ({code(rejected)})")
        again = halyna.call("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": main_id, "location_id": shared_id,
            "file": FILE_1, "file_name": "zoshyt-1.json"})
        log.check(again.status_code == 201, f"the warehouse is released at once: 2. through MAIN, «Новий список» "
                                            f"for it, the same file ({code(again)})")
        anew = again.json()["snapshot_id"]
        log.write("\nIts lines answered anew, through MAIN:")
        answer_all(halyna, anew, shared_answers, via=main_id, log=log)
        approved = approve(owner, anew, via=main_id)
        log.check(approved.status_code == 200, f"the owner approves it through MAIN, SECOND still blocked "
                                               f"({code(approved)})")
        opened = shared_main.on_hand(oksana)
        log.check(sum(opened.values()) == 7, f"the shared warehouse holds the list's 7 coats: {opened}")
        unblocked = state(owner, second_id, "ACTIVE", "Репетиція: магазин знову працює")
        log.check(unblocked.status_code == 200, f"the owner lets SECOND trade again ({code(unblocked)})")
        log.check(shared_second.on_hand(tetiana) == opened, "and SECOND's seller sees the same coats there")

        # --- part 3: the child's warehouse's list, its store blocked --------
        log.write("\n# Part 3. The child's warehouse's list, its store blocked")
        marcel = lina.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m, m_sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        child_list = lina.ok("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "location_id": child_id,
            "file": CHILD_FILE, "file_name": "zoshyt-tc.json"}, expect=201)["snapshot_id"]
        log.write("\nЛіна creates «Марсель чорний» (48, 50, 52) and starts the child's list through SECOND "
                  "(zoshyt-tc.json).")
        blocked = state(owner, second_id, "BLOCKED", "Репетиція: магазин зупинено вдруге")
        log.check(blocked.status_code == 200, f"the owner blocks SECOND again ({code(blocked)})")
        tries = {
            "Ліна, through SECOND": lina.call("POST", f"/api/v1/snapshots/{child_list}/reject?store_id={second_id}",
                                              {"reason": "спроба"}),
            "the owner, through SECOND": owner.call("POST", f"/api/v1/snapshots/{child_list}/reject?store_id="
                                                            f"{second_id}", {"reason": "спроба"}),
            "the owner, through MAIN": owner.call("POST", f"/api/v1/snapshots/{child_list}/reject?store_id={main_id}",
                                                  {"reason": "спроба"}),
            "Галина, through MAIN": halyna.call("POST", f"/api/v1/snapshots/{child_list}/reject?store_id={main_id}",
                                                {"reason": "спроба"}),
        }
        status = server.psql(f"SELECT status FROM inventory_snapshot WHERE id = '{child_list}';",
                             title="The child's list")
        log.check(all(r.status_code >= 400 for r in tries.values()) and status == "IN_REVIEW",
                  "nobody reaches it while SECOND is blocked, not even to reject it: "
                  + "; ".join(f"{k}: {code(r)}" for k, r in tries.items()) + f"; the list is still {status}")
        unblocked = state(owner, second_id, "ACTIVE", "Репетиція: магазин знову працює")
        log.check(unblocked.status_code == 200, f"SECOND trades again ({code(unblocked)})")
        child_answers = {
            "Марсель чорний 48 2 шт 2100": {"allocations": [{"product_variant_id": m, "size_id": m_sizes["48"],
                                                             "quantity": 2}], "quantity_basis": "STATED"},
            "Марсель чорний 50-1 52-1": {"allocations": [{"product_variant_id": m, "size_id": m_sizes[c],
                                                          "quantity": 1} for c in ("50", "52")],
                                         "quantity_basis": "STATED_BY_SIZE"},
        }
        log.write("\nЛіна answers its lines:")
        answer_all(lina, child_list, child_answers, via=None, log=log)
        approved = approve(owner, child_list, via=second_id)
        log.check(approved.status_code == 200, f"the owner approves it through SECOND, with the role there "
                                               f"({code(approved)})")

        # --- part 4: at the child's warehouse --------------------------------
        log.write("\n# Part 4. At the child's warehouse")
        for size in ("48", "50", "52"):
            lina.ok("POST", "/api/v1/inventory/receipts", child.receipt(m, m_sizes[size], 4), key=True, expect=201)
        held = {s: stock(lina, child, m, m_sizes[s])[0] for s in ("48", "50", "52")}
        log.check(held == {"48": 6, "50": 5, "52": 5}, f"Ліна receives 4 of each size there: {held}")

        log.write("\n## A stocktake")
        tries = {
            "Галина, a manager of every store and a seller of SECOND, through SECOND": halyna.call(
                "POST", "/api/v1/stocktakes", {"store_id": second_id, "location_id": child_id}),
            "the owner, through MAIN": owner.call("POST", "/api/v1/stocktakes",
                                                  {"store_id": main_id, "location_id": child_id}),
        }
        log.check(all(r.status_code == 403 for r in tries.values()),
                  "refused to whoever holds the right to count only through a role in every store, or through "
                  "MAIN: " + "; ".join(f"{k}: {code(r)}" for k, r in tries.items()))
        started = lina.call("POST", "/api/v1/stocktakes", {"store_id": second_id, "location_id": child_id})
        log.check(started.status_code == 201, f"Ліна starts one through SECOND ({code(started)})")
        count_id = started.json()["id"]
        positions = lina.get(f"/api/v1/stocktakes/{count_id}/positions?store_id={second_id}&limit=100")["items"]
        p48 = next(p for p in positions if p["product_variant_id"] == m and p["size_id"] == m_sizes["48"])
        counted = lina.call("POST", f"/api/v1/stocktakes/{count_id}/counts", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "product_variant_id": m,
            "size_id": m_sizes["48"], "counted_quantity": p48["quantity"] - 1,
            "expected_quantity": p48["quantity"]}, key=True)
        finished = lina.call("POST", f"/api/v1/stocktakes/{count_id}/finish", {"store_id": second_id})
        sums = finished.json().get("sums", {}) if finished.status_code == 200 else {}
        log.check(counted.status_code == 201 and finished.status_code == 200 and sums.get("shortage_units") == 1
                  and stock(lina, child, m, m_sizes["48"])[0] == 5,
                  f"Ліна counts 48 one short ({p48['quantity']} → {p48['quantity'] - 1}) and finishes: "
                  f"{code(counted)}, {code(finished)}, sums {sums}; 48 now 5")

        log.write("\n## Sales, and a seller of every store")
        sale_t = sold(tetiana, child.sale(m, m_sizes["48"], price="2100.00"))
        sale_m = sold(marko, child.sale(m, m_sizes["50"], price="2100.00"))
        halyna_key = str(uuid.uuid4())
        halyna_body = child.sale(m, m_sizes["52"], price="2100.00")
        sale_h = halyna.client.post("/api/v1/sales", json=halyna_body, headers={"Idempotency-Key": halyna_key})
        log.check(all(r.status_code == 201 for r in (sale_t, sale_m, sale_h)),
                  f"Тетяна, Марко and Галина each sell there through SECOND, with their roles in SECOND "
                  f"({code(sale_t)}, {code(sale_m)}, {code(sale_h)})")
        tries = {"through SECOND": sold(oksana, child.sale(m, m_sizes["48"])),
                 "through MAIN": sold(oksana, Place(main_id, child_id).sale(m, m_sizes["48"]))}
        log.check(all(r.status_code == 403 for r in tries.values()),
                  "Оксана, a seller of every store, may not sell from it: "
                  + "; ".join(f"{k}: {code(r)}" for k, r in tries.items()))

        log.write("\n## Transfers")
        to_child = lina.call("POST", "/api/v1/transfers", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "from_location_id": shared_id,
            "to_location_id": child_id, "lines": [{"product_variant_id": choc, "size_id": choc_sizes["M"],
                                                   "quantity": 1}]}, key=True)
        to_shared = lina.call("POST", "/api/v1/transfers", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "from_location_id": child_id,
            "to_location_id": shared_id, "lines": [{"product_variant_id": m, "size_id": m_sizes["50"],
                                                    "quantity": 1}]}, key=True)
        log.check(to_child.status_code == 201 and to_shared.status_code == 201
                  and stock(lina, child, choc, choc_sizes["M"])[0] == 1
                  and stock(lina, shared_second, m, m_sizes["50"])[0] == 1,
                  f"Ліна moves a Лоран шоколад M from the shared warehouse to the child's, and a Марсель 50 back "
                  f"({code(to_child)}, {code(to_shared)}); each where it was sent")
        tries = {
            "Галина, through SECOND": halyna.call("POST", "/api/v1/transfers", {
                "store_id": second_id, "command_id": str(uuid.uuid4()), "from_location_id": child_id,
                "to_location_id": shared_id, "lines": [{"product_variant_id": m, "size_id": m_sizes["48"],
                                                        "quantity": 1}]}, key=True),
            "the owner, through MAIN": owner.call("POST", "/api/v1/transfers", {
                "store_id": main_id, "command_id": str(uuid.uuid4()), "from_location_id": shared_id,
                "to_location_id": child_id, "lines": [{"product_variant_id": choc, "size_id": choc_sizes["M"],
                                                       "quantity": 1}]}, key=True),
        }
        log.check(all(r.status_code in (403, 422) for r in tries.values()),
                  "refused: " + "; ".join(f"{k}: {code(r)}" for k, r in tries.items()))

        log.write("\n## An order")
        order = lina.call("POST", "/api/v1/orders", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "carrier": "NOVA_POSHTA",
            "lines": [{"product_variant_id": m, "size_id": m_sizes["52"], "source_location_id": child_id,
                       "quantity": 1, "unit_price": "2100.00"}]})
        log.check(order.status_code == 201 and stock(lina, child, m, m_sizes["52"]) == (4, 1),
                  f"Ліна takes an order from the child's warehouse ({code(order)}): 52 holds 4, 1 reserved")
        no_order = oksana.call("POST", "/api/v1/orders", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "carrier": "NOVA_POSHTA",
            "lines": [{"product_variant_id": m, "size_id": m_sizes["52"], "source_location_id": child_id,
                       "quantity": 1, "unit_price": "2100.00"}]})
        log.check(no_order.status_code == 403, f"Оксана may not reserve from it ({code(no_order)})")
        listed = {name: read(p, f"/api/v1/orders?store_id={second_id}")
                  for name, p in (("Ліна", lina), ("Тетяна", tetiana), ("Оксана", oksana))}
        log.write("\nSECOND's orders, as each reads them (the child's order there or not): "
                  + str({k: (any(o["id"] == order.json()["id"] for o in v["orders"]) if isinstance(v, dict) else v)
                         for k, v in listed.items()}))

        log.write("\n## Returns")
        back_second = refund(tetiana, sale_t.json())
        log.check(back_second.status_code == 201 and stock(lina, child, m, m_sizes["48"])[0] == 5,
                  f"Тетяна's sale returned through SECOND, intact: the coat goes back to the child's warehouse "
                  f"({code(back_second)}; 48 again 5)")
        tries = {"no warehouse named": refund(oksana, sale_m.json(), through=main_id),
                 "the child's warehouse": refund(oksana, sale_m.json(), through=main_id, location=child_id)}
        log.check(all(r.status_code == 422 for r in tries.values()),
                  "Марко's sale (the child's warehouse) brought to MAIN, Оксана taking it: "
                  + "; ".join(f"{k}: {code(r)}" for k, r in tries.items()))
        back_main = refund(oksana, sale_m.json(), through=main_id, location=shared_id)
        log.check(back_main.status_code == 201 and stock(oksana, shared_main, m, m_sizes["50"])[0] == 2,
                  f"then the shared warehouse: taken ({code(back_main)}); Марсель 50 there now 2")

        log.write("\n## The money and the reports")
        drawer = tetiana.get(f"/api/v1/cash/drawer?store_id={second_id}")
        log.check(drawer["next_is_opening"] and drawer["may_close"],
                  "SECOND's drawer, as Тетяна reads it: the next close is an opening count, which Тетяна may make")
        closed = tetiana.call("POST", "/api/v1/cash/closes", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "counted": "2100.00",
            "counted_at": datetime.now(KYIV).isoformat(), "after_close_id": None})
        body = closed.json() if closed.status_code == 201 else {}
        log.check(closed.status_code == 201 and body.get("opening") and body.get("expected") is None,
                  f"Тетяна's opening count of 2 100 is taken, nothing expected of it ({code(closed)})")
        twice = tetiana.call("POST", "/api/v1/cash/closes", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "counted": "2100.00",
            "counted_at": datetime.now(KYIV).isoformat(), "after_close_id": body.get("id")})
        log.check(twice.status_code >= 400 and "ALREADY_CLOSED_TODAY" in refusal(twice),
                  f"a second close the same business day is refused ({code(twice)})")
        money = {e["target_id"] for e in lina.get(f"/api/v1/cash/events?store_id={second_id}")["items"]}
        log.check({sale_t.json()["id"], sale_m.json()["id"], sale_h.json()["id"]} <= money,
                  "the child's warehouse's three cash sales are SECOND's drawer's money, as Ліна reads the day")
        today = datetime.now(KYIV).date().isoformat()
        entries = {name: read(p, f"/api/v1/reports/sales/entries?{where}date_from={today}&date_to={today}&limit=100")
                   for name, p, where in (("Ліна, SECOND", lina, f"store_id={second_id}&"),
                                          ("Галина, SECOND", halyna, f"store_id={second_id}&"),
                                          ("the owner, SECOND", owner, f"store_id={second_id}&"),
                                          ("the owner, every store", owner, ""))}
        children = {sale_t.json()["id"], sale_m.json()["id"], sale_h.json()["id"]}
        found = {k: (len(children & {e["sale_id"] for e in v["entries"]}) if isinstance(v, dict) else v)
                 for k, v in entries.items()}
        log.check(found["Ліна, SECOND"] == 3, "SECOND's sales report holds them, as Ліна reads it")
        log.write(f"\nThe child's three sales in the report, as each reads it: {found}")

        # --- part 5: a role in SECOND taken away while a kept sale waits -----
        log.write("\n# Part 5. A role in SECOND taken away while a kept sale waits, on the phones")
        phones = Phones(log)
        hands = {}
        for key, tg, name in (("tetiana", TETIANA_TG, "Тетяна"), ("marko", MARKO_TG, "Марко"),
                              ("halyna", HALYNA_TG, "Галина"), ("oksana", SELLER_TG, "Оксана")):
            phones.do("new", phone=key, tg=tg, name=name)
            hands[key] = Hand(phones, key)
        t_hand, m_hand, h_hand, o_hand = hands["tetiana"], hands["marko"], hands["halyna"], hands["oksana"]
        cells = css(f'button.size-cell[data-location="{child_id}"]')
        o_hand.open()
        o_hand.into_store(SECOND_DOOR)
        o_hand.till()
        o_hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
        o_shown = (o_hand.see(css("button.size-cell")), phones.do("count", phone="oksana", loc=[cells]))
        t_hand.open()
        t_hand.into_store()
        t_hand.till()
        t_hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
        t_shown = (t_hand.see(cells), phones.do("count", phone="tetiana", loc=[cells]))
        log.check(o_shown[0] and o_shown[1] == 0 and t_shown[0] and t_shown[1] > 0,
                  f"Оксана's till in SECOND offers the shared warehouse's sizes and none of the child's; Тетяна's "
                  f"offers the child's ({t_shown[1]} sizes)")
        child_sale(t_hand, m, m_sizes["48"], child_id, "2100", offline=True)
        m_hand.open()
        m_hand.into_store(SECOND_DOOR)
        child_sale(m_hand, m, m_sizes["50"], child_id, "2100", offline=True)
        h_hand.open()
        h_hand.into_store(SECOND_DOOR)
        child_sale(h_hand, m, m_sizes["48"], child_id, "2100", offline=True)
        for name, hand in (("Тетяна", t_hand), ("Марко", m_hand), ("Галина", h_hand)):
            log.check(hand.see(role("heading", "Продаж ще не підтверджено"))
                      and any("sale-pending" in k for k in hand.storage()),
                      f"{name}'s phone, with no network, keeps a sale from the child's warehouse: «Продаж ще не "
                      "підтверджено»")
        server.sh(remove(TETIANA_TG, "--store SECOND") + "\n" + remove(MARKO_TG, "--store SECOND") + "\n"
                  + remove(HALYNA_TG, "--store SECOND") + "\n"
                  "docker compose run --rm --no-deps api python -m scripts.people list",
                  title="The owner takes each out of SECOND (the people report): Тетяна's last store, Марко keeps "
                        "MAIN, Галина keeps the role in every store")
        replay = halyna.client.post("/api/v1/sales", json=halyna_body, headers={"Idempotency-Key": halyna_key})
        log.check(replay.status_code == 201 and replay.json()["id"] == sale_h.json()["id"],
                  f"Галина's sale recorded before, resent after: answered what it recorded ({code(replay)}, the "
                  "same sale)")
        fresh = sold(halyna, child.sale(m, m_sizes["48"], price="2100.00"))
        log.write(f"\nA new sale of Галина's there now: {code(fresh)}")
        marko_refused = sold(marko, child.sale(m, m_sizes["50"], price="2100.00"))
        log.check(marko_refused.status_code == 403 and "FORBIDDEN_STORE" in refusal(marko_refused),
                  f"the server, to Марко through SECOND now: a store no longer theirs ({code(marko_refused)})")
        tetiana_door = Phone(TETIANA_TG, "Тетяна")
        log.check(tetiana_door.signed_in != 200 and tetiana_door.refusal.get("error", tetiana_door.refusal).get("code")
                  == "NO_ACCESS",
                  f"to Тетяна signing in now: no store left ({tetiana_door.signed_in} "
                  f"{tetiana_door.refusal.get('error', tetiana_door.refusal).get('code')})")
        before = sales_count()

        for hand in (t_hand, m_hand, h_hand):
            hand.calls()
            hand.offline(on=False)
        seen_after: dict[str, tuple[list[str], str, dict]] = {}
        for name, hand in (("Галина", h_hand), ("Марко", m_hand), ("Тетяна", t_hand)):
            calls = resent(hand)
            time.sleep(3)
            screen = hand.screen(css("body"))
            seen_after[name] = (calls, screen, hand.storage())
            said_lines = [l.strip() for l in screen.splitlines() if l.strip().startswith(("- alert", "- heading"))
                          or "status" in l.split(":")[0]]
            log.write(f"\n{name}'s page now says: {said_lines[:8]}")
            log.write(f"\n{name}'s phone back on the network: {[c for c in calls if 'POST' in c]}; kept "
                      f"{bool(seen_after[name][2])}")
        h_calls, h_screen, h_kept = seen_after["Галина"]
        log.check(any(c == "POST /api/v1/sales 403" for c in h_calls) and not h_kept
                  and "Продаж не записано: у вас більше немає доступу до цього складу" in h_screen,
                  "Галина, still a manager of every store: refused for the warehouse, nothing recorded; the phone "
                  "settles it and says «Продаж не записано: у вас більше немає доступу до цього складу. Зверніться "
                  "до менеджера.»")
        m_calls, m_screen, m_kept = seen_after["Марко"]
        log.check(any(c == "POST /api/v1/sales 403" for c in m_calls) and m_kept,
                  "Марко, who keeps MAIN: refused, a store no longer theirs; the phone still keeps the sale "
                  "(«a store not theirs … still waits», owner, 2026-10-08)")
        t_calls, t_screen, t_kept = seen_after["Тетяна"]
        log.check(any(c.startswith("POST /api/v1/sales 401") for c in t_calls) and t_kept
                  and "Доступ до магазину закрито" in t_screen,
                  "Тетяна, out of the last store: turned off; the phone says «Доступ до магазину закрито» and still "
                  "keeps the sale")
        log.check(sales_count() == before, "nothing recorded by the three resends")
        try:
            m_hand.open()
            m_hand.into_store()
            m_hand.till()
            m_hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
            m_hand.tap(role("group", "Лоран шоколад шоколад"), role("button", starts("M, вільно")))
            m_hand.settled(role("dialog", "Кошик"))
            m_hand.type_in("1900", role("dialog", "Кошик"), label("Ціна, грн"))
            m_hand.tap(role("dialog", "Кошик"), role("button", "Готово"))
            m_hand.tap(PAY, role("button", "Готівка"))
            in_main = m_hand.see(role("button", "Новий продаж"), timeout=15000)
        except RuntimeError as error:
            in_main = False
            log.write(f"\nМарко's sale in MAIN did not go through: {error}")
        log.check(in_main and sales_count() == before + 1 and m_hand.storage(),
                  "Марко, reopened, works in MAIN: a sale there recorded; the kept sale of SECOND still on the phone")

        server.sh(grant(TETIANA_TG, "--store SECOND", "SELLER") + "\n" + grant(MARKO_TG, "--store SECOND", "SELLER")
                  + "\ndocker compose run --rm --no-deps api python -m scripts.people list",
                  title="The owner gives Тетяна and Марко SECOND back")
        for name, hand, door in (("Марко", m_hand, SECOND_DOOR), ("Тетяна", t_hand, "Магазин у ТЦ SECOND")):
            hand.calls()
            hand.open()
            hand.into_store(door)
            done = hand.see(role("heading", "Продаж записано один раз"), timeout=30000)
            if not done:
                hand.till()
                done = hand.see(role("heading", "Продаж записано один раз"), timeout=20000)
            log.check(done and not hand.storage(),
                      f"{name}, reopened: «Продаж записано один раз»; the phone keeps nothing "
                      f"({[c for c in hand.calls() if c.startswith('POST')]})")
        log.check(sales_count() == before + 3, "two sales recorded now, Марко's and Тетяна's, each once; Галина's "
                                               "not at all")
        errors = {key: hand.errors() for key, hand in hands.items()}
        log.write(f"\nThe pages' console errors: {errors}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        try:
            if phones:
                phones.quit()
            if server:
                server.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None)
            shutil.rmtree(WORK, ignore_errors=True)  # the run's files and secrets
        except Exception as error:  # noqa: BLE001
            log.write(f"\nCould not remove: {error!r}")
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

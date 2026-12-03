"""The install beyond the main store, rehearsed on 2026-12-03 with the server
runbook as it stands at main: steps 6, 7 and 9 for the second store, a
manager's role, and a child store's own warehouse (`--with-child-warehouse`)
with its opening list (Q5).

The install rehearsals (2026-10-09 and earlier today) used the main store
alone. This installs one server from main (steps 1-4, as written), then:

1. **Step 6:** the seed, as the runbook writes it, without the flag.
2. **Step 7:** a seller in each store, a manager in every store.
3. **Step 9, the shared warehouse:** a list started through `MAIN`, seen,
   filled and answered through `SECOND` by the manager, approved by the owner
   through `SECOND`; the warehouse waits meanwhile, in both stores.
4. **Step 6 again, later:** the owner says the second store has a warehouse
   of its own; the seed again, with `--with-child-warehouse`. What exists is
   kept.
5. **Step 7 again:** a manager in `SECOND` alone; the owner's own role in
   `SECOND`, when the list needs it.
6. **Step 9, the child's own warehouse:** who sees it, who fills its list,
   who approves it; a first days' paper sale; a sale and a delivery there.
7. **Step 6 a third time,** and step 10's check through every phone.

Steps 8 and 8a (backups, being told) were rehearsed earlier today and are not
run. Everything runs in the Compose project `birka-edge-check`, Caddy on this
Mac's loopback (58080/58443) and nothing else published; the containers sit
on an internal network. Test secrets are made for the run and kept out of
the log. Commands run in /bin/sh -e from the clone's infra/, in a shell that
has not read `.env`. The install rehearsal's script, beside this one's
folder, gives the log, the server's shell and the signed sign-in.

Usage: rehearse_second_store.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "install_rehearsal", HERE.parent / "2026-12-03-install-restore-rehearsal/rehearse_install_restore.py")
install = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(install)

Log, Server, Phone = install.Log, install.Server, install.Phone
REPO, HOME, DOCKER_BIN, PROJECT, HTTPS = install.REPO, install.HOME, install.DOCKER_BIN, install.PROJECT, install.HTTPS
OWNER_TG, SELLER_TG, KYIV, BOT_TOKEN = install.OWNER_TG, install.SELLER_TG, install.KYIV, install.BOT_TOKEN
FILE_1, FILE_2, stock_file = install.FILE_1, install.FILE_2, install.stock_file
WORK = HOME / ".cache/birka-runtime/rehearsal-second-1203"
TETIANA_TG, HALYNA_TG, LINA_TG = 700_000_403, 700_000_404, 700_000_405
READY = f"curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:{HTTPS}/api/v1/ready; echo"
SEED = ("docker compose run --rm --no-deps api python -m scripts.seed_organization \\\n"
        f"  --telegram-user-id {OWNER_TG} --owner-name \"Власниця\" --org-name \"Репетиція\" \\\n"
        "  --main-name \"Магазин на Ринку\" --second-name \"Магазин у ТЦ\"")

CHILD_FILE = stock_file("Зошит ТЦ, костюми", [
    {"text": "Марсель чорний 48 2 шт 2100", "photo": "IMG_0101.jpg", "photo_line": 1, "model": "Марсель",
     "colours": ["чорний"], "sizes": ["48"], "count": 2, "price": "2100"},
    {"text": "Марсель чорний 50-1 52-1", "photo": "IMG_0101.jpg", "photo_line": 2, "model": "Марсель",
     "colours": ["чорний"], "size_counts": [{"size": "50", "count": 1}, {"size": "52", "count": 1}]},
])


def grant(person: int, where: str, role: str, name: str | None = None) -> str:
    named = f" --name \"{name}\"" if name else ""
    return ("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
            f"  --approved-by {OWNER_TG} --telegram-user-id {person} \\\n"
            f"  {where} --role {role}{named}")


def said(response) -> str:
    """A refusal's status and what it says, for the log; a success's status."""
    if response.status_code < 300:
        return str(response.status_code)
    try:
        body = response.json()
    except ValueError:
        return f"{response.status_code} {response.text[:200]}"
    detail = body.get("error", body) if isinstance(body, dict) else body
    if isinstance(detail, dict):
        keep = {k: detail[k] for k in ("code", "message", "details") if k in detail}
        return f"{response.status_code} {json.dumps(keep or detail, ensure_ascii=False)[:400]}"
    return f"{response.status_code} {json.dumps(detail, ensure_ascii=False)[:400]}"


def refusal(response) -> str:
    """What a refusal names: its code, and the reason a private warehouse gives."""
    try:
        body = response.json()
    except ValueError:
        return ""
    detail = body.get("error", body) if isinstance(body, dict) else {}
    text = json.dumps(detail, ensure_ascii=False)
    return text


class Place:
    """One store's view of one warehouse, through someone's phone."""

    def __init__(self, store: str, warehouse: str) -> None:
        self.store = store
        self.warehouse = warehouse

    def on_hand(self, phone: Phone) -> dict[str, int]:
        items = phone.get(f"/api/v1/catalog/stock-options?store_id={self.store}&location_id={self.warehouse}")["items"]
        return {f"{i['display_name']} {i['size_label']}": i["quantity"] for i in items if i["quantity"]}

    def sale(self, variant: str, size: str, *, price: str = "1500.00", outage: dict | None = None) -> dict:
        body = {"store_id": self.store, "command_id": str(uuid.uuid4()),
                "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": self.warehouse,
                           "quantity": 1, "unit_price": price}], "payment_method": "CASH"}
        if outage:
            body["outage"] = outage
        return body

    def receipt(self, variant: str, size: str, quantity: int) -> dict:
        return {"store_id": self.store, "location_id": self.warehouse, "command_id": str(uuid.uuid4()),
                "lines": [{"product_variant_id": variant, "size_id": size, "quantity": quantity,
                           "acquisition_type": "PURCHASE", "unit_cost": None}], "notes": None}


def stores_of(phone: Phone) -> dict[str, str]:
    return {s["code"]: s["id"] for s in phone.get("/api/v1/me")["stores"]}


def warehouses(phone: Phone, store: str) -> dict[str, dict]:
    """What a phone is offered in a store: each warehouse by its code."""
    return {l["code"]: l for l in phone.get(f"/api/v1/stock-locations?store_id={store}")}


def sold(phone: Phone, body: dict):
    return phone.call("POST", "/api/v1/sales", body, key=True)


def received(phone: Phone, body: dict):
    return phone.call("POST", "/api/v1/inventory/receipts", body, key=True)


def answer_all(phone: Phone, snapshot: str, answers: dict[str, dict], *, via: str | None, log: Log) -> None:
    where = f"?store_id={via}" if via else ""
    for line in phone.get(f"/api/v1/snapshots/{snapshot}/lines?limit=100" + (f"&store_id={via}" if via else ""))["items"]:
        done = phone.call("PUT", f"/api/v1/snapshots/{snapshot}/lines/{line['line_no']}{where}", answers[line["raw_text"]])
        log.check(done.status_code == 200, f"line {line['line_no']} «{line['raw_text']}» answered "
                                           f"({done.status_code if done.status_code == 200 else said(done)})")


def approve(phone: Phone, snapshot: str, *, via: str | None, reader: Phone | None = None):
    """The approval, at the revision the list shows. Someone who may not read
    the list is given the revision as read by `reader`, who may."""
    where = f"?store_id={via}" if via else ""
    revision = (reader or phone).get(f"/api/v1/snapshots/{snapshot}{where}")["review_revision"]
    return phone.call("POST", f"/api/v1/snapshots/{snapshot}/approve{where}", {"expected_review_revision": revision})


def install_server(log: Log, srv: Path, override: Path, commit: str, owner_pc: Path) -> Server:
    """Steps 1-4 as the install rehearsal ran them, with their checks."""
    keygen = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                             f"{owner_pc}:/owner", "--entrypoint", "age-keygen", "birka-edge-check-ops",
                             "-o", "/owner/birka-backup-key.txt"], capture_output=True, text=True, check=True)
    recipient = next(l.split(": ", 1)[1].strip() for l in (keygen.stderr + keygen.stdout).splitlines()
                     if "public key:" in l.lower())
    log.secrets.append(next(l for l in (owner_pc / "birka-backup-key.txt").read_text().splitlines()
                            if l.startswith("AGE-SECRET-KEY")))
    subprocess.run(["git", "clone", "-q", str(REPO), str(srv)], check=True)
    subprocess.run(["git", "-C", str(srv), "checkout", "-q", "--detach", commit], check=True)
    server = Server(log, srv, override)
    log.write(f"\n## Steps 1-4: the code, the settings, the build, the start\n\n`git clone` of this checkout stands "
              f"for the clone from GitHub into /srv/birka; `git checkout {commit}`. The owner's backup key from "
              "`age-keygen` (the ops image, `--network none`), for `.env`.")
    server.sh("cp .env.example .env && chmod 600 .env", title="2. .env from the example", release=False)
    made = {k: server.sh(f"openssl rand -base64 {n}", title=f"2. {k}: `openssl rand -base64 {n}`",
                         release=False, tail=0).stdout.strip()
            for k, n in (("POSTGRES_PASSWORD", 32), ("BIRKA_APP_DB_PASSWORD", 32), ("BIRKA_SESSION_SECRET", 48))}
    log.secrets.extend(made.values())
    for key, value in {"BIRKA_APP_ENV": "production", "BIRKA_DOMAIN": "localhost", **made,
                       "BIRKA_TELEGRAM_BOT_TOKEN": BOT_TOKEN, "BIRKA_BACKUP_AGE_RECIPIENTS": recipient,
                       "BIRKA_SENTRY_DSN": ""}.items():
        server.set_env(key, value)
    built = server.sh(
        "docker compose build\n"
        "docker compose --profile ops build ops\n"
        "docker compose up -d --wait db\n"
        "docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
        "docker compose --profile ops run --rm --no-deps ops alembic check\n"
        "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role",
        title="3. Build, database, migration, check, the app's role", timeout=1800, tail=12)
    out = built.stdout + built.stderr
    log.check("No new upgrade operations detected." in out and "birka_app: created" in out,
              "`alembic check` finds nothing; `scripts.app_role` creates birka_app")
    server.sh(f"docker compose up -d\n{READY}", title="4. Start; readiness through Caddy (-k: the local certificate)")
    log.check(server.who("api") == "birka_app False", "the API connects as birka_app, no superuser")
    return server


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(install.OVERRIDE)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"],
                            capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: the install beyond the main store\n\nMain at `{commit}`; started "
              f"{time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose project `{PROJECT}`; test secrets, the tests' fake "
              "bot token; no way out of the compose network but Caddy's loopback. Steps 8 and 8a are not run.")
    server: Server | None = None
    try:
        server = install_server(log, WORK / "server/srv/birka", override, commit, owner_pc)

        def locations() -> str:
            return server.psql("SELECT code || ' ' || coalesce(managing_store_id::text, '-') FROM stock_location "
                               "ORDER BY code;", title="The warehouses in the database")

        # --- step 6 ---------------------------------------------------------
        log.write("\n## Step 6: the owner, and the shop's places — as the runbook writes it, without the flag")
        server.sh(SEED, title="6. The seed")
        owner = Phone(OWNER_TG, "Власниця")
        ids = stores_of(owner)
        main_id, second_id = ids["MAIN"], ids["SECOND"]
        seen = {code: sorted(warehouses(owner, store)) for code, store in ids.items()}
        log.check(seen == {"MAIN": ["BOOTSTRAP-DAMAGED-MAIN", "BOOTSTRAP-SHARED"],
                           "SECOND": ["BOOTSTRAP-DAMAGED-SECOND", "BOOTSTRAP-SHARED"]},
                  f"the owner sees both stores; each offers the shared warehouse and its own «Брак»: {seen}")
        shared_id = warehouses(owner, main_id)["BOOTSTRAP-SHARED"]["id"]
        shared_main, shared_second = Place(main_id, shared_id), Place(second_id, shared_id)

        # --- step 7 ---------------------------------------------------------
        log.write("\n## Step 7: the people — a seller in each store, a manager in every store")
        server.sh(grant(SELLER_TG, "--store MAIN", "SELLER") + "\n"
                  + grant(TETIANA_TG, "--store SECOND", "SELLER") + "\n"
                  + grant(HALYNA_TG, "--all-stores", "MANAGER") + "\n"
                  "docker compose run --rm --no-deps api python -m scripts.people list",
                  title="7. A seller in MAIN, a seller in SECOND, a manager in every store")
        oksana, tetiana, halyna = Phone(SELLER_TG, "Оксана"), Phone(TETIANA_TG, "Тетяна"), Phone(HALYNA_TG, "Галина")
        log.check(sorted(stores_of(oksana)) == ["MAIN"] and sorted(stores_of(tetiana)) == ["SECOND"]
                  and sorted(stores_of(halyna)) == ["MAIN", "SECOND"],
                  "Оксана works in MAIN alone, Тетяна in SECOND alone, Галина in both")

        # --- step 9, the shared warehouse -----------------------------------
        log.write("\n## Step 9: the shared warehouse's list, belonging to both stores")
        models: dict[str, tuple[str, dict[str, str]]] = {}
        for colour, sizes in (("шоколад", ["M", "L"]), ("бежевий", ["S", "M", "L", "XL"])):
            body = owner.ok("POST", "/api/v1/catalog/products", {
                "store_id": main_id, "concept": f"Лоран {colour}", "variant": {"color": colour},
                "sizes": [{"system": "ALPHA", "code": c} for c in sizes]}, key=True, expect=201)
            models[colour] = (body["product_variant_id"], {s["code"]: s["size_id"] for s in body["sizes"]})
        choc, choc_sizes = models["шоколад"]
        beige, beige_sizes = models["бежевий"]
        started = owner.ok("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": main_id, "location_id": shared_id,
            "file": FILE_1, "file_name": "zoshyt-1.json"}, expect=201)
        shared_list = started["snapshot_id"]
        log.write(f"\n9.4. The owner, through MAIN: «Новий список» → the shared warehouse → zoshyt-1.json: "
                  f"{started['status']}, {started['summary']['lines']} lines.")
        listed = halyna.get(f"/api/v1/snapshots?store_id={second_id}")["items"]
        log.check([l["snapshot_id"] for l in listed] == [shared_list] and listed[0]["store_name"] == "Магазин на Ринку",
                  f"Галина, through SECOND, sees MAIN's list in «Початкові залишки», named by its store: "
                  f"{[(l['store_name'], l['status']) for l in listed]}")
        added = halyna.call("POST", f"/api/v1/snapshots/{shared_list}/parts?store_id={second_id}",
                            {"command_id": str(uuid.uuid4()), "file": FILE_2, "file_name": "zoshyt-2.json"})
        log.check(added.status_code == 201, f"Галина adds zoshyt-2.json through SECOND ({said(added)})")
        waits = {"MAIN, Оксана": sold(oksana, shared_main.sale(choc, choc_sizes["M"])),
                 "SECOND, Тетяна": sold(tetiana, shared_second.sale(choc, choc_sizes["M"]))}
        log.check(all(r.status_code == 409 for r in waits.values()),
                  "while the list waits, the shared warehouse waits in both stores: "
                  + "; ".join(f"a sale in {k}: {said(r)}" for k, r in waits.items()))
        shared_answers = {
            "Лоран шоколад M 3 шт 1850": {"allocations": [{"product_variant_id": choc, "size_id": choc_sizes["M"],
                                                           "quantity": 3}], "quantity_basis": "STATED"},
            "Лоран бежевий S-1 M-2 L-1": {"allocations": [{"product_variant_id": beige, "size_id": beige_sizes[c],
                                                           "quantity": n} for c, n in (("S", 1), ("M", 2), ("L", 1))],
                                          "quantity_basis": "STATED_BY_SIZE"},
            "Разом 7 шт": {"skip_reason": "Підсумок сторінки, не товар"},
            "Лоран шоколад L-2": {"allocations": [{"product_variant_id": choc, "size_id": choc_sizes["L"],
                                                   "quantity": 2}], "quantity_basis": "STATED_BY_SIZE"},
        }
        log.write("\n9.5. Галина answers every line, through SECOND:")
        answer_all(halyna, shared_list, shared_answers, via=second_id, log=log)
        by_manager = approve(halyna, shared_list, via=second_id)
        log.check(by_manager.status_code == 403, f"Галина, a manager, may not approve it ({said(by_manager)})")
        by_owner = approve(owner, shared_list, via=second_id)
        log.check(by_owner.status_code == 200, f"9.6. the owner approves it through SECOND ({said(by_owner)})")
        opened = {"MAIN": shared_main.on_hand(oksana), "SECOND": shared_second.on_hand(tetiana)}
        log.check(opened["MAIN"] == opened["SECOND"] and sum(opened["MAIN"].values()) == 9,
                  f"both stores' sellers see the same 9 coats in the shared warehouse: {opened['MAIN']}")
        trade = {"MAIN, Оксана": sold(oksana, shared_main.sale(choc, choc_sizes["M"])),
                 "SECOND, Тетяна": sold(tetiana, shared_second.sale(beige, beige_sizes["M"]))}
        log.check(all(r.status_code == 201 for r in trade.values()),
                  "9.8. then each store sells from it: " + "; ".join(f"{k} {r.status_code}" for k, r in trade.items()))
        shared_after = shared_main.on_hand(owner)

        # --- step 6 again: the second store's own warehouse ------------------
        log.write("\n## Step 6 again, later: the second store has a warehouse of its own\n\nThe runbook: «Add "
                  "`--with-child-warehouse` if the second store has a warehouse of its own… The seed is safe to run "
                  "again: it keeps what exists.» Here the owner says so once the shops trade.")
        before_seed = locations()
        server.sh(SEED + " \\\n  --with-child-warehouse", title="6. The seed again, with --with-child-warehouse")
        after_seed = locations()
        added_rows = sorted(set(after_seed.splitlines()) - set(before_seed.splitlines()))
        log.check(len(added_rows) == 1 and added_rows[0].startswith("BOOTSTRAP-CHILD ")
                  and added_rows[0].split()[1] != "-" and set(before_seed.splitlines()) <= set(after_seed.splitlines()),
                  f"one warehouse added, controlled by a store; the others as they were: {added_rows}")
        log.check(shared_main.on_hand(owner) == shared_after, "the shared warehouse's stock is as it was")
        child_id = server.psql("SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';",
                               title="The child's warehouse")
        child = Place(second_id, child_id)
        offered = {"the owner": sorted(warehouses(owner, second_id)),
                   "Галина": sorted(warehouses(halyna, second_id)),
                   "Тетяна": sorted(warehouses(tetiana, second_id))}
        log.write(f"\nWhat SECOND offers each phone: {offered}")
        log.check("BOOTSTRAP-CHILD" not in offered["the owner"] and "BOOTSTRAP-CHILD" not in offered["Галина"],
                  "the owner and the manager of every store are not offered it: their roles are network-wide")
        child_row = warehouses(tetiana, second_id).get("BOOTSTRAP-CHILD", {})
        log.check(child_row.get("name") == "Власний склад другого магазину" and child_row.get("awaiting_first_stock"),
                  f"Тетяна, a seller in SECOND itself, is offered it, awaiting its first stock: "
                  f"«{child_row.get('name')}», awaiting {child_row.get('awaiting_first_stock')}")
        log.check("BOOTSTRAP-CHILD" not in warehouses(oksana, main_id), "MAIN offers Оксана no such warehouse")

        # --- step 7 again: a manager in SECOND alone ------------------------
        log.write("\n## Step 7 again: a manager in SECOND alone")
        not_hers = halyna.call("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "location_id": child_id,
            "file": CHILD_FILE, "file_name": "zoshyt-tc.json"})
        log.check(not_hers.status_code == 403 and "PRIVATE_WAREHOUSE" in refusal(not_hers),
                  f"Галина, the manager of every store, may not start its list ({said(not_hers)})")
        server.sh(grant(LINA_TG, "--store SECOND", "MANAGER", "Ліна") + "\n"
                  "docker compose run --rm --no-deps api python -m scripts.people list",
                  title="7. A manager in SECOND alone, on the owner's word")
        lina = Phone(LINA_TG, "Ліна")
        log.check(sorted(stores_of(lina)) == ["SECOND"] and "BOOTSTRAP-CHILD" in warehouses(lina, second_id),
                  "Ліна works in SECOND alone, and is offered its own warehouse")

        # --- step 9, the child's own warehouse ------------------------------
        log.write("\n## Step 9: the second store's own warehouse (Q5)")
        marcel = lina.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m_variant, m_sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        log.write("\n9.3. Ліна creates «Марсель чорний» (48, 50, 52) in «Каталог», through SECOND.")
        child_started = lina.call("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": second_id, "location_id": child_id,
            "file": CHILD_FILE, "file_name": "zoshyt-tc.json"})
        log.check(child_started.status_code == 201, f"9.4. Ліна starts its list with zoshyt-tc.json "
                                                    f"({said(child_started)})")
        child_list = child_started.json()["snapshot_id"]
        seen_lists = {"the owner": [l["snapshot_id"] for l in owner.get(f"/api/v1/snapshots?store_id={second_id}")["items"]],
                      "Галина": [l["snapshot_id"] for l in halyna.get(f"/api/v1/snapshots?store_id={second_id}")["items"]],
                      "Ліна": [l["snapshot_id"] for l in lina.get(f"/api/v1/snapshots?store_id={second_id}")["items"]]}
        log.write(f"\nThe lists SECOND shows: {{the owner: {len(seen_lists['the owner'])}, Галина: "
                  f"{len(seen_lists['Галина'])}, Ліна: {len(seen_lists['Ліна'])}}}")
        log.check(child_list in seen_lists["Ліна"] and child_list not in seen_lists["Галина"],
                  "«Початкові залишки» through SECOND show the child's list to Ліна, not to Галина")
        log.check(child_list not in seen_lists["the owner"],
                  "nor to the owner, whose role is network-wide")
        unread = owner.call("GET", f"/api/v1/snapshots/{child_list}?store_id={second_id}")
        log.check(unread.status_code == 403 and "PRIVATE_WAREHOUSE" in refusal(unread),
                  f"the owner may not open it either ({said(unread)})")
        child_answers = {
            "Марсель чорний 48 2 шт 2100": {"allocations": [{"product_variant_id": m_variant, "size_id": m_sizes["48"],
                                                             "quantity": 2}], "quantity_basis": "STATED"},
            "Марсель чорний 50-1 52-1": {"allocations": [{"product_variant_id": m_variant, "size_id": m_sizes[c],
                                                          "quantity": 1} for c in ("50", "52")],
                                         "quantity_basis": "STATED_BY_SIZE"},
        }
        log.write("\n9.5. Ліна answers every line:")
        answer_all(lina, child_list, child_answers, via=None, log=log)
        refused = {"Ліна, a manager": approve(lina, child_list, via=second_id),
                   "the owner, network-wide": approve(owner, child_list, via=second_id, reader=lina)}
        log.check(all(r.status_code in (403, 404) for r in refused.values()),
                  "9.6. neither may approve it: " + "; ".join(f"{k}: {said(r)}" for k, r in refused.items()))
        server.sh(grant(OWNER_TG, "--store SECOND", "OWNER") + "\n"
                  "docker compose run --rm --no-deps api python -m scripts.people list",
                  title="7. The owner's own role in SECOND (step 6: «Even the owner reaches it only with a role in "
                        "SECOND itself»)")
        approved = approve(owner, child_list, via=second_id)
        log.check(approved.status_code == 200, f"9.6. then the owner approves it, at once, without signing in "
                                               f"again ({said(approved)})")
        log.check("BOOTSTRAP-CHILD" in warehouses(owner, second_id), "and is offered the warehouse in SECOND")
        child_opened = child.on_hand(lina)
        log.check(sum(child_opened.values()) == 4, f"«Залишки» there hold the list's 4 suits: {child_opened}")
        log.check(not warehouses(tetiana, second_id)["BOOTSTRAP-CHILD"]["awaiting_first_stock"],
                  "the till no longer says to sell on paper there")
        when = (datetime.now(KYIV) - timedelta(days=2)).strftime("%Y-%m-%dT17:10")
        paper = sold(tetiana, child.sale(m_variant, m_sizes["48"], price="2100.00",
                                         outage={"first_days": True, "sold_at": when}))
        log.check(paper.status_code == 201 and (paper.json().get("outage") or {}).get("first_days") is True,
                  f"9.7. Тетяна types a first days' paper sale there, {when}, «з паперу» ({said(paper) if paper.status_code != 201 else 201}; "
                  f"mark {paper.json().get('outage') if paper.status_code == 201 else '-'})")
        sale_here = sold(tetiana, child.sale(m_variant, m_sizes["50"], price="2100.00"))
        log.check(sale_here.status_code == 201, f"9.8. then sells from it ({sale_here.status_code})")
        no_halyna = received(halyna, child.receipt(m_variant, m_sizes["52"], 1))
        log.check(no_halyna.status_code == 403 and "PRIVATE_WAREHOUSE" in refusal(no_halyna),
                  f"Галина may not receive a delivery there ({said(no_halyna)})")
        delivery = received(lina, child.receipt(m_variant, m_sizes["52"], 2))
        log.check(delivery.status_code == 201, f"Ліна receives a delivery of 2 there ({said(delivery) if delivery.status_code != 201 else 201})")
        main_sale_child = sold(oksana, Place(main_id, child_id).sale(m_variant, m_sizes["52"]))
        log.check(main_sale_child.status_code in (403, 404, 409, 422),
                  f"a sale in MAIN from it is refused ({said(main_sale_child)})")

        # --- step 6 a third time --------------------------------------------
        log.write("\n## Step 6 a third time: the seed again, as written with the flag")
        stock_before = {"shared": shared_main.on_hand(owner), "child": child.on_hand(owner)}
        rows_before = locations()
        def people() -> list[str]:
            # Compose's own lines name each run's container, a new name each time.
            listed = server.sh("docker compose run --rm --no-deps api python -m scripts.people list",
                               title="people list").stdout.splitlines()
            return [line for line in listed if not line.strip().startswith("Container ")]

        people_before = people()
        server.sh(SEED + " \\\n  --with-child-warehouse", title="6. The seed a third time")
        log.check(locations() == rows_before, "the same warehouses, controlled as they were")
        log.check({"shared": shared_main.on_hand(owner), "child": child.on_hand(owner)} == stock_before,
                  "the same stock in both")
        log.check(people() == people_before and len(people_before) == 11, "the same people, in the same stores")

        # --- step 10 --------------------------------------------------------
        log.write("\n## Step 10: check it, through every phone")
        final = {"shared, from MAIN": shared_main.on_hand(oksana), "shared, from SECOND": shared_second.on_hand(tetiana),
                 "the child's, the owner": child.on_hand(owner), "the child's, Тетяна": child.on_hand(tetiana)}
        log.write(f"\n{json.dumps(final, ensure_ascii=False)}")
        log.check(final["shared, from MAIN"] == final["shared, from SECOND"] and sum(final["shared, from MAIN"].values()) == 7,
                  "the shared warehouse: the list's 9 less a sale in each store, the same from both")
        log.check(final["the child's, the owner"] == final["the child's, Тетяна"]
                  and sorted((k.split()[-1], v) for k, v in final["the child's, the owner"].items())
                  == [("48", 1), ("52", 3)],
                  "the child's: the list's 4, less the paper sale and a sale, plus a delivery of 2")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        if server is not None:
            try:
                server.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None)
            except Exception as error:  # noqa: BLE001
                log.write(f"\nCould not remove: {error!r}")
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

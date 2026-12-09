"""Three cases the restore rehearsal of 2026-12-06 listed as not rehearsed,
rehearsed on 2026-12-07 with the runbooks as they stand at main:

1. **A customer erased since the night whose debt was then returned, not
   paid.** Галина Повернена owes on a sale in parts at the night. Since:
   the coat is returned at the till, which settles the debt (500 back in
   cash), and her data is erased on request. Going back to the night brings
   the debt back open, with her name; restoring's step 7 is pressed, and
   then the return is recorded again.
2. **A forgotten sign-out, run.** Оксана's phone is lost since the night
   and signed out. Going back whole on the same server, as the server
   runbook prints it, step 8's query lists the sign-out, and at its second
   `# here` the owner makes every other line again but forgets that one.
   The lost phone works again; the listing kept from the old database
   brings it to light, and the sign-out made then refuses the phone.
3. **The old database gone on the same server**, a failed disk. Another
   night, then since it Ніна's phone lost twice (each signed out) and Віра
   given `MAIN`. The database's volume is lost while the server runs. The
   administrator's checks ("When the server does not answer"), then going
   back whole on the same server, the block as printed, run in its three
   parts; the owner repeats what they remember (one lost phone of Ніна's),
   the people's list read to them. Then what a sign-out made once does to a
   person signed out twice since the night; the backups the block and the
   night left on the server, and restoring's step 1 read on the owner's
   computer.

One server at main throughout: nothing here is about versions. Compose
project `birka-restore-check`, Caddy on this Mac's loopback (58180/58543),
nothing else published, the containers on an internal network. The drawer
rehearsal lives in `birka-edge-check` (58080/58443) until 9 December: this
one keeps out of its project, ports and volumes, and refuses to start
between 05:00 and 07:30 Kyiv, when that one crosses 06:00. The owner's
backup key is made with the ops image already on this Mac
(`birka-edge-check-ops`, `--network none`), as the earlier rehearsals made
it. The phones are the API through Caddy, signed in as Telegram signs them,
with the tests' fake bot token. Test secrets are made for the run and kept
out of the log. This project's images are removed at the end; the build
cache stays.

Usage: rehearse_restore_gaps.py <evidence dir>   (Python 3.10+, httpx)
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import sys
import textwrap
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The 2026-12-06 rehearsal's helpers; loading it gives the install's shell
# and phones this project and its ports, as it gave its own.
deeper = _load("restore_deeper", HERE.parent / "2026-12-06-restore-deeper/rehearse_restore_deeper.py")
install, second = deeper.install, deeper.second
PROJECT, HTTP, HTTPS, OVERRIDE, VOLUME, READY = (deeper.PROJECT, deeper.HTTP, deeper.HTTPS, deeper.OVERRIDE,
                                                 deeper.VOLUME, deeper.READY)
assert install.PROJECT == PROJECT == "birka-restore-check" and install.HTTPS == HTTPS == 58543
Log, Server, Phone, Shop, collect, nights = (install.Log, install.Server, install.Phone, install.Shop,
                                             install.collect, install.nights)
REPO, HOME, DOCKER_BIN, BOT_TOKEN = install.REPO, install.HOME, install.DOCKER_BIN, install.BOT_TOKEN
OWNER_TG, SELLER_TG, FILE_1 = install.OWNER_TG, install.SELLER_TG, install.FILE_1
SEED, grant, said = second.SEED, second.grant, second.said
NINA_TG, VIRA_TG, LARYSA_TG = deeper.NINA_TG, deeper.VIRA_TG, deeper.LARYSA_TG
running, customers, debt, erase, stores_of, roles_in, taken_at, open_night, people, LIST, ERASED, ACCESS, not_now = (
    deeper.running, deeper.customers, deeper.debt, deeper.erase, deeper.stores_of, deeper.roles_in,
    deeper.taken_at, deeper.open_night, deeper.people, deeper.LIST, deeper.ERASED, deeper.ACCESS, deeper.not_now)
HEAD = "0041"
WORK = HOME / ".cache/birka-runtime/rehearsal-restore-gaps-1207"
deeper.WORK = WORK
RUNBOOK = REPO / ".ai/project-memory/server-runbook.md"
NIGHT = "docker compose --profile ops run --rm ops\ncat backups/last-run.json; echo"


def way_three(srv: Path, commit: str) -> list[str]:
    """Going back 3, on the same server: the block as the runbook prints it,
    for this server (its path, its volume, Caddy's loopback port), the code
    the night was taken with being main, cut at its two `# here` lines."""
    text = RUNBOOK.read_text()
    bullet = text.split("**On the same server**", 1)[1]
    block = textwrap.dedent(bullet.split("```sh\n", 1)[1].split("```", 1)[0])
    block = (block.replace("/srv/birka", str(srv))
             .replace("<the previous release commit>", commit)
             .replace("birka_db_data", VOLUME)
             .replace("curl -fsS ", "curl -kfsS ")
             .replace("https://<domain>/", f"https://localhost:{HTTPS}/"))
    parts, current = [], []
    for line in block.splitlines():
        if line.startswith("# here"):
            parts.append("\n".join(current))
            current = []
        else:
            current.append(line)
    parts.append("\n".join(current))
    return parts


def maybe(server: Server, sql: str, *, title: str):
    """A query that may find no table: its output and exit, whatever they are."""
    return server.sh("docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -At' <<'SQL'\n"
                     f"{sql}\nSQL", title=title, expect=None)


def epochs(server: Server, *people_tg: int) -> dict[int, int]:
    rows = server.psql("SELECT telegram_user_id, session_epoch FROM app_user WHERE telegram_user_id IN ("
                       + ", ".join(str(p) for p in people_tg) + ") ORDER BY telegram_user_id;",
                       title="Each person's sign-in epoch on this server (`app_user.session_epoch`)")
    return {int(l.split("|")[0]): int(l.split("|")[1]) for l in rows.splitlines() if l}


def owed(owner: Phone, store: str) -> dict:
    """What the store is owed, as «Покупці»'s line and «Сьогодні» read it."""
    body = owner.get(f"/api/v1/credits/summary?store_id={store}")
    return {"owed": body["owed"], "customers": body["customers"], "debts": body["debts"]}


def status_of(owner: Phone, credit: str) -> str:
    return owner.get(f"/api/v1/credits/{credit}")["status"]


def give_back(phone: Phone, sale: dict) -> tuple[int, dict]:
    """The whole sale returned at the till, the coat back on the rail, the
    cash part handed back in cash."""
    answer = phone.call("POST", f"/api/v1/sales/{sale['id']}/refunds", {
        "command_id": str(uuid.uuid4()), "payment_method": "CASH",
        "lines": [{"sale_item_id": sale["items"][0]["id"], "quantity": 1, "restock": True, "condition": "INTACT"}],
    }, key=True)
    return answer.status_code, (answer.json().get("credit") or {}) if answer.status_code == 201 else {}


def answers(phone: Phone, store: str) -> dict[str, int]:
    return {"/me": phone.call("GET", "/api/v1/me").status_code,
            "«Покупці»": phone.call("GET", f"/api/v1/credits/customers?store_id={store}&limit=50").status_code}


def files_in(where: Path) -> list[str]:
    return sorted(p.name for p in where.iterdir() if p.name.startswith(("birka-", "last-run")))


def ok_nights(where: Path) -> list[str]:
    """Restoring for real's step 1, read on a directory of nights: each night
    whose `birka-<time>.drill.json` says `"ok": true`, oldest first."""
    found = []
    for drill in sorted(where.rglob("birka-*Z.drill.json")):
        try:
            if json.loads(drill.read_text()).get("ok") is True:
                found.append(drill.name.removesuffix(".drill.json"))
        except ValueError:
            pass
    return found


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    if (why := not_now()) is not None:
        print(f"Not started: {why}.", file=sys.stderr)
        return 2
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    srv = WORK / "server/srv/birka"
    server: Server | None = Server(log, srv, override)
    assert server.shell["COMPOSE_PROJECT_NAME"] == PROJECT and f":{HTTPS}:" in OVERRIDE and "58443" not in OVERRIDE
    log.write(f"# Rehearsal: a returned debt erased since the night, a forgotten sign-out, and the old database gone "
              f"on the same server\n\nOne server at main, `{new}` (schema `{HEAD}`); started "
              f"{time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose project `{PROJECT}`, Caddy on loopback "
              f"{HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of the compose network but "
              "Caddy's loopback.")
    try:
        # --- part 1: installed and used -----------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`, and used")
        keygen = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age-keygen", "birka-edge-check-ops",
                                 "-o", "/owner/birka-backup-key.txt"], capture_output=True, text=True, check=True)
        recipient = next(l.split(": ", 1)[1].strip() for l in (keygen.stderr + keygen.stdout).splitlines()
                         if "public key:" in l.lower())
        log.secrets.append(next(l for l in (owner_pc / "birka-backup-key.txt").read_text().splitlines()
                                if l.startswith("AGE-SECRET-KEY")))
        subprocess.run(["git", "clone", "-q", str(REPO), str(srv)], check=True)
        subprocess.run(["git", "-C", str(srv), "checkout", "-q", "--detach", new], check=True)
        server.sh("cp .env.example .env && chmod 600 .env", title="Install step 2: .env from the example", release=False)
        made = {k: server.sh(f"openssl rand -base64 {n}", title=f"{k}: `openssl rand -base64 {n}`", release=False,
                             tail=0).stdout.strip()
                for k, n in (("POSTGRES_PASSWORD", 32), ("BIRKA_APP_DB_PASSWORD", 32), ("BIRKA_SESSION_SECRET", 48))}
        log.secrets.extend(made.values())
        for key, value in {"BIRKA_APP_ENV": "production", "BIRKA_DOMAIN": "localhost", **made,
                           "BIRKA_TELEGRAM_BOT_TOKEN": BOT_TOKEN, "BIRKA_BACKUP_AGE_RECIPIENTS": recipient,
                           "BIRKA_SENTRY_DSN": ""}.items():
            server.set_env(key, value)
        server.sh("docker compose build\n"
                  "docker compose --profile ops build ops\n"
                  "docker compose up -d --wait db\n"
                  "docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
                  "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role\n"
                  "mkdir -p backups\n"
                  "docker compose up -d\n"
                  f"{READY}",
                  title=f"Install steps 3, 4 and 8's directory, at `{new}`", timeout=2400, tail=12)
        log.check(running(server) == (new, f"{HEAD}/{HEAD}"), f"the API runs `{new}` on schema `{HEAD}`")
        server.sh(SEED + "\n"
                  + grant(SELLER_TG, "--store MAIN", "SELLER", "Оксана") + "\n"
                  + grant(NINA_TG, "--store MAIN", "SELLER", "Ніна") + "\n"
                  + grant(LARYSA_TG, "--store MAIN", "MANAGER", "Лариса") + "\n"
                  + LIST,
                  title="Install steps 6 and 7: the owner and the places; Оксана and Ніна, sellers of MAIN; Лариса, "
                        "its manager")
        owner = Phone(OWNER_TG, "Власниця")
        shop = Shop(owner)
        models = {}
        for colour, sizes in (("шоколад", ["M", "L"]), ("бежевий", ["S", "M", "L", "XL"])):
            body = owner.ok("POST", "/api/v1/catalog/products", {
                "store_id": shop.store, "concept": f"Лоран {colour}", "variant": {"color": colour},
                "sizes": [{"system": "ALPHA", "code": c} for c in sizes]}, key=True, expect=201)
            models[colour] = (body["product_variant_id"], {s["code"]: s["size_id"] for s in body["sizes"]})
        choc, choc_sizes = models["шоколад"]
        beige, beige_sizes = models["бежевий"]
        listed = owner.ok("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": shop.store, "location_id": shop.warehouse,
            "file": FILE_1, "file_name": "zoshyt-1.json"}, expect=201)
        lines_answered = {
            "Лоран шоколад M 3 шт 1850": {"allocations": [{"product_variant_id": choc, "size_id": choc_sizes["M"],
                                                           "quantity": 3}], "quantity_basis": "STATED"},
            "Лоран бежевий S-1 M-2 L-1": {"allocations": [{"product_variant_id": beige, "size_id": beige_sizes[c],
                                                           "quantity": n} for c, n in (("S", 1), ("M", 2), ("L", 1))],
                                          "quantity_basis": "STATED_BY_SIZE"},
            "Разом 7 шт": {"skip_reason": "Підсумок сторінки, не товар"},
        }
        for line in owner.get(f"/api/v1/snapshots/{listed['snapshot_id']}/lines?limit=100")["items"]:
            owner.ok("PUT", f"/api/v1/snapshots/{listed['snapshot_id']}/lines/{line['line_no']}",
                     lines_answered[line["raw_text"]])
        revision = owner.get(f"/api/v1/snapshots/{listed['snapshot_id']}")["review_revision"]
        owner.ok("POST", f"/api/v1/snapshots/{listed['snapshot_id']}/approve", {"expected_review_revision": revision})
        for variant, size, n in ((choc, choc_sizes["M"], 10), (choc, choc_sizes["L"], 10),
                                 (beige, beige_sizes["M"], 10), (beige, beige_sizes["L"], 10)):
            owner.ok("POST", "/api/v1/inventory/receipts", shop.receipt(variant, size, n), key=True, expect=201)
        galyna_sale = owner.ok("POST", "/api/v1/sales", shop.sale_body(beige, beige_sizes["L"], price="2000.00", credit={
            "customer_name": "Галина Повернена", "customer_phone": "0671110005", "paid_now": "500.00"}), key=True,
            expect=201)
        galyna = galyna_sale["credit"]["credit_id"]
        oksana = Phone(SELLER_TG, "Оксана")
        nina = Phone(NINA_TG, "Ніна")
        at_start = {"debt": debt(owner, galyna), "status": status_of(owner, galyna), "owed": owed(owner, shop.store)}
        beige_l = "Лоран бежевий бежевий L"
        log.write(f"\nUsed through the API: an opening list of 7 approved; deliveries; Галина Повернена's sale in parts "
                  f"of 2 000, 500 paid. {at_start}; on hand: {shop.on_hand()}")
        log.check(at_start["debt"] == ("Галина Повернена", "1500.00") and at_start["status"] == "OPEN"
                  and at_start["owed"] == {"owed": "1500.00", "customers": 1, "debts": 1}
                  and oksana.signed_in == 200 and nina.signed_in == 200,
                  "Галина owes 1 500, open; the store is owed 1 500 by one customer; Оксана's and Ніна's phones "
                  "signed in")

        # --- part 2: the night ---------------------------------------------------
        log.write("\n# Part 2. The night (cron's command, by hand); the owner's computer collects it")
        server.sh(NIGHT, title="The night")
        night_1 = nights(server.infra / "backups")[-1]
        at_night = {"sales": shop.sales(), "on_hand": shop.on_hand()}
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night_1 in nights(collected), f"the owner's computer holds {night_1}")

        # --- part 3: since the night ---------------------------------------------
        log.write("\n# Part 3. Since the night: Галина's coat returned and her data erased; Оксана's phone lost; "
                  "access changed; one more sale")
        time.sleep(2)
        code, settled = give_back(nina, galyna_sale)
        log.check(code == 201 and settled == {"debt_reduced": "1500.00", "cash_back": "500.00", "owed_after": "0.00"},
                  f"Ніна takes the coat back at the till ({code}): the debt lowered by 1 500, 500 handed back in cash, "
                  f"nothing owed: {settled}")
        erased_since = erase(owner, galyna)
        log.check(status_of(owner, galyna) == "SETTLED" and erased_since == "erased 1, still open 0"
                  and debt(owner, galyna) == ("—", "0.00"),
                  f"the debt settled by the return; erased on request ({erased_since}); no name on it")
        since_1 = "\n".join((
            people("sign-out", SELLER_TG),
            grant(NINA_TG, "--store SECOND", "SELLER"),
            grant(LARYSA_TG, "--store MAIN", "SELLER"),
            LIST,
        ))
        server.sh(since_1, title="On the owner's word: Оксана's phone lost (sign-out); Ніна given SECOND; Лариса made "
                                 "a seller")
        owner.ok("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["L"]), key=True, expect=201)
        left = {"sales": shop.sales(), "on_hand": shop.on_hand(), "owed": owed(owner, shop.store),
                "«Покупці»": customers(owner, shop.store)[1]}
        log.check(answers(oksana, shop.store) == {"/me": 401, "«Покупці»": 401}
                  and stores_of(NINA_TG, "Ніна") == ["MAIN", "SECOND"]
                  and left["owed"] == {"owed": "0.00", "customers": 0, "debts": 0} and left["«Покупці»"] == ["—"],
                  f"on the server being left: Оксана's lost phone refused; Ніна has SECOND; nothing owed; «Покупці» "
                  f"names nobody: {left}")
        before = epochs(server, SELLER_TG, NINA_TG)
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the nights")
        dump = open_night(log, owner_pc, collected, night_1)
        shutil.copy(dump, server.infra / "backups/birka.dump")

        # --- part 4: going back whole, the sign-out forgotten ---------------------
        log.write("\n# Part 4. Going back, 3, on the same server, to the night: the block as the runbook prints it; "
                  "at its second `# here` the owner forgets the sign-out")
        parts = way_three(srv, new)
        log.check(len(parts) == 3, f"the block has its two `# here` lines ({len(parts)} parts)")
        server.sh(parts[0], title="Going back 3, the block to its first `# here`", timeout=2400, tail=12)
        taken = taken_at(night_1)
        erased_rows = server.psql(ERASED.format(taken=taken), title="Here, while the database can still be read: "
                                                                    "restoring for real's step 7, its first query")
        listing = server.psql(ACCESS.format(taken=taken), title="And step 8's query: the listing the administrator "
                                                                "keeps")
        erased_ids = [l.split("|")[0] for l in erased_rows.splitlines() if l]
        actions = [l.split("|")[1] for l in listing.splitlines() if l]
        log.check(erased_ids == [galyna], f"step 7 lists Галина's erasure ({len(erased_ids)})")
        log.check(actions[:1] == ["people.signed_out"] and len(actions) == 3,
                  f"step 8 lists the sign-out first, then the two grants: {actions}")
        server.sh(parts[1], title="The block, to its second `# here`: the database removed, restored, its rights",
                  timeout=1200, tail=12)
        server.sh("\n".join((grant(NINA_TG, "--store SECOND", "SELLER"), grant(LARYSA_TG, "--store MAIN", "SELLER"),
                             LIST)),
                  title="Here, before the API starts: step 8's people, made again on the owner's word, but not the "
                        "sign-out: forgotten")
        server.sh(parts[2], title="The block's end: start, readiness", timeout=600, tail=6)
        log.check(running(server) == (new, f"{HEAD}/{HEAD}"), f"the API runs `{new}` on schema `{HEAD}`")
        owner = Phone(OWNER_TG, "Власниця")
        log.check(shop.sales() == at_night["sales"] and shop.on_hand() == at_night["on_hand"],
                  f"the night's ledger: the return and the sale since are gone ({shop.sales()} sales)")

        # Case 2: the lost phone, working again.
        log.write("\n## The lost phone, its sign-out forgotten")
        lost_reads = customers(oksana, shop.store)
        lost_sale = oksana.call("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["M"]), key=True)
        log.check(answers(oksana, shop.store)["/me"] == 200 and lost_reads == (200, ["Галина Повернена"])
                  and lost_sale.status_code == 201,
                  f"Оксана's lost phone works again: it reads «Покупці» with the name erased since ({lost_reads}) "
                  f"and sells ({lost_sale.status_code})")
        seller = server.psql(f"SELECT u.display_name FROM sale s JOIN app_user u ON u.id = s.seller_user_id "
                             f"WHERE s.id = '{lost_sale.json()['id']}';",
                             title="Whose name the lost phone's sale carries")
        log.write(f"\nThe lost phone's sale is recorded as {seller!r}'s.")

        # Case 1: the returned debt, open again.
        log.write("\n## Step 7, the rest: Галина's debt, returned since the night, open again")
        named = server.psql(f"SELECT id, customer_name FROM customer_credit WHERE id = '{galyna}';",
                            title="7. On the restored database, the name of the one listed")
        reopened = {"debt": debt(owner, galyna), "status": status_of(owner, galyna), "owed": owed(owner, shop.store)}
        pressed = erase(owner, galyna)
        seen = {"the owner's «Покупці»": customers(owner, shop.store),
                "Ніна's «Покупці»": customers(nina, shop.store)}
        log.check(named.endswith("|Галина Повернена") and reopened["debt"] == ("Галина Повернена", "1500.00")
                  and reopened["status"] == "OPEN"
                  and reopened["owed"] == {"owed": "1500.00", "customers": 1, "debts": 1}
                  and pressed.startswith("422") and "STILL_OWED" in pressed
                  and all(v == (200, ["Галина Повернена"]) for v in seen.values()),
                  f"the debt is open again with her name, 1 500 owed, and the store owed 1 500 by one customer "
                  f"({reopened}); «Стерти дані покупця» refused ({pressed}); «Покупці» names her to the owner and to "
                  f"Ніна, a seller: {seen}")
        on_rail = shop.on_hand().get(beige_l, 0)
        code, settled = give_back(nina, galyna_sale)
        again = erase(owner, galyna)
        log.check(code == 201 and settled == {"debt_reduced": "1500.00", "cash_back": "500.00", "owed_after": "0.00"}
                  and shop.on_hand().get(beige_l, 0) == on_rail + 1 and status_of(owner, galyna) == "SETTLED"
                  and again == "erased 1, still open 0" and customers(owner, shop.store)[1] == ["—"]
                  and owed(owner, shop.store) == {"owed": "0.00", "customers": 0, "debts": 0},
                  f"the return recorded again at the till by Ніна ({code}, {settled}): the coat on the rail again, "
                  f"500 handed back in today's drawer, the debt settled; then one press erases her ({again}); "
                  "«Покупці» names nobody; nothing owed")

        # Case 2: brought to light, and made.
        log.write("\n## The forgotten sign-out, brought to light")
        log.write(f"\nThe listing kept from the old database, line by line, against what was made again at the "
                  f"second `# here` (two grants):\n\n```\n{listing}\n```")
        now_epochs = epochs(server, SELLER_TG, NINA_TG)
        listed_epoch = next(json.loads(l.split("|", 3)[3])["session_epoch"] for l in listing.splitlines()
                            if "|people.signed_out|" in l)
        log.check(now_epochs[SELLER_TG] < listed_epoch == before[SELLER_TG],
                  f"its `people.signed_out` line names Оксана (`session_epoch` {listed_epoch}); on the restored server "
                  f"hers is {now_epochs[SELLER_TG]}: the sign-out not made again")
        server.sh(people("sign-out", SELLER_TG), title="The sign-out, made now, with the server running")
        fresh = Phone(SELLER_TG, "Оксана")
        log.check(answers(oksana, shop.store) == {"/me": 401, "«Покупці»": 401} and fresh.signed_in == 200
                  and epochs(server, SELLER_TG)[SELLER_TG] >= listed_epoch,
                  "from its next request the lost phone is refused, «Покупці» too; Оксана signs in again on her new "
                  "phone")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- part 5: a night, changes, the disk fails -------------------------------
        log.write("\n# Part 5. A night; since it, Ніна's phone lost twice and Віра given MAIN; then the database's "
                  "disk fails")
        nina_a = Phone(NINA_TG, "Ніна")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night_2 = nights(server.infra / "backups")[-1]
        at_night_2 = {"sales": shop.sales(), "on_hand": shop.on_hand()}
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night_2 in nights(collected), f"the owner's computer holds {night_2}")
        time.sleep(2)
        server.sh(people("sign-out", NINA_TG), title="Ніна's phone lost: signed out")
        nina_b = Phone(NINA_TG, "Ніна")
        server.sh(people("sign-out", NINA_TG), title="Her new phone lost too: signed out again")
        nina_c = Phone(NINA_TG, "Ніна")
        server.sh(grant(VIRA_TG, "--store MAIN", "SELLER", "Віра") + "\n" + LIST, title="Віра given MAIN")
        owner.ok("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["L"]), key=True, expect=201)
        phones = {"A": nina_a, "B": nina_b, "C": nina_c}
        log.check({k: answers(p, shop.store)["/me"] for k, p in phones.items()} == {"A": 401, "B": 401, "C": 200}
                  and epochs(server, NINA_TG)[NINA_TG] == 2 and stores_of(VIRA_TG, "Віра") == ["MAIN"],
                  "Ніна's first two phones refused, the third works (her epoch 2); Віра in MAIN; one more sale")
        server.sh("docker compose stop db\ndocker compose rm -f db\n"
                  f"docker volume rm {VOLUME}",
                  title="The database's disk fails: its container and its volume gone, the rest of the server as it "
                        "was; the API and the watcher left running")

        log.write("\n## What the administrator checks (server runbook, when the server does not answer)")
        checked = server.sh("docker compose ps --format '{{.Service}} {{.State}} {{.Status}}'\n"
                            f"curl -ksS https://localhost:{HTTPS}/api/v1/ready; echo\n"
                            "docker compose logs --since 15m api | grep -o '\"event\": *\"[a-z_.]*\"' | sort | uniq -c\n"
                            "docker compose logs --since 15m db | tail -3\n"
                            "df -h / | tail -1\n"
                            f"docker volume ls --format '{{{{.Name}}}}' | grep '^{PROJECT}_' || echo 'no volume of "
                            f"{PROJECT}'",
                            title="1-4: `ps`, `ready` from outside, the logs, the disk; and the volumes",
                            expect=None, tail=40).stdout
        listed_services = {l.split()[0] for l in checked.splitlines()
                           if l.split() and l.split()[0] in ("db", "api", "backup-watch", "caddy", "web")}
        log.check("db" not in listed_services and "api" in listed_services and "database" in checked,
                  f"`ps` lists no database ({sorted(listed_services)}); readiness and the API's log name the database")

        # Restoring for real's steps 1-2 on the owner's computer.
        newest_ok = ok_nights(collected)[-1:]
        log.check(newest_ok == [night_2], f"restoring for real's step 1 on the owner's computer: the newest night "
                                          f"whose drill says ok is {newest_ok}")
        dump = open_night(log, owner_pc, collected, night_2)
        shutil.copy(dump, server.infra / "backups/birka.dump")
        before_block = files_in(server.infra / "backups")

        log.write("\n## Going back, 3, on the same server, the block as printed, the old database gone")
        parts = way_three(srv, new)
        first = server.sh(parts[0], title="Going back 3, the block to its first `# here`", expect=None, timeout=2400,
                          tail=25)
        if first.returncode != 0:
            log.write(f"\nThe block stopped at a failing line (exit {first.returncode}). The administrator reads it "
                      "and runs the rest of this part, without the backup of the state being left:")
            rest = "\n".join(l for l in parts[0].splitlines() if "run --rm ops" not in l)
            server.sh(rest, title="Going back 3, its first part, the backup line left out", timeout=2400, tail=12)
        after_block = files_in(server.infra / "backups")
        log.write(f"\nThe server's `backups/` before the block: {before_block}\n\nand after its first part: "
                  f"{after_block}\n\n`last-run.json` now: "
                  f"{(server.infra / 'backups/last-run.json').read_text().strip()[:1500] if (server.infra / 'backups/last-run.json').exists() else '(none)'}")
        q7 = maybe(server, ERASED.format(taken=taken_at(night_2)), title="Here: restoring for real's step 7, its first "
                                                                         "query, on the database there is now")
        q8 = maybe(server, ACCESS.format(taken=taken_at(night_2)), title="And step 8's query")
        log.write(f"\nStep 7's query: exit {q7.returncode}; step 8's: exit {q8.returncode}. Nothing to list from: "
                  "the owner repeats what they remember.")
        server.sh(parts[1], title="The block, to its second `# here`: the database removed, restored, its rights",
                  timeout=1200, tail=12)
        server.sh(people("sign-out", NINA_TG) + "\n" + LIST,
                  title="Here, before the API starts: what the owner remembers (Ніна's phone was lost: signed out once), "
                        "and the people's list read to them")
        listed_people = server.sh(LIST, title="The people's list, as read to the owner").stdout
        roles = roles_in(listed_people)
        log.write(f"\nRead: {json.dumps(roles, ensure_ascii=False)}. Віра has no line: the owner gives her MAIN again. "
                  "Asked whether any phone was lost since the night, the owner names Ніна's, made already.")
        server.sh(grant(VIRA_TG, "--store MAIN", "SELLER", "Віра"), title="Віра given MAIN again")
        server.sh(parts[2], title="The block's end: start, readiness", timeout=600, tail=6)
        log.check(running(server) == (new, f"{HEAD}/{HEAD}"), f"the API runs `{new}` on schema `{HEAD}`")
        owner = Phone(OWNER_TG, "Власниця")
        restored = {"sales": shop.sales(), "on_hand": shop.on_hand()}
        log.check(restored == at_night_2, f"the second night's stock and sales are back, the sale since is not: "
                                          f"{restored}")
        once = {k: answers(p, shop.store)["/me"] for k, p in phones.items()}
        log.write(f"\nНіна signed out once on the restored server (epoch {epochs(server, NINA_TG)[NINA_TG]}): her "
                  f"phones answer {once}")
        log.check(once["A"] == 401 and once["C"] == 200 and stores_of(VIRA_TG, "Віра") == ["MAIN"],
                  "the first lost phone refused, the phone she holds works; Віра in MAIN")
        log.write(f"\n**Her second lost phone (B), signed in after the first sign-out, answers {once['B']}** "
                  f"({'works' if once['B'] == 200 else 'refused'}): one sign-out made again ends only the sign-ins "
                  "made before the first one.")
        server.sh(people("sign-out", NINA_TG), title="Ніна signed out a second time")
        twice = {k: answers(p, shop.store)["/me"] for k, p in phones.items()}
        server.sh(people("sign-out", NINA_TG), title="And a third time, one more than the losses since the night")
        thrice = {k: answers(p, shop.store)["/me"] for k, p in phones.items()}
        again_in = Phone(NINA_TG, "Ніна")
        log.check(twice == {"A": 401, "B": 401, "C": 200} and thrice == {"A": 401, "B": 401, "C": 401}
                  and again_in.signed_in == 200 and stores_of(NINA_TG, "Ніна") == ["MAIN", "SECOND"],
                  f"signed out twice, both lost phones refused and the one she holds works ({twice}); a third time, "
                  f"that one too ({thrice}), and it signs in again at once, with her stores")

        log.write("\n## Backups on the same server, after")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the nights")
        log.write(f"\nOn the owner's computer, each night whose drill says ok: {ok_nights(collected)}; every manifest: "
                  f"{nights(collected)}")
        later = {}
        for name in (n for n in nights(collected) if n > night_2):
            manifest = json.loads(next(collected.rglob(f"{name}.json")).read_text())
            later[name] = {"alembic_revision": manifest.get("alembic_revision"),
                           "rows": sum((manifest.get("tables") or {}).values())}
        log.write(f"\nNights later than the one restored, as their manifests describe them: {later or 'none'}")
        log.check(ok_nights(collected)[-1:] == [night_2],
                  f"after the block, restoring for real's step 1 on the owner's computer still picks the night "
                  f"restored ({ok_nights(collected)[-1:]})")
        server.sh("docker compose run --rm backup-watch python -m scripts.backup_watch --status; echo \"exit $?\"",
                  title="Step 9 on the same server: what the watcher says before a night runs here", expect=None)
        server.sh(NIGHT + "\ndocker compose run --rm backup-watch python -m scripts.backup_watch --status",
                  title="Step 9: the restored server's first night, and the watcher's status", expect=None)
        sold = owner.call("POST", "/api/v1/sales", shop.sale_body(choc, choc_sizes["L"]), key=True)
        log.check(sold.status_code == 201, f"a sale on the restored server ({sold.status_code})")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        if server is not None:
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

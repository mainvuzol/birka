"""Going back the other ways with pages of the app left open, and a page
left open past its session, rehearsed on 2026-12-04 with the server runbook
as it stands at main.

The phone's rehearsal of 2026-12-04 took pages of the app across `0041` and
back by the code alone. It listed as not rehearsed: going back by the
downgrade or whole with a page left open, and a page left open for hours.
This takes one server from main as it was on 2026-10-16 (`7d6835db`, #93,
schema `0040`) to main and back, with real pages open beside it:

1. **Installed at the old release**, used: the owner, three sellers, an
   opening list, deliveries, sales.
2. **A new version**, the block whole. The pages opened: the new page.
3. **Going back, 2: the downgrade**, while it is lossless, with the pages
   left open: Оксана's phone keeps a sale it never sent (no network);
   Дарина's a sale recorded whose answer was lost. After it, the pages left
   open resend them, sell, and type a first days' sale; reopened, the old
   page.
4. **Forward again**, the block whole, Ніна's page left open with its first
   days' sale still kept; the old pages left open sell.
5. **The downgrade asked again**, a «з паперу» sale on record: refused by
   `0041`; the pages left open sell on.
6. **Going back, 3: everything**, from the backup the last update took
   first, on the same server, with the pages left open: what was recorded
   since that backup is gone; a sale kept on a phone is sent again; the
   sessions hold.
7. **Fixed forward, then a page left open past its session.** The session's
   12 hours (owner, 2026-10-03) stand in as 3 minutes, set for the API alone
   in the rehearsal's own Compose file. Pages left open past it: one keeps a
   sale never sent, one a sale whose answer was lost, one keeps nothing.
   Reopened, the kept ones settle once.

Everything runs in the Compose project `birka-edge-check`, Caddy on this
Mac's loopback (58080/58443) and nothing else published; the containers sit
on an internal network. The phones are headless Chromium pages (the phone
rehearsal's `phones.mjs`), a Pixel 7's screen in Kyiv's time. Test secrets
are made for the run and kept out of the log. The install rehearsal's script
(2026-12-03) gives the log, the server's shell, the signed sign-in, the shop
and the owner's computer; the phone rehearsal's gives the pages.

Usage: rehearse_going_back_pages.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import json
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


pages = _load("phone_rehearsal", HERE.parent / "2026-12-04-phone-going-back/rehearse_phone_going_back.py")
install = pages.install

Log, Server, Phone, Shop, collect, nights = (install.Log, install.Server, install.Phone, install.Shop,
                                             install.collect, install.nights)
REPO, HOME, DOCKER_BIN, PROJECT = install.REPO, install.HOME, install.DOCKER_BIN, install.PROJECT
OWNER_TG, SELLER_TG, FILE_1, BOT_TOKEN = install.OWNER_TG, install.SELLER_TG, install.FILE_1, install.BOT_TOKEN
Phones, Hand, role, label, text, css, starts = (pages.Phones, pages.Hand, pages.role, pages.label, pages.text,
                                                pages.css, pages.starts)
ledger, plus, running, served, update = pages.ledger, pages.plus, pages.running, pages.served, pages.update
PAY, CASHIER_TG, NINA_TG, SELLERS = pages.PAY, pages.CASHIER_TG, pages.NINA_TG, pages.SELLERS
OLD, OLD_HEAD, NEW_HEAD, READY = pages.OLD, pages.OLD_HEAD, pages.NEW_HEAD, pages.READY
WORK = HOME / ".cache/birka-runtime/rehearsal-goback-pages-1204"
pages.WORK = WORK
VOLUME = f"{PROJECT}_db_data"   # birka_db_data on a server (`name: birka`)
TTL = 180                       # the session's 12 hours, standing in
ENDED = "Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті."
CHOC, BEIGE = "Лоран шоколад шоколад", "Лоран бежевий бежевий"


def new_sale(hand: Hand, model: str, size: str, price: str, *, offline: bool = False, lose: bool = False) -> None:
    """A cash sale at the new release's till."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
    hand.tap(role("group", model), role("button", starts(f"{size}, вільно")))
    hand.settled(role("dialog", "Кошик"))
    hand.type_in(price, role("dialog", "Кошик"), label("Ціна, грн"))
    hand.tap(role("dialog", "Кошик"), role("button", "Готово"))
    if offline:
        hand.offline(on=True)
    if lose:
        hand.lose(path="/api/v1/sales")
    hand.tap(PAY, role("button", "Готівка"))


def said(hand: Hand) -> list[str]:
    """The page's headings, alerts and statuses, as a person reads them."""
    screen = hand.screen(css("body"))
    return [l.strip() for l in screen.splitlines()
            if l.strip().startswith(("- alert", "- heading", "- status"))][:10]


def until_sent(hand: Hand, path: str = "POST /api/v1/sales", *, timeout: int = 75) -> list[str]:
    """The phone's calls until it has sent `path`."""
    calls: list[str] = []
    for _ in range(timeout):
        calls += hand.calls()
        if any(c.startswith(path) for c in calls):
            time.sleep(3)
            return calls + hand.calls()
        time.sleep(1)
    return calls


def held_seen(hand: Hand) -> None:
    """A sale whose answer was lost: the page shows it held, and the server
    has answered the lost request, before anything else moves."""
    hand.see(role("heading", "ще не підтверджено", exact=False), timeout=30000)
    for _ in range(30):
        if hand.lost():
            return
        time.sleep(0.5)


def kept(hand: Hand, kind: str = "sale-pending") -> bool:
    return any(kind in k for k in hand.storage())


def downgrade(server: Server, title: str, *, refused: bool) -> subprocess.CompletedProcess[str]:
    """Going back, 2, the block: the downgrade by the new code, then the old
    code. A refusal stops the block (`sh -e`) before the checkout."""
    srv = server.srv
    return server.sh(
        "docker compose --profile ops run --rm ops       # a backup first\n"
        f"docker compose --profile ops run --rm --no-deps ops alembic downgrade {OLD_HEAD}   # if this refuses, "
        "stop here\n"
        f"git -C {srv} checkout {OLD}\n"
        f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
        "docker compose build && docker compose --profile ops build ops\n"
        "docker compose up -d\n"
        f"{READY}",
        title=title, timeout=2400, tail=12, expect=None if refused else 0)


def night_names(server: Server) -> set[str]:
    return {p.name.removesuffix(".json") for p in (server.infra / "backups").glob("birka-*Z.json")}


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(install.OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: going back by the downgrade and whole, and a session's end, with pages left open\n\n"
              f"From `{OLD}` (main on 2026-10-16, schema `{OLD_HEAD}`) to main at `{new}` (`{NEW_HEAD}`) and back; "
              f"started {time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose project `{PROJECT}`; test secrets, the tests' "
              "fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium "
              "pages (`phones.mjs` of the phone rehearsal), a Pixel 7's screen in Kyiv's time, each with its own "
              "storage.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    try:
        # --- part 1: the old release, installed and used ---------------------
        log.write(f"\n# Part 1. The old release, `{OLD}`, installed and used")
        keygen = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age-keygen", "birka-edge-check-ops",
                                 "-o", "/owner/birka-backup-key.txt"], capture_output=True, text=True, check=True)
        recipient = next(l.split(": ", 1)[1].strip() for l in (keygen.stderr + keygen.stdout).splitlines()
                         if "public key:" in l.lower())
        log.secrets.append(next(l for l in (owner_pc / "birka-backup-key.txt").read_text().splitlines()
                                if l.startswith("AGE-SECRET-KEY")))
        subprocess.run(["git", "clone", "-q", str(REPO), str(srv)], check=True)
        subprocess.run(["git", "-C", str(srv), "checkout", "-q", "--detach", OLD], check=True)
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
                  title=f"Install steps 3, 4 and 8's directory, at `{OLD}`", timeout=2400, tail=12)
        log.check(running(server) == (OLD, "0040/0040"), f"the API runs `{OLD}` on schema `{OLD_HEAD}`")
        server.sh("docker compose run --rm --no-deps api python -m scripts.seed_organization \\\n"
                  f"  --telegram-user-id {OWNER_TG} --owner-name \"Власниця\" --org-name \"Репетиція\" \\\n"
                  "  --main-name \"Магазин на Ринку\" --second-name \"Магазин у ТЦ\"\n"
                  + "".join("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                            f"  --approved-by {OWNER_TG} --telegram-user-id {tg} --store MAIN --role SELLER "
                            f"--name \"{name}\"\n" for tg, name in SELLERS),
                  title="Install steps 6 and 7: the owner, the places, three sellers")
        owner = Phone(OWNER_TG, "Власниця")
        shop = Shop(owner)
        models = {}
        for concept, colour, sizes in (("Лоран", "шоколад", ["M", "L"]), ("Лоран", "бежевий", ["S", "M", "L", "XL"])):
            body = owner.ok("POST", "/api/v1/catalog/products", {
                "store_id": shop.store, "concept": f"{concept} {colour}", "variant": {"color": colour},
                "sizes": [{"system": "ALPHA", "code": c} for c in sizes]}, key=True, expect=201)
            models[colour] = (body["product_variant_id"], {s["code"]: s["size_id"] for s in body["sizes"]})
        choc, choc_sizes = models["шоколад"]
        beige, beige_sizes = models["бежевий"]
        listed = owner.ok("POST", "/api/v1/snapshots", {
            "command_id": str(uuid.uuid4()), "store_id": shop.store, "location_id": shop.warehouse,
            "file": FILE_1, "file_name": "zoshyt-1.json"}, expect=201)
        answers = {
            "Лоран шоколад M 3 шт 1850": {"allocations": [{"product_variant_id": choc, "size_id": choc_sizes["M"],
                                                           "quantity": 3}], "quantity_basis": "STATED"},
            "Лоран бежевий S-1 M-2 L-1": {"allocations": [{"product_variant_id": beige, "size_id": beige_sizes[c],
                                                           "quantity": n} for c, n in (("S", 1), ("M", 2), ("L", 1))],
                                          "quantity_basis": "STATED_BY_SIZE"},
            "Разом 7 шт": {"skip_reason": "Підсумок сторінки, не товар"},
        }
        for line in owner.get(f"/api/v1/snapshots/{listed['snapshot_id']}/lines?limit=100")["items"]:
            owner.ok("PUT", f"/api/v1/snapshots/{listed['snapshot_id']}/lines/{line['line_no']}",
                     answers[line["raw_text"]])
        revision = owner.get(f"/api/v1/snapshots/{listed['snapshot_id']}")["review_revision"]
        owner.ok("POST", f"/api/v1/snapshots/{listed['snapshot_id']}/approve", {"expected_review_revision": revision})
        for variant, size, n in ((choc, choc_sizes["L"], 20), (choc, choc_sizes["M"], 12),
                                 (beige, beige_sizes["XL"], 12), (beige, beige_sizes["M"], 8)):
            owner.ok("POST", "/api/v1/inventory/receipts", shop.receipt(variant, size, n), key=True, expect=201)
        for variant, size, price in ((beige, beige_sizes["XL"], "2000.00"), (choc, choc_sizes["M"], "2300.00")):
            owner.ok("POST", "/api/v1/sales", shop.sale_body(variant, size, price=price), key=True, expect=201)
        log.write(f"\nUsed at the old release: an opening list of 7 approved; deliveries; two cash sales. On hand: "
                  f"{shop.on_hand()}")

        # --- part 2: a new version; the pages ----------------------------------
        log.write(f"\n# Part 2. A new version, `{OLD}` → `{new}`; the pages opened")
        update(server, new, "A new version (server runbook), the block whole")
        log.check(running(server) == (new, "0041/0041"), f"the API runs `{new}` on schema `{NEW_HEAD}`")
        phones = Phones(log)
        hands = {}
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("daryna", CASHIER_TG, "Дарина"),
                              ("nina", NINA_TG, "Ніна"), ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name)
            hands[key] = Hand(phones, key)
        oksana, daryna, nina, owner_hand = hands["oksana"], hands["daryna"], hands["nina"], hands["owner"]
        new_page = served()
        for hand in (oksana, daryna, nina):
            hand.open()
            hand.into_store()
        log.write(f"\nОксана, Дарина and Ніна opened the app: the new page, `{new_page}`.")
        new_sale(nina, BEIGE, "XL", "2000")
        log.check(nina.see(role("button", "Новий продаж")), "Ніна sells on it (Лоран бежевий XL, 2 000)")
        at_new = ledger(server, "Sales, returns and debt payments (all, an outage's paper, the first days')")

        # --- part 3: going back by the downgrade, the pages left open ---------
        log.write("\n# Part 3. Going back, 2: the downgrade, with the pages left open")
        new_sale(oksana, CHOC, "L", "1500", offline=True)
        log.check(oksana.see(role("heading", "Продаж ще не підтверджено")) and kept(oksana),
                  "with no network, Оксана's phone keeps a sale it never sent (Лоран шоколад L, 1 500): «Продаж ще не "
                  "підтверджено»")
        new_sale(daryna, CHOC, "M", "2100", lose=True)
        held_seen(daryna)
        daryna_lost = daryna.lost()
        daryna.offline(on=True)
        log.check(daryna_lost and daryna_lost.get("status") == 201 and kept(daryna),
                  f"Дарина's sale (Лоран шоколад M, 2 100) recorded, its answer lost on the way back "
                  f"({daryna_lost and daryna_lost.get('status')}); the phone keeps it, then loses its network")
        before_down = ledger(server, "The ledger before going back")
        log.check(before_down == plus(at_new, sales=(1, 0, 0)), "the server has Дарина's sale, not Оксана's")
        nights_before = night_names(server)
        downgrade(server, "Going back, 2 (server runbook), the block whole", refused=False)
        log.check(len(night_names(server) - nights_before) == 1, "its first line took a backup")
        log.check(running(server) == (OLD, "0040/0040"), f"the old code runs (`{OLD}`) on schema `{OLD_HEAD}`")
        on_old = ledger(server, "The ledger on the old code", before_0041=True)
        log.check(on_old == before_down, "nothing lost by the downgrade")
        log.check(served() not in new_page, f"a phone that opens the app now gets the old page: `{served()}`")
        for name, hand, path in (("Оксана", oksana, "POST /api/v1/sales"), ("Дарина", daryna, "POST /api/v1/sales")):
            hand.calls()
            hand.offline(on=False)
            calls = until_sent(hand, path)
            log.write(f"\n{name}'s page left open, back on the network: {[c for c in calls if 'POST' in c]}; "
                      f"it says {said(hand)}")
        after_resend = ledger(server, "The ledger after the two phones came back", before_0041=True)
        log.check(not kept(oksana) and not kept(daryna) and after_resend == plus(on_old, sales=(1, 0, 0)),
                  "the pages left open resend both to the old code: Оксана's recorded now, Дарина's answered as "
                  "recorded, not again; neither phone keeps anything")
        nina.calls()
        new_sale(nina, BEIGE, "M", "1900")
        sold_open = nina.see(role("button", "Новий продаж"))
        after_nina = ledger(server, "The ledger after Ніна's sale on the page left open", before_0041=True)
        log.check(sold_open and after_nina == plus(after_resend, sales=(1, 0, 0)),
                  f"Ніна's page left open sells on the old code (Лоран бежевий M, 1 900): "
                  f"{[c for c in nina.calls() if c.startswith('POST')]}")
        day = pages.paper(3, "x")[:10]
        nina.new_first_days_sale(BEIGE, "M", "1800", day, "15:30", offline=True)
        log.check(kept(nina), "and keeps a first days' sale typed with no network (Лоран бежевий M, 1 800)")
        nina.calls()
        nina.offline(on=False)
        nina_sent = until_sent(nina)
        log.check(kept(nina) and any(c == "POST /api/v1/sales 422" for c in nina_sent)
                  and ledger(server, "The ledger after Ніна's first days' sale", before_0041=True) == after_nina,
                  f"back on the network, the old code refuses it ({[c for c in nina_sent if 'POST' in c]}), nothing "
                  f"recorded, the phone still keeps it; it says {said(nina)}")
        nina.offline(on=True)
        for name, hand in (("Оксана", oksana), ("Дарина", daryna)):
            reopened = hand.open()
            hand.into_store()
            log.check(new_page not in reopened, f"{name}, reopened as going back asks: the old page, `{reopened}`")
        log.write("\nНіна's page stays open, its first days' sale kept, the phone off the network until the update "
                  "is done: reopened on the old build the sale could not be read (the phone rehearsal); it waits for "
                  "the upgrade.")

        # --- part 4: forward again ------------------------------------------
        log.write(f"\n# Part 4. Forward again, `{OLD}` → `{new}`, the pages left open")
        nights_before = night_names(server)
        update(server, new, "Forward again: a new version, the block whole")
        taken_first = sorted(night_names(server) - nights_before)
        log.check(len(taken_first) == 1, f"the update's first line took a backup: {taken_first}")
        night_before_update = taken_first[0]
        manifest = json.loads((server.infra / f"backups/{night_before_update}.json").read_text())
        log.check(manifest.get("alembic_revision") == OLD_HEAD and running(server) == (new, "0041/0041"),
                  f"the backup names `{manifest.get('alembic_revision')}`; the API runs `{new}` on `{NEW_HEAD}`")
        at_backup = ledger(server, "The ledger the backup holds, read just after the update")
        nina.calls()
        nina.offline(on=False)
        nina_sent = until_sent(nina, timeout=45)
        by_itself = any(c.startswith("POST /api/v1/sales") for c in nina_sent)
        if not by_itself:
            # Refused once, the kept sale waits for its check: the alert says
            # «Перевірте результат ще раз» (first run: nothing sent in 75 s).
            nina.tap(role("button", "Перевірити результат продажу"))
            nina_sent += until_sent(nina)
        log.write("\nНіна's page back on the network: " + ("it sent the kept sale by itself." if by_itself else
                  "nothing sent by itself in 45 s, the sale refused once before; Ніна taps «Перевірити результат "
                  "продажу», as its alert asks."))
        nina_now = ledger(server, "The ledger after Ніна's page came back")
        log.check(not kept(nina) and nina_now == plus(at_backup, sales=(1, 0, 1)),
                  f"Ніна's page left open sends its first days' sale to the new code: recorded once, «з паперу» "
                  f"({[c for c in nina_sent if 'POST' in c]}); it says {said(nina)}")
        oksana.old_sale(CHOC, "L", "1600")
        log.check(oksana.see(role("heading", "Продаж записано"))
                  and ledger(server, "The ledger after Оксана's old page sold") == plus(nina_now, sales=(1, 0, 0)),
                  "Оксана's old page left open sells on the new code (Лоран шоколад L, 1 600)")
        for hand in (oksana, daryna, nina):
            hand.open()
            hand.into_store()
        log.write("\nОксана, Дарина and Ніна reopen: the new page.")

        # --- part 5: the downgrade asked again -------------------------------
        log.write("\n# Part 5. Going back, 2, asked once a «з паперу» sale exists")
        before_ask = ledger(server, "The ledger before the downgrade is asked")
        refused = downgrade(server, "Going back, 2, asked again", refused=True)
        log.check(refused.returncode != 0 and "0040 cannot hold the mark «з паперу»: 1 rows carry it" in refused.stdout,
                  "refused by `0041`: «0040 cannot hold the mark «з паперу»: 1 rows carry it. Keep this revision.»")
        server.wait_ready()
        log.check(running(server) == (new, "0041/0041"), "nothing changed; the new code runs")
        new_sale(oksana, CHOC, "L", "1700")
        log.check(oksana.see(role("button", "Новий продаж"))
                  and ledger(server, "The ledger after Оксана's sale") == plus(before_ask, sales=(1, 0, 0)),
                  "the pages left open sell on: Оксана's sale recorded (Лоран шоколад L, 1 700)")

        # --- part 6: going back whole, the pages left open --------------------
        log.write("\n# Part 6. Going back, 3: everything, from the backup the last update took, the pages left open")
        new_sale(oksana, CHOC, "L", "1500", offline=True)
        new_sale(daryna, CHOC, "M", "2100", lose=True)
        held_seen(daryna)
        daryna.offline(on=True)
        new_sale(nina, BEIGE, "XL", "2000")
        log.check(kept(oksana) and kept(daryna) and nina.see(role("button", "Новий продаж")),
                  "Оксана's phone keeps a sale never sent; Дарина's a sale recorded, its answer lost; Ніна's sale is "
                  "answered, recorded, and kept nowhere")
        left = ledger(server, "The ledger being left")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the nights")
        log.check(pulled.returncode == 0 and night_before_update in nights(collected),
                  f"the owner's computer holds the backup the update took: {night_before_update}")
        archive = next(collected.rglob(f"{night_before_update}.dump.age"))
        opened = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                 f"{owner_pc}:/owner", "--entrypoint", "age", "birka-edge-check-ops", "--decrypt",
                                 "-i", "/owner/birka-backup-key.txt", "-o", "/owner/birka.dump",
                                 f"/owner/{archive.relative_to(owner_pc)}"], capture_output=True, text=True)
        digest = subprocess.run(["shasum", "-a", "256", str(owner_pc / "birka.dump")], capture_output=True,
                                text=True).stdout.split()[0]
        log.check(opened.returncode == 0 and digest == manifest["archive_sha256"],
                  "restoring for real's steps 1-2: opened with the owner's key; its SHA-256 equals `archive_sha256`")
        shutil.copy(owner_pc / "birka.dump", server.infra / "backups/birka.dump")
        stamp = night_before_update.removeprefix("birka-")
        taken = f"{stamp[0:4]}-{stamp[4:6]}-{stamp[6:8]} {stamp[9:11]}:{stamp[11:13]}:{stamp[13:15]}+00"
        step7 = ("SELECT entity_id AS credit_id, created_at FROM audit_log\n"
                 "WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'\n"
                 f"  AND created_at > '{taken}'\nORDER BY created_at;")
        asked = server.psql(step7, title="Restoring's step 7, its first query, while the database being left can be "
                                         "read")
        log.check(asked == "", "no customer erased on request since the backup")
        server.sh(
            "docker compose --profile ops run --rm ops       # the state being left, kept too\n"
            f"git -C {srv} checkout {OLD}   # the code the backup was taken with\n"
            f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
            "docker compose build && docker compose --profile ops build ops\n"
            "docker compose stop api backup-watch            # nothing writes while the database goes back\n"
            f"docker compose rm -sf db && docker volume rm {VOLUME}   # birka_db_data on a server\n"
            "docker compose up -d --wait db\n"
            "docker compose exec -T db sh -c 'pg_restore --username=\"$POSTGRES_USER\" --dbname=\"$POSTGRES_DB\" "
            "--exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump\n"
            "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # a backup holds no "
            "rights\n"
            "docker compose up -d\n"
            f"{READY}",
            title="Going back, 3, on the same server (server runbook), the block", timeout=2400, tail=12)
        log.check(running(server) == (OLD, "0040/0040"), f"the API runs `{OLD}` on schema `{OLD_HEAD}`")
        restored = ledger(server, "The ledger restored", before_0041=True)
        lost_since = {k: tuple(a - b for a, b in zip(left[k], restored[k])) for k in left}
        log.check(restored == at_backup,
                  f"the ledger is the backup's: lost since it, {lost_since} (all, an outage's paper, the first days'): "
                  "Ніна's first days' sale, Оксана's two old- and new-page sales, Дарина's sale whose answer was lost, "
                  "Ніна's last sale")
        reads = {}
        for name, hand in (("Ніна", nina), ("Оксана", oksana)):
            hand.calls()
            # The app come back to the screen: every read that may be old is
            # asked again (the e2e journeys' `comeBack`).
            hand.eval(js="document.dispatchEvent(new Event('visibilitychange', { bubbles: true }))")
            time.sleep(4)
            reads[name] = (hand.calls(), said(hand))
            log.write(f"\n{name}'s page left open reads the restored server: {reads[name][0][:6]}; it says "
                      f"{reads[name][1]}")
        log.check(all(calls and not any(" 401" in c for c in calls) and ENDED not in " ".join(words)
                      for calls, words in reads.values()),
                  "the sessions hold across the restore: no session is stored on the server, and the secret is the "
                  ".env's")
        for name, hand in (("Оксана", oksana), ("Дарина", daryna)):
            hand.calls()
            hand.offline(on=False)
            calls = until_sent(hand)
            log.write(f"\n{name}'s page left open, back on the network: {[c for c in calls if 'POST' in c]}; it says "
                      f"{said(hand)}")
        resent_whole = ledger(server, "The ledger after the two phones came back", before_0041=True)
        log.check(not kept(oksana) and not kept(daryna) and resent_whole == plus(restored, sales=(2, 0, 0)),
                  "both kept sales sent to the restored server and recorded: Оксана's for the first time, Дарина's "
                  "again, the restore having taken the first; neither phone keeps anything")
        log.write("\nНіна's last sale, answered before going back, is gone with the rest since the backup; the page "
                  "kept nothing that could send it again.")
        for hand in (oksana, daryna, nina):
            hand.open()
            hand.into_store()
        nina.old_sale(BEIGE, "XL", "2000")
        log.check(nina.see(role("heading", "Продаж записано")), "reopened, the old page; Ніна sells on it")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- part 7: fixed forward; a page left open past its session ---------
        log.write("\n# Part 7. Fixed forward; then pages left open past their session")
        update(server, new, "Fixed forward: a new version, the block whole")
        log.check(running(server) == (new, "0041/0041"), f"the API runs `{new}` on `{NEW_HEAD}`")
        override.write_text(install.OVERRIDE + f"  api:\n    environment:\n      BIRKA_SESSION_TTL_SECONDS: \"{TTL}\"\n")
        log.write(f"\nThe rehearsal's own Compose file now ends with:\n\n```yaml\n  api:\n    environment:\n"
                  f"      BIRKA_SESSION_TTL_SECONDS: \"{TTL}\"\n```")
        server.sh("docker compose up -d\n"
                  "docker compose exec -T api printenv BIRKA_SESSION_TTL_SECONDS\n"
                  f"{READY}",
                  title=f"The rehearsal's own Compose file gives the API a session of {TTL} s, standing in for 12 hours",
                  tail=6)
        signed: dict[str, float] = {}
        for name, hand in (("Оксана", oksana), ("Дарина", daryna), ("Ніна", nina)):
            hand.open()
            signed[name] = time.monotonic()
            hand.into_store()
        new_sale(oksana, CHOC, "L", "1500", offline=True)
        new_sale(daryna, CHOC, "M", "2100", lose=True)
        held_seen(daryna)
        daryna.offline(on=True)
        nina.till()
        log.check(kept(oksana) and kept(daryna), "Оксана's phone keeps a sale never sent, Дарина's a sale recorded "
                                                 "whose answer was lost; Ніна keeps nothing, at the till")
        before_end = ledger(server, "The ledger before the sessions end")
        wait = max(0.0, TTL + 15 - (time.monotonic() - max(signed.values())))
        log.write(f"\nThe pages left open {round(wait)} s more, past the sessions' {TTL} s.")
        time.sleep(wait)
        for hand in (oksana, daryna, nina):
            hand.calls()
        for hand in (oksana, daryna):
            hand.offline(on=False)
        ends = {}
        for name, hand in (("Оксана", oksana), ("Дарина", daryna)):
            calls = until_sent(hand)
            hand.see(role("alert"), timeout=10000)
            ends[name] = (calls, said(hand))
            log.write(f"\n{name}'s page back on the network: {[c for c in calls if 'POST' in c]}; it says "
                      f"{ends[name][1]}")
        try:
            new_sale(nina, BEIGE, "XL", "2000")
        except RuntimeError as error:
            log.write(f"\nНіна's sale stopped on the way: {str(error)[:200]}")
        nina.see(role("alert"), timeout=10000)
        ends["Ніна"] = (nina.calls(), said(nina))
        nina_kept = kept(nina)
        log.write(f"\nНіна sells on the page left open: {[c for c in ends['Ніна'][0] if 'POST' in c]}; it says "
                  f"{ends['Ніна'][1]}; keeps {nina_kept}")
        for name, hand in (("Оксана", oksana), ("Дарина", daryna)):
            calls, words = ends[name]
            log.check(f"{ENDED} Незавершене збережено." in " ".join(words) and kept(hand),
                      f"{name}'s page: the session over ({[c for c in calls if ' 401' in c][:2]}); «{ENDED} "
                      "Незавершене збережено.»; the sale still kept")
        n_calls, n_words = ends["Ніна"]
        log.check(ENDED in " ".join(n_words) and ((f"{ENDED} Незавершене збережено." in " ".join(n_words)) == nina_kept),
                  f"Ніна's page: the session over ({[c for c in n_calls if ' 401' in c][:2]}); «{ENDED}»"
                  f"{' Незавершене збережено.» — the sale kept' if nina_kept else '» — nothing kept, nothing said of it'}")
        signs = [c for h in (oksana, daryna, nina) for c in h.calls() if "auth/telegram" in c]
        log.check(not signs and ledger(server, "The ledger after the sessions ended") == before_end,
                  "no page signs in again with its old launch data, and nothing is recorded")
        for name, hand in (("Оксана", oksana), ("Дарина", daryna), ("Ніна", nina)):
            had = kept(hand)
            hand.calls()
            hand.open()
            hand.into_store()
            settled = had and hand.see(role("heading", "Продаж записано один раз"), timeout=30000)
            if had and not settled:
                hand.till()
                settled = hand.see(role("heading", "Продаж записано один раз"), timeout=20000)
            log.write(f"\n{name}, reopened from the bot: {[c for c in hand.calls() if 'POST' in c]}; it says "
                      f"{said(hand)}; keeps {kept(hand)}")
            if had:
                log.check(settled and not kept(hand), f"{name}, reopened: «Продаж записано один раз»; the phone "
                                                      "keeps nothing")
        final = ledger(server, "The ledger, reopened")
        added = final["sales"][0] - before_end["sales"][0]
        log.check(added == 1 + int(nina_kept),
                  f"Оксана's sale recorded once now{', and Ніна' + chr(39) + 's' if nina_kept else ''}; Дарина's not "
                  f"again ({added} new)")
        errors = {key: hand.errors() for key, hand in hands.items()}
        log.write(f"\nThe pages' console errors: {errors}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        try:
            if phones:
                phones.quit()
            server.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None)
            if srv.exists():
                server.sh(f"git -C {srv} checkout -q {new}\n"
                          f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
                          "docker compose build && docker compose --profile ops build ops",
                          title="The kept images built at main again", expect=None, timeout=2400, tail=3,
                          release=False)
        except Exception as error:  # noqa: BLE001
            log.write(f"\nCould not remove: {error!r}")
        shutil.rmtree(WORK, ignore_errors=True)
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

"""Returns, debt payments and stocktake counts kept on phones while the
server goes back, and a store archived while phones keep operations there,
rehearsed on 2026-12-05 with the server runbook as it stands at main.

The going-back rehearsal of 2026-12-04 took pages left open across the
downgrade and a whole restore, but kept only sales on them; the second
store's screens of the same day kept a return, an order's step and a count
while people changed, not while the server went back; an archived store
was tried with nothing kept. This takes one server from main as it was on
2026-10-16 (`7d6835db`, schema `0040`) to main and back, with real pages
open beside it:

1. **Installed at the old release**, used through the API: the owner, four
   sellers of the main store, a manager, a seller of the second store and
   one of both; deliveries; two cash sales and a debt in parts.
2. **A new version**, the block whole; the pages opened.
3. **Going back, 2: the downgrade**, the pages left open, keeping: a
   return never sent, a debt payment recorded whose answer was lost, a
   stocktake's count never sent. Back on the network, each resent to the
   old code.
4. **Forward again**, the block whole: its first line takes the backup.
5. **Going back, 3: everything**, from that backup, the pages left open.
   Kept: a return recorded whose answer was lost and a payment never sent,
   both of things the backup holds; and of things made after it, a return
   of a sale, a payment on a debt and a count in a stocktake, none of which
   the backup holds.
6. **Fixed forward**: what was still kept, resent to main.
7. **A store archived** while one seller's phone keeps a return there (the
   only store the seller has) and another's a sale whose answer was lost;
   then opened again.

Everything runs in the Compose project `birka-edge-check`, Caddy on this
Mac's loopback (58080/58443) and nothing else published; the containers sit
on an internal network. The phones are headless Chromium pages (the phone
rehearsal's `phones.mjs`), a Pixel 7's screen in Kyiv's time, opened without
a Telegram version, so each screen's one action is on the page. Test
secrets are made for the run and kept out of the log.

Usage: rehearse_kept_work.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
import time
import uuid
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gbp = _load("going_back_pages", HERE.parent / "2026-12-04-going-back-pages/rehearse_going_back_pages.py")
pages, install = gbp.pages, gbp.install

Log, Server, Phone, Shop, collect, nights = (install.Log, install.Server, install.Phone, install.Shop,
                                             install.collect, install.nights)
REPO, HOME, DOCKER_BIN, PROJECT = install.REPO, install.HOME, install.DOCKER_BIN, install.PROJECT
OWNER_TG, SELLER_TG, FILE_1, BOT_TOKEN = install.OWNER_TG, install.SELLER_TG, install.FILE_1, install.BOT_TOKEN
Phones, Hand, role, label, text, css, starts = (pages.Phones, pages.Hand, pages.role, pages.label, pages.text,
                                                pages.css, pages.starts)
ledger, plus, running, served, update = pages.ledger, pages.plus, pages.running, pages.served, pages.update
PAY, CASHIER_TG, NINA_TG = pages.PAY, pages.CASHIER_TG, pages.NINA_TG
OLD, OLD_HEAD, NEW_HEAD, READY = pages.OLD, pages.OLD_HEAD, pages.NEW_HEAD, pages.READY
new_sale, until_sent, held_seen, downgrade, night_names = (gbp.new_sale, gbp.until_sent, gbp.held_seen,
                                                           gbp.downgrade, gbp.night_names)
WORK = HOME / ".cache/birka-runtime/rehearsal-kept-work-1205"
pages.WORK = WORK
VOLUME = f"{PROJECT}_db_data"
VIRA_TG, LARYSA_TG, TETIANA_TG, MARKO_TG = 700_000_431, 700_000_432, 700_000_433, 700_000_434
CHOC, BEIGE, MARCEL = "Лоран шоколад шоколад", "Лоран бежевий бежевий", "Марсель чорний чорний"
SECOND_NAME, SECOND_DOOR, MAIN_DOOR = "Магазин у ТЦ", "Магазин у ТЦ SECOND", "Магазин на Ринку MAIN"
COUNTS = "SELECT count(*) FROM stocktake_count;"


# --- a hand on the pages (as the second store's screens rehearsal) ---------
def count(hand: Hand, *loc: list) -> int:
    return hand.phones.do("count", phone=hand.phone, loc=list(loc))


def said(hand: Hand) -> list[str]:
    """The page's headings, alerts and statuses, as a person reads them."""
    screen = hand.screen(css("body"))
    return [l.strip() for l in screen.splitlines()
            if l.strip().startswith(("- alert", "- heading", "- status"))][:12]


def words(hand: Hand) -> str:
    return " ".join(hand.phones.do("text", phone=hand.phone, loc=[css("body")]).split())


def pause() -> None:
    """A tap within 0.7 s of an answer is taken as meant for the step
    before (the e2e journeys' `readTheAnswer`)."""
    time.sleep(0.9)


def opened(hand: Hand, door: str | None = None) -> None:
    hand.open()
    hand.into_store(door) if door else hand.into_store()


def more_row(hand: Hand, row: str) -> None:
    if not count(hand, role("heading", "Ще")):
        hand.tap(role("navigation", "Розділи"), role("button", starts("Ще")))
    hand.tap(role("navigation", "Ще"), role("button", starts(row)))


def sheet(hand: Hand, name: str | dict | None) -> list:
    dialog = role("dialog", name)
    hand.settled(dialog)
    return dialog


def kept(hand: Hand, kind: str) -> bool:
    return any(k.startswith(f"birka:{kind}:") for k in hand.storage())


def keeps(hand: Hand) -> list[str]:
    """What the phone keeps unanswered: the journals' kinds alone, never
    their values (customers' names)."""
    return sorted(k.split(":")[1] for k in hand.storage() if "pending" in k.split(":")[1])


def posts(calls: list[str]) -> list[str]:
    return [c for c in calls if c.startswith("POST")]


# --- the screens ------------------------------------------------------------
def give_back(hand: Hand, model_size: str, search: str, *, offline: bool = False, lose: bool = False) -> None:
    """A return at the till: «Повернути», the sale found, its one unit."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Повернути"))
    hand.type_in(search, role("searchbox", "Що повертають?"))
    hand.press(loc=[role("searchbox", "Що повертають?")], key="Enter")
    hand.tap(role("button", starts(f"Оформити повернення: {model_size},")), ["first"])
    hand.tap(css(".line-return"), role("button", "Цілі: більше"))
    if offline:
        hand.offline(on=True)
    if lose:
        hand.lose(path="/refunds")
    hand.tap(role("button", starts("Повернути покупцю")))


def pay_in(hand: Hand, debtor: str, amount: str, *, offline: bool = False, lose: bool = False) -> None:
    """A debt payment at the till's «Внесок», in cash."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Внесок"))
    hand.tap(role("button", starts(f"Відкрити борг: {debtor}")))
    for digit in amount:
        hand.tap(role("group", "Внесок"), role("button", digit))
    if offline:
        hand.offline(on=True)
    if lose:
        hand.lose(path="/payments")
    hand.tap(role("group", "Внесок"), role("button", "Готівка"))


def begin_stocktake(hand: Hand) -> None:
    """«Ще» › «Інвентаризація» of the store's one warehouse, «Почати»."""
    more_row(hand, "Інвентаризація")
    hand.tap(role("button", "Почати інвентаризацію"))
    start = sheet(hand, starts("Почати інвентаризацію складу"))
    hand.tap(start, role("button", "Почати"))
    if not hand.see(role("heading", starts("Інвентаризація · «"))):
        raise RuntimeError(f"{hand.phone}: no stocktake")


def count_at(hand: Hand, model: str, size: str, n: int, *, offline: bool = False, lose: bool = False) -> None:
    """One position counted: its cell in the model's card, the keypad, «Записати»."""
    hand.tap(role("region", "Інвентаризація"), role("group", model), role("button", starts(f"{size}, в обліку")))
    dialog = sheet(hand, None)
    for digit in str(n):
        hand.tap(dialog, role("button", digit))
    if offline:
        hand.offline(on=True)
    if lose:
        hand.lose(path="/counts")
    hand.tap(dialog, role("button", f"Записати · {n} шт."))


def store_state(hand: Hand, name: str, button: str, question: str, yes: str, reason: str) -> None:
    """«Ще» › «Магазини», the store's card, its state changed with a reason."""
    more_row(hand, "Магазини")
    hand.tap(role("button", starts(f"Магазин {name}")))
    card = role("article", f"Магазин {name}")
    hand.see(card)
    hand.tap(card, role("button", button))
    asked = sheet(hand, question)
    hand.type_in(reason, asked, label(starts("Причина")))
    hand.tap(asked, role("button", yes))


def checked(hand: Hand, button: str, times: int) -> list[tuple[list[str], str]]:
    """The kept operation's own check pressed, as its words ask; what each
    press sent, and what the page then says."""
    seen = []
    for _ in range(times):
        hand.calls()
        if not hand.see(role("button", button), timeout=8000):
            seen.append(([], "(no such button)"))
            break
        hand.tap(role("button", button))
        time.sleep(4)
        seen.append((posts(hand.calls()), " | ".join(said(hand)[:6])))
    return seen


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
    log.write(f"# Rehearsal: returns, debt payments and counts kept on phones while the server goes back; a store "
              f"archived while phones keep operations there\n\nFrom `{OLD}` (main on 2026-10-16, schema `{OLD_HEAD}`) "
              f"to main at `{new}` (`{NEW_HEAD}`) and back; started {time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose "
              f"project `{PROJECT}`; test secrets, the tests' fake bot token; no way out of the compose network but "
              "Caddy's loopback. The phones: headless Chromium pages (`phones.mjs` of the phone rehearsal), a Pixel "
              "7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.")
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
        people = ((SELLER_TG, "MAIN", "SELLER", "Оксана"), (CASHIER_TG, "MAIN", "SELLER", "Дарина"),
                  (NINA_TG, "MAIN", "SELLER", "Ніна"), (VIRA_TG, "MAIN", "SELLER", "Віра"),
                  (LARYSA_TG, "MAIN", "MANAGER", "Лариса"), (TETIANA_TG, "SECOND", "SELLER", "Тетяна"),
                  (MARKO_TG, "MAIN", "SELLER", "Марко"), (MARKO_TG, "SECOND", "SELLER", None))
        server.sh("docker compose run --rm --no-deps api python -m scripts.seed_organization \\\n"
                  f"  --telegram-user-id {OWNER_TG} --owner-name \"Власниця\" --org-name \"Репетиція\" \\\n"
                  "  --main-name \"Магазин на Ринку\" --second-name \"Магазин у ТЦ\"\n"
                  + "".join("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                            f"  --approved-by {OWNER_TG} --telegram-user-id {tg} --store {store} --role {r}"
                            + (f" --name \"{name}\"" if name else "") + "\n" for tg, store, r, name in people),
                  title="Install steps 6 and 7: the owner, the places; Оксана, Дарина, Ніна and Віра, sellers of MAIN; "
                        "Лариса, its manager; Тетяна, a seller of SECOND alone; Марко, a seller of both")
        owner = Phone(OWNER_TG, "Власниця")
        shop = Shop(owner)
        second_id = next(s["id"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "SECOND")
        models = {}
        for concept, colour, system, sizes in (("Лоран", "шоколад", "ALPHA", ["M", "L"]),
                                               ("Лоран", "бежевий", "ALPHA", ["S", "M", "L", "XL"]),
                                               ("Марсель", "чорний", "NUMERIC_EU", ["48", "50", "52"])):
            body = owner.ok("POST", "/api/v1/catalog/products", {
                "store_id": shop.store, "concept": f"{concept} {colour}", "variant": {"color": colour},
                "sizes": [{"system": system, "code": c} for c in sizes]}, key=True, expect=201)
            models[colour] = (body["product_variant_id"], {s["code"]: s["size_id"] for s in body["sizes"]})
        choc, choc_sizes = models["шоколад"]
        beige, beige_sizes = models["бежевий"]
        black, black_sizes = models["чорний"]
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
                                 (beige, beige_sizes["XL"], 12), (beige, beige_sizes["M"], 8),
                                 (beige, beige_sizes["S"], 6), (beige, beige_sizes["L"], 6),
                                 (black, black_sizes["48"], 4), (black, black_sizes["50"], 4),
                                 (black, black_sizes["52"], 4)):
            owner.ok("POST", "/api/v1/inventory/receipts", shop.receipt(variant, size, n), key=True, expect=201)
        for variant, size, price in ((beige, beige_sizes["XL"], "2000.00"), (choc, choc_sizes["M"], "2300.00")):
            owner.ok("POST", "/api/v1/sales", shop.sale_body(variant, size, price=price), key=True, expect=201)
        irina = owner.ok("POST", "/api/v1/sales", shop.sale_body(
            beige, beige_sizes["L"], price="2000.00", credit={
                "customer_name": "Ірина Винна", "customer_phone": "0671110003", "paid_now": "500.00"}),
            key=True, expect=201)["credit"]["credit_id"]
        owed = lambda credit: Decimal(owner.get(f"/api/v1/credits/{credit}")["owed"])  # noqa: E731
        log.write(f"\nUsed at the old release, through the API: an opening list of 7 approved; deliveries; two cash "
                  f"sales (Лоран бежевий XL 2 000, Лоран шоколад M 2 300); Ірина Винна owes {owed(irina)} of 2 000 for "
                  f"Лоран бежевий L. On hand: {shop.on_hand()}")

        # --- part 2: a new version; the pages ----------------------------------
        log.write(f"\n# Part 2. A new version, `{OLD}` → `{new}`; the pages opened")
        update(server, new, "A new version (server runbook), the block whole")
        log.check(running(server) == (new, "0041/0041"), f"the API runs `{new}` on schema `{NEW_HEAD}`")
        phones = Phones(log)
        hands: dict[str, Hand] = {}
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("daryna", CASHIER_TG, "Дарина"),
                              ("nina", NINA_TG, "Ніна"), ("vira", VIRA_TG, "Віра"), ("larysa", LARYSA_TG, "Лариса"),
                              ("owner", OWNER_TG, "Власниця"), ("tetiana", TETIANA_TG, "Тетяна"),
                              ("marko", MARKO_TG, "Марко")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        oksana, daryna, nina, vira, larysa, owner_hand, tetiana, marko = (
            hands[k] for k in ("oksana", "daryna", "nina", "vira", "larysa", "owner", "tetiana", "marko"))
        new_page = served()
        for hand in (oksana, daryna, larysa):
            opened(hand)
        log.write(f"\nОксана, Дарина and Лариса opened the app: the new page, `{new_page}`.")

        # --- part 3: the downgrade, with kept work --------------------------
        log.write("\n# Part 3. Going back, 2: the downgrade, with a return, a payment and a count kept")
        give_back(oksana, f"{BEIGE} · XL", "Лоран", offline=True)
        log.check(oksana.see(role("heading", "Повернення ще не підтверджено")) and kept(oksana, "return-pending"),
                  "with no network, Оксана's phone keeps a return it never sent (Лоран бежевий XL, 2 000): "
                  "«Повернення ще не підтверджено»")
        pay_in(daryna, "Ірина Винна", "300", lose=True)
        held_seen(daryna)
        lost = daryna.lost()
        daryna.offline(on=True)
        log.check(bool(lost) and lost.get("status") == 201 and kept(daryna, "credit-pending") and owed(irina) == 1200,
                  f"Дарина's payment (Ірина, 300) recorded, its answer lost ({lost and lost.get('status')}); the phone "
                  "keeps it, then loses its network; Ірина owes 1 200")
        begin_stocktake(larysa)
        count_at(larysa, CHOC, "L", 19, offline=True)
        log.check(larysa.see(role("heading", "Підрахунок ще не підтверджено"))
                  and kept(larysa, "stocktake-count-pending"),
                  "Лариса starts a stocktake; with no network, a count of Лоран шоколад L (19 of 20) kept: "
                  "«Підрахунок ще не підтверджено»")
        stocktake_1 = server.psql("SELECT id FROM stocktake WHERE finished_at IS NULL;", title="The open stocktake")
        before_down = ledger(server, "The ledger before going back (sales, returns, payments: all, outage, first days')")
        counts_before = server.psql(COUNTS, title="Counts recorded")
        log.check(counts_before == "0", "the server has the payment, not the return nor the count")
        nights_before = night_names(server)
        downgrade(server, "Going back, 2 (server runbook), the block whole", refused=False)
        log.check(len(night_names(server) - nights_before) == 1 and running(server) == (OLD, "0040/0040"),
                  f"its first line took a backup; the old code runs (`{OLD}`) on schema `{OLD_HEAD}`")
        on_old = ledger(server, "The ledger on the old code", before_0041=True)
        log.check(on_old == before_down, "nothing lost by the downgrade")
        for name, hand, path in (("Оксана", oksana, "POST /api/v1/sales/"), ("Дарина", daryna, "POST /api/v1/credits/"),
                                 ("Лариса", larysa, "POST /api/v1/stocktakes/")):
            hand.calls()
            hand.offline(on=False)
            calls = until_sent(hand, path)
            log.write(f"\n{name}'s page left open, back on the network: {posts(calls)}; it says {said(hand)[:5]}; "
                      f"keeps {keeps(hand)}")
        after_resend = ledger(server, "The ledger after the three came back", before_0041=True)
        counts_now = server.psql(COUNTS, title="Counts recorded")
        log.check(after_resend == plus(on_old, returns=(1, 0, 0)) and owed(irina) == 1200 and counts_now == "1"
                  and not keeps(oksana) and not keeps(daryna) and not keeps(larysa),
                  "the pages left open resend all three to the old code: the return recorded, the payment answered as "
                  "recorded and not again (Ірина still owes 1 200), the count recorded; none kept")
        shortage = shop.on_hand().get(f"{CHOC} L")
        log.check(shortage == 19, f"the count applied: Лоран шоколад L holds {shortage}")
        Phone(LARYSA_TG, "Лариса").ok("POST", f"/api/v1/stocktakes/{stocktake_1}/finish", {"store_id": shop.store})
        log.write("\nЛариса's stocktake finished through the API (its page left open is the new version's).")
        for name, hand in (("Оксана", oksana), ("Дарина", daryna), ("Лариса", larysa)):
            reopened = hand.open()
            hand.into_store()
            log.check(new_page not in reopened, f"{name}, reopened as going back asks: the old page, `{reopened}`")

        # --- part 4: forward again ------------------------------------------
        log.write(f"\n# Part 4. Forward again, `{OLD}` → `{new}`")
        nights_before = night_names(server)
        update(server, new, "Forward again: a new version, the block whole")
        taken_first = sorted(night_names(server) - nights_before)
        log.check(len(taken_first) == 1 and running(server) == (new, "0041/0041"),
                  f"the update's first line took a backup ({taken_first}); the API runs `{new}` on `{NEW_HEAD}`")
        night = taken_first[0]
        manifest = json.loads((server.infra / f"backups/{night}.json").read_text())
        at_backup = ledger(server, "The ledger the backup holds, read just after the update")
        counts_at_backup = server.psql(COUNTS, title="Counts the backup holds")
        for hand in (oksana, daryna, nina, vira, larysa):
            opened(hand)
        log.write("\nОксана, Дарина, Ніна, Віра and Лариса open the app: the new page.")

        # --- part 5: going back whole, with kept work -----------------------
        log.write("\n# Part 5. Going back, 3: everything, from the backup the update took, with kept work")
        new_sale(nina, BEIGE, "S", "1800")
        log.check(nina.see(role("button", "Новий продаж")), "after the backup, Ніна sells Лоран бежевий S (1 800)")
        marta = owner.ok("POST", "/api/v1/sales", shop.sale_body(
            choc, choc_sizes["L"], price="2100.00", credit={
                "customer_name": "Марта Пізня", "customer_phone": "0671110004", "paid_now": "600.00"}),
            key=True, expect=201)["credit"]["credit_id"]
        log.write(f"\nAfter the backup, through the API: Марта Пізня owes {owed(marta)} of 2 100 for Лоран шоколад L.")
        begin_stocktake(larysa)
        stocktake_2 = server.psql("SELECT id FROM stocktake WHERE finished_at IS NULL;", title="The open stocktake")
        log.write(f"\nAfter the backup, Лариса starts another stocktake on the page ({stocktake_2[:8]}).")
        give_back(oksana, f"{CHOC} · M", "Лоран", lose=True)
        held_seen(oksana)
        oksana.offline(on=True)
        pay_in(daryna, "Ірина Винна", "200", offline=True)
        give_back(nina, f"{BEIGE} · S", "Лоран", offline=True)
        pay_in(vira, "Марта Пізня", "500", lose=True)
        held_seen(vira)
        vira.offline(on=True)
        count_at(larysa, BEIGE, "M", 7, lose=True)
        held_seen(larysa)
        larysa.offline(on=True)
        kinds = {"Оксана": (oksana, "return-pending"), "Дарина": (daryna, "credit-pending"),
                 "Ніна": (nina, "return-pending"), "Віра": (vira, "credit-pending"),
                 "Лариса": (larysa, "stocktake-count-pending")}
        log.check(all(kept(h, k) for h, k in kinds.values()),
                  "kept on the phones: Оксана's return of Лоран шоколад M (sold before the backup) recorded, its answer "
                  "lost; Дарина's payment of 200 on Ірина's debt (before the backup) never sent; Ніна's return of the "
                  "Лоран бежевий S sold after the backup, never sent; Віра's payment of 500 on Марта's debt (after the "
                  "backup) recorded, its answer lost; Лариса's count of Лоран бежевий M (7 of 8) in the stocktake "
                  f"started after the backup, recorded, its answer lost: {[(n, keeps(h)) for n, (h, _) in kinds.items()]}")
        left = ledger(server, "The ledger being left")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the nights")
        log.check(pulled.returncode == 0 and night in nights(collected),
                  f"the owner's computer holds the backup the update took: {night}")
        archive = next(collected.rglob(f"{night}.dump.age"))
        opened_dump = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                      f"{owner_pc}:/owner", "--entrypoint", "age", "birka-edge-check-ops", "--decrypt",
                                      "-i", "/owner/birka-backup-key.txt", "-o", "/owner/birka.dump",
                                      f"/owner/{archive.relative_to(owner_pc)}"], capture_output=True, text=True)
        digest = subprocess.run(["shasum", "-a", "256", str(owner_pc / "birka.dump")], capture_output=True,
                                text=True).stdout.split()[0]
        log.check(opened_dump.returncode == 0 and digest == manifest["archive_sha256"],
                  "restoring for real's steps 1-2: opened with the owner's key; its SHA-256 equals `archive_sha256`")
        shutil.copy(owner_pc / "birka.dump", server.infra / "backups/birka.dump")
        stamp = night.removeprefix("birka-")
        taken = f"{stamp[0:4]}-{stamp[4:6]}-{stamp[6:8]} {stamp[9:11]}:{stamp[11:13]}:{stamp[13:15]}+00"
        step7 = server.psql("SELECT entity_id AS credit_id, created_at FROM audit_log\n"
                            "WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'\n"
                            f"  AND created_at > '{taken}'\nORDER BY created_at;",
                            title="Restoring's step 7, its first query, while the database being left can be read")
        step8 = server.psql("SELECT a.created_at, a.action, s.name AS store_changed, a.after\n"
                            "FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id\n"
                            "WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') "
                            f"AND a.created_at > '{taken}'\nORDER BY a.created_at;",
                            title="Restoring's step 8, its query, the same")
        log.check(step7 == "" and step8 == "", "nobody erased and no access changed since the backup")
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
        log.check(restored == at_backup and server.psql(COUNTS, title="Counts restored") == counts_at_backup
                  and owed(irina) == 1200,
                  f"the backup's: lost since it, {({k: tuple(a - b for a, b in zip(left[k], restored[k])) for k in left})}"
                  " (all, an outage's paper, the first days'); the stocktake started since and its count are gone; "
                  "Ірина owes 1 200")
        gone = {"Марта's debt": server.psql(f"SELECT count(*) FROM customer_credit WHERE id = '{marta}';",
                                            title="Марта's debt"),
                "the second stocktake": server.psql(f"SELECT count(*) FROM stocktake WHERE id = '{stocktake_2}';",
                                                    title="The stocktake started after the backup")}
        log.check(all(v == "0" for v in gone.values()), f"what was made after the backup is gone: {gone}")
        outcomes: dict[str, tuple[list[str], list[str], list[str]]] = {}
        for name, (hand, kind) in kinds.items():
            hand.calls()
            hand.offline(on=False)
            calls = until_sent(hand, "POST /api/v1/")
            hand.see(role("alert"), timeout=6000)
            outcomes[name] = (posts(calls), said(hand)[:6], keeps(hand))
            log.write(f"\n{name}'s page left open, back on the network: {outcomes[name][0]}; it says "
                      f"{outcomes[name][1]}; keeps {outcomes[name][2]}")
        resent = ledger(server, "The ledger after the phones came back", before_0041=True)
        log.check(resent == plus(restored, returns=(1, 0, 0), payments=(1, 0, 0)) and owed(irina) == 1000
                  and not keeps(oksana) and not keeps(daryna),
                  "of what the backup holds: Оксана's return recorded again, the restore having taken it; Дарина's "
                  "payment recorded, Ірина owes 1 000; neither phone keeps anything")
        held = {name: kinds[name][0] for name in ("Ніна", "Віра", "Лариса") if keeps(kinds[name][0])}
        log.write(f"\nOf what was made after the backup, still kept: {sorted(held)}.")
        buttons = {"Ніна": "Перевірити результат повернення", "Віра": "Перевірити результат внеску",
                   "Лариса": "Перевірити результат підрахунку"}
        for name, hand in held.items():
            presses = checked(hand, buttons[name], 3)
            log.write(f"\n{name} presses «{buttons[name]}» three times: " + "; ".join(
                f"{sent} → «{told}»" for sent, told in presses))
            hand.calls()
            reopened_words = ""
            opened(hand)
            time.sleep(5)
            reopened_words = " | ".join(said(hand)[:6])
            menu = count(hand, role("navigation", "Розділи"))
            log.write(f"\n{name}, reopened from the bot: {posts(hand.calls())}; it says «{reopened_words}»; the menu "
                      f"{'is there' if menu else 'stands aside'}; keeps {keeps(hand)}")
        if "Ніна" in held:
            try:
                nina.till()
                nina.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
                can_sell = count(nina, role("group", BEIGE)) > 0
            except RuntimeError as error:
                can_sell = False
                log.write(f"\nНіна's till: {str(error)[:200]}")
            log.write(f"\nНіна, with the return kept, {'can' if can_sell else 'cannot'} open a sale at the till.")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- part 6: fixed forward -----------------------------------------
        log.write("\n# Part 6. Fixed forward; what is still kept, resent to main")
        update(server, new, "Fixed forward: a new version, the block whole")
        log.check(running(server) == (new, "0041/0041"), f"the API runs `{new}` on `{NEW_HEAD}`")
        still = {}
        for name, hand in held.items():
            hand.calls()
            opened(hand)
            time.sleep(6)
            still[name] = keeps(hand)
            log.write(f"\n{name}, reopened on main: {posts(hand.calls())}; it says {said(hand)[:6]}; keeps "
                      f"{still[name]}")
            if still[name]:
                presses = checked(hand, buttons[name], 1)
                log.write(f"\n{name} presses «{buttons[name]}»: {presses}")
        final_held = sorted(n for n, h in held.items() if keeps(h))
        log.write(f"\nStill kept on main: {final_held}.")

        # --- part 7: a store archived while phones keep operations there ------
        log.write("\n# Part 7. «Магазин у ТЦ» archived while phones keep operations there")
        opened(tetiana)
        new_sale(tetiana, MARCEL, "48", "2400")
        log.check(tetiana.see(role("button", "Новий продаж")), "Тетяна sells Марсель 48 at SECOND (2 400)")
        give_back(tetiana, f"{MARCEL} · 48", "Марсель", offline=True)
        log.check(tetiana.see(role("heading", "Повернення ще не підтверджено")) and kept(tetiana, "return-pending"),
                  "with no network, Тетяна's phone keeps its return, never sent")
        opened(marko, SECOND_DOOR)
        new_sale(marko, MARCEL, "50", "2500", lose=True)
        held_seen(marko)
        marko_lost = marko.lost()
        marko.offline(on=True)
        log.check(bool(marko_lost) and marko_lost.get("status") == 201 and kept(marko, "sale-pending"),
                  f"Марко sells Марсель 50 at SECOND (2 500): recorded, its answer lost "
                  f"({marko_lost and marko_lost.get('status')}); the phone keeps it, then loses its network")
        before_archive = ledger(server, "The ledger before the archive")
        opened(owner_hand, MAIN_DOOR)
        store_state(owner_hand, SECOND_NAME, "Закрити в архів", f"Закрити «{SECOND_NAME}» в архів?",
                    f"Так, закрити в архів «{SECOND_NAME}»", "Репетиція: магазин закрито")
        archived = owner_hand.see(text(f"«{SECOND_NAME}»: в архіві."))
        log.check(archived, "the owner archives SECOND on «Магазини»: nothing in its own warehouses (it sells from "
                            "the shared one), no open order")
        for name, hand in (("Тетяна", tetiana), ("Марко", marko)):
            hand.calls()
            hand.offline(on=False)
            calls = until_sent(hand, "POST /api/v1/sales")
            hand.see(role("alert"), timeout=8000)
            log.write(f"\n{name}'s page back on the network: {posts(calls)}; it says {said(hand)[:6]}; keeps "
                      f"{keeps(hand)}")
        log.check(kept(tetiana, "return-pending") and kept(marko, "sale-pending")
                  and ledger(server, "The ledger after the archive") == before_archive,
                  "the store archived, both resends refused, nothing recorded; both phones keep theirs")
        tetiana.calls()
        tetiana.open()
        time.sleep(6)
        log.write(f"\nТетяна, reopened from the bot: {posts(tetiana.calls())}; it says {said(tetiana)[:5]}; the menu "
                  f"{'is there' if count(tetiana, role('navigation', 'Розділи')) else 'is not'}; keeps "
                  f"{keeps(tetiana)}")
        opened(marko, MAIN_DOOR)
        new_sale(marko, MARCEL, "52", "2600")
        log.check(marko.see(role("button", "Новий продаж")) and kept(marko, "sale-pending"),
                  "Марко works in MAIN meanwhile (Марсель 52, 2 600); the phone still keeps SECOND's sale")
        store_state(owner_hand, SECOND_NAME, "Відкрити знову", f"Відкрити «{SECOND_NAME}» знову?",
                    f"Так, магазин працює «{SECOND_NAME}»", "Репетиція: відкриваємось")
        log.check(owner_hand.see(text(f"«{SECOND_NAME}»: працює.")), "the owner opens SECOND again")
        reopened_ledger = ledger(server, "The ledger when it trades again")
        for name, hand, door, kind in (("Тетяна", tetiana, None, "return-pending"),
                                       ("Марко", marko, SECOND_DOOR, "sale-pending")):
            hand.calls()
            opened(hand, door)
            settled = False
            for _ in range(30):
                if not kept(hand, kind):
                    settled = True
                    break
                time.sleep(1)
            log.check(settled and "записано один раз" in words(hand),
                      f"{name}, reopened in SECOND: settled once ({posts(hand.calls())}); {said(hand)[:4]}")
        log.check(ledger(server, "The ledger after both settled") == plus(reopened_ledger, returns=(1, 0, 0)),
                  "Тетяна's return recorded once; Марко's sale answered as recorded, not again")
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

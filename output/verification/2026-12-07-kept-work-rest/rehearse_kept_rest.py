"""The rest of the kept work, and a store archived with goods of its own and
an open order, rehearsed on 2026-12-07 with the server runbook as it stands
at main.

The kept-work rehearsal of 2026-12-05 took returns, debt payments and
stocktake counts kept on phones across the downgrade and a whole restore,
and archived a store with nothing of its own. Its report listed as not
rehearsed: «an order's step, a delivery, a stock correction, a return to a
supplier or a drawer close kept across going back», and «a store archived
with goods of its own, or with an open order». This takes one server from
main as it was on 2026-10-16 (`7d6835db`, schema `0040`) to main and back,
as 2026-12-05 did, with real pages open beside it:

1. **Installed at the old release**, the second store with a warehouse of
   its own (`--with-child-warehouse`), used through the API: the owner;
   four sellers and three managers of the main store; a seller of the
   second store, another of both; deliveries; a supplier; two orders.
2. **A new version**, the block whole; the pages opened.
3. **Going back, 2: the downgrade**, the pages left open, keeping: a
   delivery never sent, an order's «Відправлено» whose answer was lost, a
   stock correction never sent, a return to a supplier whose answer was
   lost, the drawer's first count never sent. Back on the network, each
   resent to the old code.
4. **Forward again**, the block whole: its first line takes the backup.
5. **Going back, 3: everything**, from that backup, the pages left open.
   Kept, of what the backup holds: an order's «Відправлено» whose answer
   was lost, a delivery never sent, a correction whose answer was lost, a
   return to a supplier never sent, the second store's first count whose
   answer was lost. Of what was made after the backup: an order's
   «Відправлено» never sent, a delivery of a model made since whose answer
   was lost, a return to a supplier added since whose answer was lost.
6. **Fixed forward**: what was still kept, resent to main.
7. **A store archived with goods of its own and an open order**: refused,
   as the owner reads it; a sale of its last coat whose answer was lost
   and the order's cancel never sent, kept meanwhile; refused again for the
   order alone; the cancel sent, then archived while a phone keeps the
   sale and another a delivery into its warehouse; opened again.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643) and nothing else published; the containers sit
on an internal network. Another rehearsal waits overnight in
`birka-edge-check` (58080/58443, its phones on 58991): this one stays out
of its project, ports, volumes and images, its phones on 58992, and refuses
to start between 04:00 and 07:30 Kyiv, so that it is over before that one's
morning. The phones are headless Chromium pages (the phone rehearsal's
`phones.mjs`), a Pixel 7's screen in Kyiv's time, each with its own storage,
opened without a Telegram version, so each screen's one action is on the
page. Test secrets are made for the run and kept out of the log. This
project's images are removed at the end; the build cache stays.

Usage: rehearse_kept_rest.py <evidence dir> [--dev]   (Python 3.10+, httpx; node with the frontend's Playwright)
`--dev` installs main alone and tries each screen once, for the script's
own locators; nothing goes back.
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


# One copy of the earlier rehearsals' helpers, given this rehearsal's own
# project, ports and phones: they read these names when called.
kw = _load("kept_work", HERE.parent / "2026-12-05-kept-work/rehearse_kept_work.py")
gbp, pages, install = kw.gbp, kw.pages, kw.install
PROJECT, HTTP, HTTPS, PHONES_PORT = "birka-kept-check", 58280, 58643, 58992
install.PROJECT, install.HTTP, install.HTTPS = PROJECT, HTTP, HTTPS
pages.PROJECT, pages.HTTPS, pages.PHONES_PORT = PROJECT, HTTPS, PHONES_PORT
gbp.PROJECT = PROJECT
READY = f"curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:{HTTPS}/api/v1/ready; echo"
pages.READY = gbp.READY = READY
VOLUME = gbp.VOLUME = f"{PROJECT}_db_data"   # birka_db_data on a server (`name: birka`)
OVERRIDE = (install.OVERRIDE.replace("127.0.0.1:58080:", f"127.0.0.1:{HTTP}:")
            .replace("127.0.0.1:58443:", f"127.0.0.1:{HTTPS}:"))
OPS_IMAGE = f"{PROJECT}-ops"
HOME = install.HOME
WORK = HOME / ".cache/birka-runtime/rehearsal-kept-rest-1207"
pages.WORK = gbp.WORK = kw.WORK = WORK

Log, Server, Phone, Shop, collect, nights = (install.Log, install.Server, install.Phone, install.Shop,
                                             install.collect, install.nights)
REPO, DOCKER_BIN, KYIV, BOT_TOKEN = install.REPO, install.DOCKER_BIN, install.KYIV, install.BOT_TOKEN
OWNER_TG, SELLER_TG, FILE_1 = install.OWNER_TG, install.SELLER_TG, install.FILE_1
Phones, Hand, role, label, text, css, starts = (pages.Phones, pages.Hand, pages.role, pages.label, pages.text,
                                                pages.css, pages.starts)
running, served, update = pages.running, pages.served, pages.update
OLD, OLD_HEAD, NEW_HEAD = pages.OLD, pages.OLD_HEAD, pages.NEW_HEAD
until_sent, held_seen, downgrade, night_names = gbp.until_sent, gbp.held_seen, gbp.downgrade, gbp.night_names
count, said, words, pause, opened, more_row, sheet, kept, keeps, posts, store_state = (
    kw.count, kw.said, kw.words, kw.pause, kw.opened, kw.more_row, kw.sheet, kw.kept, kw.keeps, kw.posts,
    kw.store_state)
CASHIER_TG, NINA_TG = pages.CASHIER_TG, pages.NINA_TG
VIRA_TG, LARYSA_TG, TETIANA_TG, MARKO_TG = kw.VIRA_TG, kw.LARYSA_TG, kw.TETIANA_TG, kw.MARKO_TG
OLENA_TG, BOHDANA_TG, ZORIANA_TG = 700_000_435, 700_000_436, 700_000_437
CHOC, BEIGE, MARCEL, BERNARD = ("Лоран шоколад шоколад", "Лоран бежевий бежевий", "Марсель чорний чорний",
                                "Бернар сірий сірий")
SECOND_NAME, SECOND_DOOR, MAIN_DOOR = kw.SECOND_NAME, kw.SECOND_DOOR, kw.MAIN_DOOR
SHARED, CHILD = "Спільний склад", "Власний склад другого магазину"
MINUS = "−"

# What the server holds of the five kinds kept here, and the drawer.
STATE = ("SELECT 'receipts', count(*) FROM goods_receipt\n"
         "UNION ALL SELECT 'adjustments', count(*) FROM stock_adjustment\n"
         "UNION ALL SELECT 'supplier_returns', count(*) FROM supplier_return\n"
         "UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status <> 'READY_TO_DISPATCH'\n"
         "UNION ALL SELECT 'orders', count(*) FROM customer_order\n"
         "UNION ALL SELECT 'closes', count(*) FROM cash_close\n"
         "UNION ALL SELECT 'suppliers', count(*) FROM supplier\n"
         "UNION ALL SELECT 'sales', count(*) FROM sale;")


def state(server: Server, title: str) -> dict[str, int]:
    rows = server.psql("\\set ON_ERROR_STOP on\n" + STATE, title=title).splitlines()
    return {r.split("|")[0]: int(r.split("|")[1]) for r in rows if r}


def more(before: dict[str, int], **added: int) -> dict[str, int]:
    return {k: v + added.get(k, 0) for k, v in before.items()}


def kyiv_now() -> datetime:
    return datetime.now(KYIV)


# --- the screens -------------------------------------------------------------
def receive(hand: Hand, query: str, model: str, size: str, n: int, *, warehouse: str | None = None,
            offline: bool = False, lose: bool = False) -> None:
    """«Ще» › «Прийшов товар»: the warehouse, a model found, its size's «+»,
    «Записати прихід · N шт.»."""
    more_row(hand, "Прийшов товар")
    hand.see(role("heading", "Прийшов товар"))
    chips = role("group", "Склад")
    # The warehouses are read as the screen opens: two or more, none chosen.
    if warehouse and hand.see(chips, role("button", warehouse), timeout=10000):
        hand.tap(chips, role("button", warehouse))
    hand.tap(label("Пошук у каталозі"))
    hand.type_in(query, label("Пошук у каталозі"))
    hand.tap(role("radio", starts(model)))
    for _ in range(n):
        hand.tap(role("group", f"Розмір {size}"), role("button", "Більше"))
    if offline:
        hand.offline(on=True)
    if lose:
        hand.lose(path="/api/v1/inventory/receipts")
    hand.tap(role("button", f"Записати прихід · {n} шт."))


def open_model(hand: Hand, query: str, model: str) -> None:
    """The till's search, the model's own screen."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
    hand.type_in(query, role("searchbox", "Знайти модель"))
    hand.tap(role("group", model), css("button.model-open"), ["first"])
    hand.see(role("heading", model))


def correct(hand: Hand, query: str, model: str, size: str, warehouse: str, lost: int, *,
            offline: bool = False, lose: bool = False) -> None:
    """A model's «Виправити залишок», the warehouse's size, «Втрачено»,
    «Списати, шт.», «Записати · −N шт.»."""
    open_model(hand, query, model)
    hand.tap(role("button", "Виправити залишок"))
    fixing = role("dialog")
    hand.settled(fixing)
    hand.tap(fixing, role("button", starts(f"{size}, {warehouse}, в обліку")))
    hand.tap(role("group", "Причина"), role("button", "Втрачено"))
    hand.type_in(str(lost), label("Списати, шт."))
    if offline:
        hand.offline(on=True)
    if lose:
        hand.lose(path="/api/v1/inventory/adjustments")
    hand.tap(role("button", f"Записати · {MINUS}{lost} шт."))


def to_supplier(hand: Hand, supplier: str, query: str, model: str, size: str, n: int, *,
                warehouse: str | None = SHARED, offline: bool = False, lose: bool = False) -> None:
    """«Ще» › «Постачальникам», «Повернути товар постачальнику»: the
    warehouse, the supplier picked, a model found, its size's «+»,
    «Повернути постачальнику · N шт.»."""
    more_row(hand, "Постачальникам")
    hand.tap(css(".screen-title"), role("button", "Повернути товар постачальнику"))
    hand.see(role("heading", "Повернути постачальнику"))
    form = role("group", "Повернення постачальнику")
    chips = role("group", "Склад")
    if warehouse and count(hand, chips, role("button", warehouse)):
        hand.tap(chips, role("button", warehouse))
    hand.tap(form, role("button", starts("Постачальник ")))
    picking = role("dialog", "Постачальник")
    hand.settled(picking)
    hand.type_in(supplier, picking, role("searchbox", "Пошук постачальника"))
    hand.tap(picking, css(".supplier-row"), ["filter", {"hasText": supplier}])
    hand.type_in(query, role("searchbox", "Пошук моделі"))
    hand.tap(role("list", "Товар на складі"), role("button", starts(model)))
    for _ in range(n):
        hand.tap(role("group", starts(f"Розмір {size}, вільно ")), role("button", "Більше"))
    if offline:
        hand.offline(on=True)
    if lose:
        hand.lose(path="/api/v1/supplier-returns")
    hand.tap(role("button", f"Повернути постачальнику · {n} шт."))


def an_order(hand: Hand, model: str) -> None:
    """«Замовлення», the open one of this model, its card."""
    hand.tap(role("navigation", "Розділи"), role("button", "Замовлення"))
    hand.tap(css(".order-row"), ["filter", {"hasText": model.split(" ")[0]}], ["first"])
    hand.see(role("button", "Відправити"))


def dispatch(hand: Hand, model: str, *, offline: bool = False, lose: bool = False) -> None:
    """An order's «Відправити», «Відправлено»."""
    an_order(hand, model)
    hand.tap(role("button", "Відправити"))
    sending = sheet(hand, "Відправити")
    if offline:
        hand.offline(on=True)
    if lose:
        hand.lose(path="/dispatch")
    hand.tap(sending, role("button", "Відправлено"))


def cancel_order(hand: Hand, model: str, *, offline: bool = False) -> None:
    """An order's «Скасувати замовлення», «Так, скасувати»."""
    an_order(hand, model)
    hand.tap(role("button", "Скасувати замовлення"))
    if offline:
        hand.offline(on=True)
    hand.tap(role("button", "Так, скасувати"))


def first_count(hand: Hand, counted: str, *, offline: bool = False, lose: bool = False) -> None:
    """«Каса», «Перший підрахунок», the sum, «Закрити касу», «Так, закрити»."""
    hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
    hand.tap(role("button", "Перший підрахунок"))
    hand.type_in(counted, label("Скільки готівки в касі зараз"))
    hand.tap(role("button", "Закрити касу"))
    asked = role("dialog", starts("Закрити касу: у касі"))
    hand.settled(asked)
    if offline:
        hand.offline(on=True)
    if lose:
        # The close is sent as `/cash/closes?age=N` (ADR-0012 §6): the
        # pattern takes the query (the first run's pattern did not, so the
        # count's answer came back; first-run.md).
        hand.lose(path="/api/v1/cash/closes*")
    hand.tap(asked, role("button", "Так, закрити"))
    if lose:
        # The network stays down from the moment the answer is lost: the
        # drawer is read again at once, and any answer sends a kept count
        # again (the second run's count settled so, before the phone was
        # taken off the network; second-run.md).
        for _ in range(400):
            if hand.lost():
                hand.offline(on=True)
                break
            time.sleep(0.02)


def child_sale(hand: Hand, variant: str, size: str, location: str, price: str, *, lose: bool = False) -> None:
    """A cash sale at the till, the size's cell of one warehouse."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
    hand.tap(css(f'button.size-cell[data-stock="{variant}:{size}"][data-location="{location}"]'))
    hand.settled(role("dialog", "Кошик"))
    hand.type_in(price, role("dialog", "Кошик"), label("Ціна, грн"))
    hand.tap(role("dialog", "Кошик"), role("button", "Готово"))
    if lose:
        hand.lose(path="/api/v1/sales")
    hand.tap(pages.PAY, role("button", "Готівка"))


# What a phone's kept operation says, and its own check, by kind.
HEADINGS = {"receipt": "Приймання ще не підтверджено", "adjustment": "Коригування ще не підтверджено",
            "supplier": "Повернення постачальнику ще не підтверджено",
            "dispatch": "Операцію «Відправлено» ще не підтверджено",
            "cancel": "Операцію «Скасувати замовлення» ще не підтверджено",
            "count": "Підрахунок ще не підтверджено", "sale": "Продаж ще не підтверджено"}
CHECKS = {"receipt": "Перевірити результат приймання", "adjustment": "Перевірити результат коригування",
          "supplier": "Перевірити результат повернення", "dispatch": "Перевірити результат замовлення",
          "cancel": "Перевірити результат замовлення", "count": "Перевірити підрахунок",
          "sale": "Перевірити результат продажу"}
JOURNALS = {"receipt": "receipt-pending", "adjustment": "adjustment-pending", "supplier": "supplier-return-pending",
            "dispatch": "pending", "cancel": "pending", "count": "cash-pending", "sale": "sale-pending"}
PATHS = {"receipt": "POST /api/v1/inventory/receipts", "adjustment": "POST /api/v1/inventory/adjustments",
         "supplier": "POST /api/v1/supplier-returns", "dispatch": "POST /api/v1/orders/",
         "cancel": "POST /api/v1/orders/", "count": "POST /api/v1/cash/closes", "sale": "POST /api/v1/sales"}


# The suppliers' kept operations are checked by their button alone (G11;
# stage 2, money task list, P0-6), not sent again when the server answers.
BUTTON_ALONE = {"supplier"}


def keeping(hand: Hand, kind: str) -> bool:
    return kept(hand, JOURNALS[kind])


def shown_kept(hand: Hand, kind: str, *, timeout: int = 20000) -> bool:
    return hand.see(role("heading", HEADINGS[kind]), timeout=timeout)


def back_on(hand: Hand, name: str, kind: str, log: Log) -> tuple[list[str], list[str], list[str]]:
    """The page left open, back on the network: what it sent, says and keeps."""
    hand.calls()
    hand.offline(on=False)
    if kind in BUTTON_ALONE and hand.see(role("button", CHECKS[kind]), timeout=8000):
        # Checked by its button alone (G11): the network back sends nothing.
        time.sleep(5)
        unasked = posts(hand.calls())
        hand.tap(role("button", CHECKS[kind]))
        log.write(f"\n{name}'s page back on the network sent {unasked or 'nothing'} by itself; «{CHECKS[kind]}» "
                  "pressed, as its words ask.")
    calls = until_sent(hand, PATHS[kind])
    hand.see(role("alert"), timeout=6000)
    time.sleep(2)
    seen = (posts(calls + hand.calls()), said(hand)[:6], keeps(hand))
    log.write(f"\n{name}'s page left open, back on the network: {seen[0]}; it says {seen[1]}; keeps {seen[2]}")
    return seen


def pressed(hand: Hand, kind: str, times: int) -> list[tuple[list[str], str]]:
    """The kept operation's own check pressed, as its words ask."""
    seen = []
    for _ in range(times):
        hand.calls()
        if not hand.see(role("button", CHECKS[kind]), timeout=8000):
            seen.append(([], "(no such button)"))
            break
        hand.tap(role("button", CHECKS[kind]))
        time.sleep(4)
        seen.append((posts(hand.calls()), " | ".join(said(hand)[:6])))
    return seen


# --- the server ----------------------------------------------------------------
def install_at(log: Log, server: Server, srv: Path, owner_pc: Path, commit: str) -> None:
    """Install steps 2-4 and 8's directory, at `commit`; the owner's key made
    with this project's own ops image once it is built."""
    subprocess.run(["git", "clone", "-q", str(REPO), str(srv)], check=True)
    subprocess.run(["git", "-C", str(srv), "checkout", "-q", "--detach", commit], check=True)
    server.sh("cp .env.example .env && chmod 600 .env", title="Install step 2: .env from the example", release=False)
    made = {k: server.sh(f"openssl rand -base64 {n}", title=f"{k}: `openssl rand -base64 {n}`", release=False,
                         tail=0).stdout.strip()
            for k, n in (("POSTGRES_PASSWORD", 32), ("BIRKA_APP_DB_PASSWORD", 32), ("BIRKA_SESSION_SECRET", 48))}
    log.secrets.extend(made.values())
    for key, value in {"BIRKA_APP_ENV": "production", "BIRKA_DOMAIN": "localhost", **made,
                       "BIRKA_TELEGRAM_BOT_TOKEN": BOT_TOKEN, "BIRKA_SENTRY_DSN": ""}.items():
        server.set_env(key, value)
    server.sh("docker compose build\ndocker compose --profile ops build ops",
              title=f"Install step 3, the images, at `{commit}`", timeout=2400, tail=6)
    keygen = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                             f"{owner_pc}:/owner", "--entrypoint", "age-keygen", OPS_IMAGE,
                             "-o", "/owner/birka-backup-key.txt"], capture_output=True, text=True, check=True)
    recipient = next(l.split(": ", 1)[1].strip() for l in (keygen.stderr + keygen.stdout).splitlines()
                     if "public key:" in l.lower())
    log.secrets.append(next(l for l in (owner_pc / "birka-backup-key.txt").read_text().splitlines()
                            if l.startswith("AGE-SECRET-KEY")))
    server.set_env("BIRKA_BACKUP_AGE_RECIPIENTS", recipient)
    log.write("\nThe owner's backup key made on the owner's computer (`age-keygen`, this project's ops image, "
              "`--network none`); its public half in `.env`.")
    server.sh("docker compose up -d --wait db\n"
              "docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
              "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role\n"
              "mkdir -p backups\n"
              "docker compose up -d\n"
              f"{READY}",
              title=f"Install step 4 and 8's directory, at `{commit}`", timeout=2400, tail=12)


PEOPLE = ((SELLER_TG, "MAIN", "SELLER", "Оксана"), (CASHIER_TG, "MAIN", "SELLER", "Дарина"),
          (NINA_TG, "MAIN", "SELLER", "Ніна"), (VIRA_TG, "MAIN", "SELLER", "Віра"),
          (LARYSA_TG, "MAIN", "MANAGER", "Лариса"), (OLENA_TG, "MAIN", "MANAGER", "Олена"),
          (BOHDANA_TG, "MAIN", "MANAGER", "Богдана"), (TETIANA_TG, "SECOND", "SELLER", "Тетяна"),
          (ZORIANA_TG, "SECOND", "SELLER", "Зоряна"), (MARKO_TG, "MAIN", "SELLER", "Марко"),
          (MARKO_TG, "SECOND", "SELLER", None))


def seed(server: Server) -> None:
    server.sh("docker compose run --rm --no-deps api python -m scripts.seed_organization \\\n"
              f"  --telegram-user-id {OWNER_TG} --owner-name \"Власниця\" --org-name \"Репетиція\" \\\n"
              "  --main-name \"Магазин на Ринку\" --second-name \"Магазин у ТЦ\" --with-child-warehouse\n"
              + "".join("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                        f"  --approved-by {OWNER_TG} --telegram-user-id {tg} --store {store} --role {r}"
                        + (f" --name \"{name}\"" if name else "") + "\n" for tg, store, r, name in PEOPLE),
              title="Install steps 6 and 7: the owner, the places, the second store's own warehouse; Оксана, "
                    "Дарина, Ніна and Віра, sellers of MAIN; Лариса, Олена and Богдана, its managers; Тетяна and "
                    "Зоряна, sellers of SECOND alone; Марко, a seller of both")


class Goods:
    """The catalogue and the places, as the owner made them through the API."""

    def __init__(self, owner: Phone, server: Server) -> None:
        self.owner = owner
        self.shop = Shop(owner)
        stores = {s["code"]: s["id"] for s in owner.get("/api/v1/me")["stores"]}
        self.main, self.second = stores["MAIN"], stores["SECOND"]
        self.shared = self.shop.warehouse
        # The second store's own warehouse is private to it: the network's
        # owner is not offered it (2026-12-03), so it is read from the
        # database, and its goods through a seller of that store.
        self.child = server.psql("SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';",
                                 title="The second store's own warehouse")
        self.models: dict[str, tuple[str, dict[str, str]]] = {}

    def model(self, concept: str, colour: str, system: str, sizes: list[str]) -> tuple[str, dict[str, str]]:
        body = self.owner.ok("POST", "/api/v1/catalog/products", {
            "store_id": self.main, "concept": f"{concept} {colour}", "variant": {"color": colour},
            "sizes": [{"system": system, "code": c} for c in sizes]}, key=True, expect=201)
        made = (body["product_variant_id"], {s["code"]: s["size_id"] for s in body["sizes"]})
        self.models[f"{concept} {colour}"] = made
        return made

    def size(self, model: str, code: str) -> tuple[str, str]:
        variant, sizes = self.models[model]
        return variant, sizes[code]

    def receive(self, model: str, code: str, n: int, *, store: str | None = None, at: str | None = None,
                by: Phone | None = None) -> None:
        variant, size = self.size(model, code)
        (by or self.owner).ok("POST", "/api/v1/inventory/receipts", {
            "store_id": store or self.main, "location_id": at or self.shared, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": variant, "size_id": size, "quantity": n,
                       "acquisition_type": "PURCHASE", "unit_cost": None}], "notes": None}, key=True, expect=201)

    def supplier(self, name: str, phone: str) -> str:
        return self.owner.ok("POST", "/api/v1/suppliers", {"store_id": self.main, "name": name, "phone": phone},
                             expect=201)["id"]

    def order(self, model: str, code: str, price: str, *, store: str | None = None) -> str:
        variant, size = self.size(model, code)
        return self.owner.ok("POST", "/api/v1/orders", {
            "store_id": store or self.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": self.shared,
                       "quantity": 1, "unit_price": price}],
            "destination": "UKRAINE", "carrier": "NOVA_POSHTA"}, key=True, expect=201)["id"]

    def order_status(self, order: str, store: str | None = None) -> str:
        return self.owner.get(f"/api/v1/orders/{order}?store_id={store or self.main}")["status"]

    def held(self, model: str, code: str, at: str | None = None, store: str | None = None,
             by: Phone | None = None) -> int:
        items = (by or self.owner).get(f"/api/v1/catalog/stock-options?store_id={store or self.main}"
                               f"&location_id={at or self.shared}&limit=100")["items"]
        variant, size = self.size(model, code)
        return next((i["quantity"] for i in items
                     if i["product_variant_id"] == variant and i["size_id"] == size), 0)


def make_goods(owner: Phone, server: Server) -> Goods:
    goods = Goods(owner, server)
    goods.model("Лоран", "шоколад", "ALPHA", ["M", "L"])
    goods.model("Лоран", "бежевий", "ALPHA", ["S", "M", "L", "XL"])
    goods.model("Марсель", "чорний", "NUMERIC_EU", ["48", "50", "52"])
    for model, code, n in (("Лоран шоколад", "L", 20), ("Лоран шоколад", "M", 12), ("Лоран бежевий", "XL", 12),
                           ("Лоран бежевий", "M", 8), ("Лоран бежевий", "S", 6), ("Лоран бежевий", "L", 6),
                           ("Марсель чорний", "48", 4), ("Марсель чорний", "50", 4), ("Марсель чорний", "52", 4)):
        goods.receive(model, code, n)
    return goods


def guard() -> None:
    now = kyiv_now()
    if 4 <= now.hour < 7 or (now.hour == 7 and now.minute < 30):
        raise SystemExit(f"{now:%H:%M} Kyiv: the drawer rehearsal's morning (04:00-07:30) is not this one's")


# --- the rehearsal ------------------------------------------------------------
def main() -> int:
    guard()
    out = Path(sys.argv[1]).resolve()
    dev = "--dev" in sys.argv[2:]
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: an order's step, a delivery, a stock correction, a return to a supplier and the "
              f"drawer's first count kept on phones while the server goes back; a store archived with goods of its "
              f"own and an open order\n\nFrom `{OLD}` (main on 2026-10-16, schema `{OLD_HEAD}`) to main at `{new}` "
              f"(`{NEW_HEAD}`) and back; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, "
              f"Caddy on 127.0.0.1:{HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of the "
              "compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs` of the phone "
              f"rehearsal, on 127.0.0.1:{PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own "
              "storage, opened without a Telegram version." + (" **A trial of the screens at main (`--dev`).**"
                                                               if dev else ""))
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: the old release, installed and used ---------------------
        start = new if dev else OLD
        log.write(f"\n# Part 1. `{start}` installed and used")
        install_at(log, server, srv, owner_pc, start)
        log.check(running(server)[0] == start, f"the API runs `{start}`")
        seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = make_goods(owner, server)
        belardi = goods.supplier("Беларді", "0671234567")
        order_a = goods.order("Марсель чорний", "48", "2300.00")
        order_b = goods.order("Марсель чорний", "50", "2400.00")
        log.write(f"\nUsed at `{start}`, through the API: three models; deliveries into «{SHARED}»; the supplier "
                  f"«Беларді»; two orders of MAIN by «Нова пошта», Марсель 48 (A) and 50 (B), both "
                  f"{goods.order_status(order_a)}. State: {state(server, 'What the server holds')}")

        phones = Phones(log)
        people = (("oksana", SELLER_TG, "Оксана"), ("daryna", CASHIER_TG, "Дарина"), ("nina", NINA_TG, "Ніна"),
                  ("vira", VIRA_TG, "Віра"), ("larysa", LARYSA_TG, "Лариса"), ("olena", OLENA_TG, "Олена"),
                  ("bohdana", BOHDANA_TG, "Богдана"), ("owner", OWNER_TG, "Власниця"),
                  ("tetiana", TETIANA_TG, "Тетяна"), ("zoriana", ZORIANA_TG, "Зоряна"), ("marko", MARKO_TG, "Марко"))
        for key, tg, name in people:
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        oksana, daryna, nina, vira, larysa, olena, bohdana, owner_hand, tetiana, zoriana, marko = (
            hands[k] for k, _, _ in people)
        if dev:
            return trial(log, server, goods, hands)  # main's own: A, B and «Беларді» made above

        # --- part 2: a new version; the pages --------------------------------
        log.write(f"\n# Part 2. A new version, `{OLD}` → `{new}`; the pages opened")
        update(server, new, "A new version (server runbook), the block whole")
        log.check(running(server) == (new, "0041/0041"), f"the API runs `{new}` on schema `{NEW_HEAD}`")
        new_page = served()
        for hand in (oksana, daryna, larysa, olena, nina):
            kw.opened(hand)
        log.write(f"\nОксана, Дарина, Лариса, Олена and Ніна opened the app: the new page, `{new_page}`.")

        # --- part 3: the downgrade, with kept work ---------------------------
        log.write("\n# Part 3. Going back, 2: the downgrade, with five operations kept")
        before = state(server, "What the server holds before anything is kept")
        receive(oksana, "Лоран", CHOC, "L", 2, offline=True)
        log.check(shown_kept(oksana, "receipt") and keeping(oksana, "receipt"),
                  "with no network, Оксана's phone keeps a delivery it never sent (Лоран шоколад L, 2): "
                  f"«{HEADINGS['receipt']}»")
        dispatch(daryna, MARCEL, lose=True)
        held_seen(daryna)
        lost = daryna.lost()
        daryna.offline(on=True)
        # «Замовлення» lists the open ones newest first: the first row is B.
        first, other = ((order_a, order_b) if goods.order_status(order_a) == "DISPATCHED" else (order_b, order_a))
        letter = {order_a: "A", order_b: "B"}
        log.check(bool(lost) and lost.get("status") == 200 and keeping(daryna, "dispatch")
                  and goods.order_status(first) == "DISPATCHED" and goods.order_status(other) == "READY_TO_DISPATCH",
                  f"Дарина's «Відправлено» of order {letter[first]} (the list's first row) recorded, its answer lost "
                  f"({lost and lost.get('status')}); the phone keeps it, then loses its network: {said(daryna)[:3]}")
        correct(larysa, "Лоран", BEIGE, "M", SHARED, 1, offline=True)
        log.check(shown_kept(larysa, "adjustment") and keeping(larysa, "adjustment"),
                  "with no network, Лариса's phone keeps a correction it never sent (Лоран бежевий M, «Втрачено», "
                  f"{MINUS}1): «{HEADINGS['adjustment']}»")
        to_supplier(olena, "Беларді", "Лоран", BEIGE, "S", 1, lose=True)
        held_seen(olena)
        lost = olena.lost()
        olena.offline(on=True)
        log.check(bool(lost) and lost.get("status") == 201 and keeping(olena, "supplier"),
                  f"Олена's return to «Беларді» (Лоран бежевий S, 1) recorded, its answer lost "
                  f"({lost and lost.get('status')}); the phone keeps it, then loses its network: {said(olena)[:3]}")
        counted_at = kyiv_now()
        first_count(nina, "500", offline=True)
        log.check(shown_kept(nina, "count") and keeping(nina, "count"),
                  f"with no network, Ніна's phone keeps MAIN's first count (500) it never sent, made "
                  f"{counted_at:%H:%M:%S}: «{HEADINGS['count']}»")
        kept_down = state(server, "What the server holds with the five kept")
        log.check(kept_down == more(before, dispatched=1, supplier_returns=1),
                  "the server has the dispatch and the return to the supplier, not the delivery, the correction "
                  "nor the count")
        nights_before = night_names(server)
        downgrade(server, "Going back, 2 (server runbook), the block whole", refused=False)
        log.check(len(night_names(server) - nights_before) == 1 and running(server) == (OLD, "0040/0040"),
                  f"its first line took a backup; the old code runs (`{OLD}`) on schema `{OLD_HEAD}`")
        on_old = state(server, "What the server holds on the old code")
        log.check(on_old == kept_down, "nothing lost by the downgrade")
        outcomes = {}
        for name, hand, kind in (("Оксана", oksana, "receipt"), ("Дарина", daryna, "dispatch"),
                                 ("Лариса", larysa, "adjustment"), ("Олена", olena, "supplier"),
                                 ("Ніна", nina, "count")):
            outcomes[name] = back_on(hand, name, kind, log)
        sent_at = kyiv_now()
        log.write(f"\nНіна's count went back on the network at {sent_at:%H:%M:%S}, "
                  f"{(sent_at - counted_at).total_seconds():.0f} s after «Так, закрити».")
        after_resend = state(server, "What the server holds after the five came back")
        closes = server.psql("SELECT count(*) FROM cash_close c JOIN store s ON s.id = c.store_id "
                             "WHERE s.code = 'MAIN';", title="MAIN's closes")
        log.write(f"\nOn the old code: {after_resend} (before the resends: {on_old}); MAIN's closes: {closes}.")
        log.check(after_resend == more(on_old, receipts=1, adjustments=1, closes=int(closes))
                  and goods.order_status(first) == "DISPATCHED" and goods.held("Лоран бежевий", "S") == 5,
                  "the pages left open resend all five to the old code: the delivery and the correction recorded; the "
                  f"dispatch and the return answered as recorded and not again (order {letter[first]} dispatched once, "
                  "Лоран бежевий S 5 of 6)")
        log.write(f"\nStill kept: {[(n, o[2]) for n, o in outcomes.items() if o[2]]}.")
        for name, hand in (("Оксана", oksana), ("Дарина", daryna), ("Лариса", larysa), ("Олена", olena),
                           ("Ніна", nina)):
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
        at_backup = state(server, "What the backup holds, read just after the update")
        for hand in (oksana, daryna, nina, vira, larysa, olena, bohdana, tetiana):
            kw.opened(hand)
        log.write("\nОксана, Дарина, Ніна, Віра, Лариса, Олена, Богдана and Тетяна open the app: the new page.")

        # --- part 5: going back whole, with kept work -----------------------
        log.write("\n# Part 5. Going back, 3: everything, from the backup the update took, with kept work")
        goods.model("Бернар", "сірий", "NUMERIC_EU", ["46", "48"])
        goods.receive("Бернар сірий", "46", 3)
        goods.receive("Бернар сірий", "48", 3)
        fortuna = goods.supplier("Фортуна", "0671234568")
        order_c = goods.order("Лоран шоколад", "L", "2600.00")
        log.write("\nAfter the backup, through the API: a new model, Бернар сірий 46 and 48, three of each delivered; "
                  "a new supplier «Фортуна»; order C of MAIN by «Нова пошта», Лоран шоколад L.")
        dispatch(daryna, MARCEL, lose=True)   # the other Марсель order, made before the backup
        held_seen(daryna)
        daryna.offline(on=True)
        receive(oksana, "Марсель", MARCEL, "50", 1, offline=True)
        correct(larysa, "Лоран", CHOC, "M", SHARED, 1, lose=True)
        held_seen(larysa)
        larysa.offline(on=True)
        to_supplier(olena, "Беларді", "Лоран", BEIGE, "L", 1, offline=True)
        first_count(tetiana, "300", lose=True)
        held_seen(tetiana)
        tetiana.offline(on=True)
        dispatch(vira, "Лоран", offline=True)  # order C, made after it
        receive(nina, "Бернар", BERNARD, "48", 1, lose=True)
        held_seen(nina)
        nina.offline(on=True)
        to_supplier(bohdana, "Фортуна", "Бернар", BERNARD, "46", 1, lose=True)
        held_seen(bohdana)
        bohdana.offline(on=True)
        kinds = {"Дарина": (daryna, "dispatch"), "Оксана": (oksana, "receipt"), "Лариса": (larysa, "adjustment"),
                 "Олена": (olena, "supplier"), "Тетяна": (tetiana, "count"), "Віра": (vira, "dispatch"),
                 "Ніна": (nina, "receipt"), "Богдана": (bohdana, "supplier")}
        log.check(all(keeping(h, k) for h, k in kinds.values()),
                  f"kept on the phones, of what the backup holds: Дарина's «Відправлено» of order {letter[other]} recorded, its answer "
                  "lost; Оксана's delivery of Марсель 50 never sent; Лариса's correction of Лоран шоколад M recorded, "
                  "its answer lost; Олена's return of Лоран бежевий L to «Беларді» never sent; Тетяна's first count of "
                  "SECOND (300) recorded, its answer lost. Of what was made after it: Віра's «Відправлено» of order C "
                  "never sent; Ніна's delivery of Бернар 48 recorded, its answer lost; Богдана's return of Бернар 46 to "
                  f"«Фортуна» recorded, its answer lost: {[(n, keeps(h)) for n, (h, _) in kinds.items()]}")
        counted_at = kyiv_now()
        left = state(server, "What the server being left holds")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the nights")
        log.check(pulled.returncode == 0 and night in nights(collected),
                  f"the owner's computer holds the backup the update took: {night}")
        archive = next(collected.rglob(f"{night}.dump.age"))
        opened_dump = subprocess.run([str(DOCKER_BIN / "docker"), "run", "--rm", "--network", "none", "-v",
                                      f"{owner_pc}:/owner", "--entrypoint", "age", OPS_IMAGE, "--decrypt",
                                      "-i", "/owner/birka-backup-key.txt", "-o", "/owner/birka.dump",
                                      f"/owner/{archive.relative_to(owner_pc)}"], capture_output=True, text=True)
        digest = subprocess.run(["shasum", "-a", "256", str(owner_pc / "birka.dump")], capture_output=True,
                                text=True).stdout.split()[0]
        log.check(opened_dump.returncode == 0 and digest == manifest["archive_sha256"],
                  "restoring for real's steps 1-2: opened with the owner's key; its SHA-256 equals `archive_sha256`")
        shutil.copy(owner_pc / "birka.dump", server.infra / "backups/birka.dump")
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
        restored = state(server, "What the server holds restored")
        log.check(restored == at_backup,
                  f"the backup's: lost since it, {({k: left[k] - restored[k] for k in left})}")
        gone = server.psql("SELECT (SELECT count(*) FROM customer_order WHERE id = '" + order_c + "'), "
                           "(SELECT count(*) FROM supplier WHERE id = '" + fortuna + "'), "
                           "(SELECT count(*) FROM product_variant WHERE id = '"
                           + goods.size("Бернар сірий", "46")[0] + "');",
                           title="Order C, «Фортуна», Бернар: made after the backup")
        log.check(gone == "0|0|0", f"what was made after the backup is gone: order C, «Фортуна», Бернар ({gone})")
        outcomes = {}
        for name, (hand, kind) in kinds.items():
            outcomes[name] = back_on(hand, name, kind, log)
        sent_at = kyiv_now()
        log.write(f"\nТетяна's count went back on the network at about {sent_at:%H:%M:%S}, "
                  f"{(sent_at - counted_at).total_seconds():.0f} s or more after «Так, закрити».")
        resent = state(server, "What the server holds after the phones came back")
        second_closes = server.psql("SELECT count(*) FROM cash_close c JOIN store s ON s.id = c.store_id "
                                    "WHERE s.code = 'SECOND';", title="SECOND's closes")
        log.write(f"\nRestored and resent: {resent} (restored: {restored}); SECOND's closes: {second_closes}; "
                  f"order {letter[other]} {goods.order_status(other)}.")
        log.check(resent == more(restored, dispatched=1, receipts=1, adjustments=1, supplier_returns=1,
                                 closes=int(second_closes))
                  and goods.order_status(other) == "DISPATCHED",
                  f"of what the backup holds: Дарина's «Відправлено» of order {letter[other]} recorded again, the restore having "
                  "taken it; Оксана's delivery recorded; Лариса's correction recorded again; Олена's return "
                  "recorded")
        before_names = ("Дарина", "Оксана", "Лариса", "Олена", "Тетяна")
        log.write(f"\nOf what the backup holds, still kept: {[(n, outcomes[n][2]) for n in before_names if outcomes[n][2]]}.")
        held = {name: kinds[name] for name in kinds if keeps(kinds[name][0])}
        log.write(f"\nStill kept after coming back: {sorted(held)}.")
        for name, (hand, kind) in held.items():
            presses = pressed(hand, kind, 3)
            log.write(f"\n{name} presses «{CHECKS[kind]}» three times: " + "; ".join(
                f"{sent} → «{told}»" for sent, told in presses))
            hand.calls()
            kw.opened(hand)
            time.sleep(5)
            menu = count(hand, role("navigation", "Розділи"))
            log.write(f"\n{name}, reopened from the bot: {posts(hand.calls())}; it says «{' | '.join(said(hand)[:6])}»; "
                      f"the menu {'is there' if menu else 'stands aside'}; keeps {keeps(hand)}")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- part 6: fixed forward -----------------------------------------
        log.write("\n# Part 6. Fixed forward; what is still kept, resent to main")
        update(server, new, "Fixed forward: a new version, the block whole")
        log.check(running(server) == (new, "0041/0041"), f"the API runs `{new}` on `{NEW_HEAD}`")
        for name, (hand, kind) in held.items():
            hand.calls()
            try:
                kw.opened(hand)
            except RuntimeError as error:
                log.write(f"\n{name}'s page: {str(error)[:200]}")
            time.sleep(6)
            log.write(f"\n{name}, reopened on main: {posts(hand.calls())}; it says {said(hand)[:6]}; keeps "
                      f"{keeps(hand)}")
            if keeps(hand):
                log.write(f"\n{name} presses «{CHECKS[kind]}»: {pressed(hand, kind, 1)}")
        log.write(f"\nStill kept on main: {sorted(n for n, (h, _) in held.items() if keeps(h))}.")

        # --- part 7: a store archived with goods of its own and an open order --
        archive_part(log, server, goods, hands)
        log.write(f"\nThe pages' console errors: {({key: hand.errors() for key, hand in hands.items()})}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        try:
            if phones:
                phones.quit()
            server.sh("docker compose --profile ops down -v --remove-orphans --rmi local", title="Removed, with this "
                      "project's own images", expect=None)
        except Exception as error:  # noqa: BLE001
            log.write(f"\nCould not remove: {error!r}")
        shutil.rmtree(WORK, ignore_errors=True)
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


def refusal_words(hand: Hand, asked: list) -> str:
    hand.see(role("alert"), timeout=8000)
    time.sleep(1)
    return " ".join(hand.screen(asked).split())


def archive_part(log: Log, server: Server, goods: Goods, hands: dict[str, Hand]) -> None:
    owner_hand, zoriana, marko = hands["owner"], hands["zoriana"], hands["marko"]
    log.write("\n# Part 7. «Магазин у ТЦ» archived with goods of its own and an open order")
    tetiana_api = Phone(TETIANA_TG, "Тетяна")
    goods.receive("Марсель чорний", "52", 1, store=goods.second, at=goods.child, by=tetiana_api)
    order_d = goods.order("Марсель чорний", "48", "2500.00", store=goods.second)
    log.write(f"\nThrough the API: one Марсель 52 delivered into «{CHILD}» by Тетяна, a seller of SECOND; order D of SECOND by «Нова пошта», "
              f"Марсель 48 from «{SHARED}», {goods.order_status(order_d, goods.second)}.")
    question, yes = f"Закрити «{SECOND_NAME}» в архів?", f"Так, закрити в архів «{SECOND_NAME}»"
    kw.opened(owner_hand, MAIN_DOOR)
    store_state(owner_hand, SECOND_NAME, "Закрити в архів", question, yes, "Репетиція: магазин закрито")
    asked = role("dialog", question)
    first = refusal_words(owner_hand, asked)
    log.check("Закрити в архів можна лише порожній магазин." in first and CHILD in first
              and "Відкриті замовлення · 1" in first,
              f"the owner archives SECOND on «Магазини»: refused, its own warehouse and the open order named: "
              f"`{first[-400:]}`")
    owner_hand.tap(asked, role("button", "Скасувати"))
    pause()
    kw.opened(zoriana)
    variant, size = goods.size("Марсель чорний", "52")
    child_sale(zoriana, variant, size, goods.child, "2600", lose=True)
    held_seen(zoriana)
    lost = zoriana.lost()
    zoriana.offline(on=True)
    log.check(bool(lost) and lost.get("status") == 201 and keeping(zoriana, "sale")
              and goods.held("Марсель чорний", "52", goods.child, goods.second, tetiana_api) == 0,
              f"Зоряна sells the last coat of «{CHILD}» (Марсель 52, 2 600): recorded, its answer lost "
              f"({lost and lost.get('status')}); the phone keeps it, then loses its network")
    kw.opened(marko, SECOND_DOOR)
    cancel_order(marko, "Марсель", offline=True)
    log.check(shown_kept(marko, "cancel") and keeping(marko, "cancel"),
              f"with no network, Марко's phone keeps order D's cancel, never sent: {said(marko)[:3]}")
    store_state(owner_hand, SECOND_NAME, "Закрити в архів", question, yes, "Репетиція: магазин закрито")
    second = refusal_words(owner_hand, asked)
    log.check("Відкриті замовлення · 1" in second and CHILD not in second,
              f"archived again: refused for the open order alone, the warehouse empty since the sale the phone "
              f"keeps: `{second[-400:]}`")
    owner_hand.tap(asked, role("button", "Скасувати"))
    pause()
    seen = back_on(marko, "Марко", "cancel", log)
    log.check(not seen[2] and goods.order_status(order_d, goods.second) == "CANCELLED",
              "Марко's phone back on the network: the cancel recorded, nothing kept")
    kw.opened(marko, SECOND_DOOR)
    receive(marko, "Марсель", MARCEL, "50", 1, warehouse=CHILD, offline=True)
    log.check(shown_kept(marko, "receipt") and keeping(marko, "receipt"),
              f"with no network, Марко's phone keeps a delivery into «{CHILD}» (Марсель 50), never sent")
    before = state(server, "What the server holds before the archive")
    store_state(owner_hand, SECOND_NAME, "Закрити в архів", question, yes, "Репетиція: магазин закрито")
    archived = owner_hand.see(text(f"«{SECOND_NAME}»: в архіві."))
    log.check(archived, "the order cancelled, the warehouse empty: the owner archives SECOND")
    for name, hand, kind in (("Зоряна", zoriana, "sale"), ("Марко", marko, "receipt")):
        back_on(hand, name, kind, log)
    log.check(keeping(zoriana, "sale") and keeping(marko, "receipt")
              and state(server, "What the server holds after the archive") == before,
              "the store archived: both resends refused, nothing recorded; both phones keep theirs")
    zoriana.calls()
    zoriana.open()
    time.sleep(6)
    log.write(f"\nЗоряна, reopened from the bot: {posts(zoriana.calls())}; it says {said(zoriana)[:5]}; the menu "
              f"{'is there' if count(zoriana, role('navigation', 'Розділи')) else 'is not'}; keeps {keeps(zoriana)}")
    store_state(owner_hand, SECOND_NAME, "Відкрити знову", f"Відкрити «{SECOND_NAME}» знову?",
                f"Так, магазин працює «{SECOND_NAME}»", "Репетиція: відкриваємось")
    log.check(owner_hand.see(text(f"«{SECOND_NAME}»: працює.")), "the owner opens SECOND again")
    for name, hand, door, kind in (("Зоряна", zoriana, None, "sale"), ("Марко", marko, SECOND_DOOR, "receipt")):
        hand.calls()
        kw.opened(hand, door)
        settled = False
        for _ in range(30):
            if not keeping(hand, kind):
                settled = True
                break
            time.sleep(1)
        log.check(settled and "записано один раз" in words(hand),
                  f"{name}, reopened in SECOND: settled once ({posts(hand.calls())}); {said(hand)[:4]}")
    log.check(state(server, "What the server holds after both settled") == more(before, receipts=1)
              and goods.held("Марсель чорний", "50", goods.child, goods.second, tetiana_api) == 1,
              f"Зоряна's sale answered as recorded, not again; Марко's delivery recorded once: «{CHILD}» holds "
              "Марсель 50 again, in a store that trades")


def trial(log: Log, server: Server, goods: Goods, hands: dict[str, Hand]) -> int:
    """Each screen once, kept with no network and sent once back on it, for
    the script's own locators; then the archive's part."""
    steps = (("Оксана", "oksana", "receipt", lambda h: receive(h, "Лоран", CHOC, "L", 2, offline=True)),
             ("Дарина", "daryna", "dispatch", lambda h: dispatch(h, MARCEL, offline=True)),
             ("Лариса", "larysa", "adjustment", lambda h: correct(h, "Лоран", BEIGE, "M", SHARED, 1, offline=True)),
             ("Олена", "olena", "supplier",
              lambda h: to_supplier(h, "Беларді", "Лоран", BEIGE, "S", 1, offline=True)),
             ("Ніна", "nina", "count", lambda h: first_count(h, "500", offline=True)))
    for name, key, kind, step in steps:
        hand = hands[key]
        try:
            kw.opened(hand)
            step(hand)
            log.write(f"\n{name}: shown kept {shown_kept(hand, kind)}, journal {keeping(hand, kind)}; it says "
                      f"{said(hand)[:4]}")
            back_on(hand, name, kind, log)
        except Exception as error:  # noqa: BLE001
            log.finding(f"{name}, {kind}: {error!r}")
            hand.offline(on=False)
    log.write(f"\nState: {state(server, 'What the server holds')}")
    try:
        archive_part(log, server, goods, hands)
    except Exception as error:  # noqa: BLE001
        log.finding(f"the archive's part: {error!r}")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

"""The phone's side of a new version and of going back, rehearsed on
2026-12-04 with the server runbook as it stands at main.

The update rehearsal of 2026-12-03 took the server across `0039`-`0041`
through the API alone. It listed the phone as not rehearsed: a page left
open across the update, a kept first days' operation held on going back by
the code alone, the old page's «Не вдалося прочитати збережений продаж…»,
the app reopened after each step; also going back to `0040`'s code, where
only «з паперу» is new, a first days' return or payment, and `0039`'s own
downgrade refusal. This takes one server from main as it was on
2026-10-16 just before `0041` (`7d6835db`, #93, schema `0040`) to main and
back, with real pages of the app open in a browser beside it:

1. **Installed at the old release**, used: the owner, three sellers, an
   opening list, deliveries, a debt in parts, sales. A return typed from
   paper during an outage, and the downgrade to `0038` asked: refused by
   `0039`.
2. **The old page open** on Оксана's phone, which keeps a sale while it has
   no network.
3. **A new version**, the block whole, with that page left open. The kept
   sale is resent and recorded; the old page sells, and types an outage's
   paper sale and return. Then reopened: the new page.
4. **The first days' paper on the new page**: a sale, a return and a
   payment, each «з паперу». Then a page of the new version left open keeps
   three: a sale and a return never recorded (no network), and a payment
   recorded whose answer was lost.
5. **Going back, 1: the code alone.** The page left open resends them: each
   refused, each still kept. Reopened on the old build: it cannot read them,
   and holds the phone. Another phone works on the old code.
6. **Fixed forward**: the block whole. Reopened: the kept three are sent
   and settled, the payment once.

Everything runs in the Compose project `birka-edge-check`, Caddy on this
Mac's loopback (58080/58443) and nothing else published; the containers sit
on an internal network. The phones are headless Chromium pages, a Pixel 7's
screen in Kyiv's time, driven by `phones.mjs` beside this script. Test
secrets are made for the run and kept out of the log. The install
rehearsal's script (2026-12-03) gives the log, the server's shell, the
signed sign-in and the shop.

Usage: rehearse_phone_going_back.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.request
import uuid
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location(
    "install_rehearsal", HERE.parent / "2026-12-03-install-restore-rehearsal/rehearse_install_restore.py")
install = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(install)

Log, Server, Phone, Shop = install.Log, install.Server, install.Phone, install.Shop
REPO, HOME, DOCKER_BIN, PROJECT, HTTPS = install.REPO, install.HOME, install.DOCKER_BIN, install.PROJECT, install.HTTPS
OWNER_TG, SELLER_TG, KYIV, FILE_1, BOT_TOKEN = (install.OWNER_TG, install.SELLER_TG, install.KYIV, install.FILE_1,
                                                install.BOT_TOKEN)
CASHIER_TG, NINA_TG = 700_000_406, 700_000_407
SELLERS = ((SELLER_TG, "Оксана"), (CASHIER_TG, "Дарина"), (NINA_TG, "Ніна"))
WORK = HOME / ".cache/birka-runtime/rehearsal-phone-1204"
OLD = "7d6835db"            # main on 2026-10-16 (#93), just before 0041: schema 0040
OLD_HEAD = "0040_warehouse_stocktake"
NEW_HEAD = "0041_first_days_mark"
READY = f"curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:{HTTPS}/api/v1/ready; echo"
PHONES_PORT = 58990


def paper(days_back: int, hour: str) -> str:
    return (datetime.now(KYIV) - timedelta(days=days_back)).strftime(f"%Y-%m-%dT{hour}")


# --- locators, as phones.mjs takes them ----------------------------------
def role(kind: str, name: str | dict | None = None, exact: bool = True) -> list:
    opts = {} if name is None else {"name": name, "exact": exact} if isinstance(name, str) else {"name": name}
    return ["role", kind, opts]


def label(text: str | dict, exact: bool = True) -> list:
    return ["label", text, {"exact": exact} if isinstance(text, str) else {}]


def text(t: str | dict, exact: bool = False) -> list:
    return ["text", t, {"exact": exact} if isinstance(t, str) else {}]


def css(selector: str) -> list:
    return ["css", selector]


def starts(words: str) -> dict:
    """A name or text that starts with these words, matched as written."""
    return {"starts": words}


class Phones:
    """Real pages of the app, kept open while the server changes."""

    def __init__(self, log: Log | None, *, spawn: bool = True) -> None:
        self.log = log
        if not spawn:  # one already listening, for trying flows by hand
            self.proc = None
            return
        node = shutil.which("node", path="/usr/local/bin:/opt/homebrew/bin:/usr/bin")
        self.proc = subprocess.Popen(
            [node, str(HERE / "phones.mjs")],
            env={"PATH": "/usr/local/bin:/opt/homebrew/bin:/usr/bin:/bin", "HOME": str(HOME),
                 "FRONTEND": str(REPO / "frontend"), "BASE": f"https://localhost:{HTTPS}", "BOT_TOKEN": BOT_TOKEN,
                 "PORT": str(PHONES_PORT),
                 "PLAYWRIGHT_BROWSERS_PATH": str(HOME / ".cache/birka-runtime/browsers")},
            stdout=subprocess.DEVNULL, stderr=open(WORK / "phones.err", "w"))
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", PHONES_PORT), timeout=1).close()
                return
            except OSError:
                time.sleep(0.2)
        raise RuntimeError("the phones never started")

    def do(self, op: str, **command):
        request = urllib.request.Request(f"http://127.0.0.1:{PHONES_PORT}/", method="POST",
                                         data=json.dumps({"op": op, **command}).encode())
        with urllib.request.urlopen(request, timeout=180) as answer:
            said = json.loads(answer.read())
        if not said["ok"]:
            raise RuntimeError(f"{command.get('phone')} {op}: {said['error'][:600]}")
        return said["value"]

    def quit(self) -> None:
        try:
            self.do("quit")
        except Exception:  # noqa: BLE001
            pass
        if self.proc is None:
            return
        try:
            self.proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self.proc.kill()


PAY = role("group", "Продати — як платить покупець")
PAPER = role("dialog", "З паперу")
FIRST_DAYS = "Перші дні, до затвердження залишків"


class Hand:
    """One person's phone, as their hand moves on it."""

    def __init__(self, phones: Phones, phone: str) -> None:
        self.phones = phones
        self.phone = phone

    def __getattr__(self, op: str):
        return lambda **kw: self.phones.do(op, phone=self.phone, **kw)

    def see(self, *loc: list, timeout: int = 15000) -> bool:
        return self.phones.do("visible", phone=self.phone, loc=list(loc), timeout=timeout)

    def screen(self, *loc: list) -> str:
        return self.phones.do("aria", phone=self.phone, loc=list(loc) or [role("main")])

    def tap(self, *loc: list) -> None:
        self.phones.do("click", phone=self.phone, loc=list(loc))

    def type_in(self, text_: str, *loc: list) -> None:
        self.phones.do("fill", phone=self.phone, loc=list(loc), text=text_)

    def tick(self, *loc: list) -> None:
        self.phones.do("check", phone=self.phone, loc=list(loc))

    def settled(self, sheet: list) -> None:
        """A sheet takes taps once it has slid in (`data-ready`)."""
        if not self.see(sheet, ["and", "[data-ready]"]):
            raise RuntimeError(f"{self.phone}: {sheet} never settled")

    def into_store(self, door_name: str = "Магазин на Ринку MAIN") -> None:
        """Opened: the store's door for someone with two stores, the
        workspace for someone with one."""
        door = role("button", door_name)
        for _ in range(40):
            if self.phones.do("count", phone=self.phone, loc=[door]):
                self.tap(door)
                break
            if self.phones.do("count", phone=self.phone, loc=[role("navigation", "Розділи")]):
                break
            time.sleep(0.5)
        if not self.see(role("navigation", "Розділи")):
            raise RuntimeError(f"{self.phone}: no workspace")

    # --- the old release's till (7d6835db) --------------------------------
    def old_sale(self, model: str, size: str, price: str, *, paper_at: str | None = None,
                 offline: bool = False) -> None:
        self.tap(role("navigation", "Розділи"), role("button", "Продаж"))
        if self.phones.do("count", phone=self.phone, loc=[role("button", "Новий продаж")]):
            self.tap(role("button", "Новий продаж"))  # the last sale's receipt
        if paper_at:  # a time of yesterday's: it is night in Kyiv as this runs
            self.tick(label("Вношу продаж з паперу"))
            self.type_in(paper_at, label("Час з паперу"))
            self.tick(label("Це було вчора"))
        self.tap(role("group", model), role("button", starts(f"{size} · ")))
        self.type_in(price, label("Ціна, грн"))
        if offline:
            self.offline(on=True)
        self.tap(PAY, role("button", "З паперу · Готівка" if paper_at else "Готівка"))

    def old_return(self, sale: str, *, paper_at: str) -> None:
        self.tap(role("navigation", "Розділи"), role("button", "Повернення"))
        self.tap(role("article"), ["filter", {"hasText": sale}], role("button", "Оформити повернення"))
        self.tick(label("Вношу повернення з паперу"))
        self.type_in(paper_at, label("Час з паперу"))
        self.tick(label("Це було вчора"))
        self.type_in("1", label("Цілих"))
        self.tap(role("button", starts("З паперу · Повернути покупцю")))

    # --- the new release's till (main) -------------------------------------
    def till(self) -> None:
        """The till, a result before it read and put away («Зрозуміло»)."""
        self.tap(role("navigation", "Розділи"), role("button", "Продаж"))
        for done in ("Новий продаж", "Зрозуміло"):  # a receipt, or a kept one's result
            if self.phones.do("count", phone=self.phone, loc=[role("button", done)]):
                self.tap(role("button", done))

    def first_days(self, switch: str, day: str, hour: str) -> None:
        """The paper switch on, its sheet's first days, the paper's day and hour."""
        self.tick(label(switch))
        if not self.see(PAPER, timeout=3000):
            self.tap(css(".paper-series"))
        self.settled(PAPER)
        self.tick(PAPER, role("radio", FIRST_DAYS))
        self.tap(PAPER, role("button", "Готово"))
        if self.phones.do("count", phone=self.phone, loc=[label("День з паперу")]):
            self.type_in(day, label("День з паперу"))
            self.type_in(hour, label("Час з паперу"))

    def new_first_days_sale(self, model: str, size: str, price: str, day: str, hour: str, *,
                            offline: bool = False) -> None:
        self.till()
        self.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
        self.first_days("Вношу продаж з паперу", day, hour)
        self.tap(role("group", model), role("button", starts(f"{size}, вільно")))
        self.settled(role("dialog", "Кошик"))
        self.type_in(price, role("dialog", "Кошик"), label("Ціна, грн"))
        self.tap(role("dialog", "Кошик"), role("button", "Готово"))
        if offline:
            self.offline(on=True)
        self.tap(PAY, role("button", "З паперу · Готівка"))

    def new_first_days_return(self, model_size: str, day: str, hour: str, *, offline: bool = False) -> None:
        self.till()
        self.tap(role("group", "Продаж, повернення або внесок"), role("button", "Повернути"))
        self.tap(role("button", starts(f"Оформити повернення: {model_size},")))
        self.first_days("Вношу повернення з паперу", day, hour)
        self.tap(role("button", "Цілі: більше"))
        if offline:
            self.offline(on=True)
        self.tap(role("button", starts("З паперу · Повернути покупцю")))

    def new_first_days_payment(self, debtor: str, amount: str, day: str, hour: str, *, lose: bool = False) -> None:
        self.till()
        self.tap(role("group", "Продаж, повернення або внесок"), role("button", "Внесок"))
        self.tap(role("button", starts(f"Відкрити борг: {debtor}")))
        self.first_days("Вношу внесок з паперу", day, hour)
        for digit in amount:
            self.tap(role("group", "Внесок"), role("button", digit))
        if lose:
            self.lose(path="/payments")
        self.tap(role("group", "Внесок"), role("button", "З паперу · Готівка"))


LEDGER = ("SELECT 'sales', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), "
          "count(*) FILTER (WHERE outage_first_days) FROM sale\n"
          "UNION ALL SELECT 'returns', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), "
          "count(*) FILTER (WHERE outage_first_days) FROM refund\n"
          "UNION ALL SELECT 'payments', count(*), count(*) FILTER (WHERE during_outage AND NOT outage_first_days), "
          "count(*) FILTER (WHERE outage_first_days) FROM credit_entry WHERE kind = 'PAYMENT';")


def ledger(server: Server, title: str, *, before_0041: bool = False) -> dict[str, tuple[int, int, int]]:
    """Every sale, return and debt payment: all, an outage's paper, the
    first days' paper («з паперу»; none before `0041`, which has no column
    for it)."""
    sql = LEDGER.replace("NOT outage_first_days", "true").replace("WHERE outage_first_days", "WHERE false") \
        if before_0041 else LEDGER
    rows = server.psql("\\set ON_ERROR_STOP on\n" + sql, title=title).splitlines()
    return {r.split("|")[0]: tuple(int(n) for n in r.split("|")[1:]) for r in rows if r}


def plus(before: dict, **more: tuple[int, int, int]) -> dict:
    return {k: tuple(a + b for a, b in zip(v, more.get(k, (0, 0, 0)))) for k, v in before.items()}


def update(server: Server, new: str, title: str) -> None:
    """"A new version", the block whole. The image prune is not run: on this
    Mac it reaches other projects' images and the build cache."""
    srv = server.srv
    server.sh(
        "docker compose --profile ops run --rm ops                 # a backup now, before anything changes\n"
        f"git -C {srv} fetch && git -C {srv} checkout {new}\n"
        f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
        "docker compose build && docker compose --profile ops build ops\n"
        "docker compose --profile ops run --rm --no-deps ops alembic upgrade head   # if this fails, stop here\n"
        "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role   # the rights, new tables too\n"
        "docker compose up -d\n"
        f"{READY}\n"
        "# docker image prune -f && docker builder prune -f --filter until=720h   (not run: other projects' images "
        "on this Mac)",
        title=title, timeout=2400, tail=12)


def code_alone(server: Server, title: str) -> None:
    srv = server.srv
    server.sh(
        f"git -C {srv} checkout {OLD}\n"
        f"export BIRKA_RELEASE=$(git -C {srv} rev-parse --short HEAD)\n"
        "docker compose build && docker compose --profile ops build ops\n"
        "docker compose up -d\n"
        f"{READY}",
        title=title, timeout=2400, tail=12)


def running(server: Server) -> tuple[str, str]:
    said = server.sh("docker compose exec -T api printenv BIRKA_RELEASE\n"
                     "docker compose exec -T api sh -c 'ls migrations/versions | grep -E \"^[0-9]{4}_\" | sort | tail -1'\n"
                     "docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -At "
                     "-c \"SELECT version_num FROM alembic_version\"'",
                     title="What the API runs (its release, its code's newest migration), and the schema",
                     release=False).stdout.split()
    return said[0], said[1].removesuffix(".py").split("_", 1)[0] + "/" + said[2].split("_", 1)[0]


def served() -> str:
    """The page a phone gets when it opens the app now: its script."""
    import httpx
    page = httpx.get(f"https://localhost:{HTTPS}/", verify=False, timeout=30).text
    return next(part.split('"')[0] for part in page.split('src="')[1:] if part.startswith("/assets/"))


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(install.OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: the phone's side of a new version, and of going back\n\nFrom `{OLD}` (main on 2026-10-16, "
              f"just before `0041`, schema `{OLD_HEAD}`) to main at `{new}` (`{NEW_HEAD}`) and back; started "
              f"{time.strftime('%Y-%m-%d %H:%M:%S %Z')}. Compose project `{PROJECT}`; test secrets, the tests' fake bot "
              "token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages "
              "(`phones.mjs`), a Pixel 7's screen in Kyiv's time, each with its own storage.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    try:
        # --- part 1: the old release, installed and used ---------------------
        log.write(f"\n# Part 1. The old release, `{OLD}`, installed and used")
        owner_pc = WORK / "owners-computer"
        owner_pc.mkdir()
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
        for variant, size, n in ((choc, choc_sizes["L"], 8), (beige, beige_sizes["XL"], 6), (choc, choc_sizes["M"], 4),
                                 (black, black_sizes["48"], 2), (black, black_sizes["50"], 2),
                                 (black, black_sizes["52"], 2)):
            owner.ok("POST", "/api/v1/inventory/receipts", shop.receipt(variant, size, n), key=True, expect=201)
        sold = owner.ok("POST", "/api/v1/sales", shop.sale_body(
            beige, beige_sizes["XL"], price="2000.00", credit={
                "customer_name": "Ірина Винна", "customer_phone": "0671110003", "paid_now": "500.00"}),
            key=True, expect=201)
        credit = sold["credit"]["credit_id"]
        for variant, size, price in ((beige, beige_sizes["XL"], "2000.00"), (choc, choc_sizes["M"], "2300.00"),
                                     (black, black_sizes["48"], "2400.00"), (black, black_sizes["50"], "2500.00")):
            last = owner.ok("POST", "/api/v1/sales", shop.sale_body(variant, size, price=price), key=True, expect=201)
            if price == "2000.00":
                returned = last
        paper_return = owner.call("POST", f"/api/v1/sales/{returned['id']}/refunds", {
            "command_id": str(uuid.uuid4()), "payment_method": "CASH", "outage": {"at": paper(1, "17:00")},
            "lines": [{"sale_item_id": returned["items"][0]["id"], "quantity": 1, "restock": True,
                       "condition": "INTACT"}]}, key=True)
        if not log.check(paper_return.status_code == 201,
                         f"a return typed from paper during an outage, on the old release ({paper_return.status_code}"
                         f"{'' if paper_return.status_code == 201 else ': ' + paper_return.text[:300]})"):
            raise RuntimeError("no marked return: the downgrade below would not be refused")
        log.write("\nUsed at the old release: an opening list of 7 approved; deliveries; Ірина owes 1 500 of 2 000; "
                  "four cash sales (2 000, 2 300, 2 400, 2 500), the first returned, typed from paper during an outage, "
                  f"yesterday 17:00. On hand: {shop.on_hand()}")
        refused = server.sh("docker compose --profile ops run --rm --no-deps ops alembic downgrade 0038_customer_erasure",
                            title="The downgrade to `0038` asked, while a return carries the outage's mark and no "
                                  "stocktake exists", expect=None, tail=8)
        log.check(refused.returncode != 0 and "0038 cannot hold the mark «під час збою» on returns and payments"
                  in refused.stdout, "refused by `0039` itself: «0038 cannot hold the mark «під час збою» on returns "
                                     "and payments…»")
        tables = server.psql("SELECT version_num, (SELECT count(*) FROM information_schema.tables WHERE table_schema = "
                             "'public' AND table_name LIKE 'stocktake%') FROM alembic_version;",
                             title="The schema after it, and the stocktake's tables (0040)")
        log.check(tables == f"{OLD_HEAD}|3", f"and changes nothing: `0040`'s own step had run before `0039` refused; "
                                             f"one transaction (`{tables}`)")
        server.wait_ready()

        # --- part 2: the old pages ---------------------------------------------
        log.write("\n# Part 2. The old release's page, open on Оксана's phone")
        phones = Phones(log)
        hands = {}
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("daryna", CASHIER_TG, "Дарина"),
                              ("owner", OWNER_TG, "Власниця"), ("nina", NINA_TG, "Ніна")):
            phones.do("new", phone=key, tg=tg, name=name)
            hands[key] = Hand(phones, key)
        oksana, daryna, owner_hand, nina = hands["oksana"], hands["daryna"], hands["owner"], hands["nina"]
        old_page = oksana.open()
        oksana.into_store()
        log.write(f"\nОксана opened the app: `{old_page}`, the page `{OLD}` serves.")
        oksana.old_sale("Лоран шоколад шоколад", "L", "1500", offline=True)
        kept = oksana.see(role("heading", "Незавершений продаж"))
        log.check(kept and any("sale-pending" in k for k in oksana.storage()),
                  "with no network, Оксана's sale (Лоран шоколад L, 1 500 готівкою) is kept on the phone: «Незавершений "
                  "продаж»; the phone holds it")
        before_update = ledger(server, "Sales, returns and debt payments (all, an outage's paper, the first days')",
                               before_0041=True)

        # --- part 3: a new version, the old page left open ---------------------
        log.write(f"\n# Part 3. A new version, `{OLD}` → `{new}`, with Оксана's page left open")
        update(server, new, "A new version (server runbook), the block whole")
        log.check(running(server) == (new, "0041/0041"), f"the API runs `{new}` on schema `{NEW_HEAD}`")
        now_served = served()
        log.check(now_served not in old_page, f"a phone that opens the app now gets the new page: `{now_served}`")
        log.check(oksana.eval(js="[...document.scripts].map(s => s.src.replace(location.origin, ''))") == old_page,
                  "Оксана's page left open is still the old one")
        oksana.calls()
        oksana.offline(on=False)
        confirmed = oksana.see(role("heading", "Продаж підтверджено"), timeout=60000)
        resent = [c for c in oksana.calls() if c.startswith("POST /api/v1/sales")]
        after_resend = ledger(server, "The ledger after Оксана's phone came back")
        log.check(confirmed and resent == ["POST /api/v1/sales 201"] and not oksana.storage()
                  and after_resend == plus(before_update, sales=(1, 0, 0)),
                  f"Оксана's phone back on the network: the kept sale is sent to the new server once ({resent}) and "
                  "recorded, «Продаж підтверджено»; the phone keeps nothing")
        oksana.tap(role("button", "Зрозуміло"))
        oksana.tap(role("navigation", "Розділи"), role("button", "Продаж"))
        oksana.tick(label("Вношу продаж з паперу"))
        old_mode = oksana.screen(role("region", "Режим: продаж з паперу"))
        log.check("продано під час збою" in old_mode and "Що вносите з паперу" not in oksana.screen(),
                  f"the old page's paper mode shows the old texts: no question which paper; `{old_mode.splitlines()[-1].strip()}`")
        oksana.old_sale("Лоран бежевий бежевий", "M", "1900", paper_at="18:00")
        typed = oksana.see(role("heading", "Продаж записано"))
        after_paper = ledger(server, "The ledger after Оксана's paper sale")
        log.check(typed and after_paper == plus(after_resend, sales=(1, 1, 0)),
                  "it sends an outage's mark as it always did: the paper sale (Лоран бежевий M, 1 900, yesterday 18:00) "
                  "is taken, an outage's, not «з паперу»")
        oksana.old_return("2300,00 грн", paper_at="17:30")
        for _ in range(20):
            after_return = ledger(server, "The ledger after Оксана's paper return")
            if after_return != after_paper:
                break
            time.sleep(1)
        log.check(after_return == plus(after_paper, returns=(1, 1, 0)),
                  "and a return typed from paper (the 2 300 sale, yesterday 17:30): an outage's, not «з паперу»")
        reopened = oksana.open()
        oksana.into_store()
        log.check(reopened != old_page and now_served in reopened,
                  f"reopened, Оксана's phone runs the new page: `{reopened}`")

        # --- part 4: the first days' paper, on the new page -------------------
        log.write("\n# Part 4. The first days' paper on the new page")
        day = paper(3, "x")[:10]
        oksana.till()
        oksana.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
        oksana.tick(label("Вношу продаж з паперу"))
        oksana.settled(PAPER)
        asks = oksana.screen(PAPER, role("group", "Що вносите з паперу?"))
        log.check(FIRST_DAYS in asks and "Сервер не відповідав" in asks,
                  "its paper switch asks which paper it is: «Перші дні, до затвердження залишків» or «Сервер не "
                  "відповідав»")
        oksana.tap(PAPER, role("button", "Готово"))
        shown = day[8:10] + "." + day[5:7]
        oksana.new_first_days_sale("Лоран бежевий бежевий", "S", "1800", day, "15:30")
        log.check(oksana.see(text(f"Продано з паперу · за папером {shown}, 15:30")),
                  f"a first days' sale (Лоран бежевий S, 1 800): «Продано з паперу · за папером {shown}, 15:30»")
        oksana.new_first_days_return("Марсель чорний чорний · 48", day, "16:00")
        log.check(oksana.see(text(f"Повернено з паперу · за папером {shown}, 16:00")),
                  f"a first days' return (Марсель 48): «Повернено з паперу · за папером {shown}, 16:00»")
        oksana.new_first_days_payment("Ірина Винна", "200", day, "16:30")
        log.check(oksana.see(text("Внесок 200,00 грн з паперу записано")),  # its no-break space matched as a space
                  "a first days' payment (Ірина, 200): «Внесок 200,00 грн з паперу записано…»")
        first = ledger(server, "The ledger after the first days' sale, return and payment")
        log.check(first == plus(after_return, sales=(1, 0, 1), returns=(1, 0, 1), payments=(1, 0, 1)),
                  f"each taken, each «з паперу» ({day})")
        owed = owner.get(f"/api/v1/credits/{credit}")["owed"]
        log.check(Decimal(owed) == 1300, f"Ірина owes 1 300 ({owed})")

        log.write("\nPages of the new version left open, each keeping a first days' operation:")
        daryna.open()
        daryna.into_store()
        daryna.new_first_days_sale("Лоран шоколад шоколад", "M", "2100", day, "11:00", offline=True)
        owner_hand.open()
        owner_hand.into_store()
        owner_hand.new_first_days_payment("Ірина Винна", "300", day, "12:00", lose=True)
        held_payment = owner_hand.see(role("heading", "ще не підтверджено", exact=False))
        owner_hand.offline(on=True)
        oksana.new_first_days_return("Марсель чорний чорний · 50", day, "13:00", offline=True)
        held = {
            "Дарина's sale, never recorded (no network)": (daryna, "sale-pending", "Продаж ще не підтверджено"),
            "the owner's payment, recorded, its answer lost": (owner_hand, "credit-pending", None),
            "Оксана's return, never recorded (no network)": (oksana, "return-pending", "Повернення ще не підтверджено"),
        }
        for what, (hand, kind, heading) in held.items():
            log.check((hand.see(role("heading", heading)) if heading else held_payment)
                      and any(kind in k for k in hand.storage()), f"kept on the phone: {what}")
        lost = owner_hand.lost()
        kept_ledger = ledger(server, "The ledger with the three kept")
        log.check(lost and lost.get("status") == 201 and kept_ledger == plus(first, payments=(1, 0, 1)),
                  f"the server recorded the payment ({lost and lost.get('status')}); the sale and the return it never saw")
        owed = owner.get(f"/api/v1/credits/{credit}")["owed"]
        log.check(Decimal(owed) == 1000, f"Ірина owes 1 000 ({owed})")
        first_days_sale = server.psql("SELECT id FROM sale WHERE outage_first_days ORDER BY created_at LIMIT 1;",
                                      title="The first days' sale")

        # --- part 5: going back by the code alone -----------------------------
        log.write(f"\n# Part 5. Going back, 1: the code alone, to `{OLD}`")
        code_alone(server, "Going back, 1 (server runbook): the previous commit, the release, the build, `up -d`, "
                           "the readiness check")
        log.check(running(server) == (OLD, "0040/0041"), f"the old code runs (`{OLD}`) on the schema left at "
                                                         f"`{NEW_HEAD}`")
        owner = Phone(OWNER_TG, "Власниця")
        read = owner.get(f"/api/v1/sales/{first_days_sale}").get("outage")
        log.check(read is not None and "first_days" not in read,
                  f"the old code reads the first days' sale as an outage's, «продано під час збою»: {read}")
        for hand, _, _ in held.values():
            hand.calls()
            hand.offline(on=False)
        time.sleep(35)  # each page checks the server every 20 s while it keeps something
        for what, (hand, kind, heading) in held.items():
            sent = [c for c in hand.calls() if c.startswith("POST")]
            alert = hand.screen(role("alert")) if hand.see(role("alert"), timeout=3000) else ""
            log.check(sent and all(c.endswith(" 422") for c in sent) and any(kind in k for k in hand.storage())
                      and "сервер не прийняв запит" in alert,
                      f"the page left open resends {what}: refused before the lookup ({sent}), still kept: "
                      f"`{alert.strip()}`")
        back = ledger(server, "The ledger on the old code")
        log.check(back == kept_ledger, "nothing recorded: the ledger as before going back")
        texts = {"daryna": "Не вдалося прочитати збережений продаж. Не очищайте дані застосунку; зверніться до "
                           "менеджера.",
                 "owner": "Не вдалося прочитати збережений внесок.",
                 "oksana": "Не вдалося прочитати збережене повернення."}
        for hand, _, _ in held.values():
            hand.open()
            hand.into_store()
            said = hand.screen(role("alert")) if hand.see(role("alert"), timeout=10000) else ""
            stopped = hand.phones.do("count", phone=hand.phone,
                                     loc=[role("navigation", "Розділи"), role("button", "Продаж"), ["and", ":disabled"]])
            log.check(texts[hand.phone] in said and stopped and hand.storage(),
                      f"{hand.phone}, reopened on the old build as going back asks: `{said.strip()}`; selling "
                      "stopped; its kept operation still on the phone")
        nina.open()
        nina.into_store()
        nina.old_sale("Лоран шоколад шоколад", "L", "1600")
        sold_old = nina.see(role("heading", "Продаж записано"))
        nina.tap(role("button", "Новий продаж"))
        nina.tick(label("Вношу продаж з паперу"))
        mode = nina.screen(role("region", "Режим: продаж з паперу"))
        log.check(sold_old and "продано під час збою" in mode and "Що вносите з паперу" not in nina.screen(),
                  "Ніна, who keeps nothing, sells on the old code; its paper mode knows only the outage's mark")
        old_end = ledger(server, "The ledger after Ніна's sale")
        log.check(old_end == plus(back, sales=(1, 0, 0)), "Ніна's sale recorded, nothing else")

        # --- part 6: fixed forward ------------------------------------------
        log.write("\n# Part 6. Fixed forward")
        update(server, new, "Fixed forward: the block whole")
        log.check(running(server) == (new, "0041/0041"), f"the API runs `{new}` again; nothing to migrate")
        settled = {"daryna": ("Продаж записано один раз", "Продано з паперу"),
                   "oksana": ("Повернення записано один раз", "Повернено з паперу"),
                   "owner": ("Внесок записано один раз", "Внесок з паперу 300,00 грн")}
        for hand, _, _ in held.values():
            hand.calls()
            hand.open()
            hand.into_store()
            heading, mark = settled[hand.phone]
            done = hand.see(role("heading", heading), timeout=20000)
            if not done:  # the owner opens on «Сьогодні»: the till holds the result
                hand.tap(role("navigation", "Розділи"), role("button", "Продаж"))
                done = hand.see(role("heading", heading), timeout=20000)
            log.check(done and mark in hand.screen() and not hand.storage(),
                      f"{hand.phone}, reopened: «{heading}», «{mark}…»; the phone keeps nothing "
                      f"({[c for c in hand.calls() if c.startswith('POST /api/v1/s') or 'payments' in c]})")
        final = ledger(server, "The ledger, fixed forward")
        log.check(final == plus(old_end, sales=(1, 0, 1), returns=(1, 0, 1)),
                  "Дарина's sale and Оксана's return recorded now, «з паперу»; the owner's payment not again")
        owed = Phone(OWNER_TG, "Власниця").get(f"/api/v1/credits/{credit}")["owed"]
        log.check(Decimal(owed) == 1000, f"Ірина owes 1 000, the payment counted once ({owed})")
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
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

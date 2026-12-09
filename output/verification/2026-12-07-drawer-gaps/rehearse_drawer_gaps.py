"""What the drawer run of 2026-12-07 left out, on real pages of the app with
the server runbook as it stands at main, across real days: started
2026-12-07, its counts sent across 06:00 Kyiv of 2026-12-09.

The run of 2026-12-07 (drawer-over-days-rehearsal-2026-12-07-report.md)
listed as not rehearsed: a difference at the close and the bot's word to the
owner; a close kept on a phone across 06:00; a whole day with no close; a
manager closing the child store's drawer, and the owner's view of both
stores' days. A store closes once a business day (06:00 to 06:00 Kyiv), so a
close counted before 06:00 needs a store not yet closed that business day:
the first counts are made today, the stores trade the next business day and
nobody closes it, and the counts are taken before the following 06:00 and
reach the server after it. Nothing is faked: no clock moved, no row dated
back.

0. **Today** (the business day of the start): each store's first count, then
   a cash sale at each.
1. **The next business day** (from 09:00, or whenever this Mac is awake
   before the counts): a cash sale at each store, 150 out of the second
   store's drawer for packets. Nobody closes either drawer.
2. **Across the following 06:00:** Оксана counts the main store's drawer at
   05:44 and Ліна, the second store's manager, at 05:53, both with no
   network. At 06:00:20 both phones are back: Оксана's count is over ten
   minutes old, Ліна's is not. Ліна's count is 100 short; she writes why.
   Оксана counts again, 50 over, and writes nothing. The bot's messages
   reach the owner, read where they arrive.
3. **Read:** the owner's «Закриття» of each store on her phone; each close's
   day, figures and the days nobody closed.

The bot's messages: the containers sit on an internal network, so Telegram
is a stand-in on it, answering as `api.telegram.org` with a certificate of
a rehearsal's own authority, which the watcher's container trusts beside
the usual ones (a file mounted over certifi's bundle). The stand-in records
each call: method, chat, text, whether silent. The app's code is main's,
unchanged.

Everything runs in the Compose project `birka-edge-check`, Caddy on this
Mac's loopback (58080/58443) and nothing else published. The phones are
headless Chromium pages (the phone rehearsal's `phones.mjs`, on 58991), a
Pixel 7's screen in Kyiv's time, opened without a Telegram version. Test
secrets are made for the run and kept out of the log. Waits are by the wall
clock, a minute at a time, so a Mac that slept is noticed when it wakes.
The power may go out here from 01:00 to 06:00 both nights (the user,
2026-12-08), so between parts the stand's containers are stopped
(`docker compose stop`, the database's volume kept) and started again
before the next part: the Mac waits on its battery with less to run. A
first start of 00:30 was stopped for this after its part 0
(`stopped-for-power.md`).

Usage: rehearse_drawer_gaps.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


drawer = _load("drawer_over_days", HERE.parent / "2026-12-05-drawer-over-days/rehearse_drawer_over_days.py")
second, pages, install = drawer.second, drawer.pages, drawer.install
Log, Server, Phone = install.Log, install.Server, install.Phone
REPO, HOME, PROJECT, KYIV, SELLER_TG, OWNER_TG, ADMIN_TG = (install.REPO, install.HOME, install.PROJECT, install.KYIV,
                                                            install.SELLER_TG, install.OWNER_TG, install.ADMIN_TG)
SEED, grant, Place, stores_of, warehouses = second.SEED, second.grant, second.Place, second.stores_of, second.warehouses
Phones, Hand, role, label, text, css, starts = (pages.Phones, pages.Hand, pages.role, pages.label, pages.text,
                                                pages.css, pages.starts)
TETIANA_TG, LINA_TG = second.TETIANA_TG, second.LINA_TG
sell_from, count_drawer, words, pause, opened, kyiv_now, next_six = (
    drawer.sell_from, drawer.count_drawer, drawer.words, drawer.pause, drawer.opened, drawer.kyiv_now,
    drawer.next_six)

WORK = HOME / ".cache/birka-runtime/rehearsal-drawer-gaps-1207"
pages.WORK = WORK
pages.PHONES_PORT = 58991
TG = WORK / "telegram"
CERTIFI = "/usr/local/lib/python3.12/site-packages/certifi/cacert.pem"
MAIN_DOOR, SECOND_DOOR = "Магазин на Ринку MAIN", "Магазин у ТЦ SECOND"
MAIN_NAME, SECOND_NAME = "Магазин на Ринку", "Магазин у ТЦ"
REASON = "Дала зайву решту"

# The stand-in Telegram, run by the backend image's Python on the internal
# network. It records every call, never the bot's token (the path's).
STUB = r'''
import json, ssl, time
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

sent = 0


class Telegram(BaseHTTPRequestHandler):
    def do_POST(self):
        global sent
        raw = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        kind = self.headers.get("Content-Type", "")
        if kind.startswith("multipart/"):
            message = BytesParser(policy=default).parsebytes(
                b"Content-Type: " + kind.encode() + b"\r\n\r\n" + raw)
            fields = {part.get_param("name", header="content-disposition"): part.get_content()
                      for part in message.iter_parts()}
        elif kind.startswith("application/json"):
            fields = json.loads(raw or b"{}")
        else:
            fields = {k: v[0] for k, v in parse_qs(raw.decode()).items()}
        method = self.path.rsplit("/", 1)[-1]
        with open("/stub/calls.jsonl", "a") as f:
            f.write(json.dumps({"at": time.time(), "method": method,
                                **{k: fields.get(k) for k in ("chat_id", "text", "disable_notification")}},
                               ensure_ascii=False) + "\n")
        if method == "getMe":
            result = {"id": 123456, "is_bot": True, "first_name": "Бірка", "username": "birka_rehearsal_bot"}
        elif method == "sendMessage":
            sent += 1
            result = {"message_id": sent, "date": int(time.time()),
                      "chat": {"id": int(fields.get("chat_id")), "type": "private"}, "text": fields.get("text")}
        else:
            result = True
        body = json.dumps({"ok": True, "result": result}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    do_GET = do_POST

    def log_message(self, *args):
        pass


server = ThreadingHTTPServer(("0.0.0.0", 443), Telegram)
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.load_cert_chain("/stub/leaf.pem", "/stub/leaf.key")
server.socket = context.wrap_socket(server.socket, server_side=True)
server.serve_forever()
'''


def override() -> str:
    """The install rehearsal's own (internal network, Caddy alone on the
    loopback), and the stand-in Telegram beside it."""
    return install.OVERRIDE + f"""\
  backup-watch:
    volumes:
      - {TG}/cacert.pem:{CERTIFI}:ro
  telegram:
    image: {PROJECT}-backup-watch
    pull_policy: never
    user: "0"
    command: ["python", "/stub/stub.py"]
    volumes:
      - {TG}:/stub
    mem_limit: 128m
    networks:
      default:
        aliases: [api.telegram.org]
"""


def telegram_files() -> None:
    """The stand-in's authority and certificate, and the bundle the watcher
    trusts: certifi's own with the authority after it."""
    TG.mkdir(parents=True)
    (TG / "stub.py").write_text(STUB)
    (TG / "leaf.ext").write_text("subjectAltName=DNS:api.telegram.org\nbasicConstraints=CA:FALSE\n"
                                 "keyUsage=digitalSignature,keyEncipherment\nextendedKeyUsage=serverAuth\n")
    ssl_ = "/usr/bin/openssl"
    for args in (
        [ssl_, "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "7", "-subj", "/CN=Rehearsal CA",
         "-keyout", "ca.key", "-out", "ca.pem"],
        [ssl_, "req", "-newkey", "rsa:2048", "-nodes", "-subj", "/CN=api.telegram.org", "-keyout", "leaf.key",
         "-out", "leaf.csr"],
        [ssl_, "x509", "-req", "-in", "leaf.csr", "-CA", "ca.pem", "-CAkey", "ca.key", "-CAcreateserial",
         "-days", "7", "-extfile", "leaf.ext", "-out", "leaf.pem"],
    ):
        subprocess.run(args, cwd=TG, check=True, capture_output=True)
    bundle = Path(subprocess.run([sys.executable, "-c", "import certifi; print(certifi.where())"],
                                 capture_output=True, text=True, check=True).stdout.strip()).read_text()
    (TG / "cacert.pem").write_text(bundle + "\n" + (TG / "ca.pem").read_text())
    (TG / "calls.jsonl").write_text("")
    for name in ("ca.key", "leaf.csr", "ca.srl"):
        (TG / name).unlink(missing_ok=True)
    TG.chmod(0o777)
    (TG / "calls.jsonl").chmod(0o666)
    (TG / "leaf.key").chmod(0o644)


def calls() -> list[dict]:
    return [json.loads(l) for l in (TG / "calls.jsonl").read_text().splitlines() if l.strip()]


def messages(since: float = 0.0) -> list[dict]:
    return [c for c in calls() if c["method"] == "sendMessage" and c["at"] >= since]


def wait_message(log: Log, since: float, needle: str, minutes: float) -> dict | None:
    """The first message since `since` whose text holds `needle`, waited for
    by the wall clock."""
    until = time.time() + minutes * 60
    while time.time() < until:
        for m in messages(since):
            if needle in (m.get("text") or ""):
                return m
        time.sleep(10)
    log.write(f"\nMessages since then: {messages(since)}")
    return None


def wait_until(moment: datetime) -> None:
    """By the wall clock, a minute at a time: a long sleep does not count
    the time the Mac itself slept."""
    while True:
        left = (moment - kyiv_now()).total_seconds()
        if left <= 0:
            return
        time.sleep(min(60.0, left))


def to_cash(hand: Hand, store: str | None) -> None:
    """«Каса»: a seller's own tab; for whoever reads the money (a manager,
    the owner), «Гроші» › «Каса · {store}»."""
    if store is None:
        hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
        return
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("navigation", "Гроші"), role("button", f"Каса · {store}"))


def pause_stand(server: Server) -> None:
    server.sh("docker compose stop", title="The stand stopped while it waits (the database's volume kept)",
              expect=None, tail=4)


def resume_stand(server: Server) -> None:
    server.sh(f"docker compose start\n{second.READY}", title="The stand started again; readiness through Caddy",
              tail=6)


def kept_count(hand: Hand, counted: str, store: str | None = None) -> str:
    """«Каса», «Закрити касу», the sum, and «Так, закрити» with no network:
    the count kept on the phone. The banner's words."""
    to_cash(hand, store)
    hand.tap(role("button", "Закрити касу"))
    hand.type_in(counted, label("Скільки готівки в касі зараз"))
    hand.tap(role("button", "Закрити касу"))
    asked = role("dialog", starts("Закрити касу: у касі"))
    hand.settled(asked)
    hand.offline(on=True)
    hand.tap(asked, role("button", "Так, закрити"))
    hand.see(text("ще не підтверджено"))
    pause()
    return words(hand)


def back_online(hand: Hand) -> None:
    """The network back; the phone checks by itself, and if its banner still
    stands after 20 seconds, «Перевірити підрахунок» is tapped."""
    hand.offline(on=False)
    if hand.phones.do("gone", phone=hand.phone, loc=[text("ще не підтверджено")], timeout=20000):
        return
    if hand.phones.do("count", phone=hand.phone, loc=[role("button", "Перевірити підрахунок")]):
        hand.tap(role("button", "Перевірити підрахунок"))
    hand.phones.do("gone", phone=hand.phone, loc=[text("ще не підтверджено")], timeout=20000)


def close_now(hand: Hand, counted: str) -> str:
    """A close after a count refused: from the count's screen if the phone
    is still on it (the menu steps aside there), else from «Каса»."""
    field = label("Скільки готівки в касі зараз")
    if not hand.phones.do("count", phone=hand.phone, loc=[field]):
        to_cash(hand, None)
        hand.tap(role("button", "Закрити касу"))
    hand.type_in(counted, field)
    hand.tap(role("button", "Закрити касу"))
    asked = role("dialog", starts("Закрити касу: у касі"))
    hand.settled(asked)
    hand.tap(asked, role("button", "Так, закрити"))
    hand.see(text("Касу закрито"))
    pause()
    return words(hand)


def closes_list(hand: Hand, door: str, store: str) -> str:
    """The owner's «Закриття» of one store, as her phone shows it: «Гроші» ›
    «Закриття · {store}»."""
    hand.open()
    hand.into_store(door)
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("navigation", "Гроші"), role("button", f"Закриття · {store}"))
    hand.see(role("list", "Закриття каси"))
    pause()
    return hand.screen(role("list", "Закриття каси"))


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    telegram_files()
    over = WORK / "override.yml"
    over.write_text(override())
    start = kyiv_now()
    # The business day after the start's begins at the first 06:00; the
    # counts go across the 06:00 after that one.
    counts_at = next_six() + timedelta(days=1)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: the drawer's gaps of 2026-12-07\n\nMain at `{commit}`; started "
              f"{start:%Y-%m-%d %H:%M:%S} Kyiv. The counts are to cross {counts_at:%Y-%m-%d %H:%M}. Compose project "
              f"`{PROJECT}`; test secrets; no way out of the compose network but Caddy's loopback. Telegram is a "
              "stand-in on that network (`api.telegram.org`, a rehearsal's own certificate authority trusted by the "
              "watcher's container beside certifi's). The phones: headless Chromium pages, a Pixel 7's screen in "
              "Kyiv's time, opened without a Telegram version.")
    server: Server | None = None
    phones: Phones | None = None
    try:
        server = second.install_server(log, WORK / "server/srv/birka", over, commit, owner_pc)
        log.write("\n# The shop: step 6 with the child's warehouse, step 7")
        server.sh(SEED + " \\\n  --with-child-warehouse", title="6. The seed, with the flag")
        server.sh(grant(LINA_TG, "--store SECOND", "MANAGER", "Ліна") + "\n"
                  + grant(TETIANA_TG, "--store SECOND", "SELLER", "Тетяна") + "\n"
                  + grant(SELLER_TG, "--store MAIN", "SELLER", "Оксана") + "\n"
                  "docker compose run --rm --no-deps api python -m scripts.people list",
                  title="7. Ліна, a manager of SECOND; Тетяна, a seller of SECOND; Оксана, a seller of MAIN")
        bot = server.sh("docker compose exec -T backup-watch python -c \"import asyncio, os; "
                        "from app.modules.telegram.messages import check_bot; "
                        "asyncio.run(check_bot(os.environ['BIRKA_TELEGRAM_BOT_TOKEN'])); print('getMe answered')\"",
                        title="The watcher's container asks the stand-in Telegram who the bot is (the app's "
                              "`check_bot`)", expect=None)
        log.check("getMe answered" in bot.stdout, "the watcher reaches the stand-in Telegram over TLS, as it would "
                                                  "reach Telegram")
        owner = Phone(OWNER_TG, "Власниця")
        lina, tetiana, oksana = Phone(LINA_TG, "Ліна"), Phone(TETIANA_TG, "Тетяна"), Phone(SELLER_TG, "Оксана")
        ids = stores_of(owner)
        main_id, second_id = ids["MAIN"], ids["SECOND"]
        shared_id = warehouses(owner, main_id)["BOOTSTRAP-SHARED"]["id"]
        child_id = warehouses(lina, second_id)["BOOTSTRAP-CHILD"]["id"]
        marcel = lina.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m, sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        child, shared = Place(second_id, child_id), Place(second_id, shared_id)
        for size in ("48", "50", "52"):
            lina.ok("POST", "/api/v1/inventory/receipts", child.receipt(m, sizes[size], 4), key=True, expect=201)
            lina.ok("POST", "/api/v1/inventory/receipts", shared.receipt(m, sizes[size], 3), key=True, expect=201)
        log.write(f"\nThrough the API: Марсель чорний 48, 50, 52, four of each in the child's warehouse, three of each "
                  f"in the shared one. The child's: {child.on_hand(lina)}; the shared: {shared.on_hand(lina)}")

        # --- 0. today ------------------------------------------------------------
        day0 = kyiv_now() - timedelta(hours=6)
        log.write(f"\n# Part 0. The business day of {day0:%d.%m}, from {kyiv_now():%H:%M}: the first counts")
        phones = Phones(log)
        t_hand, o_hand = Hand(phones, "tetiana"), Hand(phones, "oksana")
        phones.do("new", phone="tetiana", tg=TETIANA_TG, name="Тетяна", version=None)
        phones.do("new", phone="oksana", tg=SELLER_TG, name="Оксана", version=None)
        opened(t_hand)
        opened(o_hand)
        log.check("Перший підрахунок записано" in count_drawer(t_hand, True, "500"),
                  f"{kyiv_now():%H:%M} SECOND's first count, 500, by Тетяна: «Перший підрахунок записано»")
        log.check("Перший підрахунок записано" in count_drawer(o_hand, True, "300"),
                  f"{kyiv_now():%H:%M} MAIN's first count, 300, by Оксана: «Перший підрахунок записано»")
        log.check(sell_from(t_hand, m, sizes["48"], child_id, "2100"),
                  f"{kyiv_now():%H:%M} Тетяна sells Марсель 48 from the child's warehouse at SECOND, 2 100 cash")
        log.check(sell_from(o_hand, m, sizes["52"], shared_id, "2300"),
                  f"{kyiv_now():%H:%M} Оксана sells Марсель 52 from the shared warehouse at MAIN, 2 300 cash")
        log.write(f"\nThe pages' console errors: {{'tetiana': {t_hand.errors()}, 'oksana': {o_hand.errors()}}}")
        phones.quit()
        phones = None
        log.write(f"\nThe stand-in's calls so far: {[(c['method'], c.get('chat_id')) for c in calls()]}")
        pause_stand(server)

        # --- 1. the next business day -------------------------------------------
        day1_at = counts_at - timedelta(hours=21)  # 09:00 of the business day before the counts
        print(f"{kyiv_now():%H:%M} part 0 done; waiting until {day1_at:%Y-%m-%d %H:%M}", flush=True)
        wait_until(day1_at)
        if kyiv_now() > counts_at - timedelta(minutes=25):
            counts_at += timedelta(days=1)
            log.write(f"\nWoken at {kyiv_now():%Y-%m-%d %H:%M}, too late for the counts before "
                      f"{counts_at - timedelta(days=1):%H:%M}: they wait for {counts_at:%Y-%m-%d %H:%M}.")
        resume_stand(server)
        day1 = kyiv_now() - timedelta(hours=6)
        log.write(f"\n# Part 1. The business day of {day1:%d.%m}, from {kyiv_now():%Y-%m-%d %H:%M}: trade, no close")
        phones = Phones(log)
        t_hand, o_hand = Hand(phones, "tetiana"), Hand(phones, "oksana")
        phones.do("new", phone="tetiana", tg=TETIANA_TG, name="Тетяна", version=None)
        phones.do("new", phone="oksana", tg=SELLER_TG, name="Оксана", version=None)
        opened(t_hand)
        opened(o_hand)
        log.check(sell_from(t_hand, m, sizes["50"], child_id, "2200"),
                  f"{kyiv_now():%H:%M} Тетяна sells Марсель 50 from the child's warehouse at SECOND, 2 200 cash")
        log.check(sell_from(o_hand, m, sizes["48"], shared_id, "2400"),
                  f"{kyiv_now():%H:%M} Оксана sells Марсель 48 from the shared warehouse at MAIN, 2 400 cash")
        newest = lina.get(f"/api/v1/cash/drawer?store_id={second_id}")["last_close"]["id"]
        out_ = lina.call("POST", "/api/v1/cash/movements", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "kind": "EXPENSES", "amount": "150.00",
            "note": "Пакети", "after_close_id": newest}, key=True)
        log.check(out_.status_code == 201, f"{kyiv_now():%H:%M} Ліна gives 150 out of SECOND's drawer for packets "
                                           f"(through the API) ({out_.status_code})")
        for name, sid, phone in (("SECOND", second_id, lina), ("MAIN", main_id, oksana)):
            d = phone.get(f"/api/v1/cash/drawer?store_id={sid}")
            log.write(f"\n{name}'s drawer as its phone reads it: last close "
                      f"{d['last_close'] and d['last_close']['business_day']}, closed today {d['closed_today']}, "
                      f"may close {d['may_close']}, unclosed days {d['unclosed_days']}")
            log.check(not d["closed_today"] and d["may_close"] and d["unclosed_days"] == [],
                      f"{name}: not closed today, may be closed, no day unclosed yet (the first count's day had it)")
        log.write(f"\nThe pages' console errors: {{'tetiana': {t_hand.errors()}, 'oksana': {o_hand.errors()}}}")
        phones.quit()
        phones = None
        log.write(f"\nNobody closes either drawer this business day. The stand-in's calls so far: "
                  f"{[(c['method'], c.get('chat_id')) for c in calls()]}")
        pause_stand(server)

        # --- 2. across 06:00 -------------------------------------------------------
        while True:
            print(f"{kyiv_now():%H:%M} part 1 done; waiting until {counts_at - timedelta(minutes=20):%Y-%m-%d %H:%M}",
                  flush=True)
            wait_until(counts_at - timedelta(minutes=20))
            if kyiv_now() <= counts_at - timedelta(minutes=15):
                break
            counts_at += timedelta(days=1)
            log.write(f"\nWoken at {kyiv_now():%Y-%m-%d %H:%M}, too late for a count over ten minutes before "
                      f"06:00: the counts wait for {counts_at:%Y-%m-%d %H:%M}.")
        resume_stand(server)
        wait_until(counts_at - timedelta(minutes=16))
        day2 = counts_at - timedelta(days=1)
        log.write(f"\n# Part 2. Across 06:00 of {counts_at:%Y-%m-%d}: counted in the business day of {day2:%d.%m}, "
                  f"sent in that of {counts_at:%d.%m}")
        phones = Phones(log)
        l_hand, o_hand = Hand(phones, "lina"), Hand(phones, "oksana")
        phones.do("new", phone="lina", tg=LINA_TG, name="Ліна", version=None)
        phones.do("new", phone="oksana", tg=SELLER_TG, name="Оксана", version=None)
        o_hand.open()
        o_hand.into_store()
        l_hand.open()
        l_hand.into_store()
        # MAIN should hold 300 + 2 300 + 2 400; SECOND 500 + 2 100 + 2 200 − 150.
        o_banner = kept_count(o_hand, "5000")
        o_at = kyiv_now()
        log.write(f"\nOксана's banner: `{o_banner[:400]}`")
        log.check("Підрахунок ще не підтверджено" in o_banner,
                  f"{o_at:%H:%M:%S} Оксана counts MAIN's drawer, 5 000, with no network: «Підрахунок ще не "
                  "підтверджено», kept")
        wait_until(counts_at - timedelta(minutes=6, seconds=30))
        l_banner = kept_count(l_hand, "4550", SECOND_NAME)
        l_at = kyiv_now()
        log.write(f"\nЛіна's banner: `{l_banner[:400]}`")
        log.check("Підрахунок ще не підтверджено" in l_banner and l_at < counts_at,
                  f"{l_at:%H:%M:%S} Ліна counts SECOND's drawer, 4 550 (it should hold 4 650), with no network: "
                  "kept, before 06:00")
        while kyiv_now() < counts_at + timedelta(seconds=20):
            time.sleep(5)
        sent_at = time.time()
        log.write(f"\nBoth phones back on the network at {kyiv_now():%H:%M:%S}: Оксана's count "
                  f"{(kyiv_now() - o_at).total_seconds():.0f} s old, Ліна's {(kyiv_now() - l_at).total_seconds():.0f} s")
        back_online(l_hand)
        back_online(o_hand)
        time.sleep(3)
        l_said, o_said = words(l_hand), words(o_hand)
        log.write(f"\nЛіна's page: `{l_said[:900]}`")
        log.write(f"\nОксана's page: `{o_said[:700]}`")
        days = f"&date_from={day2 - timedelta(days=1):%Y-%m-%d}&date_to={counts_at:%Y-%m-%d}"
        s_closes = owner.get(f"/api/v1/cash/closes?store_id={second_id}{days}")["items"]
        m_closes = owner.get(f"/api/v1/cash/closes?store_id={main_id}{days}")["items"]
        log.write(f"\nSECOND's closes: {[(c['business_day'], c['closed_by'], c['counted'], c['expected'], c['difference'], c['unclosed_days']) for c in s_closes]}")
        log.write(f"\nMAIN's closes: {[(c['business_day'], c['closed_by'], c['counted'], c['expected'], c['difference'], c['unclosed_days']) for c in m_closes]}")
        lina_close = s_closes[0] if s_closes and not s_closes[0]["opening"] else None
        log.check(lina_close is not None and lina_close["business_day"] == f"{counts_at:%Y-%m-%d}"
                  and Decimal(lina_close["expected"]) == 4650 and Decimal(lina_close["difference"]) == -100,
                  f"Ліна's count, taken before 06:00 and sent after it within ten minutes, is recorded: SECOND's close "
                  f"of {counts_at:%d.%m} (the business day it reached the server in), 4 650 expected, 100 short")
        if lina_close:
            log.write(f"\nIts days nobody closed: {lina_close['unclosed_days']}; closed at {lina_close['closed_at']}")
        log.check(len(m_closes) == 1 and m_closes[0]["opening"]
                  and "дійшов надто пізно" in o_said and "увечері" in o_said,
                  "Оксана's count, over ten minutes old, is not recorded: «Підрахунок не записано — він дійшов надто "
                  "пізно. Закрийте касу, як завжди, увечері: цей день увійде в те закриття.»; MAIN has only its "
                  "first count")
        if "Чому не збігається" not in l_said:
            to_cash(l_hand, SECOND_NAME)
            if l_hand.phones.do("count", phone="lina", loc=[role("button", "Записати причину")]):
                l_hand.tap(role("button", "Записати причину"))
        l_hand.type_in(REASON, label("Чому не збігається? (обов’язково)"))
        l_hand.tap(role("button", "Записати причину"))
        log.check(l_hand.see(text("Причину записано")),
                  f"{kyiv_now():%H:%M} Ліна writes why: «{REASON}»; «Причину записано. Власник отримає повідомлення.»")
        told = wait_message(log, sent_at, "Магазин у ТЦ", 4)
        log.write(f"\nThe message about SECOND's close: {told}")
        log.check(told is not None and int(told["chat_id"]) == OWNER_TG
                  and str(told.get("disable_notification")).lower() == "true"
                  and f"нестача 100,00 грн" in told["text"] and f"Причина: «{REASON}»." in told["text"]
                  and "Підрахунок: Ліна, " in told["text"],
                  "the bot tells the owner, silently, of SECOND's shortage, with Ліна's reason")
        log.check(not [c for c in messages(sent_at) if int(c.get("chat_id") or 0) == LINA_TG],
                  "nothing is sent to Ліна, who closed")
        o_again = close_now(o_hand, "5050")
        o_closed = kyiv_now()
        log.write(f"\nОксана's close, as the page says it: `{o_again[:900]}`")
        m_closes = owner.get(f"/api/v1/cash/closes?store_id={main_id}{days}")["items"]
        main_close = m_closes[0]
        log.check("Касу закрито" in o_again and main_close["business_day"] == f"{counts_at:%Y-%m-%d}"
                  and Decimal(main_close["expected"]) == 5000 and Decimal(main_close["difference"]) == 50
                  and main_close["unclosed_days"] == [f"{day2:%Y-%m-%d}"],
                  f"{o_closed:%H:%M} Оксана counts again, 5 050: MAIN's close of {counts_at:%d.%m}, 5 000 expected, 50 "
                  f"over; the day nobody closed, {day2:%d.%m}, is in it")
        log.write("\nОксана writes no reason; her page is left as it is.")
        phones.do("offline", phone="oksana", on=True)
        told_main = wait_message(log, sent_at, "Магазин на Ринку", 18)
        log.write(f"\nThe message about MAIN's close: {told_main}")
        log.check(told_main is not None and int(told_main["chat_id"]) == OWNER_TG
                  and told_main["at"] - o_closed.timestamp() >= 14 * 60
                  and "надлишок 50,00 грн" in told_main["text"] and "Причину не вказано." in told_main["text"]
                  and f"Не закрито: {day2:%d.%m} — цей день увійшов у це закриття." in told_main["text"],
                  "15 minutes after MAIN's close with no reason, the bot tells the owner: 50 over, «Причину не "
                  f"вказано.», «Не закрито: {day2:%d.%m} — цей день увійшов у це закриття.»")

        # --- 3. the owner's view -----------------------------------------------------
        log.write("\n# Part 3. The owner's «Закриття» of each store")
        phones.do("new", phone="owner", tg=OWNER_TG, name="Власниця", version=None)
        w_hand = Hand(phones, "owner")
        for name, door, store in (("SECOND", SECOND_DOOR, SECOND_NAME), ("MAIN", MAIN_DOOR, MAIN_NAME)):
            seen = closes_list(w_hand, door, store)
            log.write(f"\n{name}'s «Закриття» on the owner's phone:\n\n```\n{seen[:1500]}\n```")
            log.check(f"listitem \"Закриття {counts_at:%d.%m}\"" in seen
                      and f"listitem \"{day2:%d.%m} — не закрито\"" in seen
                      and f"listitem \"Закриття {day0:%d.%m}\"" in seen,
                      f"{name}: the close of {counts_at:%d.%m}, {day2:%d.%m} «Не закрито», the first count of "
                      f"{day0:%d.%m}")
        all_messages = messages()
        log.write(f"\nEvery message the bot sent in the run: "
                  f"{[(time.strftime('%d.%m %H:%M', time.localtime(c['at'])), c['chat_id'], c['text']) for c in all_messages]}")
        errors = {h.phone: h.errors() for h in (l_hand, o_hand, w_hand)}
        log.write(f"\nThe pages' console errors: {errors}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        try:
            if phones:
                phones.quit()
            if server:
                (out / "telegram-calls.jsonl").write_text((TG / "calls.jsonl").read_text())
                server.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None)
        except Exception as error:  # noqa: BLE001
            log.write(f"\nCould not remove: {error!r}")
        shutil.rmtree(WORK, ignore_errors=True)
        log.write("\n## Findings\n")
        log.write("\n".join(f"- {f}" for f in log.findings) or "None.")
    return 1 if log.findings else 0


if __name__ == "__main__":
    sys.exit(main())

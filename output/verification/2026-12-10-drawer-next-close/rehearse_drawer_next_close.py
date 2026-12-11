"""The pair the run of 2026-12-10 left (drawer-kept-across-six-rehearsal-
2026-12-10-report.md, «Not rehearsed»): the next business day's close
holding the trade made after a close the same day, and a difference under
1 грн, which the bot does not report (G41). Started on the evening of
2026-12-10; the next close is made on the morning of 2026-12-11.

The count kept across 06:00 of 2026-12-10 became that day's close at
06:00:22, and the 2 200 sold at 06:01 was in no close. Its business day was
closed; that store's next close is the next business day's. The same holds
for any close of a day with trade after it: here the close is made tonight,
by the evening's count, and the trade after it is real. The close of the
next business day should take it in: its period from tonight's close, its
expected cash tonight's count and the sale.

As in the runs of 2026-12-09 and 2026-12-10, the store's first count is
moved one business day back in the database right after it is made
(`business_day` and `closed_at`, one day; printed below), so that tonight's
close can be made: the one thing staged.

0. **Tonight** (the business day of 10.12): SECOND's first count, 500, by
   Тетяна, then moved to 09.12. She sells 2 100 cash and closes the
   drawer, 2 600 counted, as expected. Then she sells 2 200 cash, after the
   close. The stand stops while it waits (the power may go out from 01:00
   to 06:00).
1. **The morning of 11.12, 07:00:** Тетяна closes the drawer, 4 799,50
   counted against 4 800: 0,50 short. The close through the API: its day,
   its period from tonight's close, the 2 200 in it. Her page asks no
   reason; the bot says nothing for 17 minutes. The owner's «Закриття».

Usage: rehearse_drawer_next_close.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


gaps = _load("drawer_gaps", HERE.parent / "2026-12-07-drawer-gaps/rehearse_drawer_gaps.py")
second, pages, install = gaps.second, gaps.pages, gaps.install
Log, Server, Phone = install.Log, install.Server, install.Phone
REPO, HOME, PROJECT, KYIV, OWNER_TG = install.REPO, install.HOME, install.PROJECT, install.KYIV, install.OWNER_TG
SEED, grant, Place, stores_of, warehouses = second.SEED, second.grant, second.Place, second.stores_of, second.warehouses
Phones, Hand, role, label, text = pages.Phones, pages.Hand, pages.role, pages.label, pages.text
TETIANA_TG, LINA_TG = second.TETIANA_TG, second.LINA_TG
sell_from, count_drawer, words, opened, kyiv_now = (gaps.sell_from, gaps.count_drawer, gaps.words, gaps.opened,
                                                    gaps.kyiv_now)
wait_until, closes_list, messages, wait_message = gaps.wait_until, gaps.closes_list, gaps.messages, gaps.wait_message
SECOND_DOOR, SECOND_NAME = gaps.SECOND_DOOR, gaps.SECOND_NAME

WORK = HOME / ".cache/birka-runtime/rehearsal-drawer-next-close-1210"
gaps.WORK = WORK
gaps.TG = WORK / "telegram"
pages.WORK = WORK
pages.PHONES_PORT = 58991
TG = gaps.TG

PSQL = "docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -At -v ON_ERROR_STOP=1'"


def api(telegram_id: int, name: str) -> Phone:
    """A fresh sign-in for each read: a session lasts 12 hours."""
    return Phone(telegram_id, name)


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    gaps.telegram_files()
    over = WORK / "override.yml"
    over.write_text(gaps.override())
    start = kyiv_now()
    trade_day = start - timedelta(hours=6)
    first_day = trade_day - timedelta(days=1)
    next_day = trade_day + timedelta(days=1)
    closes_at = next_day.replace(hour=7, minute=0, second=0, microsecond=0)
    if not 18 <= start.hour <= 23:
        print(f"Not started: {start:%H:%M} Kyiv; tonight's part is for the evening.", file=sys.stderr)
        return 2
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: the next business day's close, holding the trade after a close; a difference under "
              f"1 грн\n\nMain at `{commit}`; started {start:%Y-%m-%d %H:%M:%S} Kyiv, in the business day of "
              f"{trade_day:%d.%m}. The next close is to be made at {closes_at:%Y-%m-%d %H:%M}. Compose project "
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
                  "docker compose run --rm --no-deps api python -m scripts.people list",
                  title="7. Ліна, a manager of SECOND; Тетяна, a seller of SECOND")
        bot = server.sh("docker compose exec -T backup-watch python -c \"import asyncio, os; "
                        "from app.modules.telegram.messages import check_bot; "
                        "asyncio.run(check_bot(os.environ['BIRKA_TELEGRAM_BOT_TOKEN'])); print('getMe answered')\"",
                        title="The watcher's container asks the stand-in Telegram who the bot is (the app's "
                              "`check_bot`)", expect=None)
        log.check("getMe answered" in bot.stdout, "the watcher reaches the stand-in Telegram over TLS, as it would "
                                                  "reach Telegram")
        owner, lina = api(OWNER_TG, "Власниця"), api(LINA_TG, "Ліна")
        second_id = stores_of(owner)["SECOND"]
        child_id = warehouses(lina, second_id)["BOOTSTRAP-CHILD"]["id"]
        marcel = lina.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m, sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        child = Place(second_id, child_id)
        for size in ("48", "50", "52"):
            lina.ok("POST", "/api/v1/inventory/receipts", child.receipt(m, sizes[size], 4), key=True, expect=201)
        log.write(f"\nThrough the API: Марсель чорний 48, 50, 52, four of each in the child's warehouse: "
                  f"{child.on_hand(lina)}")

        # --- 0. tonight ------------------------------------------------------------
        log.write(f"\n# Part 0. The business day of {trade_day:%d.%m}: the first count, moved to {first_day:%d.%m}; "
                  "a sale; the close; a sale after it")
        phones = Phones(log)
        t_hand = Hand(phones, "tetiana")
        phones.do("new", phone="tetiana", tg=TETIANA_TG, name="Тетяна", version=None)
        opened(t_hand)
        log.check("Перший підрахунок записано" in count_drawer(t_hand, True, "500"),
                  f"{kyiv_now():%H:%M} SECOND's first count, 500, by Тетяна: «Перший підрахунок записано»")
        moved = server.sh(PSQL + " <<'SQL'\nSET session_replication_role = replica;\n"
                          "UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';\n"
                          "SELECT business_day, closed_at, is_opening, counted FROM cash_close;\nSQL",
                          title="Staged: the first count moved one business day back (the one thing staged)", tail=6)
        log.check(moved.stdout.count(f"{first_day:%Y-%m-%d}|") == 1, f"the first count is now of {first_day:%d.%m}")
        t_hand.open()
        t_hand.into_store()
        log.check(sell_from(t_hand, m, sizes["48"], child_id, "2100"),
                  f"{kyiv_now():%H:%M} Тетяна sells Марсель 48 from the child's warehouse, 2 100 cash")
        closed = count_drawer(t_hand, False, "2600")
        log.write(f"\nТетяна's page after her count: `{closed[:700]}`")
        days = f"&date_from={first_day:%Y-%m-%d}&date_to={next_day:%Y-%m-%d}"
        tonight = api(OWNER_TG, "Власниця").get(f"/api/v1/cash/closes?store_id={second_id}{days}")["items"][0]
        log.check("Касу закрито" in closed and not tonight["opening"]
                  and tonight["business_day"] == f"{trade_day:%Y-%m-%d}" and Decimal(tonight["counted"]) == 2600
                  and Decimal(tonight["expected"]) == 2600 and Decimal(tonight["difference"]) == 0,
                  f"{kyiv_now():%H:%M} Тетяна closes the drawer: the close of {trade_day:%d.%m}, 2 600 counted, as "
                  "expected (500 + 2 100)")
        t_hand.open()
        t_hand.into_store()
        log.check(sell_from(t_hand, m, sizes["50"], child_id, "2200"),
                  f"{kyiv_now():%H:%M} Тетяна sells Марсель 50, 2 200 cash, after the close")
        d = api(TETIANA_TG, "Тетяна").get(f"/api/v1/cash/drawer?store_id={second_id}")
        log.write(f"\nThe drawer as her phone reads it: last close {d['last_close']['business_day']}, closed today "
                  f"{d['closed_today']}, unclosed days {d['unclosed_days']}")
        log.check(d["closed_today"] and d["last_close"]["id"] == tonight["id"],
                  f"the drawer reads closed today, by tonight's close; the 2 200 waits for the close of "
                  f"{next_day:%d.%m}")
        log.write(f"\nThe page's console errors: {t_hand.errors()}")
        phones.quit()
        phones = None
        gaps.pause_stand(server)

        # --- 1. the next business day --------------------------------------------------
        print(f"{kyiv_now():%H:%M} part 0 done; waiting until {closes_at:%Y-%m-%d %H:%M}", flush=True)
        wait_until(closes_at)
        if kyiv_now() > closes_at + timedelta(hours=3):
            raise RuntimeError(f"woken at {kyiv_now():%Y-%m-%d %H:%M}, long after {closes_at:%H:%M}")
        gaps.resume_stand(server)
        log.write(f"\n# Part 1. The business day of {next_day:%d.%m}: the next close, 0,50 short")
        phones = Phones(log)
        t_hand = Hand(phones, "tetiana")
        phones.do("new", phone="tetiana", tg=TETIANA_TG, name="Тетяна", version=None)
        t_hand.open()
        t_hand.into_store()
        d = api(TETIANA_TG, "Тетяна").get(f"/api/v1/cash/drawer?store_id={second_id}")
        log.write(f"\n{kyiv_now():%H:%M} the drawer as her phone reads it: last close "
                  f"{d['last_close']['business_day']}, closed today {d['closed_today']}, unclosed days "
                  f"{d['unclosed_days']}")
        log.check(not d["closed_today"] and d["last_close"]["id"] == tonight["id"] and d["unclosed_days"] == [],
                  f"last closed {trade_day:%d.%m}, not closed today, no day unclosed")
        sent_at = time.time()
        # The drawer should hold 2 600 + 2 200 = 4 800.
        said = count_drawer(t_hand, False, "4799,50")
        log.write(f"\nТетяна's page after her count: `{said[:900]}`")
        closes = api(OWNER_TG, "Власниця").get(f"/api/v1/cash/closes?store_id={second_id}{days}")["items"]
        log.write(f"\nThe store's closes, through the API: {closes}")
        nxt = closes[0] if closes and closes[0]["id"] != tonight["id"] else None
        log.check(nxt is not None and nxt["business_day"] == f"{next_day:%Y-%m-%d}"
                  and nxt["since"] == tonight["closed_at"] and Decimal(nxt["opening_float"]) == 2600
                  and Decimal(nxt["cash_in"]) == 2200 and Decimal(nxt["expected"]) == 4800
                  and nxt["unclosed_days"] == [],
                  f"the close of {next_day:%d.%m} holds the trade after tonight's: its period from tonight's close, "
                  "its float tonight's 2 600, the 2 200 sold after it in, 4 800 expected; no day unclosed")
        log.check(nxt is not None and Decimal(nxt["counted"]) == Decimal("4799.50")
                  and Decimal(nxt["difference"]) == Decimal("-0.50") and nxt["reason_required"] is False
                  and "Касу закрито" in said and "Чому не збігається" not in said
                  and "Поки причину не записано" not in said,
                  "0,50 short is recorded; no reason is asked, on the page or by the API (G41)")
        told = wait_message(log, sent_at, SECOND_NAME, 17)
        log.check(told is None, "17 minutes on, the bot has told nobody of it (G41)")
        phones.do("new", phone="owner", tg=OWNER_TG, name="Власниця", version=None)
        w_hand = Hand(phones, "owner")
        seen = closes_list(w_hand, SECOND_DOOR, SECOND_NAME)
        log.write(f"\nThe store's «Закриття» on the owner's phone:\n\n```\n{seen[:1500]}\n```")
        log.check(f"listitem \"Закриття {next_day:%d.%m}\"" in seen
                  and f"listitem \"Закриття {trade_day:%d.%m}\"" in seen
                  and f"listitem \"Закриття {first_day:%d.%m}\"" in seen and "не закрито" not in seen,
                  f"the owner's «Закриття»: the closes of {next_day:%d.%m} and {trade_day:%d.%m}, the first count of "
                  f"{first_day:%d.%m}, no day unclosed")
        log.write(f"\nEvery message the bot sent in the run: "
                  f"{[(time.strftime('%d.%m %H:%M:%S', time.localtime(c['at'])), c['chat_id'], c['disable_notification'], c['text']) for c in messages()]}")
        log.write(f"\nThe pages' console errors: {{'tetiana': {t_hand.errors()}, 'owner': {w_hand.errors()}}}")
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

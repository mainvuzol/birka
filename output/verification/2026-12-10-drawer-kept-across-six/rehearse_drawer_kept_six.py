"""A count kept on a phone across a real 06:00 Kyiv, read through the API,
and that store's next close the same business day: the pair the runs of
2026-12-09 left (drawer-gaps-rehearsal-2026-12-09-report.md, «Not
rehearsed»). Started 2026-12-09 at 23:00; the count crosses the 06:00 of
2026-12-10.

The first run of 2026-12-09 saw on the seller's page that a count taken at
05:53 and sent at 06:00:22 became the new day's close, naming the day it
was taken in as «Не закрито»; it stopped before reading the close through
the API, and before that store's next close.

To have a day with trade and no close before the count, as that run had,
the store's first count is moved one business day back in the database
right after it is made (`business_day` and `closed_at`, one day; printed
below): the one thing staged. The trade of today, the count before 06:00
and everything after it are real, on the real clock.

0. **Tonight** (the business day of 09.12): SECOND's first count, 500, by
   Тетяна, then moved to 08.12. Тетяна sells 2 100 cash; Ліна gives 150 out
   for packets (through the API). Nobody closes. The stand stops while it
   waits (the power may go out from 01:00 to 06:00).
1. **Across 06:00:** Тетяна counts the drawer at 05:53:30, 2 350 (it should
   hold 2 450), with no network; her phone is back at 06:00:20. The close
   is read through the API (a fresh sign-in): its day, figures, the day
   nobody closed, its moments. She writes why; the bot's message is read.
2. **The same business day:** Тетяна sells after 06:00, opens «Каса», and a
   second close of that day is sent through the API. The owner's
   «Закриття» of the store.

Usage: rehearse_drawer_kept_six.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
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


gaps = _load("drawer_gaps", HERE.parent / "2026-12-07-drawer-gaps/rehearse_drawer_gaps.py")
second, pages, install = gaps.second, gaps.pages, gaps.install
Log, Server, Phone = install.Log, install.Server, install.Phone
REPO, HOME, PROJECT, KYIV, SELLER_TG, OWNER_TG = (install.REPO, install.HOME, install.PROJECT, install.KYIV,
                                                  install.SELLER_TG, install.OWNER_TG)
SEED, grant, Place, stores_of, warehouses = second.SEED, second.grant, second.Place, second.stores_of, second.warehouses
Phones, Hand, role, label, text = pages.Phones, pages.Hand, pages.role, pages.label, pages.text
TETIANA_TG, LINA_TG = second.TETIANA_TG, second.LINA_TG
sell_from, count_drawer, words, pause, opened, kyiv_now, next_six = (gaps.sell_from, gaps.count_drawer, gaps.words,
                                                                     gaps.pause, gaps.opened, gaps.kyiv_now,
                                                                     gaps.next_six)
kept_count, back_online, wait_until, closes_list, messages, wait_message = (
    gaps.kept_count, gaps.back_online, gaps.wait_until, gaps.closes_list, gaps.messages, gaps.wait_message)
SECOND_DOOR, SECOND_NAME, REASON = gaps.SECOND_DOOR, gaps.SECOND_NAME, gaps.REASON

WORK = HOME / ".cache/birka-runtime/rehearsal-drawer-kept-six-1210"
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
    counts_at = next_six()
    if counts_at - start < timedelta(minutes=40):
        counts_at += timedelta(days=1)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: a count kept across 06:00, read through the API, and the same day's next close\n\n"
              f"Main at `{commit}`; started {start:%Y-%m-%d %H:%M:%S} Kyiv, in the business day of {trade_day:%d.%m}. "
              f"The count is to cross {counts_at:%Y-%m-%d %H:%M}. Compose project `{PROJECT}`; test secrets; no way out "
              "of the compose network but Caddy's loopback. Telegram is a stand-in on that network "
              "(`api.telegram.org`, a rehearsal's own certificate authority trusted by the watcher's container beside "
              "certifi's). The phones: headless Chromium pages, a Pixel 7's screen in Kyiv's time, opened without a "
              "Telegram version.")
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
                  "trade; no close")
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
        lina = api(LINA_TG, "Ліна")
        newest = lina.get(f"/api/v1/cash/drawer?store_id={second_id}")["last_close"]["id"]
        out_ = lina.call("POST", "/api/v1/cash/movements", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "kind": "EXPENSES", "amount": "150.00",
            "note": "Пакети", "after_close_id": newest}, key=True)
        log.check(out_.status_code == 201, f"{kyiv_now():%H:%M} Ліна gives 150 out of the drawer for packets "
                                           f"(through the API) ({out_.status_code})")
        d = api(TETIANA_TG, "Тетяна").get(f"/api/v1/cash/drawer?store_id={second_id}")
        log.write(f"\nThe drawer as Тетяна's phone reads it: last close {d['last_close']['business_day']}, closed today "
                  f"{d['closed_today']}, may close {d['may_close']}, unclosed days {d['unclosed_days']}")
        log.check(d["last_close"]["business_day"] == f"{first_day:%Y-%m-%d}" and not d["closed_today"]
                  and d["may_close"], f"last closed {first_day:%d.%m}, not closed today, may be closed")
        log.write(f"\nThe page's console errors: {t_hand.errors()}")
        phones.quit()
        phones = None
        log.write("\nNobody closes the drawer this business day.")
        gaps.pause_stand(server)

        # --- 1. across 06:00 ---------------------------------------------------------
        print(f"{kyiv_now():%H:%M} part 0 done; waiting until {counts_at - timedelta(minutes=20):%Y-%m-%d %H:%M}",
              flush=True)
        wait_until(counts_at - timedelta(minutes=20))
        if kyiv_now() > counts_at - timedelta(minutes=12):
            raise RuntimeError(f"woken at {kyiv_now():%Y-%m-%d %H:%M}, too late for a count before "
                               f"{counts_at:%H:%M}")
        gaps.resume_stand(server)
        log.write(f"\n# Part 1. Across 06:00 of {counts_at:%Y-%m-%d}: counted in the business day of "
                  f"{trade_day:%d.%m}, sent in that of {counts_at:%d.%m}")
        phones = Phones(log)
        t_hand = Hand(phones, "tetiana")
        phones.do("new", phone="tetiana", tg=TETIANA_TG, name="Тетяна", version=None)
        t_hand.open()
        t_hand.into_store()
        wait_until(counts_at - timedelta(minutes=6, seconds=30))
        # The drawer should hold 500 + 2 100 − 150 = 2 450.
        banner = kept_count(t_hand, "2350")
        t_at = kyiv_now()
        log.write(f"\nТетяна's banner: `{banner[:400]}`")
        log.check("Підрахунок ще не підтверджено" in banner and t_at < counts_at,
                  f"{t_at:%H:%M:%S} Тетяна counts the drawer, 2 350 (it should hold 2 450), with no network: kept, "
                  "before 06:00")
        while kyiv_now() < counts_at + timedelta(seconds=20):
            time.sleep(5)
        sent_at = time.time()
        log.write(f"\nТетяна's phone back on the network at {kyiv_now():%H:%M:%S}: her count "
                  f"{(kyiv_now() - t_at).total_seconds():.0f} s old")
        back_online(t_hand)
        time.sleep(3)
        said = words(t_hand)
        log.write(f"\nТетяна's page: `{said[:900]}`")
        days = f"&date_from={first_day:%Y-%m-%d}&date_to={counts_at:%Y-%m-%d}"
        closes = api(OWNER_TG, "Власниця").get(f"/api/v1/cash/closes?store_id={second_id}{days}")["items"]
        log.write(f"\nThe store's closes, through the API: {closes}")
        kept = closes[0] if closes and not closes[0]["opening"] else None
        log.check(kept is not None and kept["business_day"] == f"{counts_at:%Y-%m-%d}" and kept["closed_by"] == "Тетяна"
                  and Decimal(kept["counted"]) == 2350 and Decimal(kept["expected"]) == 2450
                  and Decimal(kept["difference"]) == -100 and kept["unclosed_days"] == [f"{trade_day:%Y-%m-%d}"],
                  f"the count taken at {t_at:%H:%M:%S} is the close of {counts_at:%d.%m}: Тетяна, 2 350 counted, 2 450 "
                  f"expected, −100; the day nobody closed: {trade_day:%d.%m}, the day it was counted in")
        if kept:
            closed_at = datetime.fromisoformat(kept["closed_at"]).astimezone(KYIV)
            log.write(f"\nIts moment: closed_at {closed_at:%Y-%m-%d %H:%M:%S} Kyiv; the count was taken {t_at:%H:%M:%S}. "
                      f"Its period: opening {kept.get('opening_float')}, cash in {kept.get('cash_in')}, taken out "
                      f"{kept.get('taken_out')}")
            log.check(closed_at >= counts_at and Decimal(kept["opening_float"]) == 500
                      and Decimal(kept["cash_in"]) == 2100 and Decimal(kept["taken_out"]) == 150,
                      f"its moment is the server's, {closed_at:%H:%M:%S}, after 06:00; its period holds the first "
                      "count's 500, the 2 100 sold and the 150 given out")
        if "Чому не збігається" in said:
            t_hand.type_in(REASON, label("Чому не збігається? (обов’язково)"))
            t_hand.tap(role("button", "Записати причину"))
            t_hand.see(text("Причину записано"))
        told = wait_message(log, sent_at, "Магазин у ТЦ", 4)
        log.write(f"\nThe bot's message about the close: {told}")
        log.check(told is not None and int(told["chat_id"]) == OWNER_TG
                  and f"Не закрито: {trade_day:%d.%m} — цей день увійшов у це закриття." in told["text"],
                  f"the bot tells the owner of it, with «Не закрито: {trade_day:%d.%m} — цей день увійшов у це "
                  "закриття.»")

        # --- 2. the same business day: the next close --------------------------------
        log.write(f"\n# Part 2. The business day of {counts_at:%d.%m}: trade goes on; the next close")
        t_hand.open()
        t_hand.into_store()
        log.check(sell_from(t_hand, m, sizes["50"], child_id, "2200"),
                  f"{kyiv_now():%H:%M} Тетяна sells Марсель 50, 2 200 cash, after the close")
        t_hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
        time.sleep(2)
        cash = words(t_hand)
        offered = t_hand.phones.do("count", phone="tetiana", loc=[role("button", "Закрити касу")])
        log.write(f"\nТетяна's «Каса»: `{cash[:700]}`; «Закрити касу» buttons: {offered}")
        d = api(TETIANA_TG, "Тетяна").get(f"/api/v1/cash/drawer?store_id={second_id}")
        log.write(f"\nThe drawer as her phone reads it: last close {d['last_close']['business_day']}, closed today "
                  f"{d['closed_today']}, may close {d['may_close']}, unclosed days {d['unclosed_days']}")
        log.check(d["closed_today"] and not d["may_close"] and not offered,
                  f"{kyiv_now():%H:%M} the drawer reads closed today and may not be closed; «Каса» offers no "
                  "«Закрити касу»")
        tetiana = api(TETIANA_TG, "Тетяна")
        again = tetiana.call("POST", "/api/v1/cash/closes", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "counted": "4550.00",
            "counted_at": datetime.now(KYIV).isoformat(), "after_close_id": d["last_close"]["id"]}, key=True)
        log.write(f"\nA second close of {counts_at:%d.%m}, through the API: {second.said(again)}")
        log.check(again.status_code == 422 and "ALREADY_CLOSED_TODAY" in again.text,
                  f"a second close of {counts_at:%d.%m} is refused, 422 ALREADY_CLOSED_TODAY: the day's trade after "
                  "06:00 waits for the next business day's close")
        phones.do("new", phone="owner", tg=OWNER_TG, name="Власниця", version=None)
        w_hand = Hand(phones, "owner")
        seen = closes_list(w_hand, SECOND_DOOR, SECOND_NAME)
        log.write(f"\nThe store's «Закриття» on the owner's phone:\n\n```\n{seen[:1500]}\n```")
        log.check(f"listitem \"Закриття {counts_at:%d.%m}\"" in seen
                  and f"listitem \"{trade_day:%d.%m} — не закрито\"" in seen
                  and f"listitem \"Закриття {first_day:%d.%m}\"" in seen,
                  f"the owner's «Закриття»: the close of {counts_at:%d.%m}, {trade_day:%d.%m} «не закрито», the first "
                  f"count of {first_day:%d.%m}")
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

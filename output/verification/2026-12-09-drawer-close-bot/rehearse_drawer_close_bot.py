"""The two drawer gaps the run of 2026-12-07 never reached, as their own
pair, in one sitting on 2026-12-09: a difference at the close and the bot's
word to the owner (with a reason, and with none after 15 minutes); a
manager closing the child store's drawer, and the owner's view of both
stores' closes.

The run of 2026-12-07 (`../2026-12-07-drawer-gaps/`) checked four gaps in
one run across two nights; it stopped at 06:00:46 of 2026-12-09 on its own
API sign-in, made 29 hours before (sessions last 12 hours), after the two
gaps of the 06:00 boundary were seen on the phones and before these two.
The user asked for checks in pairs (2026-12-09).

A store closes once a business day (06:00 to 06:00 Kyiv), and its first
count is that day's close. So that both stores can close tonight, their
first counts are moved one business day back in the database right after
they are made (`business_day` and `closed_at`, one day; printed below): the
one thing staged. These two gaps cross no 06:00 and leave no day unclosed;
everything after the move is the app's own, on real pages and the real
clock.

0. Each store's first count, 500 at SECOND by Тетяна, 300 at MAIN by Оксана;
   then moved a day back.
1. Today's trade: a cash sale at each store; 150 out of SECOND's drawer for
   packets (Ліна, through the API).
2. Ліна, SECOND's manager, closes its drawer from «Гроші» › «Каса · Магазин у
   ТЦ»: 100 short; she writes why. The bot tells the owner, silently;
   nothing to Ліна.
3. Оксана closes MAIN's: 50 over; she writes nothing. 15 minutes on, the bot
   tells the owner «Причину не вказано.».
4. The owner's «Закриття» of each store on her phone.

The stand, the stand-in Telegram and the phones are the run of 2026-12-07's
(its script is loaded for them). Every read through the API signs in again
first.

Usage: rehearse_drawer_close_bot.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
import uuid
from datetime import timedelta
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
REPO, HOME, PROJECT, SELLER_TG, OWNER_TG = install.REPO, install.HOME, install.PROJECT, install.SELLER_TG, install.OWNER_TG
SEED, grant, Place, stores_of, warehouses = second.SEED, second.grant, second.Place, second.stores_of, second.warehouses
Phones, Hand, role, label, text, starts = pages.Phones, pages.Hand, pages.role, pages.label, pages.text, pages.starts
TETIANA_TG, LINA_TG = second.TETIANA_TG, second.LINA_TG
sell_from, count_drawer, words, pause, opened, kyiv_now = (gaps.sell_from, gaps.count_drawer, gaps.words, gaps.pause,
                                                           gaps.opened, gaps.kyiv_now)
to_cash, closes_list, messages, wait_message, calls = (gaps.to_cash, gaps.closes_list, gaps.messages,
                                                       gaps.wait_message, gaps.calls)
MAIN_DOOR, SECOND_DOOR, MAIN_NAME, SECOND_NAME, REASON = (gaps.MAIN_DOOR, gaps.SECOND_DOOR, gaps.MAIN_NAME,
                                                          gaps.SECOND_NAME, gaps.REASON)

WORK = HOME / ".cache/birka-runtime/rehearsal-drawer-close-bot-1209"
gaps.WORK = WORK
gaps.TG = WORK / "telegram"
pages.WORK = WORK
pages.PHONES_PORT = 58991
TG = gaps.TG

PSQL = "docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -At -v ON_ERROR_STOP=1'"


def api(telegram_id: int, name: str) -> Phone:
    """A fresh sign-in for each read: a session lasts 12 hours."""
    return Phone(telegram_id, name)


def close_as_manager(hand: Hand, counted: str, store: str) -> str:
    """«Гроші» › «Каса · {store}», «Закрити касу», the sum, «Так, закрити»."""
    to_cash(hand, store)
    hand.tap(role("button", "Закрити касу"))
    hand.type_in(counted, label("Скільки готівки в касі зараз"))
    hand.tap(role("button", "Закрити касу"))
    asked = role("dialog", starts("Закрити касу: у касі"))
    hand.settled(asked)
    hand.tap(asked, role("button", "Так, закрити"))
    hand.see(text("Касу закрито"))
    pause()
    return words(hand)


def shape(c: dict) -> tuple:
    return (c["business_day"], c["opening"], c["closed_by"], c["counted"], c["expected"], c["difference"],
            c["unclosed_days"])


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
    today = start - timedelta(hours=6)
    yesterday = today - timedelta(days=1)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: the drawer's close, the bot's word, a manager and the owner's view (2026-12-09)\n\n"
              f"Main at `{commit}`; started {start:%Y-%m-%d %H:%M:%S} Kyiv, in the business day of {today:%d.%m}. "
              f"Compose project `{PROJECT}`; test secrets; no way out of the compose network but Caddy's loopback. "
              "Telegram is a stand-in on that network (`api.telegram.org`, a rehearsal's own certificate authority "
              "trusted by the watcher's container beside certifi's). The phones: headless Chromium pages, a Pixel 7's "
              "screen in Kyiv's time, opened without a Telegram version.")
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
        owner, lina = api(OWNER_TG, "Власниця"), api(LINA_TG, "Ліна")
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

        # --- 0. the first counts, moved a day back -------------------------------
        log.write(f"\n# Part 0. The first counts, then moved to {yesterday:%d.%m}")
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
        moved = server.sh(PSQL + " <<'SQL'\nSET session_replication_role = replica;\n"
                          "UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';\n"
                          "SELECT business_day, closed_at, is_opening, counted FROM cash_close ORDER BY counted;\nSQL",
                          title="Staged: both first counts moved one business day back (the one thing staged)",
                          tail=6)
        log.check(moved.stdout.count(f"{yesterday:%Y-%m-%d}|") == 2, f"both first counts are now of {yesterday:%d.%m}")
        for name, sid, who in (("SECOND", second_id, (LINA_TG, "Ліна")), ("MAIN", main_id, (SELLER_TG, "Оксана"))):
            d = api(*who).get(f"/api/v1/cash/drawer?store_id={sid}")
            log.write(f"\n{name}'s drawer as its phone reads it: last close "
                      f"{d['last_close'] and d['last_close']['business_day']}, closed today {d['closed_today']}, "
                      f"may close {d['may_close']}, unclosed days {d['unclosed_days']}")
            log.check(d["last_close"]["business_day"] == f"{yesterday:%Y-%m-%d}" and not d["closed_today"]
                      and d["may_close"], f"{name}: last closed {yesterday:%d.%m}, not closed today, may be closed")

        # --- 1. today's trade -----------------------------------------------------
        log.write(f"\n# Part 1. The business day of {today:%d.%m}: trade")
        o_hand.open()
        o_hand.into_store()
        t_hand.open()
        t_hand.into_store()
        log.check(sell_from(t_hand, m, sizes["48"], child_id, "2100"),
                  f"{kyiv_now():%H:%M} Тетяна sells Марсель 48 from the child's warehouse at SECOND, 2 100 cash")
        log.check(sell_from(o_hand, m, sizes["52"], shared_id, "2300"),
                  f"{kyiv_now():%H:%M} Оксана sells Марсель 52 from the shared warehouse at MAIN, 2 300 cash")
        lina = api(LINA_TG, "Ліна")
        newest = lina.get(f"/api/v1/cash/drawer?store_id={second_id}")["last_close"]["id"]
        out_ = lina.call("POST", "/api/v1/cash/movements", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "kind": "EXPENSES", "amount": "150.00",
            "note": "Пакети", "after_close_id": newest}, key=True)
        log.check(out_.status_code == 201, f"{kyiv_now():%H:%M} Ліна gives 150 out of SECOND's drawer for packets "
                                           f"(through the API) ({out_.status_code})")
        log.write(f"\nThe pages' console errors: {{'tetiana': {t_hand.errors()}, 'oksana': {o_hand.errors()}}}")

        # --- 2. Ліна, a manager, closes the child store's drawer: 100 short -------
        log.write("\n# Part 2. Ліна, SECOND's manager, closes its drawer: 100 short, with a reason")
        phones.do("new", phone="lina", tg=LINA_TG, name="Ліна", version=None)
        l_hand = Hand(phones, "lina")
        l_hand.open()
        l_hand.into_store(SECOND_DOOR)
        since = time.time()
        # SECOND should hold 500 + 2 100 − 150 = 2 450.
        l_said = close_as_manager(l_hand, "2350", SECOND_NAME)
        l_closed = kyiv_now()
        log.write(f"\nЛіна's page: `{l_said[:900]}`")
        s_closes = api(OWNER_TG, "Власниця").get(
            f"/api/v1/cash/closes?store_id={second_id}&date_from={yesterday:%Y-%m-%d}&date_to={today:%Y-%m-%d}")["items"]
        log.write(f"\nSECOND's closes: {[shape(c) for c in s_closes]}")
        lina_close = s_closes[0] if s_closes and not s_closes[0]["opening"] else None
        log.check("Касу закрито" in l_said and "Нестача 100,00 грн" in l_said and lina_close is not None
                  and lina_close["business_day"] == f"{today:%Y-%m-%d}" and Decimal(lina_close["expected"]) == 2450
                  and Decimal(lina_close["difference"]) == -100 and lina_close["unclosed_days"] == [],
                  f"{l_closed:%H:%M} Ліна, a manager, closes SECOND's drawer from «Гроші» › «Каса · {SECOND_NAME}»: "
                  f"the close of {today:%d.%m}, 2 450 expected, 2 350 counted, «Нестача 100,00 грн»")
        log.check("Чому не збігається? (обов’язково)" in l_said,
                  "her page asks why, and waits for it: «Чому не збігається? (обов’язково)»")
        l_hand.type_in(REASON, label("Чому не збігається? (обов’язково)"))
        l_hand.tap(role("button", "Записати причину"))
        log.check(l_hand.see(text("Причину записано")),
                  f"{kyiv_now():%H:%M} Ліна writes why: «{REASON}»; «Причину записано»")
        log.write(f"\nЛіна's page after: `{words(l_hand)[:400]}`")
        told = wait_message(log, since, "Магазин у ТЦ", 4)
        log.write(f"\nThe message about SECOND's close: {told}")
        log.check(told is not None and int(told["chat_id"]) == OWNER_TG
                  and str(told.get("disable_notification")).lower() == "true"
                  and "нестача 100,00 грн" in told["text"] and f"Причина: «{REASON}»." in told["text"]
                  and "Підрахунок: Ліна, " in told["text"] and "мало бути 2450,00 грн" in told["text"]
                  and "Не закрито" not in told["text"],
                  f"{time.strftime('%H:%M', time.localtime(told['at'])) if told else '—'} the bot tells the owner, "
                  "silently, of SECOND's shortage, with Ліна's reason, within minutes of it")

        # --- 3. Оксана closes MAIN's: 50 over, no reason --------------------------
        log.write("\n# Part 3. Оксана closes MAIN's drawer: 50 over, no reason")
        # MAIN should hold 300 + 2 300 = 2 600.
        o_said = count_drawer(o_hand, False, "2650")
        o_closed = kyiv_now()
        log.write(f"\nОксана's page: `{o_said[:900]}`")
        m_closes = api(OWNER_TG, "Власниця").get(
            f"/api/v1/cash/closes?store_id={main_id}&date_from={yesterday:%Y-%m-%d}&date_to={today:%Y-%m-%d}")["items"]
        log.write(f"\nMAIN's closes: {[shape(c) for c in m_closes]}")
        main_close = m_closes[0] if m_closes and not m_closes[0]["opening"] else None
        log.check("Касу закрито" in o_said and main_close is not None
                  and main_close["business_day"] == f"{today:%Y-%m-%d}" and Decimal(main_close["expected"]) == 2600
                  and Decimal(main_close["difference"]) == 50,
                  f"{o_closed:%H:%M} Оксана closes MAIN's drawer: the close of {today:%d.%m}, 2 600 expected, 2 650 "
                  "counted, 50 over")
        log.write("\nОксана writes no reason; her phone is put off the network and left as it is.")
        phones.do("offline", phone="oksana", on=True)
        early = wait_message(log, o_closed.timestamp(), "Магазин на Ринку", 12)
        log.check(early is None, "no message about MAIN's close in the first 12 minutes, while a reason may still "
                                 "come")
        told_main = early or wait_message(log, o_closed.timestamp(), "Магазин на Ринку", 8)
        log.write(f"\nThe message about MAIN's close: {told_main}")
        log.check(told_main is not None and int(told_main["chat_id"]) == OWNER_TG
                  and str(told_main.get("disable_notification")).lower() == "true"
                  and told_main["at"] - o_closed.timestamp() >= 14 * 60
                  and "надлишок 50,00 грн" in told_main["text"] and "Причину не вказано." in told_main["text"]
                  and "Підрахунок: Оксана, " in told_main["text"] and "Не закрито" not in told_main["text"],
                  f"{time.strftime('%H:%M', time.localtime(told_main['at'])) if told_main else '—'}, "
                  f"{(told_main['at'] - o_closed.timestamp()) / 60 if told_main else 0:.0f} minutes after MAIN's close "
                  "with no reason, the bot tells the owner, silently: 50 over, «Причину не вказано.»")
        sent_to = {int(c.get("chat_id") or 0) for c in messages(since)}
        log.check(sent_to == {OWNER_TG}, f"every message since the closes went to the owner alone ({sent_to}); "
                                         "nothing to Ліна or Оксана, who closed")

        # --- 4. the owner's view ----------------------------------------------------
        log.write("\n# Part 4. The owner's «Закриття» of each store")
        phones.do("new", phone="owner", tg=OWNER_TG, name="Власниця", version=None)
        w_hand = Hand(phones, "owner")
        for name, door, store in (("SECOND", SECOND_DOOR, SECOND_NAME), ("MAIN", MAIN_DOOR, MAIN_NAME)):
            seen = closes_list(w_hand, door, store)
            log.write(f"\n{name}'s «Закриття» on the owner's phone:\n\n```\n{seen[:1500]}\n```")
            log.check(f"listitem \"Закриття {today:%d.%m}\"" in seen
                      and f"listitem \"Закриття {yesterday:%d.%m}\"" in seen and "не закрито" not in seen,
                      f"{name}: the close of {today:%d.%m} and the first count of {yesterday:%d.%m}, no day unclosed")
            log.write(f"\nThe whole page: `{words(w_hand)[:900]}`")
        all_messages = messages()
        log.write(f"\nEvery message the bot sent in the run: "
                  f"{[(time.strftime('%d.%m %H:%M:%S', time.localtime(c['at'])), c['chat_id'], c['disable_notification'], c['text']) for c in all_messages]}")
        errors = {h.phone: h.errors() for h in (t_hand, o_hand, l_hand, w_hand)}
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

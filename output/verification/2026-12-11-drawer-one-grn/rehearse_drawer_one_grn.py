"""The pair the run of 10-11 December left (drawer-next-close-rehearsal-
2026-12-11-report.md, «Not rehearsed»), on both sides of 1 грн, the line
under which a difference needs no reason and no message (owner decisions,
2026-10-04; ADR-0012, G41; `SMALL_DIFFERENCE = 1.00`, compared with `>=`):

A. **Exactly 1,00 short.** Оксана closes MAIN's drawer 1,00 short. Her page
   should ask why («Чому не збігається? (обов’язково)»); she writes it,
   and the bot tells the owner, silently, at once, with her reason.
B. **A surplus under 1 грн.** Тетяна closes SECOND's drawer 0,40 over. Only
   a shortage was run on 11.12; the code takes the difference's absolute
   value. Her page should ask nothing, and the bot say nothing for 17
   minutes (a close with no reason is reported 15 minutes on).

As in the runs of 2026-12-09 and 2026-12-10, both stores' first counts are
moved one business day back in the database right after they are made
(`business_day` and `closed_at`, one day; printed below), so that today's
closes can be made: the one thing staged. The rest is the 2026-12-09 run's
stand, people and screens, loaded unchanged.

Usage: rehearse_drawer_one_grn.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cb = _load("drawer_close_bot", HERE.parent / "2026-12-09-drawer-close-bot/rehearse_drawer_close_bot.py")
gaps, second, pages, install = cb.gaps, cb.second, cb.pages, cb.install
Log, Server, Phone = install.Log, install.Server, install.Phone
REPO, HOME, PROJECT, SELLER_TG, OWNER_TG = install.REPO, install.HOME, install.PROJECT, install.SELLER_TG, install.OWNER_TG
SEED, grant, Place, stores_of, warehouses = second.SEED, second.grant, second.Place, second.stores_of, second.warehouses
Phones, Hand, role, label, text = pages.Phones, pages.Hand, pages.role, pages.label, pages.text
TETIANA_TG, LINA_TG = second.TETIANA_TG, second.LINA_TG
sell_from, count_drawer, words, opened, kyiv_now = gaps.sell_from, gaps.count_drawer, gaps.words, gaps.opened, gaps.kyiv_now
messages, wait_message = gaps.messages, gaps.wait_message
MAIN_NAME, SECOND_NAME, REASON = gaps.MAIN_NAME, gaps.SECOND_NAME, gaps.REASON
api, shape, PSQL = cb.api, cb.shape, cb.PSQL

WORK = HOME / ".cache/birka-runtime/rehearsal-drawer-one-grn-1211"
gaps.WORK = cb.WORK = WORK
gaps.TG = cb.TG = WORK / "telegram"
pages.WORK = WORK
pages.PHONES_PORT = 58991
TG = gaps.TG
assert PROJECT == "birka-edge-check"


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
    if not 8 <= start.hour <= 23:
        print(f"Not started: {start:%H:%M} Kyiv; the run must end before 06:00 moves the business day.",
              file=sys.stderr)
        return 2
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: the drawer on both sides of 1 грн: exactly 1,00 short, and 0,40 over\n\n"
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
                  f"in the shared one.")

        # --- the first counts, moved a day back; the day's trade -------------------
        log.write(f"\n# Part 0. The first counts, then moved to {yesterday:%d.%m}; the trade of {today:%d.%m}")
        phones = Phones(log)
        t_hand, o_hand = Hand(phones, "tetiana"), Hand(phones, "oksana")
        phones.do("new", phone="tetiana", tg=TETIANA_TG, name="Тетяна", version=None)
        phones.do("new", phone="oksana", tg=SELLER_TG, name="Оксана", version=None)
        opened(t_hand)
        opened(o_hand)
        firsts = (count_drawer(t_hand, True, "500"), count_drawer(o_hand, True, "300"))
        log.check(all("Перший підрахунок записано" in s for s in firsts),
                  f"{kyiv_now():%H:%M} the first counts: SECOND's 500 by Тетяна, MAIN's 300 by Оксана")
        moved = server.sh(PSQL + " <<'SQL'\nSET session_replication_role = replica;\n"
                          "UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';\n"
                          "SELECT business_day, closed_at, is_opening, counted FROM cash_close ORDER BY counted;\nSQL",
                          title="Staged: both first counts moved one business day back (the one thing staged)",
                          tail=6)
        log.check(moved.stdout.count(f"{yesterday:%Y-%m-%d}|") == 2, f"both first counts are now of {yesterday:%d.%m}")
        o_hand.open()
        o_hand.into_store()
        t_hand.open()
        t_hand.into_store()
        log.check(sell_from(t_hand, m, sizes["48"], child_id, "2100")
                  and sell_from(o_hand, m, sizes["52"], shared_id, "2300"),
                  f"{kyiv_now():%H:%M} Тетяна sells Марсель 48 at SECOND, 2 100 cash; Оксана sells Марсель 52 at "
                  "MAIN, 2 300 cash")
        days = f"&date_from={yesterday:%Y-%m-%d}&date_to={today:%Y-%m-%d}"

        # --- case B: SECOND, 0,40 over -------------------------------------------------
        log.write("\n# Case B. Тетяна closes SECOND's drawer 0,40 over")
        # SECOND should hold 500 + 2 100 = 2 600.
        b_at = time.time()
        t_said = count_drawer(t_hand, False, "2600,40")
        log.write(f"\nТетяна's page: `{t_said[:900]}`")
        s_closes = api(OWNER_TG, "Власниця").get(f"/api/v1/cash/closes?store_id={second_id}{days}")["items"]
        log.write(f"\nSECOND's closes: {[shape(c) + (c['reason_required'],) for c in s_closes]}")
        b = s_closes[0] if s_closes and not s_closes[0]["opening"] else None
        log.check(b is not None and b["business_day"] == f"{today:%Y-%m-%d}" and Decimal(b["expected"]) == 2600
                  and Decimal(b["difference"]) == Decimal("0.40") and b["reason_required"] is False
                  and "Касу закрито" in t_said and "Надлишок 0,40" in t_said
                  and "Чому не збігається" not in t_said and "Поки причину не записано" not in t_said,
                  f"{kyiv_now():%H:%M} 0,40 over is recorded and named on her page («Надлишок 0,40 грн»); no reason "
                  "is asked, on the page or by the API")

        # --- case A: MAIN, exactly 1,00 short -------------------------------------------
        log.write("\n# Case A. Оксана closes MAIN's drawer exactly 1,00 short, and writes why")
        # MAIN should hold 300 + 2 300 = 2 600.
        a_at = time.time()
        o_said = count_drawer(o_hand, False, "2599")
        log.write(f"\nОксана's page: `{o_said[:900]}`")
        m_closes = api(OWNER_TG, "Власниця").get(f"/api/v1/cash/closes?store_id={main_id}{days}")["items"]
        log.write(f"\nMAIN's closes: {[shape(c) + (c['reason_required'],) for c in m_closes]}")
        a = m_closes[0] if m_closes and not m_closes[0]["opening"] else None
        asked = "Чому не збігається? (обов’язково)" in o_said
        if asked:
            o_hand.type_in(REASON, label("Чому не збігається? (обов’язково)"))
            o_hand.tap(role("button", "Записати причину"))
        written = asked and o_hand.see(text("Причину записано"))
        told = wait_message(log, a_at, MAIN_NAME, 4)
        log.write(f"\nThe message about MAIN's close: {told}")
        log.check(a is not None and a["business_day"] == f"{today:%Y-%m-%d}" and Decimal(a["expected"]) == 2600
                  and Decimal(a["difference"]) == Decimal("-1.00") and a["reason_required"] is True
                  and "Нестача 1,00" in o_said and asked and written
                  and told is not None and int(told["chat_id"]) == OWNER_TG
                  and str(told.get("disable_notification")).lower() == "true"
                  and "нестача 1,00 грн" in told["text"] and f"Причина: «{REASON}»." in told["text"]
                  and "Підрахунок: Оксана, " in told["text"],
                  f"exactly 1,00 short: her page asks why («Чому не збігається? (обов’язково)»), she writes «{REASON}», "
                  f"«Причину записано»; the bot tells the owner, silently, "
                  f"{(told['at'] - a_at) / 60 if told else 0:.1f} minutes after the close, with her reason")

        # --- case B, the bot -------------------------------------------------------------
        log.write("\nТетяна's phone is put off the network and left as it is.")
        phones.do("offline", phone="tetiana", on=True)
        # Waited for until 17 minutes after SECOND's close (`wait_message` counts
        # its minutes from now).
        quiet = wait_message(log, b_at, SECOND_NAME, max(0.5, 17 - (time.time() - b_at) / 60))
        log.check(quiet is None, f"{(time.time() - b_at) / 60:.0f} minutes after SECOND's close, the bot has told "
                                 "nobody of the 0,40 over")
        log.write(f"\nEvery message the bot sent in the run: "
                  f"{[(time.strftime('%d.%m %H:%M:%S', time.localtime(c['at'])), c['chat_id'], c['disable_notification'], c['text']) for c in messages()]}")
        log.write(f"\nThe pages' console errors: {({h.phone: h.errors() for h in (t_hand, o_hand)})}")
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

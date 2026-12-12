"""A blocked store, a stocktake's count and the drawer's close kept there: the
gap the blocked store's delivery and correction left (blocked-delivery-
correction-rehearsal-2026-12-12-report.md, «Not rehearsed»), with the gap
the stale count of 2026-12-10 left: a count past ten minutes of an ordinary
close, not the first (kept-stale-cancel-rehearsal-2026-12-10-report.md). One
server at main's code.

The server runbook says a blocked store holds a phone's kept operation there
until it trades again (owner, 2026-10-08). A sale, a return, an order's
«Відправлено», a delivery and a correction were rehearsed that way on
2026-12-12. A count of the drawer also carries its own age: one that reaches
the server over ten minutes after it was taken is refused
(`COUNT_IS_STALE`, G31), and the same evening the page is to say to count
again (owner decision 2026-10-21, В3). The server asks whether the store
trades before the age (`cash/service.py`), so a close kept across a block
longer than ten minutes should be held while blocked, then refused as too
late once the store trades again:

1. Goods of SECOND's own warehouse, through the API: Ліна, a manager of
   SECOND, takes two Марсель 48 into it. Зоряна, a seller of SECOND alone,
   makes SECOND's first count, 500, on her page; it is moved a business day
   back, so that the next close is an ordinary one.
2. With no network: Ліна begins a stocktake of SECOND's own warehouse and
   counts Марсель 48, one of two; Зоряна closes SECOND's drawer, 500. Both
   kept. The owner blocks SECOND (with a reason).
3. Back on the network, each page sends its own: refused and kept? Opened
   again: the block's plate, the operation still kept?
4. Over ten minutes after Зоряна's count, the owner lets SECOND trade again.
   Opened in SECOND, Ліна's app sends her count once: recorded. Зоряна's
   sends hers: refused as too late, not recorded, let go, and the page says
   so? She closes again: recorded once.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_blocked_counts.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
from datetime import timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The blocked store's order step of 2026-12-12, and through it its delivery
# and correction's helpers, its people, its invoice, and the 2026-12-07 and
# 2026-12-05 kept-work scripts: the project, install, people, phones, the
# block, the stocktake's screens.
bos = _load("blocked_order_step", HERE.parent / "2026-12-12-blocked-order-step/rehearse_blocked_order_step.py")
bsm, bsp, bs, kr, kw, pages = bos.bsm, bos.bsp, bos.bs, bos.kr, bos.kw, bos.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
assert kr.JOURNALS["count"] == "cash-pending" and kr.PATHS["count"] == "POST /api/v1/cash/closes"
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, ZORIANA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.ZORIANA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-blocked-counts-1212g"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bos.WORK = WORK
set_state, reopened, tabs, BLOCKED_WORDS = bsp.set_state, bsp.reopened, bsp.tabs, bsp.BLOCKED_WORDS
CHILD, MARCEL = "Власний склад другого магазину", "Марсель чорний чорний"

# A stocktake's count as a kind of the 2026-12-07 script (the role change's
# run of 2026-12-12: inventory/Stocktake.tsx, App.tsx).
kr.HEADINGS["stocktake"] = "Підрахунок ще не підтверджено"
kr.CHECKS["stocktake"] = "Перевірити підрахунок"
kr.JOURNALS["stocktake"] = "stocktake-count-pending"
kr.PATHS["stocktake"] = "POST /api/v1/stocktakes/"

# The first count moved one business day back (the expense and close pair of
# 2026-12-12), so that the next close is an ordinary one.
DAY_BACK = ("SET session_replication_role = replica;\n"
            "UPDATE cash_close SET business_day = business_day - 1, closed_at = closed_at - interval '1 day';\n"
            "SELECT number || ' ' || business_day || ' ' || is_opening || ' ' || counted FROM cash_close ORDER BY number;")
TOO_LATE = "Підрахунок не записано — він дійшов надто пізно. Перерахуйте касу ще раз і закрийте."


def is_count(call: str) -> bool:
    return call.startswith("POST /api/v1/stocktakes/") and "/counts" in call


def is_close(call: str) -> bool:
    return call.startswith("POST /api/v1/cash/closes")


def count_drawer(hand: Hand, opening: bool, counted: str) -> str:
    """«Каса», its count, «Закрити касу», «Так, закрити»; the result's words
    (the drawer rehearsals' steps, 2026-12-05)."""
    hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
    hand.tap(role("button", "Перший підрахунок" if opening else "Закрити касу"))
    hand.type_in(counted, label("Скільки готівки в касі зараз"))
    hand.tap(role("button", "Закрити касу"))
    asked = role("dialog", starts("Закрити касу: у касі"))
    hand.settled(asked)
    hand.tap(asked, role("button", "Так, закрити"))
    hand.see(text("Перший підрахунок записано" if opening else "Касу закрито"))
    kw.pause()
    return kw.words(hand)


def close_kept(hand: Hand, counted: str) -> None:
    """The same, «Так, закрити» pressed with no network."""
    hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
    hand.tap(role("button", "Закрити касу"))
    hand.type_in(counted, label("Скільки готівки в касі зараз"))
    hand.tap(role("button", "Закрити касу"))
    asked = role("dialog", starts("Закрити касу: у касі"))
    hand.settled(asked)
    hand.offline(on=True)
    hand.tap(asked, role("button", "Так, закрити"))


def stocktake_begun(hand: Hand, log: Log) -> bool:
    """«Ще» › «Інвентаризація», SECOND's own warehouse, «Почати» (the role
    change's steps of 2026-12-12)."""
    kw.more_row(hand, "Інвентаризація")
    hand.see(role("heading", "Інвентаризація"))
    for _ in range(20):
        if kw.count(hand, role("group", "Склад")) or kw.count(hand, css(".stocktaking-place")):
            break
        time.sleep(0.5)
    if kw.count(hand, role("group", "Склад")):
        hand.tap(role("group", "Склад"), role("button", CHILD))
    if not hand.see(role("button", "Почати інвентаризацію"), timeout=10000):
        log.write(f"\nЛіна's «Інвентаризація»: `{kw.words(hand)[:700]}`")
    hand.tap(role("button", "Почати інвентаризацію"))
    start = kw.sheet(hand, starts("Почати інвентаризацію складу"))
    hand.tap(start, role("button", "Почати"))
    return hand.see(role("heading", starts("Інвентаризація · «")))


def held(server: Server, second: str, title: str) -> tuple[int, int]:
    """The stocktake's counts, and SECOND's closes, as the database has them."""
    row = server.psql("SELECT (SELECT count(*) FROM stocktake_count) || ' ' || "
                      f"(SELECT count(*) FROM cash_close WHERE store_id = '{second}');", title=title).split()
    return int(row[0]), int(row[1])


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(kr.OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: a blocked store, a stocktake's count and the drawer's close kept there\n\nOne server at "
              f"main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on "
              f"127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of the compose "
              f"network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on "
              f"127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, opened "
              "without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's goods; its first count ----------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; two Марсель 48 in SECOND's own warehouse; SECOND's "
                  "first count, a business day back")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {bsp.LINA_TG} --store SECOND --role MANAGER "
                  "--name \"Ліна\"", title="Install step 7 again: Ліна, a manager of SECOND")
        lina_api = Phone(bsp.LINA_TG, "Ліна")
        goods.receive("Марсель чорний", "48", 2, store=goods.second, at=goods.child, by=lina_api)
        log.write("\nUsed through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 "
                  "into «Власний склад другого магазину».")

        phones = Phones(log)
        for key, tg, name in (("zoriana", ZORIANA_TG, "Зоряна"), ("lina", bsp.LINA_TG, "Ліна")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        zoriana, lina = hands["zoriana"], hands["lina"]
        kw.opened(zoriana)
        kw.opened(lina)
        first = count_drawer(zoriana, True, "500")
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        log.write(f"\nSECOND's closes now: `{moved}`")
        log.check("Перший підрахунок записано" in first and held(server, goods.second, "SECOND's closes") == (0, 1),
                  f"{kyiv_now():%H:%M} SECOND's first count: 500, by Зоряна, on her page; a business day back")

        # --- part 2: kept; SECOND blocked -------------------------------------------
        log.write("\n# Part 2. With no network: Ліна's stocktake count, Зоряна's close; the owner blocks SECOND")
        begun = stocktake_begun(lina, log)
        kw.count_at(lina, MARCEL, "48", 1, offline=True)
        # Her page had stayed on «Каса» since the first count and does not
        # read it again by itself: opened again, as the next day (the expense
        # and close pair's second run).
        kw.opened(zoriana)
        close_kept(zoriana, "500")
        counted_at = kyiv_now()
        log.check(begun and kr.shown_kept(lina, "stocktake") and kr.keeping(lina, "stocktake")
                  and kr.shown_kept(zoriana, "count") and kr.keeping(zoriana, "count")
                  and held(server, goods.second, "What the server holds with both kept") == (0, 1),
                  f"{counted_at:%H:%M:%S} kept: Ліна's count of Марсель 48 (1 of 2) in the stocktake begun on her "
                  f"page, Зоряна's close of 500, each «Підрахунок ще не підтверджено»; the server holds neither: "
                  f"{[('Ліна', kw.keeps(lina)), ('Зоряна', kw.keeps(zoriana))]}")
        log.write(f"\nЛіна's page: `{kw.words(lina)[:700]}`\n\nЗоряна's page: `{kw.words(zoriana)[:700]}`")
        blocked = set_state(owner, goods.second, "BLOCKED", "Перевірка в магазині у ТЦ")
        state_now = next(s["state"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "SECOND")
        log.write(f"\nThe block's answer: {bs.answer(blocked)}\n\nSECOND, as the server has it: {state_now}")
        log.check(blocked.status_code == 200 and state_now == "BLOCKED", "the owner blocks SECOND, with a reason")

        # --- part 3: back on the network; opened again -------------------------------
        log.write("\n# Part 3. Each page back on the network, then opened again")
        for hand, name, kind, sent_by in ((lina, "Ліна", "stocktake", is_count),
                                          (zoriana, "Зоряна", "count", is_close)):
            sent, told, kept_now = bsm.back_on(hand, name, sent_by, log)
            log.check(sum(1 for c in sent if sent_by(c)) == 1 and any(c.endswith(" 403") for c in sent if sent_by(c))
                      and held(server, goods.second, f"What the server holds after {name}'s page") == (0, 1),
                      f"{name}'s {kind} sent once and refused (403): nothing recorded; sent {sent}")
            log.check(kr.JOURNALS[kind] in kept_now and any(BLOCKED_WORDS in t for t in told),
                      f"her phone keeps it and says «{BLOCKED_WORDS}»: {told[:4]}")
            again = reopened(hand)
            log.write(f"\n{name}'s app opened again: `{again[:700]}`\n\nIts sections: {tabs(hand)}")
            log.check("Магазин заблоковано власником з" in again and kr.JOURNALS[kind] in kw.keeps(hand),
                      f"{name}'s app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her "
                      f"phone still keeps the {kind}")

        # --- part 4: SECOND trades again, over ten minutes on ---------------------------
        due = counted_at + timedelta(minutes=10, seconds=30)
        log.write(f"\n# Part 4. At {due:%H:%M:%S}, over ten minutes after Зоряна's count, the owner lets SECOND "
                  "trade again; each app opened in SECOND")
        while kyiv_now() < due:
            time.sleep(5)
        active = set_state(owner, goods.second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe answer: {bs.answer(active)}")
        lina.calls()
        kw.opened(lina)
        lina_done = bsm.settled(lina, kr.JOURNALS["stocktake"])
        posted = kw.posts(lina.calls())
        log.write(f"\nЛіна's app sent {posted}; it says `{kw.words(lina)[:500]}`")
        log.check(active.status_code == 200 and lina_done and sum(1 for c in posted if is_count(c)) <= 1
                  and held(server, goods.second, "What the server holds after Ліна's app")[0] == 1,
                  f"SECOND trades again; opened there, Ліна's app sends her count once by itself: recorded, her "
                  f"phone keeps nothing ({kw.keeps(lina)})")

        # Opened as from the bot, not waiting for «Розділи»: a count refused as
        # too late leaves her on the count's own screen, its keypad and
        # «Закрити касу» before her, with no menu (the 2026-12-10 stale
        # count's first run; this run's first, first-run.md).
        zoriana.calls()
        zoriana.open()
        zoriana_done = bsm.settled(zoriana, kr.JOURNALS["count"])
        time.sleep(4)
        posted = kw.posts(zoriana.calls())
        words = kw.words(zoriana)
        told = kw.said(zoriana)[:6]
        # A drawer refusal after its lookup is 422 with its reason (cash/service.py,
        # `refuse`; the second run looked for 409: second-run.md).
        log.write(f"\nЗоряна's app sent {posted}; it says {told}; its words `{words[:900]}`")
        log.check(zoriana_done and any(is_close(c) and c.endswith(" 422") for c in posted)
                  and held(server, goods.second, "What the server holds after Зоряна's app")[1] == 1,
                  f"Зоряна's app sends her close {(kyiv_now() - counted_at).total_seconds():.0f} s after it was "
                  "taken: refused (422, `COUNT_IS_STALE`), not recorded, let go")
        log.check(any(TOO_LATE in t for t in told) or TOO_LATE in words,
                  f"her page says «{TOO_LATE}»")
        # On the screen the refusal leaves, she counts again (the 2026-12-10
        # stale count's steps).
        again = kw.count(zoriana, role("button", "Закрити касу"))
        zoriana.type_in("500", label("Скільки готівки в касі зараз"))
        zoriana.tap(role("button", "Закрити касу"))
        asked = role("dialog", starts("Закрити касу: у касі"))
        zoriana.settled(asked)
        zoriana.tap(asked, role("button", "Так, закрити"))
        closed = zoriana.see(text("Касу закрито"))
        kw.pause()
        closes = server.psql(f"SELECT count(*) || ' ' || sum(CASE WHEN is_opening THEN 0 ELSE 1 END) || ' ' || "
                             f"max(counted) FROM cash_close WHERE store_id = '{goods.second}';",
                             title="SECOND's closes after her close again")
        log.write(f"\nЗоряна's page after her close again: `{kw.words(zoriana)[:500]}`")
        log.check(again == 1 and closed and closes == "2 1 500.00",
                  f"on the same screen she counts again, 500: «Касу закрито», recorded once: {closes}")
        log.write(f"\nThe pages' console errors: {({k: h.errors() for k, h in hands.items()})}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        if phones:
            try:
                phones.quit()
            except Exception:  # noqa: BLE001
                pass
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

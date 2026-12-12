"""A blocked store, two more kinds: Тетяна's return kept at SECOND while it is
blocked, and Марко, a seller of both stores, with a sale kept there. Does his
app open MAIN meanwhile? The gaps the blocked store's people run the same day
left (blocked-store-people-rehearsal-2026-12-12-report.md, «Not rehearsed»),
on one server at main's code.

The server runbook says a blocked store holds a phone's kept operation there
until it trades again, and that the phone works in other stores meanwhile
(owner, 2026-10-08). An archived store was rehearsed that way on 2026-12-05
(kept-work-going-back, part 7): a return and a sale kept, Марко selling in
MAIN meanwhile. Here the store is blocked:

1. Goods of SECOND's own warehouse, through the API (the shared one waits for
   its opening list, so nothing is sold from it here). Тетяна sells a Марсель
   48 there at her till, on the network.
2. With no network: Тетяна's return of it; Марко, opened in SECOND, sells a
   Марсель 50. Each kept. The owner blocks SECOND (as «Магазини» sends it,
   with a reason).
3. Back on the network: each refused and kept? Opened again: Тетяна's on the
   block's plate; Марко's door, read; he goes into MAIN and records a
   delivery into «Спільний склад», on the network.
4. The owner lets SECOND trade again. Each app opened in SECOND sends its own
   once.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_blocked_store_more.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The blocked store's people of the same day, and through it its invoice, the
# archived store's pages, and the 2026-12-07 and 2026-12-05 kept-work
# scripts: the project, install, people, phones, the block, the return.
bsp = _load("blocked_store_people", HERE.parent / "2026-12-12-blocked-store-people/rehearse_blocked_store_people.py")
bs, kr, kw, pages = bsp.bs, bsp.kr, bsp.kw, bsp.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
assert hasattr(kw, "give_back") and kw.SECOND_DOOR == "Магазин у ТЦ SECOND"
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, TETIANA_TG, MARKO_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.TETIANA_TG, kr.MARKO_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-blocked-store-more-1212d"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = WORK
set_state, reopened, tabs, BLOCKED_WORDS = bsp.set_state, bsp.reopened, bsp.tabs, bsp.BLOCKED_WORDS
PAY, MARCEL, MAIN_DOOR, SECOND_DOOR = bsp.PAY, kw.MARCEL, kw.MAIN_DOOR, kw.SECOND_DOOR


def till_sale(hand: Hand, variant: str, size: str, child: str, price: str, *, offline: bool) -> None:
    """A cash sale at the till, the size taken from SECOND's own warehouse
    (the blocked store's people script's, on the network or not)."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
    hand.tap(css(f'button.size-cell[data-stock="{variant}:{size}"][data-location="{child}"]'))
    hand.settled(role("dialog", "Кошик"))
    hand.type_in(price, role("dialog", "Кошик"), label("Ціна, грн"))
    hand.tap(role("dialog", "Кошик"), role("button", "Готово"))
    if offline:
        hand.offline(on=True)
    hand.tap(PAY, role("button", "Готівка"))


def back_on(hand: Hand, name: str, sent_by, log: Log) -> tuple[list[str], list[str], list[str]]:
    """The page left open, back on the network, until it has sent its own;
    what it sent, says and keeps."""
    hand.calls()
    hand.offline(on=False)
    calls: list[str] = []
    for _ in range(75):
        calls += hand.calls()
        if any(sent_by(c) for c in calls):
            break
        time.sleep(1)
    hand.see(role("alert"), timeout=8000)
    time.sleep(3)
    seen = (kw.posts(calls + hand.calls()), kw.said(hand)[:6], kw.keeps(hand))
    log.write(f"\n{name}'s page left open, back on the network: {seen[0]}; it says {seen[1]}; keeps {seen[2]}")
    return seen


def is_sale(call: str) -> bool:
    return call.startswith("POST /api/v1/sales ")


def is_refund(call: str) -> bool:
    return call.startswith("POST /api/v1/sales/") and "/refunds " in call


def ledger(server: Server, title: str) -> dict[str, int]:
    rows = server.psql("SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund;",
                       title=title).splitlines()
    return {r.split("|")[0]: int(r.split("|")[1]) for r in rows if r}


def settled(hand: Hand, journal: str) -> bool:
    for _ in range(30):
        if not kw.kept(hand, journal):
            return True
        time.sleep(1)
    return False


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
    log.write(f"# Rehearsal: a blocked store, two more kinds — a return kept there, and a seller of both stores with "
              f"a sale kept there\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. "
              f"Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot "
              "token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its "
              "own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's own goods; Тетяна's sale -------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; goods in SECOND's own warehouse; Тетяна sells a Марсель "
                  "48 there")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        # SECOND's own warehouse takes goods only from someone of SECOND
        # directly (the first run had the owner: 403, first-run.md): Ліна, a
        # manager of SECOND, as the blocked store's people's script has her.
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {bsp.LINA_TG} --store SECOND --role MANAGER "
                  "--name \"Ліна\"", title="Install step 7 again: Ліна, a manager of SECOND")
        lina = Phone(bsp.LINA_TG, "Ліна")
        for code, n in (("48", 2), ("50", 2)):
            goods.receive("Марсель чорний", code, n, store=goods.second, at=goods.child, by=lina)
        m, s48 = goods.size("Марсель чорний", "48")
        _, s50 = goods.size("Марсель чорний", "50")
        log.write("\nUsed through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 "
                  "and two 50 into «Власний склад другого магазину».")
        phones = Phones(log)
        for key, tg, name in (("tetiana", TETIANA_TG, "Тетяна"), ("marko", MARKO_TG, "Марко")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        tetiana, marko = hands["tetiana"], hands["marko"]
        kw.opened(tetiana)
        till_sale(tetiana, m, s48, goods.child, "2400", offline=False)
        sold = tetiana.see(role("button", "Новий продаж"))
        before = ledger(server, "The ledger after her sale")
        log.check(sold and before == {"sales": 1, "refunds": 0},
                  f"Тетяна sells Марсель 48 from SECOND's own warehouse, 2 400: {before}")

        # --- part 2: kept; SECOND blocked -------------------------------------------
        log.write("\n# Part 2. With no network: Тетяна's return of it, Марко's sale of a Марсель 50 in SECOND; the "
                  "owner blocks SECOND")
        kw.give_back(tetiana, f"{MARCEL} · 48", "Марсель", offline=True)
        kw.opened(marko, SECOND_DOOR)
        till_sale(marko, m, s50, goods.child, "2500", offline=True)
        log.check(tetiana.see(role("heading", "Повернення ще не підтверджено")) and kw.kept(tetiana, "return-pending")
                  and kr.shown_kept(marko, "sale") and kr.keeping(marko, "sale")
                  and ledger(server, "The ledger with both kept") == before,
                  f"{kyiv_now():%H:%M:%S} kept: «Повернення ще не підтверджено» on Тетяна's page, «Продаж ще не "
                  f"підтверджено» on Марко's; the server holds neither: {[kw.keeps(tetiana), kw.keeps(marko)]}")
        blocked = set_state(owner, goods.second, "BLOCKED", "Перевірка в магазині у ТЦ")
        state_now = next(s["state"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "SECOND")
        log.write(f"\nThe block's answer: {bs.answer(blocked)}\n\nSECOND, as the server has it: {state_now}")
        log.check(blocked.status_code == 200 and state_now == "BLOCKED", "the owner blocks SECOND, with a reason")

        # --- part 3: back on the network; opened again --------------------------------
        log.write("\n# Part 3. Both pages back on the network; then opened again; Марко goes into MAIN")
        sent_t, told_t, kept_t = back_on(tetiana, "Тетяна", is_refund, log)
        sent_m, told_m, kept_m = back_on(marko, "Марко", is_sale, log)
        log.check(sum(1 for c in sent_t if is_refund(c)) == 1 and any(c.endswith(" 403") for c in sent_t if is_refund(c))
                  and sum(1 for c in sent_m if is_sale(c)) == 1 and any(c.endswith(" 403") for c in sent_m if is_sale(c))
                  and ledger(server, "The ledger after both pages") == before,
                  f"each sent once and refused (403): nothing recorded; sent {sent_t}, {sent_m}")
        log.check("return-pending" in kept_t and "sale-pending" in kept_m
                  and any(BLOCKED_WORDS in t for t in told_t) and any(BLOCKED_WORDS in t for t in told_m),
                  f"each phone keeps its own and says «{BLOCKED_WORDS}»: {told_t[:4]}; {told_m[:4]}")
        again_t = reopened(tetiana)
        log.write(f"\nТетяна's app opened again: `{again_t[:700]}`\n\nIts sections: {tabs(tetiana)}")
        log.check("Магазин заблоковано власником з" in again_t and "return-pending" in kw.keeps(tetiana),
                  "Тетяна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone "
                  "still keeps the return")
        marko.calls()
        marko.open()
        time.sleep(6)
        door = kw.words(marko)
        log.write(f"\nМарко's app opened again, before a store is chosen: `{door[:700]}`")
        marko.into_store(MAIN_DOOR)
        log.write(f"\nIn MAIN: `{kw.words(marko)[:500]}`; sections {tabs(marko)}")
        on_hand = (f"SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = '{goods.shared}' "
                   f"AND size_id = '{s48}';")
        shared_before = server.psql(on_hand, title="Марсель 48 in «Спільний склад» before his delivery").strip()
        kr.receive(marko, "Марсель", MARCEL, "48", 1, warehouse="Спільний склад")
        time.sleep(4)
        shared_after = server.psql(on_hand, title="Марсель 48 in «Спільний склад» after it").strip()
        log.write(f"\nМарко's page after the delivery: `{kw.words(marko)[:500]}`")
        log.check(int(shared_after) == int(shared_before) + 1 and "sale-pending" in kw.keeps(marko),
                  f"Марко works in MAIN meanwhile: a delivery of one Марсель 48 into «Спільний склад» recorded "
                  f"({shared_before} → {shared_after}); his phone still keeps SECOND's sale")

        # --- part 4: SECOND trades again -----------------------------------------------
        log.write("\n# Part 4. The owner lets SECOND trade again; each app opened in SECOND")
        active = set_state(owner, goods.second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe answer: {bs.answer(active)}")
        tetiana.calls()
        kw.opened(tetiana)
        done_t = settled(tetiana, "return-pending")
        words_t = kw.words(tetiana)
        log.write(f"\nТетяна's app sent {kw.posts(tetiana.calls())}; it says `{words_t[:600]}`")
        marko.calls()
        kw.opened(marko, SECOND_DOOR)
        done_m = settled(marko, "sale-pending")
        words_m = kw.words(marko)
        log.write(f"\nМарко's app sent {kw.posts(marko.calls())}; it says `{words_m[:600]}`")
        after = ledger(server, "The ledger after both")
        log.check(active.status_code == 200 and done_t and "Повернення записано один раз" in words_t
                  and done_m and "Продаж записано один раз" in words_m and after == {"sales": 2, "refunds": 1},
                  f"SECOND trades again; opened there, each app sends its own once by itself: «Повернення записано "
                  f"один раз», «Продаж записано один раз»; {after}; neither phone keeps anything")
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

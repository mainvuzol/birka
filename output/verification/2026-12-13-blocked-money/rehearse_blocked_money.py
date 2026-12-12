"""A blocked store, an expense and a buyer's payment kept there: the money the
blocked store's runs of 2026-12-12 left (a sale, a return, an order's step, a
delivery and a correction were held; nothing of the drawer's money or a
debt), on one server at main's code.

The server runbook says a blocked store holds a phone's kept operation there
until it trades again (owner, 2026-10-08). The drawer asks whether the store
trades before anything else of a movement (`cash/service.py`); a payment
names the store taking the money and is refused there by name, before any
answer is replayed (`credit/service.py`, owner decisions 2026-10-01). So an
expense and a payment should be held the same way:

1. Through the API: Ліна, a manager of SECOND, takes two Марсель 48 into
   SECOND's own warehouse and sells one on credit to Олена Винна, 2 600, 600
   paid now (a payment of its own): she owes 2 000. Зоряна, a seller of
   SECOND alone, makes SECOND's first count, 500, on her page.
2. With no network: Тетяна, a seller of SECOND, gives out 150 for «Витрати»
   from SECOND's drawer; Зоряна takes 300 from Олена at the till's «Внесок»,
   in cash. Both kept.
   The owner blocks SECOND (with a reason).
3. Back on the network, each page sends its own: refused and kept? Opened
   again: the block's plate, the operation still kept?
4. The owner lets SECOND trade again. Each app opened in SECOND sends its own
   once: one expense of 150; Олена owes 1 700.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_blocked_money.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import uuid
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The blocked store's two counts of the same night, and through it the
# blocked store's runs of 2026-12-12 and the 2026-12-07 and 2026-12-05
# kept-work scripts: the project, install, people, phones, the block, the
# first count, the till's «Внесок».
bc = _load("blocked_counts", HERE.parent / "2026-12-13-blocked-counts/rehearse_blocked_counts.py")
bsm, bsp, bs, kr, kw, pages = bc.bsm, bc.bsp, bc.bs, bc.kr, bc.kw, bc.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, ZORIANA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.ZORIANA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-blocked-money-1212g"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = WORK
set_state, reopened, tabs, BLOCKED_WORDS = bsp.set_state, bsp.reopened, bsp.tabs, bsp.BLOCKED_WORDS
BUYER, BUYER_PHONE, NOTE = "Олена Винна", "0671110007", "Пакети для магазину"

# An expense and a debt's payment as kinds of the 2026-12-07 script (the
# correction and expense pair of 2026-12-12; App.tsx's kept payment).
kr.HEADINGS["movement"] = "Видачу ще не підтверджено"
kr.CHECKS["movement"] = "Перевірити видачу"
kr.JOURNALS["movement"] = "cash-pending"
kr.PATHS["movement"] = "POST /api/v1/cash/movements"
kr.HEADINGS["credit"] = "Внесок ще не підтверджено"
kr.CHECKS["credit"] = "Перевірити результат внеску"
kr.JOURNALS["credit"] = "credit-pending"
kr.PATHS["credit"] = "POST /api/v1/credits/"


def is_movement(call: str) -> bool:
    return call.startswith("POST /api/v1/cash/movements")


def is_payment(call: str) -> bool:
    return call.startswith("POST /api/v1/credits/") and "/payments" in call


def expense(hand: Hand, amount: str, note: str) -> None:
    """«Каса» › «Видати з каси», «Витрати», the sum on the keys, «На що»,
    «Видати …» pressed with no network (the 2026-12-12 expense's steps)."""
    hand.tap(role("navigation", "Розділи"), role("button", "Каса"))
    hand.tap(role("button", "Видати з каси"))
    out = kw.sheet(hand, "Видати з каси")
    kw.pause()
    hand.tap(out, role("group", "Кому чи на що"), role("button", "Витрати"))
    for key in amount:
        hand.tap(out, css(".keypad"), role("button", key))
    hand.type_in(note, out, label(starts("На що")))
    hand.offline(on=True)
    hand.tap(out, role("button", starts(f"Видати {amount}")))


def money(server: Server, second: str, title: str) -> tuple[int, int]:
    """SECOND's movements of the drawer, and the debts' payments, as the
    database has them."""
    row = server.psql(f"SELECT (SELECT count(*) FROM cash_movement WHERE store_id = '{second}') || ' ' || "
                      "(SELECT count(*) FROM credit_entry WHERE kind = 'PAYMENT');", title=title).split()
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
    log.write(f"# Rehearsal: a blocked store, an expense and a buyer's payment kept there\n\nOne server at main, "
              f"`{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on "
              f"127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of the compose "
              f"network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on "
              f"127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, opened "
              "without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's debt; its first count -----------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; Олена's debt at SECOND; SECOND's first count")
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
        variant, size = goods.size("Марсель чорний", "48")
        credit = lina_api.ok("POST", "/api/v1/sales", {
            "store_id": goods.second, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": goods.child,
                       "quantity": 1, "unit_price": "2600.00"}], "payment_method": "CASH",
            "credit": {"customer_name": BUYER, "customer_phone": BUYER_PHONE, "paid_now": "600.00"}},
            key=True, expect=201)["credit"]["credit_id"]

        def owed() -> Decimal:
            return Decimal(lina_api.get(f"/api/v1/credits/{credit}")["owed"])

        log.write("\nUsed through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 "
                  f"into «Власний склад другого магазину» and sells one on credit to {BUYER}, 2 600, 600 paid now.")
        log.check(owed() == 2000, f"{BUYER} owes SECOND {owed()}")

        phones = Phones(log)
        # The expense is a seller's: a manager's sections have «Гроші», not
        # «Каса» (the first run gave it to Ліна; first-run.md).
        for key, tg, name in (("zoriana", ZORIANA_TG, "Зоряна"), ("tetiana", kr.TETIANA_TG, "Тетяна")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        zoriana, tetiana = hands["zoriana"], hands["tetiana"]
        kw.opened(zoriana)
        kw.opened(tetiana)
        first = bc.count_drawer(zoriana, True, "500")
        # The 600 paid at the sale is a payment of its own (the first run
        # counted none; first-run.md).
        log.check("Перший підрахунок записано" in first
                  and money(server, goods.second, "SECOND's money") == (0, 1),
                  f"{kyiv_now():%H:%M} SECOND's first count: 500, by Зоряна, on her page; no movement; one payment, "
                  "the 600 paid at the sale")

        # --- part 2: kept; SECOND blocked -------------------------------------------
        log.write(f"\n# Part 2. With no network: Тетяна's 150 for «Витрати», Зоряна's 300 from {BUYER}; the owner "
                  "blocks SECOND")
        # Each app opened again after the first count, so that «Каса» reads the
        # drawer as it is now (the expense and close pair's second run).
        kw.opened(tetiana)
        expense(tetiana, "150", NOTE)
        kw.opened(zoriana)
        kw.pay_in(zoriana, BUYER, "300", offline=True)
        log.check(kr.shown_kept(tetiana, "movement") and kr.keeping(tetiana, "movement")
                  and kr.shown_kept(zoriana, "credit") and kr.keeping(zoriana, "credit")
                  and money(server, goods.second, "What the server holds with both kept") == (0, 1),
                  f"{kyiv_now():%H:%M:%S} kept: «{kr.HEADINGS['movement']}» on Тетяна's page, "
                  f"«{kr.HEADINGS['credit']}» on Зоряна's; the server holds neither: "
                  f"{[('Тетяна', kw.keeps(tetiana)), ('Зоряна', kw.keeps(zoriana))]}")
        log.write(f"\nТетяна's page: `{kw.words(tetiana)[:700]}`\n\nЗоряна's page: `{kw.words(zoriana)[:700]}`")
        blocked = set_state(owner, goods.second, "BLOCKED", "Перевірка в магазині у ТЦ")
        state_now = next(s["state"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "SECOND")
        log.write(f"\nThe block's answer: {bs.answer(blocked)}\n\nSECOND, as the server has it: {state_now}")
        log.check(blocked.status_code == 200 and state_now == "BLOCKED", "the owner blocks SECOND, with a reason")

        # --- part 3: back on the network; opened again -------------------------------
        log.write("\n# Part 3. Each page back on the network, then opened again")
        for hand, name, kind, sent_by in ((tetiana, "Тетяна", "movement", is_movement),
                                          (zoriana, "Зоряна", "credit", is_payment)):
            sent, told, kept_now = bsm.back_on(hand, name, sent_by, log)
            log.check(sum(1 for c in sent if sent_by(c)) == 1 and any(c.endswith(" 403") for c in sent if sent_by(c))
                      and money(server, goods.second, f"What the server holds after {name}'s page") == (0, 1),
                      f"{name}'s {kind} sent once and refused (403): nothing recorded; sent {sent}")
            log.check(kr.JOURNALS[kind] in kept_now and any(BLOCKED_WORDS in t for t in told),
                      f"her phone keeps it and says «{BLOCKED_WORDS}»: {told[:4]}")
            again = reopened(hand)
            log.write(f"\n{name}'s app opened again: `{again[:700]}`\n\nIts sections: {tabs(hand)}")
            log.check("Магазин заблоковано власником з" in again and kr.JOURNALS[kind] in kw.keeps(hand),
                      f"{name}'s app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her "
                      f"phone still keeps the {kind}")

        # --- part 4: SECOND trades again -----------------------------------------------
        log.write("\n# Part 4. The owner lets SECOND trade again; each app opened in SECOND")
        active = set_state(owner, goods.second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe answer: {bs.answer(active)}")
        done = {}
        for hand, name, kind, sent_by in ((tetiana, "Тетяна", "movement", is_movement),
                                          (zoriana, "Зоряна", "credit", is_payment)):
            hand.calls()
            kw.opened(hand)
            done[name] = bsm.settled(hand, kr.JOURNALS[kind])
            posted = kw.posts(hand.calls())
            log.write(f"\n{name}'s app sent {posted}; it says `{kw.words(hand)[:500]}`")
            done[name] = done[name] and sum(1 for c in posted if sent_by(c)) <= 1
        made = money(server, goods.second, "SECOND's money after both apps")
        spent = server.psql(f"SELECT string_agg(amount::text, ',') FROM cash_movement WHERE store_id = '{goods.second}';",
                            title="SECOND's movements")
        log.write(f"\nSECOND's movements: {spent}; the payments, the sale's 600 with them: {made[1]}; {BUYER} owes {owed()}")
        log.check(active.status_code == 200 and all(done.values()) and made == (1, 2) and spent == "150.00"
                  and owed() == 1700,
                  "SECOND trades again; opened there, each app sends its own once by itself: the expense of 150 and "
                  f"the payment of 300, each recorded once; {BUYER} owes {owed()}; the phones keep nothing: {done}")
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

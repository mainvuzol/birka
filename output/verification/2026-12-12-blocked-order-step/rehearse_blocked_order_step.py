"""A blocked store, an order's step: Тетяна's «Відправлено» kept at SECOND
while it is blocked, and what Марко, a seller of both stores, finds when he
chooses the blocked store at the app's door. The gaps the blocked store's
run the same evening left (blocked-store-more-rehearsal-2026-12-12-report.md,
«Not rehearsed»), on one server at main's code.

The server runbook says a blocked store holds a phone's kept operation there
until it trades again (owner, 2026-10-08). A sale and a return were
rehearsed that way the same evening. A refusal for a store that does not
trade comes before any lookup (`authz/scope.py`, `STORE_NOT_TRADING`),
saying nothing of what was recorded, so an order's step should be held the
same way:

1. Goods of SECOND's own warehouse, through the API: Ліна, a manager of
   SECOND, takes two Марсель 48 into it and makes an order of one there,
   to be sent by Нова пошта.
2. Тетяна, a seller of SECOND alone, opens the order's card, «Відправити»,
   and presses «Відправлено» with no network: kept. The owner blocks SECOND
   (with a reason).
3. Back on the network: refused and kept? Opened again: her app on the
   block's plate. Марко opens the app: the door, read; he chooses SECOND
   there; what opens is read, not assumed.
4. The owner lets SECOND trade again. Тетяна's app opened in SECOND sends
   her step once.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_blocked_order_step.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The blocked store's two more kinds of the same evening, and through it its
# people, its invoice, the archived store's pages, and the 2026-12-07 and
# 2026-12-05 kept-work scripts: the project, install, people, phones, the
# block, the order's kinds.
bsm = _load("blocked_store_more", HERE.parent / "2026-12-12-blocked-store-more/rehearse_blocked_store_more.py")
bsp, bs, kr, kw, pages = bsm.bsp, bsm.bs, bsm.kr, bsm.kw, bsm.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
assert kr.HEADINGS["dispatch"] == "Операцію «Відправлено» ще не підтверджено" and kr.JOURNALS["dispatch"] == "pending"
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, TETIANA_TG, MARKO_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.TETIANA_TG, kr.MARKO_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-blocked-order-step-1212e"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = WORK
set_state, reopened, tabs, BLOCKED_WORDS = bsp.set_state, bsp.reopened, bsp.tabs, bsp.BLOCKED_WORDS
MAIN_DOOR, SECOND_DOOR = kw.MAIN_DOOR, kw.SECOND_DOOR
MODEL = "Марсель"


def card(hand: Hand, knot: str, model: str) -> None:
    """«Замовлення», the place on the string, the order's row: its card. A
    row tapped within 0.7 s of its list drawn is let go, so it is tapped
    again until the card's heading shows (the 2026-12-11 order steps')."""
    hand.tap(role("navigation", "Розділи"), role("button", "Замовлення"))
    hand.tap(role("group", "Замовлення"), role("button", starts(knot)))
    time.sleep(1.5)
    for _ in range(3):
        hand.tap(css(".order-row"), ["filter", {"hasText": model}], ["first"])
        if hand.see(role("heading", starts(model)), timeout=6000):
            return
    raise RuntimeError(f"{hand.phone}: the card of {model} did not open")


def dispatch(hand: Hand, model: str) -> None:
    """«Відправити» on the card; «Відправлено» pressed with no network."""
    card(hand, "До відправлення", model)
    hand.tap(role("button", "Відправити"))
    sending = kw.sheet(hand, "Відправити")
    hand.offline(on=True)
    hand.tap(sending, role("button", "Відправлено"))


def is_dispatch(call: str) -> bool:
    return call.startswith("POST /api/v1/orders/") and "/dispatch" in call


def status(server: Server, order: str, title: str) -> str:
    return server.psql(f"SELECT status FROM customer_order WHERE id = '{order}';", title=title).strip()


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
    log.write(f"# Rehearsal: a blocked store, an order's step kept there, and the blocked store chosen at the door\n\n"
              f"One server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way "
              "out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, "
              f"on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, "
              "opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's own goods; Ліна's order -------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; goods in SECOND's own warehouse; Ліна's order of a "
                  "Марсель 48 there")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        # SECOND's own warehouse takes goods only from someone of SECOND
        # directly (blocked-store-more's first run): Ліна, a manager of SECOND.
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {bsp.LINA_TG} --store SECOND --role MANAGER "
                  "--name \"Ліна\"", title="Install step 7 again: Ліна, a manager of SECOND")
        lina = Phone(bsp.LINA_TG, "Ліна")
        goods.receive("Марсель чорний", "48", 2, store=goods.second, at=goods.child, by=lina)
        variant, size = goods.size("Марсель чорний", "48")
        order = lina.ok("POST", "/api/v1/orders", {
            "store_id": goods.second, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": goods.child,
                       "quantity": 1, "unit_price": "2400.00"}],
            "destination": "UKRAINE", "carrier": "NOVA_POSHTA"}, key=True, expect=201)["id"]
        before = status(server, order, "The order, as made")
        log.write("\nUsed through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 "
                  "into «Власний склад другого магазину» and makes an order of one there.")
        log.check(before == "READY_TO_DISPATCH", f"Ліна's order at SECOND waits to be sent: {before}")

        # --- part 2: kept; SECOND blocked -------------------------------------------
        log.write("\n# Part 2. With no network: Тетяна's «Відправлено»; the owner blocks SECOND")
        phones = Phones(log)
        for key, tg, name in (("tetiana", TETIANA_TG, "Тетяна"), ("marko", MARKO_TG, "Марко")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        tetiana, marko = hands["tetiana"], hands["marko"]
        kw.opened(tetiana)
        dispatch(tetiana, MODEL)
        log.check(kr.shown_kept(tetiana, "dispatch") and kr.keeping(tetiana, "dispatch")
                  and status(server, order, "The order with the step kept") == before,
                  f"{kyiv_now():%H:%M:%S} kept: «{kr.HEADINGS['dispatch']}» on Тетяна's page; the server holds the "
                  f"order unsent: {kw.keeps(tetiana)}")
        log.write(f"\nТетяна's page: `{kw.words(tetiana)[:700]}`")
        blocked = set_state(owner, goods.second, "BLOCKED", "Перевірка в магазині у ТЦ")
        state_now = next(s["state"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "SECOND")
        log.write(f"\nThe block's answer: {bs.answer(blocked)}\n\nSECOND, as the server has it: {state_now}")
        log.check(blocked.status_code == 200 and state_now == "BLOCKED", "the owner blocks SECOND, with a reason")

        # --- part 3: back on the network; opened again; Марко's door ---------------
        log.write("\n# Part 3. Тетяна's page back on the network, then opened again; Марко chooses SECOND at the "
                  "door")
        sent, told, kept_now = bsm.back_on(tetiana, "Тетяна", is_dispatch, log)
        log.check(sum(1 for c in sent if is_dispatch(c)) == 1 and any(c.endswith(" 403") for c in sent if is_dispatch(c))
                  and status(server, order, "The order after her page") == before,
                  f"her step sent once and refused (403): nothing recorded; sent {sent}")
        log.check("pending" in kept_now and any(BLOCKED_WORDS in t for t in told),
                  f"her phone keeps it and says «{BLOCKED_WORDS}»: {told[:4]}")
        again = reopened(tetiana)
        log.write(f"\nТетяна's app opened again: `{again[:700]}`\n\nIts sections: {tabs(tetiana)}")
        log.check("Магазин заблоковано власником з" in again and "pending" in kw.keeps(tetiana),
                  "Тетяна's app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her phone "
                  "still keeps the step")
        marko.open()
        time.sleep(6)
        door = kw.words(marko)
        marko.tap(role("button", starts(SECOND_DOOR)))
        time.sleep(4)
        chose = kw.words(marko)
        log.write(f"\nМарко's door: `{door[:600]}`\n\nSECOND chosen there: `{chose[:900]}`\n\nIts sections: "
                  f"{tabs(marko)}\n\nHis calls: {kw.posts(marko.calls())}")
        log.check("Заблоковано власником з" in door and "Магазин заблоковано власником з" in chose,
                  "Марко's door names SECOND blocked; chosen there, it opens on the block's plate")

        # --- part 4: SECOND trades again -----------------------------------------------
        log.write("\n# Part 4. The owner lets SECOND trade again; Тетяна's app opened in SECOND")
        active = set_state(owner, goods.second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe answer: {bs.answer(active)}")
        tetiana.calls()
        kw.opened(tetiana)
        done = bsm.settled(tetiana, "pending")
        words = kw.words(tetiana)
        posted = kw.posts(tetiana.calls())
        after = status(server, order, "The order after her app")
        events = server.psql(f"SELECT count(*) FROM order_command WHERE order_id = '{order}' "
                             "AND response_snapshot->>'status' = 'DISPATCHED';",
                             title="The order's commands that sent it").strip()
        log.write(f"\nТетяна's app sent {posted}; it says `{words[:600]}`\n\nThe order: {after}; sent {events} time(s)")
        log.check(active.status_code == 200 and done and after == "DISPATCHED" and events == "1",
                  f"SECOND trades again; opened there, her app sends the step once by itself: the order «Відправлено», "
                  f"once; her phone keeps nothing")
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

"""An order's «Відправлено» kept on a seller's phone: does it hold the till
and the drawer on the page while it waits, and let them go once sent? The
item a run of 2026-12-07 left (kept-work-rest-rehearsal-2026-12-07-report.md,
«Not rehearsed»: whether a kept order step holds the till on the page; read
in the code only), on one server at main's code.

What the code says (`frontend/src/App.tsx`): every kept journal but a stock
correction's and a store state's holds the other screens; an order step
kept in `birka:pending:<organization>:<user>:<store>` is one of them, so
«Сьогодні», «Продаж» and «Замовлення» (`blocked`) and «Каса»
(`otherThanCash`) are held until it is settled; «Гроші» only while a first
send is in flight. A kept step goes by itself once the network is back
(the kept-work rehearsals of 2026-12-05 and 2026-12-07):

1. Through the API, the owner makes an order at MAIN of «Лоран бежевий» M
   from «Спільний склад», to be sent by Nova Poshta.
2. Ніна, a seller of MAIN, opens the order's card, «Відправити», and
   presses «Відправлено» with no network: kept. Her sections while it
   waits?
3. Her page back on the network: the step sent once; her sections free?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_kept_step_holds_till.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The past day's fix on the page, of the same night, and through it the
# owner's fix after the close and the runs before.
pd = _load("past_day_fix_pages", HERE.parent / "2026-12-13-past-day-fix-pages/rehearse_past_day_fix_pages.py")
ce, bc, kr, kw, pages = pd.ce, pd.bc, pd.kr, pd.kw, pd.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, NINA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.NINA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-step-holds-till-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ce.bs.asp.ksc.WORK = ce.bs.WORK = ce.bsp.WORK = ce.bsm.WORK = WORK
bc.bos.WORK = bc.WORK = ce.be.WORK = ce.el.WORK = ce.ec.WORK = ce.ew.WORK = ce.WORK = pd.WORK = WORK
plain = pd.plain
MODEL = "Лоран бежевий"
assert kr.JOURNALS["dispatch"] == "pending"


def tabs(hand: Hand) -> list[str]:
    """«Розділи»'s tabs, each with «(недоступно)» when it is disabled (the
    kept expense's run, 2026-12-12)."""
    return hand.phones.do("eval", phone=hand.phone, js=(
        "[...document.querySelectorAll('nav[aria-label=\"Розділи\"] button')]"
        ".map(b => b.textContent.trim() + (b.disabled ? ' (недоступно)' : ''))"))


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
    log.write(f"# Rehearsal: an order's «Відправлено» kept on a seller's phone: the till and the drawer while it "
              f"waits\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out "
              f"of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on "
              f"127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, opened "
              "without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; the order ---------------------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; the owner's order at MAIN")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive(MODEL, "M", 1)
        variant, size = goods.size(MODEL, "M")
        order = owner.ok("POST", "/api/v1/orders", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "1800.00"}],
            "destination": "UKRAINE", "carrier": "NOVA_POSHTA"}, key=True, expect=201)["id"]

        def status(title: str) -> str:
            return server.psql(f"SELECT status FROM customer_order WHERE id = '{order}';", title=title).strip()

        made = status("The order, as made")
        log.check(made == "READY_TO_DISPATCH", f"the order at MAIN waits to be sent: {made}")

        # --- part 2: kept; her sections -------------------------------------------------------------
        log.write("\n# Part 2. Ніна: the order's card, «Відправити», «Відправлено» with no network")
        phones = Phones(log)
        phones.do("new", phone="nina", tg=NINA_TG, name="Ніна", version=None)
        nina = hands["nina"] = Hand(phones, "nina")
        kw.opened(nina)
        free = tabs(nina)
        card(nina, "До відправлення", "Лоран")
        nina.tap(role("button", "Відправити"))
        sending = kw.sheet(nina, "Відправити")
        nina.offline(on=True)
        nina.tap(sending, role("button", "Відправлено"))
        shown = kr.shown_kept(nina, "dispatch")
        time.sleep(2)
        held = tabs(nina)
        page = plain(kw.words(nina))
        waits = status("The order while her step waits")
        log.write(f"\nНіна's sections before: {free}\n\nWhile it waits: {held}\n\nHer page: `{page[:700]}`\n\n"
                  f"The order on the server: {waits}")
        log.check(shown and kr.keeping(nina, "dispatch") and waits == "READY_TO_DISPATCH",
                  "kept, never sent: «Операцію «Відправлено» ще не підтверджено» on her page; the order unsent")
        log.check(free == ["Продаж", "Замовлення", "Каса", "Ще"]
                  and held == ["Продаж (недоступно)", "Замовлення (недоступно)", "Каса (недоступно)", "Ще"],
                  f"while it waits, «Продаж», «Замовлення» and «Каса» are unavailable on her phone, as the code reads: "
                  f"{held}")

        # --- part 3: back on the network -------------------------------------------------------------
        log.write("\n# Part 3. Ніна's page back on the network")
        sent, told, kept_now = kr.back_on(nina, "Ніна", "dispatch", log)
        time.sleep(2)
        after = tabs(nina)
        done = status("The order after her page")
        log.write(f"\nНіна's sections after: {after}")
        log.check(sum(1 for c in sent if "/dispatch" in c and c.endswith(" 200")) == 1 and done == "DISPATCHED"
                  and "pending" not in " ".join(kept_now),
                  f"the step sent once by itself, the order «Відправлено» ({done}); her phone keeps nothing of it: "
                  f"{sent}")
        log.check(after == ["Продаж", "Замовлення", "Каса", "Ще"], f"her sections free again: {after}")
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

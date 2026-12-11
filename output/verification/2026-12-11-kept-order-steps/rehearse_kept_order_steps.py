"""Two order steps the run of 2026-12-10 left (kept-stale-cancel-rehearsal-
2026-12-10-report.md, «Not rehearsed»), as a pair, kept on phones across
going back whole on the same server, at main's code:

A. **«Прибув на пошту».** Order B of MAIN, sent before the night. Ніна
   presses «Прибув на пошту» on its card with no network: kept. Back on the
   network after going back, it should be sent once and recorded.
B. **«Клієнт забрав».** Order C of MAIN, sent and arrived before the night.
   Оксана presses «Клієнт забрав», «Накладений платіж» with no network:
   kept. Back on the network, it should be sent once and recorded, with its
   sale.

«Повернено на склад» is left for a pair of its own.

The server is installed at main, used through the API (the 2026-12-07
script's goods and people; orders B and C made and moved on by the owner),
takes a night, and goes back whole to it by the server runbook's block as
printed. Nothing changed since the night but the two kept steps, so nothing
is listed at its `# here` lines.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. Another
rehearsal runs in `birka-edge-check` (58080/58443, phones on 58991): this
one stays out of its project, ports, volumes and images. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_kept_order_steps.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The 2026-12-10 kept-work pair, and through it the 2026-12-07 kept-work
# script: its project (`birka-kept-check`), ports and phones' port.
ksc = _load("kept_stale_cancel", HERE.parent / "2026-12-10-kept-stale-cancel/rehearse_kept_stale_cancel.py")
kr = ksc.kr
kw, pages = kr.kw, kr.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, collect, nights = kr.Log, kr.Server, kr.Phone, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, NINA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG, kr.NINA_TG
Phones, Hand, role, label, text, css, starts = kr.Phones, kr.Hand, kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, state, running = kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-order-steps-1211"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = WORK
NIGHT = ksc.NIGHT

# The two steps as kinds of the 2026-12-07 script: an order's steps are kept
# in its `pending` journal and sent to `/api/v1/orders/{id}/{step}`.
for kind, step in (("arrive", "Прибув на пошту"), ("collect", "Клієнт забрав")):
    kr.HEADINGS[kind] = f"Операцію «{step}» ще не підтверджено"
    kr.CHECKS[kind] = "Перевірити результат замовлення"
    kr.JOURNALS[kind] = "pending"
    kr.PATHS[kind] = "POST /api/v1/orders/"


def card(hand: Hand, knot: str, model: str) -> None:
    """«Замовлення», the place on the string, the order's row: its card. A
    row tapped within 0.7 s of its list drawn is let go, so it is tapped
    again until the card's heading shows."""
    hand.tap(role("navigation", "Розділи"), role("button", "Замовлення"))
    hand.tap(role("group", "Замовлення"), role("button", starts(knot)))
    time.sleep(1.5)
    for _ in range(3):
        hand.tap(css(".order-row"), ["filter", {"hasText": model}], ["first"])
        if hand.see(role("heading", starts(model)), timeout=6000):
            return
    raise RuntimeError(f"{hand.phone}: the card of {model} did not open")


def arrive(hand: Hand, model: str) -> None:
    """«Прибув на пошту» on the card, with no network."""
    card(hand, "Відправлено", model)
    hand.see(role("button", "Прибув на пошту"))
    hand.offline(on=True)
    hand.tap(role("button", "Прибув на пошту"))


def collected(hand: Hand, model: str, way: str) -> None:
    """«Клієнт забрав» on the card, its way pressed with no network."""
    card(hand, "Прибув на пошту", model)
    hand.tap(role("button", "Клієнт забрав"))
    ways = kw.sheet(hand, "Клієнт забрав — як оплачено?")
    hand.offline(on=True)
    hand.tap(ways, role("button", way))


def main() -> int:
    kr.guard()
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected_dir = owner_pc / "birka-backups"
    collected_dir.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(kr.OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: «Прибув на пошту» and «Клієнт забрав» kept on phones, across going back whole\n\n"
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
        # --- part 1: installed and used ---------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`, and used; a night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        order_b = goods.order("Марсель чорний", "48", "2300.00")
        order_c = goods.order("Лоран бежевий", "XL", "1900.00")
        for order, steps in ((order_b, ("dispatch",)), (order_c, ("dispatch", "arrive"))):
            for step in steps:
                owner.ok("POST", f"/api/v1/orders/{order}/{step}", {"command_id": str(uuid.uuid4())}, key=True)
        log.write(f"\nUsed through the API: three models; deliveries into «{kr.SHARED}»; two orders of MAIN by «Нова "
                  f"пошта»: B, Марсель 48, {goods.order_status(order_b)}; C, Лоран бежевий XL, "
                  f"{goods.order_status(order_c)}.")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        at_night = state(server, "What the night holds")
        pulled = collect(log, srv, server.infra / "backups", collected_dir, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected_dir) and goods.order_status(order_b) == "DISPATCHED"
                  and goods.order_status(order_c) == "ARRIVED",
                  f"the owner's computer holds {night}: order B sent, order C arrived")

        phones = Phones(log)
        for key, tg, name in (("nina", NINA_TG, "Ніна"), ("oksana", SELLER_TG, "Оксана")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        nina, oksana = hands["nina"], hands["oksana"]

        # --- part 2: kept ---------------------------------------------------------
        log.write("\n# Part 2. Kept on the phones, never sent: Ніна's «Прибув на пошту» of order B; Оксана's "
                  "«Клієнт забрав», «Накладений платіж», of order C")
        arrive(nina, "Марсель")
        collected(oksana, "Лоран бежевий", "Накладений платіж")
        log.check(kr.keeping(nina, "arrive") and kr.shown_kept(nina, "arrive")
                  and kr.keeping(oksana, "collect") and kr.shown_kept(oksana, "collect"),
                  f"{kyiv_now():%H:%M:%S} kept: «Операцію «Прибув на пошту» ще не підтверджено» on Ніна's page, "
                  f"«Операцію «Клієнт забрав» ще не підтверджено» on Оксана's: "
                  f"{[('Ніна', kr.keeps(nina)), ('Оксана', kr.keeps(oksana))]}")
        log.check(state(server, "What the server holds") == at_night and goods.order_status(order_b) == "DISPATCHED"
                  and goods.order_status(order_c) == "ARRIVED", "the server holds neither: as the night left it")

        # --- part 3: going back whole --------------------------------------------
        log.write(f"\n# Part 3. Going back whole on the same server to the night {night}, at main's code, the block "
                  "as printed")
        shutil.copy(ksc.open_night(log, owner_pc, collected_dir, night), server.infra / "backups/birka.dump")
        server.sh(ksc.going_back_whole(srv, new), title="Going back whole, the block (nothing to list at its `# here` "
                                                        "lines)", timeout=2400, tail=12)
        log.check(running(server)[0] == new and state(server, "What the server holds restored") == at_night,
                  f"the API runs `{new}`; the night's state")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- case A: «Прибув на пошту» --------------------------------------------
        log.write("\n# Case A. Ніна's page back on the network")
        sent, told, kept_now = kr.back_on(nina, "Ніна", "arrive", log)
        after_a = state(server, "What the server holds after Ніна's page")
        log.check(goods.order_status(order_b) == "ARRIVED" and not kept_now
                  and sum(1 for c in sent if c.startswith("POST") and "/arrive" in c) == 1 and after_a == at_night,
                  f"her «Прибув на пошту» sent once and recorded: order B {goods.order_status(order_b)}; her phone "
                  "keeps nothing; no order, sale or close added or lost")

        # --- case B: «Клієнт забрав» ----------------------------------------------
        log.write("\n# Case B. Оксана's page back on the network")
        sent, told, kept_now = kr.back_on(oksana, "Оксана", "collect", log)
        after_b = state(server, "What the server holds after Оксана's page")
        paid = server.psql("SELECT payment_method, total FROM sale ORDER BY sold_at DESC LIMIT 1;",
                           title="The newest sale on the server: order C's")
        log.write(f"\nThe newest sale: `{paid}`")
        log.check(goods.order_status(order_c) == "COLLECTED" and not kept_now
                  and sum(1 for c in sent if c.startswith("POST") and "/collect" in c) == 1
                  and after_b == kr.more(at_night, sales=1) and paid == "CARRIER_COD|1900.00",
                  f"her «Клієнт забрав» sent once and recorded: order C {goods.order_status(order_c)}, its sale once, "
                  "1 900 by «Накладений платіж»; "
                  "her phone keeps nothing")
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

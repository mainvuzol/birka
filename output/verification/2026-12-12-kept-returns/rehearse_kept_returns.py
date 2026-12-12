"""«Повернено на склад» kept on phones across going back whole: the step the
run of 2026-12-11 left for a pair of its own (kept-order-steps-rehearsal-
2026-12-11-report.md, «Not rehearsed»), on the same server at main's code:

A. **An order on its way.** Order B of MAIN, sent before the night. Ніна
   opens «Товар повернувся на склад» on its card, writes why, ticks that the
   goods are in hand and presses «Прийняти повернення» with no network:
   kept. Back on the network after going back, it should be sent once and
   recorded, the coat back on its warehouse and her reason with it.
B. **An order at the post office.** Order C of MAIN, sent and arrived before
   the night. Оксана does the same with a reason of her own: kept, then sent
   once and recorded, the coat back, her reason with it.

The server is installed at main, used through the API (the 2026-12-07
script's goods and people; orders B and C made and moved on by the owner),
takes a night, and goes back whole to it by the server runbook's block as
printed. Nothing changed since the night but the two kept steps, so nothing
is listed at its `# here` lines.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_kept_returns.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The 2026-12-11 order-steps pair, and through it the 2026-12-10 and
# 2026-12-07 kept-work scripts: the project (`birka-kept-check`), ports,
# phones' port, and an order's card.
kos = _load("kept_order_steps", HERE.parent / "2026-12-11-kept-order-steps/rehearse_kept_order_steps.py")
ksc, kr = kos.ksc, kos.kr
kw, pages = kr.kw, kr.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, collect, nights = kr.Log, kr.Server, kr.Phone, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, NINA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG, kr.NINA_TG
Phones, Hand, role, label, starts = kr.Phones, kr.Hand, kr.role, kr.label, kr.starts
kyiv_now, state, running = kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-returns-1212"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = WORK
NIGHT = ksc.NIGHT
card = kos.card
WHY_B = "Клієнт відмовився на пошті: не підійшов розмір"
WHY_C = "Не забрали з відділення за сім днів"

# The return as a kind of the 2026-12-07 script: kept in the order's
# `pending` journal, sent to `/api/v1/orders/{id}/return`.
kr.HEADINGS["return"] = "Операцію «Прийняти повернення» ще не підтверджено"
kr.CHECKS["return"] = "Перевірити результат замовлення"
kr.JOURNALS["return"] = "pending"
kr.PATHS["return"] = "POST /api/v1/orders/"


def returned(hand: Hand, knot: str, model: str, why: str) -> None:
    """«Товар повернувся на склад» on the card: the reason, the tick, and
    «Прийняти повернення» pressed with no network."""
    card(hand, knot, model)
    hand.tap(role("button", starts("Товар повернувся на склад")))
    hand.see(role("heading", "Товар повернувся на склад"))
    # Its label holds the hint under it, «Без імен і телефонів покупців.»:
    # matched by its start.
    hand.type_in(why, label(starts("Причина повернення")))
    # A tick within 0.7 s of the screen shown is taken as carried from the
    # row's tap, and let go.
    time.sleep(1.0)
    hand.tick(label("Усі товари фізично отримані на складах відправлення"))
    hand.offline(on=True)
    hand.tap(role("button", "Прийняти повернення"))


def reason_of(server: Server, order: str) -> str:
    return server.psql(f"SELECT after->>'reason' FROM audit_log WHERE action = 'order.return' "
                       f"AND entity_id = '{order}';", title="The return's reason, as the server keeps it")


def main() -> int:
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
    log.write(f"# Rehearsal: «Прийняти повернення» kept on phones, across going back whole\n\n"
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
        held = {"b": goods.held("Марсель чорний", "48"), "c": goods.held("Лоран бежевий", "XL")}
        pulled = collect(log, srv, server.infra / "backups", collected_dir, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected_dir) and goods.order_status(order_b) == "DISPATCHED"
                  and goods.order_status(order_c) == "ARRIVED",
                  f"the owner's computer holds {night}: order B sent, order C arrived; in «{kr.SHARED}» Марсель 48 "
                  f"{held['b']}, Лоран бежевий XL {held['c']}")

        phones = Phones(log)
        for key, tg, name in (("nina", NINA_TG, "Ніна"), ("oksana", SELLER_TG, "Оксана")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        nina, oksana = hands["nina"], hands["oksana"]

        # --- part 2: kept ---------------------------------------------------------
        log.write("\n# Part 2. Kept on the phones, never sent: Ніна's return of order B, on its way; Оксана's of "
                  "order C, at the post office")
        returned(nina, "Відправлено", "Марсель", WHY_B)
        returned(oksana, "Прибув на пошту", "Лоран бежевий", WHY_C)
        log.check(kr.keeping(nina, "return") and kr.shown_kept(nina, "return")
                  and kr.keeping(oksana, "return") and kr.shown_kept(oksana, "return"),
                  f"{kyiv_now():%H:%M:%S} kept: «Операцію «Прийняти повернення» ще не підтверджено» on both pages: "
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

        # --- case A: on its way ---------------------------------------------------
        log.write("\n# Case A. Ніна's page back on the network")
        sent, told, kept_now = kr.back_on(nina, "Ніна", "return", log)
        after_a = state(server, "What the server holds after Ніна's page")
        why_a, back_b = reason_of(server, order_b), goods.held("Марсель чорний", "48")
        log.write(f"\nThe reason kept: «{why_a}»; Марсель 48 in «{kr.SHARED}»: {back_b}")
        log.check(goods.order_status(order_b) == "RETURNED" and not kept_now
                  and sum(1 for c in sent if c.startswith("POST") and "/return" in c) == 1 and after_a == at_night
                  and why_a == WHY_B and back_b == held["b"] + 1,
                  f"her return sent once and recorded: order B {goods.order_status(order_b)}; Марсель 48 back in "
                  f"«{kr.SHARED}» ({held['b']} → {back_b}); her reason kept as she wrote it; her phone keeps nothing; "
                  "no order, sale or close added or lost")

        # --- case B: at the post office -------------------------------------------
        log.write("\n# Case B. Оксана's page back on the network")
        sent, told, kept_now = kr.back_on(oksana, "Оксана", "return", log)
        after_b = state(server, "What the server holds after Оксана's page")
        why_b, back_c = reason_of(server, order_c), goods.held("Лоран бежевий", "XL")
        log.write(f"\nThe reason kept: «{why_b}»; Лоран бежевий XL in «{kr.SHARED}»: {back_c}")
        log.check(goods.order_status(order_c) == "RETURNED" and not kept_now
                  and sum(1 for c in sent if c.startswith("POST") and "/return" in c) == 1 and after_b == at_night
                  and why_b == WHY_C and back_c == held["c"] + 1,
                  f"her return sent once and recorded: order C {goods.order_status(order_c)}; Лоран бежевий XL back "
                  f"in «{kr.SHARED}» ({held['c']} → {back_c}); her reason kept as she wrote it; her phone keeps "
                  "nothing; no order, sale or close added or lost")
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

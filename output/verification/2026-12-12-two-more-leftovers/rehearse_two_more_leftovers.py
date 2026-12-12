"""Two more leftovers, kept on phones across going back whole: a return of an
order whose goods came from two warehouses (kept-returns-rehearsal-
2026-12-12-report.md, «Not rehearsed»), and an invoice with a part paid at
once on a supplier made since the night (two-leftovers-rehearsal-2026-12-12-
report.md, «Not rehearsed»), on one server at main's code.

Before the night: Ліна, a manager of SECOND, takes two Марсель 50 into
SECOND's own warehouse and makes order E of SECOND by Нова пошта: a Марсель
48 from «Спільний склад» and a Марсель 50 from SECOND's own. She sends it.
The owner adds «Зоря» to MAIN. After the night the owner adds «Фортуна».

R. **The return of order E.** Тетяна, a seller of SECOND, opens «Товар
   повернувся на склад» on its card, writes why, ticks that the goods are
   in hand and presses «Прийняти повернення» with no network. Back on the
   network after going back, it should be sent once and recorded, each coat
   back in the warehouse it was sent from.
P. **An invoice on «Фортуна», 4 000 with 1 000 paid at once.** Лариса, a
   manager of MAIN, with no network. Going back whole loses the supplier. An
   invoice on a supplier made since was let go that afternoon with the
   generic words alone (kept-invoices, 2026-12-12; owner pack № 93), its
   refusal coming after its command's lookup. What its words say of the
   1 000 paid is read, not assumed.

An order's kept steps are sent again by the page itself; a supplier's kept
operations are checked by their button alone (G11).

The server is installed at main, used through the API (the 2026-12-07
script's goods and people), takes a night, and goes back whole to it by the
server runbook's block as printed. Nothing typed since the night is listed
at its `# here` lines: the lost supplier is the case.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_two_more_leftovers.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The two leftovers of the same evening, and through it the invoices' pair,
# the correction and expense pair, the 2026-12-12 collect pair and the
# 2026-12-10, 2026-12-07 and 2026-12-05 kept-work scripts: the project,
# ports, phones, the night, going back, the invoice as a kind, the invoice
# with a part paid. An order's card and its return are the 2026-12-11 and
# 2026-12-12 returns' steps, copied here so one chain of scripts is loaded.
tl = _load("two_leftovers", HERE.parent / "2026-12-12-two-leftovers/rehearse_two_leftovers.py")
ki, kce, kcp, ksc, kr, kw, pages = tl.ki, tl.kce, tl.kcp, tl.ksc, tl.kr, tl.kw, tl.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
assert kr.HEADINGS["invoice"] == "Накладну ще не підтверджено" and "invoice" in kr.BUTTON_ALONE
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, LARYSA_TG, TETIANA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.LARYSA_TG, kr.TETIANA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, state, running = kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-two-more-leftovers-1212e"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = kcp.WORK = kce.WORK = ki.WORK = tl.WORK = WORK
NIGHT = ksc.NIGHT
SHARED, CHILD = "Спільний склад", tl.CHILD
HELD, SINCE = "Зоря", "Фортуна"
WHY = "Клієнт відмовився на пошті: обидва не підійшли"

# The return as a kind of the 2026-12-07 script: kept in the order's
# `pending` journal, sent to `/api/v1/orders/{id}/return` (kept-returns).
kr.HEADINGS["return"] = "Операцію «Прийняти повернення» ще не підтверджено"
kr.CHECKS["return"] = "Перевірити результат замовлення"
kr.JOURNALS["return"] = "pending"
kr.PATHS["return"] = "POST /api/v1/orders/"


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


def returned(hand: Hand, knot: str, model: str, why: str) -> None:
    """«Товар повернувся на склад» on the card: the reason, the tick, and
    «Прийняти повернення» pressed with no network (kept-returns')."""
    card(hand, knot, model)
    hand.tap(role("button", starts("Товар повернувся на склад")))
    hand.see(role("heading", "Товар повернувся на склад"))
    hand.type_in(why, label(starts("Причина повернення")))
    # A tick within 0.7 s of the screen shown is taken as carried from the
    # row's tap, and let go.
    time.sleep(1.0)
    hand.tick(label("Усі товари фізично отримані на складах відправлення"))
    hand.offline(on=True)
    hand.tap(role("button", "Прийняти повернення"))


def on_hand(server: Server, location: str, size: str, title: str) -> int:
    return int(server.psql(f"SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = '{location}' "
                           f"AND size_id = '{size}';", title=title).strip())


def status(server: Server, order: str) -> str:
    """The order's status from the database: the owner may not read an order
    with a line from SECOND's own warehouse (403 `PRIVATE_WAREHOUSE`; the
    first run asked her, first-run.md)."""
    return server.psql(f"SELECT status FROM customer_order WHERE id = '{order}';",
                       title="Order E's status").strip()


def reason_of(server: Server, order: str) -> str:
    return server.psql(f"SELECT after->>'reason' FROM audit_log WHERE action = 'order.return' "
                       f"AND entity_id = '{order}';", title="The return's reason, as the server keeps it").strip()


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
    log.write(f"# Rehearsal: two more leftovers kept across going back whole — an order's return from two "
              f"warehouses, and an invoice with a part paid at once on a supplier made since\n\nOne server at main, "
              f"`{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on "
              f"127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of the compose "
              f"network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on "
              f"127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, "
              "opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed and used; order E sent; «Зоря»; a night -------------
        log.write(f"\n# Part 1. Installed at main, `{new}`, and used; order E of SECOND from two warehouses, sent; "
                  f"«{HELD}»; a night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        # SECOND's own warehouse takes goods only from someone of SECOND
        # directly (blocked-store-more's first run): Ліна, a manager of SECOND.
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {tl.LINA_TG} --store SECOND --role MANAGER "
                  "--name \"Ліна\"", title="Install step 7 again: Ліна, a manager of SECOND")
        lina = Phone(tl.LINA_TG, "Ліна")
        goods.receive("Марсель чорний", "50", 2, store=goods.second, at=goods.child, by=lina)
        variant, s48 = goods.size("Марсель чорний", "48")
        _, s50 = goods.size("Марсель чорний", "50")
        order = lina.ok("POST", "/api/v1/orders", {
            "store_id": goods.second, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": variant, "size_id": s48, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "2400.00"},
                      {"product_variant_id": variant, "size_id": s50, "source_location_id": goods.child,
                       "quantity": 1, "unit_price": "2500.00"}],
            "destination": "UKRAINE", "carrier": "NOVA_POSHTA"}, key=True, expect=201)["id"]
        lina.ok("POST", f"/api/v1/orders/{order}/dispatch", {"command_id": str(uuid.uuid4())}, key=True)
        goods.supplier(HELD, "0671234569")
        log.write(f"\nUsed through the API: three models; deliveries into «{SHARED}»; Ліна takes two Марсель 50 into "
                  f"«{CHILD}», makes order E of SECOND, a Марсель 48 from «{SHARED}» and a Марсель 50 from "
                  f"«{CHILD}», and sends it; the owner adds «{HELD}» to MAIN.")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        at_night = state(server, "What the night holds")
        held = {"48": on_hand(server, goods.shared, s48, f"Марсель 48 in «{SHARED}» at night"),
                "50": on_hand(server, goods.child, s50, f"Марсель 50 in «{CHILD}» at night")}
        sent_status = status(server, order)
        pulled = collect(log, srv, server.infra / "backups", collected_dir, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected_dir) and sent_status == "DISPATCHED"
                  and tl.invoices(server, "The night's invoices") == [],
                  f"the owner's computer holds {night}: order E sent ({sent_status}); Марсель 48 in «{SHARED}» "
                  f"{held['48']}, Марсель 50 in «{CHILD}» {held['50']}; «{HELD}», no invoice")

        # --- part 2: after the night; kept -------------------------------------------
        log.write(f"\n# Part 2. After the night: the owner adds «{SINCE}»; kept on the phones, never sent: Тетяна's "
                  f"return of order E, Лариса's invoice of 4 000 on «{SINCE}» with 1 000 paid at once")
        goods.supplier(SINCE, "0671234568")
        phones = Phones(log)
        for key, tg, name in (("tetiana", TETIANA_TG, "Тетяна"), ("larysa", LARYSA_TG, "Лариса")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        tetiana, larysa = hands["tetiana"], hands["larysa"]
        returned(tetiana, "Відправлено", "Марсель", WHY)
        tl.invoice_paid(larysa, SINCE, "4000", "1000", "накладна № 12")
        log.check(kr.keeping(tetiana, "return") and kr.shown_kept(tetiana, "return")
                  and kr.keeping(larysa, "invoice") and kr.shown_kept(larysa, "invoice"),
                  f"{kyiv_now():%H:%M:%S} kept: «{kr.HEADINGS['return']}» on Тетяна's page, «Накладну ще не "
                  f"підтверджено» on Лариса's: {[('Тетяна', kr.keeps(tetiana)), ('Лариса', kr.keeps(larysa))]}")
        log.write(f"\nТетяна's page: `{kw.words(tetiana)[:700]}`\n\nЛариса's page: `{kw.words(larysa)[:700]}`")
        log.check(status(server, order) == "DISPATCHED"
                  and tl.invoices(server, "The invoices now") == [],
                  "the server holds neither: order E still sent, no invoice")

        # --- part 3: going back whole --------------------------------------------
        log.write(f"\n# Part 3. Going back whole on the same server to the night {night}, at main's code, the block "
                  "as printed")
        shutil.copy(ksc.open_night(log, owner_pc, collected_dir, night), server.infra / "backups/birka.dump")
        server.sh(ksc.going_back_whole(srv, new), title="Going back whole, the block (nothing listed at its `# here` "
                                                        "lines: the lost supplier is the case)", timeout=2400, tail=12)
        log.check(running(server)[0] == new and state(server, "What the server holds restored") == at_night
                  and status(server, order) == "DISPATCHED"
                  and tl.invoices(server, "Restored: invoices") == [],
                  f"the API runs `{new}`; the night's state: order E sent, no «{SINCE}», no invoice")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- case R: the return from two warehouses ------------------------------------
        log.write("\n# Case R. Тетяна's page back on the network: her return of order E")
        sent, told, kept_now = kr.back_on(tetiana, "Тетяна", "return", log)
        back = {"48": on_hand(server, goods.shared, s48, f"Марсель 48 in «{SHARED}» after"),
                "50": on_hand(server, goods.child, s50, f"Марсель 50 in «{CHILD}» after")}
        why = reason_of(server, order)
        log.write(f"\nТетяна's page: `{kw.words(tetiana)[:700]}`\n\nThe reason kept: «{why}»; Марсель 48 in «{SHARED}» "
                  f"{held['48']} → {back['48']}; Марсель 50 in «{CHILD}» {held['50']} → {back['50']}")
        log.check(status(server, order) == "RETURNED" and not kept_now
                  and sum(1 for c in sent if c.startswith("POST") and "/return" in c) == 1
                  and back == {"48": held["48"] + 1, "50": held["50"] + 1} and why == WHY,
                  f"her return sent once and recorded: order E {status(server, order)}; the 48 back "
                  f"in «{SHARED}», the 50 back in «{CHILD}», each where it was sent from; her reason kept as she "
                  "wrote it; her phone keeps nothing")

        # --- case P: the invoice on a supplier made since ---------------------------------
        log.write(f"\n# Case P. Лариса's page back on the network: her invoice on «{SINCE}», 1 000 paid at once")
        sent, told, kept_now = kr.back_on(larysa, "Лариса", "invoice", log)
        words_p = kw.words(larysa)
        log.write(f"\nЛариса's page: `{words_p[:900]}`")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/supplier-invoices" in c) == 1
                  and tl.invoices(server, "The invoices after Лариса's page") == [],
                  f"her invoice sent once, at her press, and refused: nothing recorded, nor its 1 000; sent {sent}")
        log.check(not kept_now and "Не вдалося виконати операцію. Спробуйте ще раз." in words_p,
                  f"her phone lets it go and keeps nothing, as with nothing paid; it says {told[:3]}; of the 1 000: "
                  f"{'named' if '1 000' in words_p else 'nothing'}")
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

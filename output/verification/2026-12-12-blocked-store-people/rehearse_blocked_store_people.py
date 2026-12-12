"""A blocked store's own people on their phones, and a payment cancelled on a
phone: the pair the run earlier the same day left (blocked-store-rehearsal-
2026-12-12-report.md, «Not rehearsed»), on one server at main's code.

B. **SECOND's own people while it is blocked.** Тетяна, a seller of SECOND
   alone, sells a Марсель 50 from SECOND's own warehouse with no network:
   kept. The owner blocks SECOND. Back on the network, her page should send
   it once and be refused, and keep it: a store blocked holds a phone's kept
   operation there until it trades again (server runbook, «A store blocked,
   or a warehouse closed, while a phone keeps an operation there»; owner,
   2026-10-08). Her app and Ліна's (a manager of SECOND alone) are opened
   again while it is blocked: what each shows is logged. Once the owner lets
   SECOND trade again, Тетяна's app opened again should settle the sale
   once.
X. **Ліна's payment cancelled on Лариса's phone.** Ліна paid 1 000 of
   SECOND's invoice at SECOND before the block. Лариса, a manager of MAIN,
   opens it on her phone through MAIN («Гроші» › «Накладні магазину
   «Магазин на Ринку»» › «Накладні магазинів, що не працюють»), presses Ліна's
   payment in its history, «Скасувати: оплата …», the reason, «Так,
   скасувати». The run earlier the same day cancelled it through the API.

One server at main, used through the API for the goods, the block and its
end (as the phones send them). Compose project `birka-kept-check`, Caddy on
this Mac's loopback (58280/58643), the phones' server on 58992. The phones
are headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with
its own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_blocked_store_people.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
import uuid
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The blocked store's invoice of the same day, and through it the archived
# store's pages and the 2026-12-07 kept-work script: the project, install,
# people, phones, the invoice's plate and its calls.
bs = _load("blocked_store", HERE.parent / "2026-12-12-blocked-store/rehearse_blocked_store.py")
asp, kr, kw, pages = bs.asp, bs.kr, bs.kw, bs.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, LARYSA_TG, TETIANA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.LARYSA_TG, kr.TETIANA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-blocked-store-people-1212c"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = asp.ksc.WORK = bs.WORK = WORK
LINA_TG, SECOND, MAIN, PLATE, MISTAKE = bs.LINA_TG, bs.SECOND, bs.MAIN, bs.PLATE, bs.MISTAKE
answer, pay, body, owed_now = bs.answer, bs.pay, bs.body, bs.owed_now
PAY = role("group", "Продати — як платить покупець")
BLOCKED_WORDS = "Магазин заблоковано власником: операції в ньому зупинено."


def child_sale(hand: Hand, variant: str, size: str, child: str, price: str) -> None:
    """A cash sale at the till, the size taken from the child's warehouse,
    «Готівка» pressed with no network (the 2026-12-04 deeper script's)."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
    hand.tap(css(f'button.size-cell[data-stock="{variant}:{size}"][data-location="{child}"]'))
    hand.settled(role("dialog", "Кошик"))
    hand.type_in(price, role("dialog", "Кошик"), label("Ціна, грн"))
    hand.tap(role("dialog", "Кошик"), role("button", "Готово"))
    hand.offline(on=True)
    hand.tap(PAY, role("button", "Готівка"))


def reopened(hand: Hand) -> str:
    """The app opened again, as from the bot; its words once it has read."""
    hand.open()
    time.sleep(6)
    return kw.words(hand)


def tabs(hand: Hand) -> list[str]:
    return hand.phones.do("eval", phone=hand.phone, js=(
        "[...document.querySelectorAll('nav[aria-label=\"Розділи\"] button')]"
        ".map(b => b.textContent.trim() + (b.disabled ? ' (недоступно)' : ''))"))


def sales(server: Server) -> int:
    return int(server.psql("SELECT count(*) FROM sale;", title="Every sale"))


def set_state(owner: Phone, store: str, state: str, reason: str | None = None):
    return owner.call("POST", f"/api/v1/stores/{store}/state", {
        "command_id": str(uuid.uuid4()), "state": state} | ({"reason": reason} if reason else {}))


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
    log.write(f"# Rehearsal: a blocked store's own people on their phones, and a payment cancelled on a phone\n\n"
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
        # --- part 1: installed; SECOND's goods and invoice, part paid --------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; SECOND's goods; its borrowed sold and marked sold; Ліна "
                  "pays 1 000 at SECOND")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {LINA_TG} --store SECOND --role MANAGER --name \"Ліна\"",
                  title="Install step 7 again: Ліна, a manager of SECOND")
        owner, lina_api, tetiana_api = Phone(OWNER_TG, "Власниця"), Phone(LINA_TG, "Ліна"), Phone(TETIANA_TG, "Тетяна")
        stores = {s["code"]: s["id"] for s in owner.get("/api/v1/me")["stores"]}
        main_id, second_id = stores["MAIN"], stores["SECOND"]
        child = server.psql("SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';",
                            title="The second store's own warehouse")
        marcel = lina_api.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m, sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        lender = owner.ok("POST", "/api/v1/suppliers", {"store_id": second_id, "name": "Сусідня крамниця",
                                                        "phone": "0671234569"}, expect=201)["id"]
        borrowed = lina_api.call("POST", "/api/v1/inventory/receipts", {
            "store_id": second_id, "location_id": child, "command_id": str(uuid.uuid4()), "supplier_id": lender,
            "notes": None, "lines": [{"product_variant_id": m, "size_id": sizes["52"], "quantity": 2,
                                      "acquisition_type": "BORROWED", "unit_cost": "2000.00"}]}, key=True)
        own = lina_api.call("POST", "/api/v1/inventory/receipts", {
            "store_id": second_id, "location_id": child, "command_id": str(uuid.uuid4()), "notes": None,
            "lines": [{"product_variant_id": m, "size_id": sizes["50"], "quantity": 2,
                       "acquisition_type": "PURCHASE", "unit_cost": None}]}, key=True)
        sold = [tetiana_api.call("POST", "/api/v1/sales", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "payment_method": "CASH",
            "lines": [{"product_variant_id": m, "size_id": sizes["52"], "source_location_id": child,
                       "quantity": 1, "unit_price": "2600.00"}]}, key=True) for _ in range(2)]
        lent = next((l for l in owner.get(f"/api/v1/borrowed?store_id={second_id}")["items"]
                     if l["acquisition_type"] == "BORROWED"), None)
        marked = lina_api.call("POST", "/api/v1/supplier-invoices/sold", {
            "command_id": str(uuid.uuid4()), "store_id": second_id,
            "stock_lot_id": lent and lent["stock_lot_id"], "quantity": 2})
        invoice = marked.json().get("id") if marked.status_code == 201 else None
        before = pay(lina_api, invoice, "1000.00")
        lina_entry = next((e["id"] for e in before.json().get("entries", []) if e["kind"] == "PAYMENT"), None) \
            if before.status_code == 201 else None
        log.write(f"\nЛіна marks the two borrowed sold: {answer(marked)}\n\nЛіна pays 1 000 at SECOND: {answer(before)}")
        log.check(borrowed.status_code == 201 and own.status_code == 201 and [s.status_code for s in sold] == [201, 201]
                  and invoice is not None and before.status_code == 201 and Decimal(before.json()["owed"]) == 3000
                  and lina_entry is not None and sales(server) == 2,
                  "Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, and two Марсель 50 of "
                  "the shop's own into SECOND's own warehouse; Тетяна sells both 52; Ліна marks them sold: an invoice "
                  "of 4 000; she pays 1 000 of it at SECOND: 3 000 owed")

        # --- case B: Тетяна's sale kept; SECOND blocked -----------------------------
        log.write("\n# Case B. Тетяна sells a Марсель 50 with no network; the owner blocks SECOND")
        phones = Phones(log)
        for key, tg, name in (("tetiana", TETIANA_TG, "Тетяна"), ("lina", LINA_TG, "Ліна"),
                              ("larysa", LARYSA_TG, "Лариса")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        tetiana, lina, larysa = hands["tetiana"], hands["lina"], hands["larysa"]
        child_sale(tetiana, m, sizes["50"], child, "2600")
        log.check(kr.keeping(tetiana, "sale") and kr.shown_kept(tetiana, "sale") and sales(server) == 2,
                  f"{kyiv_now():%H:%M:%S} kept: «Продаж ще не підтверджено» on Тетяна's page, {kr.keeps(tetiana)}; "
                  "the server holds the two sales of before")
        blocked = set_state(owner, second_id, "BLOCKED", "Перевірка в магазині у ТЦ")
        state_now = next(s["state"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "SECOND")
        log.write(f"\nThe block's answer: {answer(blocked)}\n\nSECOND, as the server has it: {state_now}")
        sent, told, kept_now = kr.back_on(tetiana, "Тетяна", "sale", log)
        words_t = kw.words(tetiana)
        log.write(f"\nТетяна's page: `{words_t[:900]}`")
        log.check(blocked.status_code == 200 and state_now == "BLOCKED"
                  and sum(1 for c in sent if c.startswith("POST /api/v1/sales")) == 1
                  and sales(server) == 2 and "sale-pending" in kept_now,
                  f"SECOND blocked; her sale sent once and refused, nothing recorded; her phone keeps it: sent {sent}, "
                  f"it says {told[:3]}")
        again_t = reopened(tetiana)
        log.write(f"\nТетяна's app opened again: `{again_t[:900]}`\n\nIts sections: {tabs(tetiana)}")
        again_l = reopened(lina)
        log.write(f"\nЛіна's app opened again: `{again_l[:900]}`\n\nIts sections: {tabs(lina)}")
        log.check("Магазин заблоковано власником" in again_t and "Магазин заблоковано власником" in again_l
                  and "sale-pending" in kr.keeps(tetiana),
                  "opened again while SECOND is blocked, each says «Магазин заблоковано власником…»; Тетяна's phone "
                  "still keeps the sale")

        # --- case X: Ліна's 1 000 cancelled on Лариса's phone ------------------------
        log.write("\n# Case X. Лариса cancels Ліна's 1 000 on her phone, through MAIN, SECOND blocked")
        larysa.tap(role("navigation", "Розділи"), role("button", "Гроші"))
        larysa.tap(role("article", "Ви винні постачальникам"), role("button", starts("Накладні магазину")))
        larysa.see(role("heading", "Накладні"))
        larysa.tap(role("button", starts("Накладні магазинів, що не працюють")))
        larysa.see(role("heading", "Накладні магазинів, що не працюють"))
        larysa.see(role("list", "Накладні"), role("article"), ["filter", {"hasText": "Сусідня крамниця"}])
        kw.pause()
        plate = False
        for _ in range(3):
            larysa.tap(role("list", "Накладні"), role("article"), ["filter", {"hasText": "Сусідня крамниця"}],
                       css(".order-row"), ["first"])
            plate = larysa.see(css(".banner-blocked"), text(PLATE), timeout=6000)
            if plate:
                break
        history = body(larysa, role("list", "Історія накладної"))
        log.write(f"\nIts card: `{body(larysa, role('main'))[:700]}`\n\nIts history: `{history}`")
        larysa.tap(role("list", "Історія накладної"), role("button", starts("Скасувати: ")),
                   ["filter", {"hasText": "Ліна"}])
        why = kw.sheet(larysa, starts("Скасувати: оплата"))
        asked = body(larysa, why)
        larysa.type_in(MISTAKE, why, label("Чому скасовуємо"))
        larysa.tap(why, role("button", "Так, скасувати"))
        kw.pause()
        time.sleep(2)
        result = body(larysa, role("main"))
        now = owed_now(owner, invoice, main_id)
        entry = next((e for e in now["entries"] if e["id"] == lina_entry), None)
        log.write(f"\nThe sheet: `{asked}`\n\nThe card after: `{result[:700]}`\n\nThe invoice, as the server has it: "
                  f"{now['status']}, owed {now['owed']}; Ліна's payment: {entry}")
        log.check(plate and "Ліна" in history and "1 000,00" in asked and "скасовано" in result
                  and Decimal(now["owed"]) == 4000 and now["status"] == "OPEN"
                  and entry is not None and entry["cancelled"] is not None
                  and entry["cancelled"]["reason"] == MISTAKE,
                  f"case X: on Лариса's phone the card says «{PLATE}»; Ліна's payment in its history, pressed, asks "
                  "«Скасувати: оплата 1 000,00 грн»; with its reason, «Так, скасувати»: cancelled, 4 000 owed again")

        # --- SECOND trades again ----------------------------------------------------
        log.write("\n# SECOND trades again: the owner lets it; Тетяна opens the app again")
        # A reason is asked for this way too (the first run gave none: 422).
        active = set_state(owner, second_id, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe answer: {answer(active)}")
        tetiana.calls()
        kw.opened(tetiana)
        calls: list[str] = []
        for _ in range(40):
            calls += tetiana.calls()
            if any(c.startswith("POST /api/v1/sales") for c in calls):
                break
            time.sleep(1)
        time.sleep(3)
        words_after = kw.words(tetiana)
        log.write(f"\nТетяна's app sent {[c for c in calls if c.startswith('POST')]}; it says `{words_after[:700]}`")
        log.check(active.status_code == 200 and sum(1 for c in calls if c.startswith("POST /api/v1/sales")) == 1
                  and sales(server) == 3 and "sale-pending" not in kr.keeps(tetiana)
                  and "Продаж записано один раз" in words_after,
                  "SECOND trades again; Тетяна's app opened there sends the sale once by itself: «Продаж записано один "
                  "раз», three sales, her phone keeps nothing")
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

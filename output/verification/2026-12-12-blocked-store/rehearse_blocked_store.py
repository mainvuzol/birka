"""A blocked store's invoice — paid on a phone through the main store, and a
payment cancelled: the pair the runs of 2026-12-12 left for a store
`BLOCKED`, not archived (archived-store-pages- and archived-store-cancel-
write-off-rehearsal-2026-12-12-report.md, «Not rehearsed»):

M. **Лариса pays SECOND's invoice on her phone, SECOND blocked.** A manager
   of MAIN: «Гроші» › «Накладні магазину «Магазин на Ринку»» › «Накладні
   магазинів, що не працюють», SECOND's invoice, «Сплатити», 1 500 on the
   keypad. Its card should say the store is blocked («заблоковано»), not
   closed, and the server should record the payment through MAIN.
N. **A payment cancelled while SECOND is blocked.** Ліна paid 1 000 at SECOND
   before the block; it turns out a mistake. As for an archived store
   (2026-12-12): at SECOND it should be refused, by Ліна through MAIN too,
   and by Лариса through MAIN it should be cancelled, the invoice owing it
   again.

One server at main, used through the API for the goods and the block (as
the phones send them) and through Лариса's page for case M. Compose project
`birka-kept-check`, Caddy on this Mac's loopback (58280/58643), the phones'
server on 58992. The phone is a headless Chromium page, a Pixel 7's screen in
Kyiv's time, with its own storage, opened without a Telegram version. Test
secrets are made for the run and kept out of the log. This project's images
are removed at the end; the build cache stays.

Usage: rehearse_blocked_store.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The 2026-12-12 archived store's pages, and through it the 2026-12-07
# kept-work script: the project (`birka-kept-check`), install, people and
# phones; the cancel's call from the same night's API pair.
asp = _load("archived_store_pages", HERE.parent / "2026-12-12-archived-store-pages/rehearse_archived_store_pages.py")
ascw = _load("archived_store_cancel_write_off",
             HERE.parent / "2026-12-12-archived-store-cancel-write-off/rehearse_archived_store_cancel_write_off.py")
kr, kw, pages = asp.kr, asp.kw, asp.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone = kr.Log, kr.Server, kr.Phone
REPO, DOCKER_BIN, OWNER_TG, LARYSA_TG, TETIANA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.LARYSA_TG, kr.TETIANA_TG
Phones, Hand, role, label, text, css, starts = kr.Phones, kr.Hand, kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-blocked-store-1212"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = asp.ksc.WORK = WORK
LINA_TG, SECOND, MAIN = asp.LINA_TG, asp.SECOND, asp.MAIN
PLATE = f"Накладна магазину «{SECOND}» (заблоковано). Сплачуєте ви, борг — за «{SECOND}»."
MISTAKE = "Оплату внесли помилково"
body, owed_now, cancel, code = asp.body, asp.owed_now, ascw.cancel, ascw.code


def answer(response) -> str:
    return f"{response.status_code} {response.text[:400]}"


def pay(phone: Phone, invoice: str, amount: str, at: str | None = None):
    payload = {"command_id": str(uuid.uuid4()), "amount": amount} | ({"store_id": at} if at else {})
    return phone.call("POST", f"/api/v1/supplier-invoices/{invoice}/payments", payload)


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
    log.write(f"# Rehearsal: a blocked store's invoice — paid on Лариса's phone through MAIN, a payment cancelled\n\n"
              f"One server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way "
              "out of the compose network but Caddy's loopback. The phone: a headless Chromium page (`phones.mjs`, "
              f"on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, with its own storage, opened "
              "without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's invoice, part paid; the block ---------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; SECOND's borrowed goods sold and marked sold; Ліна pays "
                  "1 000 at SECOND; the owner blocks SECOND")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {LINA_TG} --store SECOND --role MANAGER --name \"Ліна\"",
                  title="Install step 7 again: Ліна, a manager of SECOND")
        owner, lina, tetiana, larysa_api = (Phone(OWNER_TG, "Власниця"), Phone(LINA_TG, "Ліна"),
                                            Phone(TETIANA_TG, "Тетяна"), Phone(LARYSA_TG, "Лариса"))
        stores = {s["code"]: s["id"] for s in owner.get("/api/v1/me")["stores"]}
        main_id, second_id = stores["MAIN"], stores["SECOND"]
        child = server.psql("SELECT id FROM stock_location WHERE code = 'BOOTSTRAP-CHILD';",
                            title="The second store's own warehouse")
        marcel = lina.ok("POST", "/api/v1/catalog/products", {
            "store_id": second_id, "concept": "Марсель чорний", "variant": {"color": "чорний"},
            "sizes": [{"system": "NUMERIC_EU", "code": c} for c in ("48", "50", "52")]}, key=True, expect=201)
        m, sizes = marcel["product_variant_id"], {s["code"]: s["size_id"] for s in marcel["sizes"]}
        lender = owner.ok("POST", "/api/v1/suppliers", {"store_id": second_id, "name": "Сусідня крамниця",
                                                        "phone": "0671234569"}, expect=201)["id"]
        got = lina.call("POST", "/api/v1/inventory/receipts", {
            "store_id": second_id, "location_id": child, "command_id": str(uuid.uuid4()), "supplier_id": lender,
            "notes": None, "lines": [{"product_variant_id": m, "size_id": sizes["52"], "quantity": 2,
                                      "acquisition_type": "BORROWED", "unit_cost": "2000.00"}]}, key=True)
        sold = [tetiana.call("POST", "/api/v1/sales", {
            "store_id": second_id, "command_id": str(uuid.uuid4()), "payment_method": "CASH",
            "lines": [{"product_variant_id": m, "size_id": sizes["52"], "source_location_id": child,
                       "quantity": 1, "unit_price": "2600.00"}]}, key=True) for _ in range(2)]
        lent = next((l for l in owner.get(f"/api/v1/borrowed?store_id={second_id}")["items"]
                     if l["acquisition_type"] == "BORROWED"), None)
        marked = lina.call("POST", "/api/v1/supplier-invoices/sold", {
            "command_id": str(uuid.uuid4()), "store_id": second_id,
            "stock_lot_id": lent and lent["stock_lot_id"], "quantity": 2})
        invoice = marked.json().get("id") if marked.status_code == 201 else None
        before = pay(lina, invoice, "1000.00")
        lina_entry = next((e["id"] for e in before.json().get("entries", []) if e["kind"] == "PAYMENT"), None) \
            if before.status_code == 201 else None
        blocked = owner.call("POST", f"/api/v1/stores/{second_id}/state", {
            "command_id": str(uuid.uuid4()), "state": "BLOCKED", "reason": "Перевірка в магазині у ТЦ"})
        state_now = next(s["state"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "SECOND")
        log.write(f"\nЛіна marks the two borrowed sold: {answer(marked)}\n\nЛіна pays 1 000 at SECOND: "
                  f"{answer(before)}\n\nThe block's answer: {answer(blocked)}\n\nSECOND, as the server has it: "
                  f"{state_now}")
        log.check(got.status_code == 201 and [s.status_code for s in sold] == [201, 201] and invoice is not None
                  and Decimal(marked.json()["owed"]) == 4000 and before.status_code == 201
                  and Decimal(before.json()["owed"]) == 3000 and lina_entry is not None
                  and blocked.status_code == 200 and state_now == "BLOCKED",
                  "Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, into SECOND's own "
                  "warehouse; Тетяна sells both; Ліна marks them sold: an invoice of 4 000; she pays 1 000 of it at "
                  "SECOND: 3 000 owed; the owner blocks SECOND")

        # --- case M: Лариса pays on her phone ---------------------------------------
        log.write("\n# Case M. Лариса pays 1 500 of SECOND's invoice on her phone, through MAIN, SECOND blocked")
        phones = Phones(log)
        phones.do("new", phone="larysa", tg=LARYSA_TG, name="Лариса", version=None)
        larysa = hands["larysa"] = Hand(phones, "larysa")
        kw.opened(larysa)
        larysa.tap(role("navigation", "Розділи"), role("button", "Гроші"))
        larysa.tap(role("article", "Ви винні постачальникам"), role("button", starts("Накладні магазину")))
        larysa.see(role("heading", "Накладні"))
        larysa.tap(role("button", starts("Накладні магазинів, що не працюють")))
        larysa.see(role("heading", "Накладні магазинів, що не працюють"))
        # Read once its tags are drawn, not while «Завантажуємо накладні…».
        larysa.see(role("list", "Накладні"), role("article"), ["filter", {"hasText": "Сусідня крамниця"}])
        listed = body(larysa, role("main"))
        log.write(f"\nThe invoices MAIN pays for stores that do not trade: `{listed[:600]}`")
        kw.pause()
        # A row tapped within 0.7 s of its list drawn is let go: tapped again
        # until the plate shows.
        plate = False
        for _ in range(3):
            larysa.tap(role("list", "Накладні"), role("article"), ["filter", {"hasText": "Сусідня крамниця"}],
                       css(".order-row"), ["first"])
            plate = larysa.see(css(".banner-blocked"), text(PLATE), timeout=6000)
            if plate:
                break
        log.write(f"\nIts card: `{body(larysa, role('main'))[:700]}`")
        larysa.tap(css(".order-dock"), role("button", "Сплатити"))
        for key in "1500":
            larysa.tap(css(".keypad"), role("button", key))
        larysa.tap(role("group", "Оплата"), role("button", starts("Сплатити")))
        paid = larysa.see(css(".invoice-result"), text("Залишок 1 500,00 грн."))
        result = body(larysa, css(".invoice-result")) if paid else body(larysa, role("main"))[:700]
        now = owed_now(owner, invoice, main_id)
        payments = sorted((e["amount"], e["paid_at"], e["by"]) for e in now["entries"] if e["kind"] == "PAYMENT")
        log.write(f"\nThe result: `{result}`\n\nThe invoice, as the server has it: {now['status']}, owed "
                  f"{now['owed']}; payments {payments}")
        log.check("Сусідня крамниця" in listed and SECOND in listed and plate and paid
                  and Decimal(now["owed"]) == 1500 and now["status"] == "OPEN"
                  and payments == [("1000.00", None, "Ліна"), ("1500.00", MAIN, "Лариса")],
                  f"case M: on Лариса's phone MAIN lists SECOND's invoice among the stores that do not trade; its card "
                  f"says «{PLATE}»; she pays 1 500 on the keypad: «Залишок 1 500,00 грн.»; the server has it paid "
                  f"through «{MAIN}» by Лариса beside Ліна's 1 000 at SECOND (a payment made at its own store names no "
                  "other; the first run expected SECOND's name, first-run.md), 1 500 owed")

        # --- case N: Ліна's 1 000 cancelled -----------------------------------------
        log.write("\n# Case N. Ліна's 1 000, paid at SECOND before the block, cancelled as a mistake")
        at_second = cancel(owner, invoice, lina_entry, MISTAKE)
        by_lina = cancel(lina, invoice, lina_entry, MISTAKE, main_id)
        by_larysa = cancel(larysa_api, invoice, lina_entry, MISTAKE, main_id)
        log.write(f"\nThe owner cancels it where it is owed (SECOND): {answer(at_second)}\n\nЛіна cancels it through "
                  f"MAIN: {answer(by_lina)}\n\nЛариса cancels it through MAIN: {answer(by_larysa)}")
        cancelled = next((e for e in (by_larysa.json().get("entries", []) if by_larysa.status_code == 200 else [])
                          if e["id"] == lina_entry), None)
        log.check(at_second.status_code == 403 and code(at_second) == "STORE_NOT_TRADING"
                  and by_lina.status_code == 403
                  and by_larysa.status_code == 200 and Decimal(by_larysa.json()["owed"]) == 2500
                  and by_larysa.json()["status"] == "OPEN"
                  and cancelled is not None and cancelled["cancelled"] is not None
                  and cancelled["cancelled"]["reason"] == MISTAKE,
                  "case N: Ліна's 1 000 is refused cancelled at SECOND (403 `STORE_NOT_TRADING`) and by Ліна through "
                  f"MAIN (403 `{code(by_lina)}`); Лариса cancels it through MAIN with its reason: 2 500 owed again")
        log.write(f"\nThe page's console errors: {({k: h.errors() for k, h in hands.items()})}")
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

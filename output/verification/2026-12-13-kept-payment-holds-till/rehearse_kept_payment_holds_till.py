"""A debt's payment kept at the till on a seller's phone: does it hold the
till, the orders and the drawer on the page while it waits, and let them go
once sent? The order step's run of the same night read the holds of a kept
order step (kept-step-holds-till-rehearsal-2026-12-13-report.md); a debt's
payment, the kept kind a seller makes most, was never read on the page,
on one server at main's code.

What the code says: the sections bar is out of the way while a payment's
form stands at the till (`frontend/src/App.tsx`, `TabBar away={taskScreen}`;
spec S21), and the payment's screen's «← До боргів» is held while its
command is kept (`credits/Debt.tsx`, `working = busy || pending !== null`):
a kept payment holds the seller on its own screen. A kept payment goes by
itself once the network is back (the kept-work rehearsals):

1. Through the API, the owner sells on credit at MAIN to Ірина Боржник,
   2 000, 500 paid now.
2. Оксана, a seller of MAIN, at the till's «Внесок», Ірина's debt, 300 in
   cash with no network: kept. Its screen while it waits: the sections,
   «← До боргів»?
3. Her page back on the network: the payment sent once; her sections free?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_kept_payment_holds_till.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-payment-holds-till-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ce.bs.asp.ksc.WORK = ce.bs.WORK = ce.bsp.WORK = ce.bsm.WORK = WORK
bc.bos.WORK = bc.WORK = ce.be.WORK = ce.el.WORK = ce.ec.WORK = ce.ew.WORK = ce.WORK = pd.WORK = WORK
plain = pd.plain
DEBTOR, DEBTOR_PHONE = pd.DEBTOR, pd.DEBTOR_PHONE
# A debt's payment as a kind of the 2026-12-07 script, as the blocked money's
# run of the same night has it (`App.tsx` creditKey; «Внесок ще не
# підтверджено»), sent to `POST /credits/{id}/payments`.
kr.HEADINGS["credit"] = "Внесок ще не підтверджено"
kr.CHECKS["credit"] = "Перевірити результат внеску"
kr.JOURNALS["credit"] = "credit-pending"
kr.PATHS["credit"] = "POST /api/v1/credits/"


def back_held(hand: Hand) -> list[bool]:
    """The screen's «← До боргів»: whether each such button is disabled."""
    return hand.phones.do("eval", phone=hand.phone, js=(
        "[...document.querySelectorAll('button')].filter(b => b.textContent.includes('До боргів'))"
        ".map(b => b.disabled)"))


def tabs(hand: Hand) -> list[str]:
    """«Розділи»'s tabs, each with «(недоступно)» when it is disabled (the
    kept expense's run, 2026-12-12)."""
    return hand.phones.do("eval", phone=hand.phone, js=(
        "[...document.querySelectorAll('nav[aria-label=\"Розділи\"] button')]"
        ".map(b => b.textContent.trim() + (b.disabled ? ' (недоступно)' : ''))"))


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
    log.write(f"# Rehearsal: a debt's payment kept at the till on a seller's phone: the till and the drawer "
              f"while it waits\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose "
              f"project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no "
              f"way out of the compose network but Caddy's loopback. The phones: headless Chromium pages "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own "
              "storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; the debt -----------------------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; {DEBTOR}'s debt at MAIN")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран шоколад", "L", 1)
        choc, choc_l = goods.size("Лоран шоколад", "L")
        credit = owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": choc, "size_id": choc_l, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "2000.00"}], "payment_method": "CASH",
            "credit": {"customer_name": DEBTOR, "customer_phone": DEBTOR_PHONE, "paid_now": "500.00"}},
            key=True, expect=201)["credit"]["credit_id"]

        def payments(title: str) -> str:
            return server.psql(f"SELECT count(*) || ' ' || coalesce(sum(amount)::text, '0') FROM credit_entry "
                               f"WHERE credit_id = '{credit}' AND kind = 'PAYMENT';", title=title).strip()

        made = payments("Her debt's payments, as made")
        log.check(made == "1 500.00", f"{DEBTOR} owes 1 500: one payment of 500 at the sale (`{made}`)")

        # --- part 2: kept; her sections -------------------------------------------------------------
        log.write(f"\n# Part 2. Оксана: the till's «Внесок», {DEBTOR}'s debt, 300 in cash with no network")
        phones = Phones(log)
        phones.do("new", phone="oksana", tg=SELLER_TG, name="Оксана", version=None)
        oksana = hands["oksana"] = Hand(phones, "oksana")
        kw.opened(oksana)
        free = tabs(oksana)
        kw.pay_in(oksana, DEBTOR, "300", offline=True)
        shown = kr.shown_kept(oksana, "credit")
        time.sleep(2)
        held = tabs(oksana)
        back = back_held(oksana)
        page = plain(kw.words(oksana))
        waits = payments("Her debt's payments while it waits")
        log.write(f"\nОксана's sections before: {free}\n\nWhile it waits: {held}; «← До боргів» disabled: {back}"
                  f"\n\nHer page: `{page[:700]}`\n\n"
                  f"The debt's payments on the server: {waits}")
        log.check(shown and kr.keeping(oksana, "credit") and waits == "1 500.00",
                  "kept, never sent: «Внесок ще не підтверджено» on her page; nothing recorded")
        log.check(free == ["Продаж", "Замовлення", "Каса", "Ще"] and held == [] and back == [True],
                  "while it waits, its screen holds her: no sections on it (a payment's form at the till, by "
                  f"design) and «← До боргів» held, as the code reads: sections {held}, «← До боргів» disabled {back}")

        # --- part 3: back on the network -------------------------------------------------------------
        log.write("\n# Part 3. Оксана's page back on the network")
        sent, told, kept_now = kr.back_on(oksana, "Оксана", "credit", log)
        time.sleep(2)
        after = tabs(oksana)
        done = payments("Her debt's payments after her page")
        log.write(f"\nОксана's sections after: {after}")
        log.check(sum(1 for c in sent if "/payments" in c and c.endswith(" 201")) == 1 and done == "2 800.00"
                  and "credit-pending" not in " ".join(kept_now),
                  f"the payment sent once by itself, recorded once (`{done}`); her phone keeps nothing of it: {sent}")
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

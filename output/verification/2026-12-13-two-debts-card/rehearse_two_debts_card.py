"""A buyer with two debts at one store pays both off, one after the other,
from her card in «Покупці». The item a run of 2026-12-12 left
(collect-other-ways-rehearsal-2026-12-12-report.md, «Not rehearsed»: the
buyer's two debts paid off together in «Покупці»), on one server at main's
code.

The rules: the card's «Внесок», with more than one debt, asks «На який
борг вносить?» first, nothing chosen; with one, it is that debt's payment
(owner decision, 2026-10-01; `credits/Customer.tsx`); each payment is of
one debt; «Покупці» shows one status at a time, «Винні зараз · Сплачені ·
Списані» (owner decision, 2026-11-01, В2 (а)); a debt's payment in cash is
the drawer's (G7):

1. Through the API, the owner sells on credit at MAIN to Ірина Боржник
   twice: «Лоран шоколад» L, 2 000, 500 paid now; «Лоран бежевий» M,
   1 800, 800 paid now. Оксана makes MAIN's first count, 1 000, moved
   a business day back.
2. Оксана, «Ще» › «Покупці», Ірина's card: «Внесок» — the choice, nothing
   chosen; «Лоран шоколад», 1 500 in cash; back on the card, «Внесок» — the
   one debt left, 1 000 in cash.
3. «Покупці»: Ірина under «Сплачені», not under «Винні зараз»?
4. Оксана closes MAIN's drawer counting 3 500: expected 1 000 + 2 500?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_two_debts_card.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, LARYSA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG, kr.LARYSA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-two-debts-card-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ce.bs.asp.ksc.WORK = ce.bs.WORK = ce.bsp.WORK = ce.bsm.WORK = WORK
bc.bos.WORK = bc.WORK = ce.be.WORK = ce.el.WORK = ce.ec.WORK = ce.ew.WORK = ce.WORK = pd.WORK = WORK
plain, DAY_BACK = pd.plain, pd.DAY_BACK
DEBTOR, DEBTOR_PHONE = pd.DEBTOR, pd.DEBTOR_PHONE


def pay_on_card(hand: Hand, amount: str) -> str:
    """S21 from the card: the sum on the keypad, «Готівка»; the result's words."""
    hand.see(role("group", "Внесок"))
    for digit in amount:
        hand.tap(role("group", "Внесок"), role("button", digit))
    hand.tap(role("group", "Внесок"), role("button", "Готівка"))
    hand.see(role("heading", starts("Внесок записано")))
    time.sleep(2)
    kw.pause()
    return plain(kw.words(hand))


def listed_as(hand: Hand, status: str) -> str:
    """«Покупці» under one status: its words."""
    hand.tap(role("group", "Які борги показати"), role("button", status))
    time.sleep(3)
    kw.pause()
    return plain(kw.words(hand))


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
    log.write(f"# Rehearsal: a buyer's two debts paid off one after the other from her card in «Покупці»\n\nOne "
              f"server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, "
              f"Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of the "
              f"compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:"
              f"{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, opened without a "
              "Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; two debts; MAIN's first count --------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; {DEBTOR}'s two debts; MAIN's first count")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран шоколад", "L", 1)
        goods.receive("Лоран бежевий", "M", 1)
        credits = []
        for model, code, price, now in (("Лоран шоколад", "L", "2000.00", "500.00"),
                                         ("Лоран бежевий", "M", "1800.00", "800.00")):
            variant, size = goods.size(model, code)
            credits.append(owner.ok("POST", "/api/v1/sales", {
                "store_id": goods.main, "command_id": str(uuid.uuid4()),
                "lines": [{"product_variant_id": variant, "size_id": size, "source_location_id": goods.shared,
                           "quantity": 1, "unit_price": price}], "payment_method": "CASH",
                "credit": {"customer_name": DEBTOR, "customer_phone": DEBTOR_PHONE, "paid_now": now}},
                key=True, expect=201)["credit"]["credit_id"])
        phones = Phones(log)
        phones.do("new", phone="oksana", tg=SELLER_TG, name="Оксана", version=None)
        oksana = hands["oksana"] = Hand(phones, "oksana")
        kw.opened(oksana)
        first = bc.count_drawer(oksana, True, "1000")
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        log.write(f"\nThe closes now: `{moved}`")
        log.check("Перший підрахунок записано" in first and len(credits) == 2,
                  f"two debts of {DEBTOR}: 1 500 and 1 000 owed; {kyiv_now():%H:%M} MAIN's first count, 1 000, a "
                  "business day back")

        # --- part 2: her card; the choice; each paid -------------------------------------------------
        log.write(f"\n# Part 2. Оксана, «Ще» › «Покупці», {DEBTOR}'s card: «Внесок» twice")
        kw.opened(oksana)
        kw.more_row(oksana, "Покупці")
        oksana.see(role("button", starts(f"{DEBTOR}, ")))
        before = plain(kw.words(oksana))
        oksana.tap(role("button", starts(f"{DEBTOR}, ")))
        oksana.see(role("list", "Історія покупця"))
        time.sleep(1)
        card = plain(kw.words(oksana))
        oksana.calls()
        oksana.tap(role("button", "Внесок"))
        oksana.see(role("list", "Борги, на які можна внести"))
        time.sleep(1)
        choice = plain(oksana.phones.do("text", phone="oksana", loc=[role("list", "Борги, на які можна внести")]))
        offered = oksana.phones.do("text", phone="oksana", loc=[kw.sheet(oksana, "На який борг вносить?")])
        oksana.tap(role("list", "Борги, на які можна внести"), role("button", starts("Лоран шоколад")))
        first_paid = pay_on_card(oksana, "1500")
        oksana.tap(role("button", DEBTOR))
        oksana.see(role("list", "Історія покупця"))
        time.sleep(2)
        kw.pause()
        between = plain(kw.words(oksana))
        oksana.tap(role("button", "Внесок"))
        oksana.see(role("group", "Внесок"))
        asked_again = oksana.see(role("list", "Борги, на які можна внести"), timeout=2000)
        second_paid = pay_on_card(oksana, "1000")
        posted = kw.posts(oksana.calls())
        log.write(f"\n«Покупці»: `{before[:500]}`\n\nHer card: `{card[:900]}`\n\n«На який борг вносить?»: "
                  f"`{plain(offered)[:500]}`\n\nThe first paid: `{first_paid[:500]}`\n\nBack on her card: "
                  f"`{between[:700]}`\n\nThe second paid: `{second_paid[:500]}`\n\nIt sent {posted}")
        log.check("1 500,00 грн" in choice and "1 000,00 грн" in choice and "Лоран шоколад" in choice
                  and "Лоран бежевий" in choice,
                  f"«Внесок» with two debts: «На який борг вносить?», both offered, nothing chosen: `{choice[:300]}`")
        log.check("Борг сплачено повністю" in first_paid and not asked_again
                  and "Борг сплачено повністю" in second_paid
                  and sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 2,
                  "the first paid in full; back on her card, «Внесок» opened the one debt left, nothing asked; it "
                  "paid in full; two payments recorded, one each")
        paid = server.psql(
            "SELECT string_agg(c.status || ' ' || e.amount::text, ', ' ORDER BY e.amount DESC) FROM customer_credit c "
            "JOIN credit_entry e ON e.credit_id = c.id AND e.kind = 'PAYMENT' "
            f"WHERE c.id IN ('{credits[0]}', '{credits[1]}') AND e.amount IN (1500, 1000);",
            title="Her debts and their payments")
        log.write(f"\nThe database: `{paid}`")
        log.check(paid == "SETTLED 1500.00, SETTLED 1000.00", f"each debt paid by its own payment, both settled "
                                                               f"(`{paid}`)")

        # --- part 3: «Покупці» ------------------------------------------------------------------------
        log.write("\n# Part 3. «Покупці»: «Винні зараз», «Сплачені»")
        kw.opened(oksana)
        kw.more_row(oksana, "Покупці")
        time.sleep(2)
        owing = listed_as(oksana, "Винні зараз")
        settled = listed_as(oksana, "Сплачені")
        log.write(f"\n«Винні зараз»: `{owing[:500]}`\n\n«Сплачені»: `{settled[:600]}`")
        log.check(DEBTOR not in owing and DEBTOR in settled,
                  f"{DEBTOR} gone from «Винні зараз», under «Сплачені»")

        # --- part 4: the close ------------------------------------------------------------------------
        log.write("\n# Part 4. Оксана closes MAIN's drawer counting 3 500")
        kw.opened(oksana)
        closed = plain(bc.count_drawer(oksana, False, "3500"))
        log.write(f"\nHer close: `{closed[:600]}`")
        log.check("Мало бути 3 500,00 грн" in closed and "Збіглося до копійки" in closed,
                  "the close: «Мало бути 3 500,00 грн» — the first count's 1 000 and both payments — «Збіглося до "
                  "копійки»")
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

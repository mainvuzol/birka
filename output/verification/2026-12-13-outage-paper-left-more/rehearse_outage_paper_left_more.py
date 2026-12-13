"""A return and a debt's payment typed from paper, each naming a person who
has left the store since its phone read the list. The item the person who
left at the till left (outage-paper-left-rehearsal-2026-12-13-report.md,
«Not rehearsed»: the same for a return or a payment), on one server at
main's code.

The rules: a return or a payment from paper may name who took it, a person
of the store from a list (ADR-0021); the check and the list are one
function (ADR-0013 §5.3, G4); naming someone else is refused, nothing
recorded, and the seller fixes the mark and sends it again. At the till the
sheet went on offering the person refused until the app was opened again (a
finding); the return's and the payment's sheet read their list the same
way (`frontend/src/sales/paperMark.tsx`):

1. Installed at main. Through the API, the owner sells «Лоран бежевий» M
   at MAIN, 1 800, cash, and on credit to Ірина Боржник, 2 000, 500 paid
   now.
2. Ніна starts the return from paper of that sale, and Оксана Ірина's
   payment of 300 from paper, each naming Дарина as who took it, a quarter
   of an hour back; neither pressed.
3. The owner takes Дарина out of MAIN. Each presses: refused, nothing
   recorded?
4. Each opens its sheet again: Дарина no longer offered? «Не вказано»,
   pressed again: recorded once, naming nobody?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_outage_paper_left_more.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
import uuid
from datetime import timedelta
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The person who left at the till, of the same night, and through it the
# paper that names and the runs before.
pl = _load("outage_paper_left", HERE.parent / "2026-12-13-outage-paper-left/rehearse_outage_paper_left.py")
pn, oc, oe, orp, op, bc, bsm, bsp, bs, kr, kw, pages = (pl.pn, pl.oc, pl.oe, pl.orp, pl.op, pl.bc, pl.bsm, pl.bsp,
                                                        pl.bs, pl.kr, pl.kw, pl.pages)
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, CASHIER_TG, NINA_TG = (kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG,
                                                              kr.CASHIER_TG, kr.NINA_TG)
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-outage-paper-left-more-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = op.WORK = oe.WORK = orp.WORK = oc.WORK = pn.WORK = pl.WORK = WORK
PAPER, plain, from_paper_naming, NAMED, BEIGE = op.PAPER, op.plain, pn.from_paper_naming, pn.NAMED, pl.BEIGE
DEBTOR, DEBTOR_PHONE = pn.DEBTOR, pn.DEBTOR_PHONE
REFUSED = "Ця людина не може приймати це в цьому магазині. Оберіть іншу або залиште «не вказано»."
RETURN_PRESS = role("button", starts("З паперу · Повернути покупцю"))
PAYMENT_PRESS = [role("group", "Внесок"), role("button", "З паперу · Готівка")]


def return_unpressed(hand: Hand, model_size: str, search: str, who: str, at: str) -> None:
    """The till's «Повернути», the sale found, «Вношу повернення з паперу»
    naming who took it, its one unit: all but the press."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Повернути"))
    hand.type_in(search, role("searchbox", "Що повертають?"))
    hand.press(loc=[role("searchbox", "Що повертають?")], key="Enter")
    hand.tap(role("button", starts(f"Оформити повернення: {model_size},")), ["first"])
    from_paper_naming(hand, "Вношу повернення з паперу", who, at)
    hand.tap(css(".line-return"), role("button", "Цілі: більше"))


def payment_unpressed(hand: Hand, debtor: str, amount: str, who: str, at: str) -> None:
    """«Внесок», the debt, «Вношу внесок з паперу» naming who took it, the
    sum: all but the press."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Внесок"))
    hand.tap(role("button", starts(f"Відкрити борг: {debtor}")))
    from_paper_naming(hand, "Вношу внесок з паперу", who, at)
    for digit in amount:
        hand.tap(role("group", "Внесок"), role("button", digit))


def refused_then_nobody(hand: Hand, press: list) -> tuple[bool, str, list[str], str, list[str], str]:
    """Pressed: the refusal's words and calls; the sheet opened again; «Не
    вказано», pressed again: the calls and words after."""
    hand.calls()
    hand.tap(*press)
    refused = hand.see(text(starts(REFUSED[:25])), timeout=20000)
    time.sleep(2)
    said = plain(kw.words(hand))
    first = kw.posts(hand.calls())
    hand.tap(css(".paper-series"))
    hand.settled(PAPER)
    time.sleep(2)
    sheet = plain(hand.phones.do("text", phone=hand.phone, loc=[PAPER]))
    hand.tick(PAPER, role("radio", "Не вказано"))
    hand.tap(PAPER, role("button", "Готово"))
    hand.tap(*press)
    hand.see(text(starts(("Повернення" if press is RETURN_PRESS else "Внесок") + " записано")), timeout=20000)
    time.sleep(2)
    kw.pause()
    return refused, said, first, sheet, kw.posts(hand.calls()), plain(kw.words(hand))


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
    log.write(f"# Rehearsal: a return and a payment from paper, each naming a person who has left the store\n\n"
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
        # --- part 1: installed; a sale to return; a debt -------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; a sale to return; {DEBTOR}'s debt")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран шоколад", "L", 2)
        choc, choc_l = goods.size("Лоран шоколад", "L")
        beige, beige_m = goods.size("Лоран бежевий", "M")
        owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": beige, "size_id": beige_m, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "1800.00"}], "payment_method": "CASH"}, key=True, expect=201)
        credit = owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": choc, "size_id": choc_l, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "2000.00"}], "payment_method": "CASH",
            "credit": {"customer_name": DEBTOR, "customer_phone": DEBTOR_PHONE, "paid_now": "500.00"}},
            key=True, expect=201)["credit"]["credit_id"]

        def owed() -> Decimal:
            return Decimal(owner.get(f"/api/v1/credits/{credit}")["owed"])

        log.check(owed() == 1500, f"two sales recorded; {DEBTOR} owes {owed()}")

        # --- part 2: both started, naming Дарина ---------------------------------------------------
        at = f"{kyiv_now() - timedelta(minutes=15):%H:%M}"
        log.write(f"\n# Part 2. Ніна starts the return from paper, Оксана the payment from paper, each of {at} naming "
                  f"{NAMED}; neither pressed")
        phones = Phones(log)
        for key, tg, name in (("nina", NINA_TG, "Ніна"), ("oksana", SELLER_TG, "Оксана")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        nina, oksana = hands["nina"], hands["oksana"]
        return_unpressed(nina, f"{BEIGE} · M", "Лоран", NAMED, at)
        payment_unpressed(oksana, DEBTOR, "300", NAMED, at)
        log.write(f"\nНіна's return before the press: `{plain(kw.words(nina))[-300:]}`\n\nОксана's payment before the "
                  f"press: `{plain(kw.words(oksana))[-300:]}`")

        # --- part 3/4: Дарина leaves; each pressed, refused, named again -------------------------------
        log.write(f"\n# Part 3. The owner takes {NAMED} out of MAIN; each presses; then opens the sheet again, «Не "
                  "вказано», and presses again")
        server.sh("docker compose run --rm --no-deps api python -m scripts.people remove \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {CASHIER_TG} --store MAIN",
                  title=f"{NAMED} leaves MAIN, on the owner's word")
        returned = refused_then_nobody(nina, [RETURN_PRESS])
        paid = refused_then_nobody(oksana, PAYMENT_PRESS)
        refund = server.psql(
            "SELECT count(*) || ' ' || coalesce(string_agg(during_outage || ' ' || coalesce(outage_taken_by::text, "
            "'nobody') || ' ' || to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI'), ', '), '-') "
            "FROM refund;", title="The returns: their mark, who took them by the paper, the paper's time")
        entry = server.psql(
            "SELECT count(*) || ' ' || coalesce(string_agg(amount::text || ' ' || coalesce(outage_taken_by::text, "
            "'nobody') || ' ' || to_char(outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI'), ', '), '-') "
            "FROM credit_entry WHERE kind = 'PAYMENT' AND during_outage;",
            title="The payments from paper: their sum, who took them by the paper, the paper's time")
        for name, seen in (("Ніна's return", returned), ("Оксана's payment", paid)):
            refused, said, first, sheet, again, words = seen
            log.write(f"\n{name}: pressed, it sent {first}; it says `{said[:500]}`\n\nIts sheet opened again: "
                      f"`{sheet[:500]}`\n\nPressed again with «Не вказано»: it sent {again}; it says `{words[:500]}`")
        log.write(f"\nThe database: returns `{refund}`; payments from paper `{entry}`")
        for name, seen, path in (("the return", returned, "/refunds"), ("the payment", paid, "/payments")):
            refused, said, first, sheet, again, words = seen
            log.check(refused and REFUSED in said and any(path in c and c.endswith(" 422") for c in first),
                      f"{name} naming {NAMED}: refused (422), «{REFUSED}», nothing recorded")
            log.check(NAMED not in sheet and "Не вказано" in sheet,
                      f"{name}'s sheet opened again after the refusal no longer offers {NAMED}")
            log.check(sum(1 for c in again if path in c and c.endswith(" 201")) == 1,
                      f"{name} pressed again with «Не вказано»: recorded once")
        log.check(refund == f"1 true nobody {at}" and entry == f"1 300.00 nobody {at}" and owed() == 1200,
                  f"the database: one return and one payment from paper, each naming nobody, the paper's time kept; "
                  f"{DEBTOR} owes {owed()}")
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

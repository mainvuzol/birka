"""A return typed from paper naming who took it; then a paper sale naming a
person who has left the store since the phone read its list. The items the
paper that names (outage-paper-named-rehearsal-2026-12-13-report.md, «Not
rehearsed») left, on one server at main's code.

The rules: the mark may name who sold, or for a return who took it, a
person of the store from a list (ADR-0013 §5.1, ADR-0021); the check and
the list are one function, «who may be named»: an active person with an
active membership of the store, whose role holds the permission (§5.3,
G4); naming someone else is refused, nothing recorded, «Цієї людини немає
серед продавців магазину. Оберіть іншу або залиште «не вказано».», and the
seller fixes the mark and sends it again (§5.3):

1. Installed at main. Through the API, the owner sells «Лоран бежевий» M
   at MAIN, 1 800, cash.
2. Оксана types from paper its return, of a quarter of an hour ago, the
   paper naming Дарина, a seller of MAIN, as who took it. Recorded once,
   marked with her name?
3. Оксана starts a paper sale naming Дарина, her sheet read with Дарина in
   it. The owner then takes Дарина out of MAIN, by the people command.
   Оксана sends the sale: refused, nothing recorded?
4. Оксана opens the sheet again: Дарина no longer offered? «Не вказано»,
   sent again: recorded once, naming nobody?
5. Оксана's app opened again from the bot, the till's paper switch on:
   Дарина offered still? (The first run: the sheet of part 4 still offered
   her.)

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_outage_paper_left.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
import uuid
from datetime import timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The paper that names, of the same night, and through it the paper's sheet,
# the install, people and phones.
pn = _load("outage_paper_named", HERE.parent / "2026-12-13-outage-paper-named/rehearse_outage_paper_named.py")
oc, oe, orp, op, bc, bsm, bsp, bs, kr, kw, pages = (pn.oc, pn.oe, pn.orp, pn.op, pn.bc, pn.bsm, pn.bsp, pn.bs, pn.kr,
                                                    pn.kw, pn.pages)
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, CASHIER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG, kr.CASHIER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-outage-paper-left-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = op.WORK = oe.WORK = orp.WORK = oc.WORK = pn.WORK = WORK
PAPER, plain, from_paper_naming, NAMED = op.PAPER, op.plain, pn.from_paper_naming, pn.NAMED
BEIGE = "Лоран бежевий бежевий"
REFUSED = "Цієї людини немає серед продавців магазину. Оберіть іншу або залиште «не вказано»."


def named_paper_return(hand: Hand, model_size: str, search: str, who: str, at: str) -> None:
    """The till's «Повернути», the sale found, «Вношу повернення з паперу»
    naming who took it, its one unit, «З паперу · Повернути покупцю …»."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Повернути"))
    hand.type_in(search, role("searchbox", "Що повертають?"))
    hand.press(loc=[role("searchbox", "Що повертають?")], key="Enter")
    hand.tap(role("button", starts(f"Оформити повернення: {model_size},")), ["first"])
    from_paper_naming(hand, "Вношу повернення з паперу", who, at)
    hand.tap(css(".line-return"), role("button", "Цілі: більше"))
    hand.tap(role("button", starts("З паперу · Повернути покупцю")))


def named_paper_basket(hand: Hand, variant: str, size: str, location: str, price: str, who: str, at: str) -> None:
    """The till's «Продати», from paper naming who sold, the size's cell and
    its price: all but the press."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
    from_paper_naming(hand, "Вношу продаж з паперу", who, at)
    hand.tap(css(f'button.size-cell[data-stock="{variant}:{size}"][data-location="{location}"]'))
    hand.settled(role("dialog", "Кошик"))
    hand.type_in(price, role("dialog", "Кошик"), label("Ціна, грн"))
    hand.tap(role("dialog", "Кошик"), role("button", "Готово"))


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
    log.write(f"# Rehearsal: a paper return naming who took it; a paper sale naming a person who has left the store"
              f"\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way "
              "out of the compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, "
              f"on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, "
              "opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; a sale to return --------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; the owner sells «Лоран бежевий» M at MAIN")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        beige, beige_m = goods.size("Лоран бежевий", "M")
        beige_l = goods.size("Лоран бежевий", "L")[1]
        owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": beige, "size_id": beige_m, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "1800.00"}], "payment_method": "CASH"}, key=True, expect=201)
        people = server.psql(f"SELECT string_agg(display_name || ' ' || telegram_user_id::text, ', ') FROM app_user "
                             f"WHERE telegram_user_id IN ({SELLER_TG}, {CASHIER_TG});",
                             title="Оксана and Дарина, by name")
        log.check(NAMED in people, f"the sale recorded; {NAMED} is one of MAIN's people (`{people}`)")

        # --- part 2: the return from paper, naming who took it -----------------------------------
        on_paper = kyiv_now() - timedelta(minutes=15)
        at = f"{on_paper:%H:%M}"
        log.write(f"\n# Part 2. Оксана types from paper its return of {at}, the paper naming {NAMED} as who took it")
        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana = hands["oksana"]
        oksana.calls()
        named_paper_return(oksana, f"{BEIGE} · M", "Лоран", NAMED, at)
        oksana.see(text(starts("Повернення записано")))
        kw.pause()
        returned = plain(kw.words(oksana))
        posted = kw.posts(oksana.calls())
        refund = server.psql(
            "SELECT r.during_outage || ' ' || r.total_amount::text || ' ' || took.display_name || ' ' || "
            "typed.display_name || ' ' || to_char(r.outage_taken_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') "
            "FROM refund r\nJOIN app_user took ON took.id = r.outage_taken_by "
            "JOIN app_user typed ON typed.id = r.actor_user_id;",
            title="The return: its mark, sum, who took it by the paper, who typed it, the paper's time")
        log.write(f"\nIt sent {posted}; the return says `{returned[:800]}`")
        log.check(sum(1 for c in posted if c.startswith("POST ") and "refund" in c and c.endswith(" 201")) == 1
                  and f"хто прийняв: {NAMED}" in returned and refund == f"true 1800.00 {NAMED} Оксана {at}",
                  f"recorded once; the return names «хто прийняв: {NAMED}»; the database: taken by {NAMED} on the "
                  f"paper, typed by Оксана (`{refund}`)")

        # --- part 3: a paper sale naming Дарина, who leaves before it is sent ------------------------
        log.write(f"\n# Part 3. Оксана starts a paper sale of {at} naming {NAMED}; the owner takes {NAMED} out of MAIN; "
                  "Оксана sends it")
        kw.opened(oksana)
        named_paper_basket(oksana, beige, beige_l, goods.shared, "1900", NAMED, at)
        server.sh("docker compose run --rm --no-deps api python -m scripts.people remove \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {CASHIER_TG} --store MAIN",
                  title=f"{NAMED} leaves MAIN, on the owner's word")
        oksana.calls()
        oksana.tap(pages.PAY, role("button", "З паперу · Готівка"))
        refused = oksana.see(text(starts(REFUSED[:30])), timeout=20000)
        time.sleep(2)
        kw.pause()
        said = plain(kw.words(oksana))
        posted = kw.posts(oksana.calls())
        sales = server.psql("SELECT count(*) FROM sale;", title="The sales now")
        log.write(f"\nIt sent {posted}; the page says `{said[:900]}`")
        log.check(refused and REFUSED in said and any(c.startswith("POST /api/v1/sales ") and c.endswith(" 422")
                                                      for c in posted) and sales == "1",
                  f"refused (422): «{REFUSED}»; nothing recorded (sales: {sales})")

        # --- part 4: the sheet again; nobody named ------------------------------------------------
        log.write("\n# Part 4. Оксана opens the sheet again, then «Не вказано» and sends again")
        oksana.tap(css(".paper-series"))
        oksana.settled(PAPER)
        time.sleep(2)
        sheet = plain(oksana.phones.do("text", phone="oksana", loc=[PAPER]))
        oksana.tick(PAPER, role("radio", "Не вказано"))
        oksana.tap(PAPER, role("button", "Готово"))
        oksana.calls()
        oksana.tap(pages.PAY, role("button", "З паперу · Готівка"))
        oksana.see(text(starts("Продаж записано")))
        kw.pause()
        receipt = plain(kw.words(oksana))
        posted = kw.posts(oksana.calls())
        sale = server.psql(
            "SELECT s.during_outage || ' ' || coalesce(sold.display_name, 'nobody') || ' ' || typed.display_name || "
            "' ' || to_char(s.outage_sold_at AT TIME ZONE 'Europe/Kyiv', 'HH24:MI') || ' ' || s.total::text "
            "FROM sale s\nLEFT JOIN app_user sold ON sold.id = s.outage_sold_by "
            "JOIN app_user typed ON typed.id = s.seller_user_id WHERE s.during_outage;",
            title="The paper sale: its mark, who sold by the paper, who typed it, the paper's time, its sum")
        log.write(f"\nThe sheet: `{sheet[:600]}`\n\nIt sent {posted}; its receipt: `{receipt[:700]}`")
        log.check(NAMED not in sheet and "Не вказано" in sheet,
                  f"the sheet opened again after the refusal no longer offers {NAMED}: `{sheet[:300]}`")
        log.check(sum(1 for c in posted if c.startswith("POST /api/v1/sales ") and c.endswith(" 201")) == 1
                  and sale == f"true nobody Оксана {at} 1900.00" and f"продавець: {NAMED}" not in receipt,
                  f"sent again with nobody named: recorded once, marked, typed by Оксана, the paper's time kept "
                  f"(`{sale}`)")

        # --- part 5: the app opened again; the till's paper switch on --------------------------------
        log.write("\n# Part 5. Оксана's app opened again from the bot; «Продати», «Вношу продаж з паперу»; the sheet")
        kw.opened(oksana)
        oksana.calls()
        oksana.till()
        oksana.tap(role("group", "Продаж, повернення або внесок"), role("button", "Продати"))
        oksana.tick(label("Вношу продаж з паперу"))
        if not oksana.see(PAPER, timeout=3000):
            oksana.tap(css(".paper-series"))
        oksana.settled(PAPER)
        time.sleep(2)
        fresh = plain(oksana.phones.do("text", phone="oksana", loc=[PAPER]))
        asked = [c for c in oksana.calls() if "/sellers" in c]
        log.write(f"\nIt asked {asked}; the sheet: `{fresh[:600]}`")
        log.check(NAMED not in fresh and "Не вказано" in fresh and any(c.endswith(" 200") for c in asked),
                  f"opened again, the till reads the list anew and no longer offers {NAMED}")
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

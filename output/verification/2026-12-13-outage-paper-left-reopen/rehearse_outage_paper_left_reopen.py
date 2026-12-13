"""A return of a sale paid by transfer, typed from paper after the drawer's
close and naming a person who has left the store: refused, then the app
opened again. The items two runs of the same night left: the app opened
again on the return's screen (outage-paper-left-more-rehearsal-2026-12-13-
report.md, «Not rehearsed»; at the till that read the list anew) and a
return by transfer from paper after a close (outage-paper-card-back-
rehearsal-2026-12-13-report.md), on one server at main's code.

The rules: a return from paper may name who took it, a person of the store
from a list (ADR-0021); the check and the list are one function (ADR-0013
§5.3, G4); naming someone else is refused, nothing recorded; a return
offers the sale's own way; what is typed from paper is dated the day it is
typed, its money in the drawer's period it is typed in (ADR-0013 §5.1); a
close shows the transfer's sum beside the cash, and asks a reason for cash
alone (owner, answer 11; G41):

1. Through the API, before any count, the owner sells «Лоран бежевий» M at
   MAIN, 1 800, by transfer. Оксана makes MAIN's first count, 1 000, moved
   a business day back.
2. On paper during an outage, a quarter of an hour back: the sale returned,
   1 800 sent back by transfer, Дарина named as who took it.
3. Before the paper is typed, Оксана closes the drawer counting 1 000.
4. The owner takes Дарина out of MAIN. Ніна types the paper naming her:
   refused. She opens the app again and starts again: Дарина no longer
   offered? «Не вказано»: recorded once?
5. The next evening (the closes moved a business day back again), Оксана
   counts 1 000 again: «Переказ» −1 800 beside the drawer, nothing asked?

No outage is staged: the paper says «Сервер не відповідав». Everything runs
in the Compose project `birka-kept-check`, Caddy on this Mac's loopback
(58280/58643), the phones' server on 58992. The phones are headless
Chromium pages, a Pixel 7's screen in Kyiv's time, each with its own
storage, opened without a Telegram version. Test secrets are made for the
run and kept out of the log. This project's images are removed at the end;
the build cache stays.

Usage: rehearse_outage_paper_left_reopen.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import json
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


# The return and the payment naming a person who left, of the same night,
# and through it the till's run, the paper that names and the runs before.
lm = _load("outage_paper_left_more",
           HERE.parent / "2026-12-13-outage-paper-left-more/rehearse_outage_paper_left_more.py")
pl, pn, op, bc, kr, kw, pages = lm.pl, lm.pn, lm.op, lm.bc, lm.kr, lm.kw, lm.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, CASHIER_TG, NINA_TG = (kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG,
                                                              kr.CASHIER_TG, kr.NINA_TG)
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-outage-paper-left-reopen-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = lm.bs.asp.ksc.WORK = lm.bs.WORK = lm.bsp.WORK = lm.bsm.WORK = WORK
bc.bos.WORK = bc.WORK = op.WORK = lm.oe.WORK = lm.orp.WORK = lm.oc.WORK = pn.WORK = pl.WORK = lm.WORK = WORK
PAPER, plain, NAMED, BEIGE, REFUSED = op.PAPER, op.plain, pn.NAMED, pl.BEIGE, lm.REFUSED
RETURN_PRESS, return_unpressed, DAY_BACK = lm.RETURN_PRESS, lm.return_unpressed, bc.DAY_BACK


def return_again(hand: Hand, model_size: str, search: str, at: str) -> str:
    """The till's «Повернути», the sale found, «Вношу повернення з паперу»;
    the sheet read; «Сервер не відповідав», «Не вказано», the paper's time,
    its one unit, the press. The sheet's words."""
    hand.till()
    hand.tap(role("group", "Продаж, повернення або внесок"), role("button", "Повернути"))
    hand.type_in(search, role("searchbox", "Що повертають?"))
    hand.press(loc=[role("searchbox", "Що повертають?")], key="Enter")
    hand.tap(role("button", starts(f"Оформити повернення: {model_size},")), ["first"])
    hand.tick(label("Вношу повернення з паперу"))
    if not hand.see(PAPER, timeout=3000):
        hand.tap(css(".paper-series"))
    hand.settled(PAPER)
    time.sleep(2)
    sheet = plain(hand.phones.do("text", phone=hand.phone, loc=[PAPER]))
    hand.tick(PAPER, role("radio", "Сервер не відповідав"))
    hand.tick(PAPER, role("radio", "Не вказано"))
    hand.tap(PAPER, role("button", "Готово"))
    hand.type_in(at, label("Час з паперу"))
    hand.tap(css(".line-return"), role("button", "Цілі: більше"))
    hand.tap(RETURN_PRESS)
    return sheet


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
    log.write(f"# Rehearsal: a transfer sale's return typed from paper after the close, naming a person who has "
              f"left: refused, then the app opened again\n\nOne server at main, `{new}`; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; "
              "test secrets, the tests' fake bot token; no way out of the compose network but Caddy's loopback. The "
              f"phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen "
              "in Kyiv's time, each with its own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; a transfer sale; MAIN's first count -----------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; a sale by transfer; MAIN's first count, a business day "
                  "back")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        beige, beige_m = goods.size("Лоран бежевий", "M")
        owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": beige, "size_id": beige_m, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "1800.00"}], "payment_method": "TRANSFER"}, key=True, expect=201)

        def closes(title: str) -> str:
            return server.psql("SELECT coalesce(string_agg(CASE WHEN is_opening THEN 'opening ' || counted::text "
                               "ELSE counted::text || ' of ' || expected::text || ' (' || difference::text || ')' END, "
                               f"', ' ORDER BY number), '-') FROM cash_close WHERE store_id = '{goods.main}';",
                               title=title)

        def last_close() -> dict:
            got = owner.get(f"/api/v1/cash/closes?store_id={goods.main}")["items"][0]
            return {k: got.get(k) for k in ("number", "expected", "counted", "difference", "card", "transfer",
                                            "reason_required")}

        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("nina", NINA_TG, "Ніна")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana, nina = hands["oksana"], hands["nina"]
        first = bc.count_drawer(oksana, True, "1000")
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        log.write(f"\nThe closes now: `{moved}`")
        log.check("Перший підрахунок записано" in first,
                  f"the transfer sale recorded; {kyiv_now():%H:%M} MAIN's first count, 1 000, a business day back")

        # --- part 2/3: the paper; the close before it is typed ------------------------------------------
        at = f"{kyiv_now() - timedelta(minutes=15):%H:%M}"
        log.write(f"\n# Part 2. On paper during an outage at {at}: the sale returned, 1 800 sent back by transfer, "
                  f"{NAMED} named as who took it. Nothing typed yet.")
        log.write("\n# Part 3. Before typing the paper, Оксана closes the drawer, counting 1 000")
        kw.opened(oksana)
        before = plain(bc.count_drawer(oksana, False, "1000"))
        made = closes("MAIN's closes after the first evening")
        log.write(f"\nHer close: `{before[:600]}`\n\nThrough the API: {json.dumps(last_close(), ensure_ascii=False)}")
        log.check("Збіглося до копійки" in before and "Переказ 0,00 грн" in before
                  and made == "opening 1000.00, 1000.00 of 1000.00 (0.00)",
                  f"the close before the paper: «Збіглося до копійки», «Переказ 0,00 грн»; nothing asked (`{made}`)")

        # --- part 4: Дарина leaves; refused; the app opened again ------------------------------------------
        log.write(f"\n# Part 4. The owner takes {NAMED} out of MAIN; Ніна types the paper naming her; then opens the "
                  "app again and starts again")
        kw.opened(nina)
        return_unpressed(nina, f"{BEIGE} · M", "Лоран", NAMED, at)
        server.sh("docker compose run --rm --no-deps api python -m scripts.people remove \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {CASHIER_TG} --store MAIN",
                  title=f"{NAMED} leaves MAIN, on the owner's word")
        nina.calls()
        nina.tap(RETURN_PRESS)
        refused = nina.see(text(starts(REFUSED[:25])), timeout=20000)
        time.sleep(2)
        said = plain(kw.words(nina))
        first_try = kw.posts(nina.calls())
        kw.opened(nina)
        sheet = return_again(nina, f"{BEIGE} · M", "Лоран", at)
        nina.see(text(starts("Повернення записано")), timeout=20000)
        time.sleep(2)
        kw.pause()
        returned = plain(kw.words(nina))
        second_try = kw.posts(nina.calls())
        refund = server.psql(
            "SELECT count(*) || ' ' || coalesce(string_agg(during_outage || ' ' || coalesce(outage_taken_by::text, "
            "'nobody') || ' ' || coalesce(payment_method, '-') || ' ' || total_amount::text, ', '), '-') FROM refund;",
            title="The returns: their mark, who took them by the paper, the way, the sum")
        log.write(f"\nPressed, it sent {first_try}; it says `{said[:400]}`\n\nThe app opened again, the sheet: "
                  f"`{sheet[:400]}`\n\nPressed with «Не вказано», it sent {second_try}; it says `{returned[:500]}`\n\n"
                  f"The database: `{refund}`")
        log.check(refused and REFUSED in said and any("/refunds" in c and c.endswith(" 422") for c in first_try),
                  f"naming {NAMED}: refused (422), «{REFUSED}», nothing recorded")
        log.check(NAMED not in sheet and "Не вказано" in sheet,
                  f"the app opened again: the sheet no longer offers {NAMED}")
        log.check(sum(1 for c in second_try if "/refunds" in c and c.endswith(" 201")) == 1
                  and refund == "1 true nobody TRANSFER 1800.00" and "під час збою" in returned,
                  "«Не вказано»: one return recorded, marked, by transfer, naming nobody")

        # --- part 5: the next evening's close -----------------------------------------------------------
        log.write("\n# Part 5. The next evening: Оксана counts 1 000 again")
        moved = server.psql(DAY_BACK, title="Staged: the closes moved one business day back again")
        log.write(f"\nMAIN's closes now: `{moved}`")
        kw.opened(oksana)
        after = plain(bc.count_drawer(oksana, False, "1000"))
        made = closes("MAIN's closes after the next evening")
        next_close = last_close()
        log.write(f"\nHer close: `{after[:600]}`\n\nThrough the API: {json.dumps(next_close, ensure_ascii=False)}")
        log.check("Збіглося до копійки" in after and "Переказ −1 800,00 грн" in after
                  and "Чому не збігається" not in after
                  and made == "opening 1000.00, 1000.00 of 1000.00 (0.00), 1000.00 of 1000.00 (0.00)"
                  and next_close["transfer"]["went_out"] == "1800.00" and next_close["transfer"]["net"] == "-1800.00",
                  "the next close: «Збіглося до копійки», «Переказ −1 800,00 грн» beside the drawer; nothing asked "
                  f"(`{made}`)")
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

"""A blocked store, a delivery and a correction kept there: the gap the
blocked store's order-step run the same evening left (blocked-order-step-
rehearsal-2026-12-12-report.md, «Not rehearsed»), on one server at main's
code.

The server runbook says a blocked store holds a phone's kept operation there
until it trades again (owner, 2026-10-08). A sale, a return and an order's
«Відправлено» were rehearsed that way the same evening. A refusal for a store
that does not trade comes before any lookup (`authz/scope.py`,
`STORE_NOT_TRADING`), saying nothing of what was recorded, so a delivery and
a correction should be held the same way:

1. Goods of SECOND's own warehouse, through the API: Ліна, a manager of
   SECOND, takes two Марсель 48 into it.
2. With no network: Зоряна, a seller of SECOND alone, records a delivery of
   two more Марсель 48 there («Прийшов товар»); Ліна writes one off as lost
   («Виправити залишок», «Втрачено»). Both kept. The owner blocks SECOND
   (with a reason).
3. Back on the network, each page sends its own: refused and kept? Opened
   again: the block's plate, the operation still kept?
4. The owner lets SECOND trade again. Each app opened in SECOND sends its own
   once: three Марсель 48 there.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_blocked_delivery_correction.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The blocked store's order step of the same evening, and through it its two
# more kinds, its people, its invoice, and the 2026-12-07 kept-work script:
# the project, install, people, phones, the block, the delivery's and the
# correction's screens.
bos = _load("blocked_order_step", HERE.parent / "2026-12-12-blocked-order-step/rehearse_blocked_order_step.py")
bsm, bsp, bs, kr, kw, pages = bos.bsm, bos.bsp, bos.bs, bos.kr, bos.kw, bos.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
assert kr.JOURNALS["receipt"] == "receipt-pending" and kr.JOURNALS["adjustment"] == "adjustment-pending"
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, ZORIANA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.ZORIANA_TG
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-blocked-delivery-1212f"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bos.WORK = WORK
set_state, reopened, tabs, BLOCKED_WORDS = bsp.set_state, bsp.reopened, bsp.tabs, bsp.BLOCKED_WORDS
MARCEL, CHILD = kr.MARCEL, kr.CHILD


def is_receipt(call: str) -> bool:
    return call.startswith("POST /api/v1/inventory/receipts ")


def is_adjustment(call: str) -> bool:
    return call.startswith("POST /api/v1/inventory/adjustments ")


def counts(server: Server, second: str, title: str) -> tuple[str, str]:
    """SECOND's deliveries and corrections, as the database has them."""
    row = server.psql(f"SELECT (SELECT count(*) FROM goods_receipt WHERE receiving_store_id = '{second}') || ' ' || "
                      f"(SELECT count(*) FROM stock_adjustment WHERE acting_store_id = '{second}');",
                      title=title).strip().split()
    return row[0], row[1]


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
    log.write(f"# Rehearsal: a blocked store, a delivery and a correction kept there\n\nOne server at main, `{new}`; "
              f"started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on "
              f"127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of the compose "
              f"network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on "
              f"127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, opened "
              "without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; SECOND's own goods ----------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; two Марсель 48 in SECOND's own warehouse")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        # SECOND's own warehouse takes goods only from someone of SECOND
        # directly (blocked-store-more's first run): Ліна, a manager of SECOND.
        server.sh("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
                  f"  --approved-by {OWNER_TG} --telegram-user-id {bsp.LINA_TG} --store SECOND --role MANAGER "
                  "--name \"Ліна\"", title="Install step 7 again: Ліна, a manager of SECOND")
        lina_api = Phone(bsp.LINA_TG, "Ліна")
        goods.receive("Марсель чорний", "48", 2, store=goods.second, at=goods.child, by=lina_api)
        _, size = goods.size("Марсель чорний", "48")

        def there(title: str) -> int:
            return bos_on_hand(server, goods.child, size, title)

        before = there("Марсель 48 in SECOND's own warehouse")
        made = counts(server, goods.second, "SECOND's deliveries and corrections")
        log.write("\nUsed through the API: three models; deliveries into «Спільний склад»; Ліна takes two Марсель 48 "
                  "into «Власний склад другого магазину».")
        log.check(before == 2 and made == ("1", "0"),
                  f"two Марсель 48 in SECOND's own warehouse; SECOND's deliveries and corrections: {made}")

        # --- part 2: kept; SECOND blocked -------------------------------------------
        log.write("\n# Part 2. With no network: Зоряна's delivery of two, Ліна's correction of one lost; the owner "
                  "blocks SECOND")
        phones = Phones(log)
        for key, tg, name in (("zoriana", ZORIANA_TG, "Зоряна"), ("lina", bsp.LINA_TG, "Ліна")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        zoriana, lina = hands["zoriana"], hands["lina"]
        kw.opened(zoriana)
        kw.opened(lina)
        kr.receive(zoriana, "Марсель", MARCEL, "48", 2, warehouse=CHILD, offline=True)
        kr.correct(lina, "Марсель", MARCEL, "48", CHILD, 1, offline=True)
        log.check(kr.shown_kept(zoriana, "receipt") and kr.keeping(zoriana, "receipt")
                  and kr.shown_kept(lina, "adjustment") and kr.keeping(lina, "adjustment")
                  and there("Марсель 48 there with both kept") == before,
                  f"{kyiv_now():%H:%M:%S} kept: «{kr.HEADINGS['receipt']}» on Зоряна's page, "
                  f"«{kr.HEADINGS['adjustment']}» on Ліна's; the server holds neither: "
                  f"{[('Зоряна', kw.keeps(zoriana)), ('Ліна', kw.keeps(lina))]}")
        log.write(f"\nЗоряна's page: `{kw.words(zoriana)[:700]}`\n\nЛіна's page: `{kw.words(lina)[:700]}`")
        blocked = set_state(owner, goods.second, "BLOCKED", "Перевірка в магазині у ТЦ")
        state_now = next(s["state"] for s in owner.get("/api/v1/me")["stores"] if s["code"] == "SECOND")
        log.write(f"\nThe block's answer: {bs.answer(blocked)}\n\nSECOND, as the server has it: {state_now}")
        log.check(blocked.status_code == 200 and state_now == "BLOCKED", "the owner blocks SECOND, with a reason")

        # --- part 3: back on the network; opened again -------------------------------
        log.write("\n# Part 3. Each page back on the network, then opened again")
        for hand, name, kind, sent_by in ((zoriana, "Зоряна", "receipt", is_receipt),
                                          (lina, "Ліна", "adjustment", is_adjustment)):
            sent, told, kept_now = bsm.back_on(hand, name, sent_by, log)
            log.check(sum(1 for c in sent if sent_by(c)) == 1 and any(c.endswith(" 403") for c in sent if sent_by(c))
                      and there(f"Марсель 48 there after {name}'s page") == before,
                      f"{name}'s {kind} sent once and refused (403): nothing recorded; sent {sent}")
            log.check(kr.JOURNALS[kind] in kept_now and any(BLOCKED_WORDS in t for t in told),
                      f"her phone keeps it and says «{BLOCKED_WORDS}»: {told[:4]}")
            again = reopened(hand)
            log.write(f"\n{name}'s app opened again: `{again[:700]}`\n\nIts sections: {tabs(hand)}")
            log.check("Магазин заблоковано власником з" in again and kr.JOURNALS[kind] in kw.keeps(hand),
                      f"{name}'s app, opened again, shows SECOND's plate, «Магазин заблоковано власником з …»; her "
                      f"phone still keeps the {kind}")

        # --- part 4: SECOND trades again -----------------------------------------------
        log.write("\n# Part 4. The owner lets SECOND trade again; each app opened in SECOND")
        active = set_state(owner, goods.second, "ACTIVE", "Перевірку закінчено")
        log.write(f"\nThe answer: {bs.answer(active)}")
        done = {}
        for hand, name, kind, sent_by in ((zoriana, "Зоряна", "receipt", is_receipt),
                                          (lina, "Ліна", "adjustment", is_adjustment)):
            hand.calls()
            kw.opened(hand)
            done[name] = bsm.settled(hand, kr.JOURNALS[kind])
            posted = kw.posts(hand.calls())
            log.write(f"\n{name}'s app sent {posted}; it says `{kw.words(hand)[:500]}`")
            done[name] = done[name] and sum(1 for c in posted if sent_by(c)) <= 1
        after = there("Марсель 48 there after both apps")
        made_after = counts(server, goods.second, "SECOND's deliveries and corrections after both apps")
        log.write(f"\nМарсель 48 in SECOND's own warehouse: {after}; SECOND's deliveries and corrections: {made_after}")
        log.check(active.status_code == 200 and all(done.values()) and after == before + 2 - 1
                  and made_after == ("2", "1"),
                  "SECOND trades again; opened there, each app sends its own once by itself: the delivery of two and "
                  f"the correction of one, each recorded once, {after} there; the phones keep nothing: {done}")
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


def bos_on_hand(server: Server, location: str, size: str, title: str) -> int:
    """What a warehouse holds of a size (the two-warehouse return's way)."""
    return int(server.psql(f"SELECT coalesce(sum(quantity), 0) FROM inventory WHERE location_id = '{location}' "
                           f"AND size_id = '{size}';", title=title).strip())


if __name__ == "__main__":
    sys.exit(main())

"""A set-off and a write-off kept on phones, each on a supplier's invoice made
since the backup, across going back whole: the gap the payments' run the same
evening left (kept-payments-rehearsal-2026-12-12-report.md, «Not
rehearsed»), on the same server at main's code.

Before the night the owner adds «Зоря» and «Фортуна» to MAIN and returns two
of «Лоран шоколад» L from «Спільний склад» to «Зоря». After it she records an
invoice of 3 000 on «Зоря» and one of 2 000 on «Фортуна». Each is then done
with no network, from the invoice's card, «Дії з накладною»:

S. **A set-off.** Олена, a manager of MAIN, counts the return against
   «Зоря»'s invoice for 1 000 («Зарахувати повернення»).
W. **A write-off.** The owner writes off what «Фортуна»'s invoice owes
   («Списати залишок»), saying why.

Going back whole loses both invoices; the return stays. A set-off and a
write-off each look their invoice up first (`suppliers/invoices.py`,
`set_off`, `write_off`: `_locked`), before their command's lookup, saying
nothing of what was recorded, so each phone should keep its own, as a
payment on an invoice made since is kept (kept-payments, 2026-12-12; owner
pack № 93's (а)). The owner's words after three checks are observed (a
manager was told «Зверніться до менеджера»). What Олена's «Сьогодні» shows
while hers waits is read, not assumed.

A supplier's kept operations are checked by their button alone (G11): back
on the network, each page sends nothing by itself until its «Перевірити
результат заліку» / «… списання» is pressed, as its words ask.

The server is installed at main, used through the API (the 2026-12-07
script's goods and people), takes a night, and goes back whole to it by the
server runbook's block as printed. Nothing typed since the night is listed
at its `# here` lines: the lost invoices are the case.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_kept_set_off_write_off.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# The payments' pair of the same evening, and through it the invoices' pair,
# the correction and expense pair, the 2026-12-12 collect pair and the
# 2026-12-10 and 2026-12-07 kept-work scripts: the project, ports, phones,
# the night, going back.
kp = _load("kept_payments", HERE.parent / "2026-12-12-kept-payments/rehearse_kept_payments.py")
ki, kce, kcp, ksc, kr, kw, pages = kp.ki, kp.kce, kp.kcp, kp.ksc, kp.kr, kp.kw, kp.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, OLENA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.OLENA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, state, running = kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-set-off-1212e"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = kcp.WORK = kce.WORK = ki.WORK = kp.WORK = WORK
NIGHT = ksc.NIGHT
SET_OFF_AT, WRITE_OFF_AT = "Зоря", "Фортуна"
RETURNED = ("Лоран шоколад", "L", 2)
WHY = "Постачальник пробачив борг"

# A set-off and a write-off as kinds of the 2026-12-07 script: in the
# invoices' journal (suppliers/kept.ts: «Залік ще не підтверджено»,
# «Перевірити результат заліку»; «Списання …»), checked by their button
# alone (G11).
for kind, what, check in (("set-off", "Залік", "Перевірити результат заліку"),
                          ("write-off", "Списання", "Перевірити результат списання")):
    kr.HEADINGS[kind] = f"{what} ще не підтверджено"
    kr.CHECKS[kind] = check
    kr.JOURNALS[kind] = "supplier-invoice-pending"
    kr.PATHS[kind] = "POST /api/v1/supplier-invoices/"
    kr.BUTTON_ALONE.add(kind)


def to_card(hand: Hand, supplier: str) -> None:
    """«Гроші» › «Ви винні постачальникам» › «Накладні магазину …»; the
    supplier's row opens its card; «Дії з накладною»."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("article", "Ви винні постачальникам"), role("button", starts("Накладні магазину")))
    hand.see(role("heading", "Накладні"))
    hand.tap(role("article", supplier), css(".order-row"))
    hand.see(role("heading", supplier))
    hand.tap(role("button", "Дії з накладною"))
    # The actions sheet settled first: a tap while it slides in is let go
    # (shared/Sheet.tsx; the first run's, first-run.md).
    kw.sheet(hand, None)


def set_off(hand: Hand, supplier: str, amount: str) -> None:
    """«Зарахувати повернення»: the return chosen, what the supplier counted;
    «Зарахувати … грн» pressed with no network."""
    to_card(hand, supplier)
    hand.tap(role("button", "Зарахувати повернення"))
    sheet = kw.sheet(hand, "Зарахувати повернення")
    hand.tap(sheet, role("radiogroup", "Повернення"), role("radio"), ["first"])
    hand.type_in(amount, sheet, label("Скільки зарахував постачальник, грн"))
    hand.offline(on=True)
    hand.tap(sheet, role("button", starts(f"Зарахувати {amount[0]}")))


def write_off(hand: Hand, supplier: str, why: str) -> None:
    """«Списати залишок»: why; «Так, списати … грн» pressed with no network."""
    to_card(hand, supplier)
    hand.tap(role("button", "Списати залишок"))
    sheet = kw.sheet(hand, starts("Списати залишок"))
    hand.type_in(why, sheet, label("Чому списуємо"))
    hand.offline(on=True)
    hand.tap(sheet, role("button", starts("Так, списати")))


def returned(owner: Phone, goods, supplier: str) -> str:
    model, code, n = RETURNED
    variant, size = goods.size(model, code)
    return owner.ok("POST", "/api/v1/supplier-returns", {
        "command_id": str(uuid.uuid4()), "store_id": goods.main, "location_id": goods.shared,
        "supplier_id": supplier, "lines": [{"product_variant_id": variant, "size_id": size, "quantity": n}],
        "note": "брак шва"}, key=True, expect=201)["id"]


def returns(server: Server, title: str) -> list[str]:
    return [r for r in server.psql(
        "SELECT s.name || ' ' || sum(l.quantity) FROM supplier_return r JOIN supplier s ON s.id = r.supplier_id "
        "JOIN supplier_return_line l ON l.supplier_return_id = r.id GROUP BY s.name ORDER BY s.name;",
        title=title).splitlines() if r]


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
    log.write(f"# Rehearsal: a set-off and a write-off kept on phones across going back whole, each on an invoice "
              f"made since the night\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. "
              f"Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot "
              "token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its "
              "own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed and used; the return; a night -------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`, and used; two of «Лоран шоколад» L returned to "
                  f"«{SET_OFF_AT}»; a night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        set_off_id = goods.supplier(SET_OFF_AT, "0671234569")
        write_off_id = goods.supplier(WRITE_OFF_AT, "0671234568")
        returned(owner, goods, set_off_id)
        log.write(f"\nUsed through the API: three models; deliveries into «Спільний склад»; the owner adds "
                  f"«{SET_OFF_AT}» and «{WRITE_OFF_AT}» to MAIN, and returns two of «Лоран шоколад» L to "
                  f"«{SET_OFF_AT}».")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        at_night = state(server, "What the night holds")
        at_night_returns = returns(server, "What the night holds: returns to suppliers")
        pulled = collect(log, srv, server.infra / "backups", collected_dir, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected_dir)
                  and at_night_returns == [f"{SET_OFF_AT} 2"]
                  and kp.invoices(server, "What the night holds: invoices") == [],
                  f"the owner's computer holds {night}: the return of two to «{SET_OFF_AT}», no invoice; "
                  f"{at_night_returns}")

        # --- part 2: after the night; kept ---------------------------------------
        log.write(f"\n# Part 2. After the night: the owner records «{SET_OFF_AT}»'s invoice of 3 000 and "
                  f"«{WRITE_OFF_AT}»'s of 2 000; kept on the phones, never sent: Олена sets 1 000 of the return off "
                  f"against «{SET_OFF_AT}»'s, the owner writes off «{WRITE_OFF_AT}»'s")
        kp.invoice(owner, goods.main, set_off_id, "3000.00", "накладна № 41")
        kp.invoice(owner, goods.main, write_off_id, "2000.00", "накладна № 42")
        phones = Phones(log)
        for key, tg, name in (("olena", OLENA_TG, "Олена"), ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        olena, her = hands["olena"], hands["owner"]
        kw.opened(olena)
        kw.opened(her, kw.MAIN_DOOR)
        set_off(olena, SET_OFF_AT, "1000")
        write_off(her, WRITE_OFF_AT, WHY)
        log.check(kr.keeping(olena, "set-off") and kr.shown_kept(olena, "set-off")
                  and kr.keeping(her, "write-off") and kr.shown_kept(her, "write-off"),
                  f"{kyiv_now():%H:%M:%S} kept: «Залік ще не підтверджено» on Олена's page, «Списання ще не "
                  f"підтверджено» on the owner's: {[('Олена', kr.keeps(olena)), ('Власниця', kr.keeps(her))]}")
        log.write(f"\nОлена's page: `{kw.words(olena)[:700]}`\n\nThe owner's page: `{kw.words(her)[:700]}`")
        log.check(kp.entries(server, "The entries now") == []
                  and kp.invoices(server, "The invoices now") == [f"{SET_OFF_AT} 3000.00 OPEN",
                                                                  f"{WRITE_OFF_AT} 2000.00 OPEN"],
                  "the server holds both invoices, open, and neither the set-off nor the write-off")

        # --- part 3: going back whole --------------------------------------------
        log.write(f"\n# Part 3. Going back whole on the same server to the night {night}, at main's code, the block "
                  "as printed")
        shutil.copy(ksc.open_night(log, owner_pc, collected_dir, night), server.infra / "backups/birka.dump")
        server.sh(ksc.going_back_whole(srv, new), title="Going back whole, the block (nothing listed at its `# here` "
                                                        "lines: the lost invoices are the case)", timeout=2400, tail=12)
        log.check(running(server)[0] == new and state(server, "What the server holds restored") == at_night
                  and returns(server, "Restored: returns to suppliers") == at_night_returns
                  and kp.invoices(server, "Restored: invoices") == []
                  and kp.entries(server, "Restored: entries") == [],
                  f"the API runs `{new}`; the night's state: the return to «{SET_OFF_AT}», no invoice")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- case S: the set-off ---------------------------------------------------
        log.write(f"\n# Case S. Олена's page back on the network: her set-off on «{SET_OFF_AT}»'s invoice, made since")
        sent, told, kept_now = kr.back_on(olena, "Олена", "set-off", log)
        log.write(f"\nОлена's page: `{kw.words(olena)[:900]}`")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/set-offs" in c) == 1
                  and any(c.endswith(" 404") for c in sent)
                  and kp.entries(server, "The entries after Олена's page") == [],
                  f"her set-off sent once, at her press, and refused (404, the invoice unknown): nothing recorded; "
                  f"sent {sent}")
        log.check("supplier-invoice-pending" in kept_now and kr.shown_kept(olena, "set-off", timeout=5000),
                  f"her phone keeps it and waits, «Залік ще не підтверджено»; it says {told[:3]}")
        # What she can open while it waits is read, not assumed: «Накладні»
        # puts the menu aside (kept-payments); «← Гроші», then «Сьогодні».
        olena.tap(role("button", "Гроші"), ["first"])
        olena.see(role("navigation", "Розділи"))
        tabs = kp.kce_tabs(olena)
        # «Сьогодні» opened only where it can be pressed (the second run
        # tapped it disabled; second-run.md).
        if "Сьогодні" in tabs:
            olena.tap(role("navigation", "Розділи"), role("button", "Сьогодні"))
            today = kw.words(olena)
        else:
            today = "(«Сьогодні» cannot be pressed)"
        log.write(f"\nОлена's sections while it waits, from «Гроші»: {tabs}\n\nHer «Сьогодні»: `{today[:900]}`")
        log.check(bool(tabs) and "supplier-invoice-pending" in kr.keeps(olena),
                  f"«← Гроші» leads out of «Накладні» while it waits; «Сьогодні» is read; still kept: {tabs}")

        # --- case W: the write-off ---------------------------------------------------
        log.write(f"\n# Case W. The owner's page back on the network: her write-off of «{WRITE_OFF_AT}»'s invoice, "
                  "made since")
        sent, told, kept_now = kr.back_on(her, "Власниця", "write-off", log)
        log.write(f"\nThe owner's page: `{kw.words(her)[:900]}`")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/write-off" in c) == 1
                  and any(c.endswith(" 404") for c in sent)
                  and kp.entries(server, "The entries after the owner's page") == [],
                  f"her write-off sent once, at her press, and refused (404, the invoice unknown): nothing recorded; "
                  f"sent {sent}")
        log.check("supplier-invoice-pending" in kept_now and kr.shown_kept(her, "write-off", timeout=5000),
                  f"her phone keeps it and waits, «Списання ще не підтверджено»; it says {told[:3]}")
        checks = kr.pressed(her, "write-off", 3)
        log.write(f"\n«{kr.CHECKS['write-off']}» pressed three times more, as its words ask: {checks}")
        log.check(len(checks) == 3 and all(any("/write-off" in c for c in sent_) for sent_, _ in checks)
                  and "supplier-invoice-pending" in kr.keeps(her),
                  f"each check asks again and is refused; still kept; the third says: {checks[-1][1][:300]}")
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

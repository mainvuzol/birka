"""Two payments on suppliers' invoices kept on phones across going back whole:
the gap the invoices' run the same day left (kept-invoices-rehearsal-2026-12-
12-report.md, «Not rehearsed»), on the same server at main's code.

The owner adds the suppliers «Зоря» and «Фортуна» to MAIN and records an
invoice of 3 000 on «Зоря» before the night, and one of 4 000 on «Фортуна»
after it. Two managers of MAIN each pay with no network, from the invoice's
tag on «Накладні»:

S. **On «Фортуна»'s invoice, made after the night.** Лариса pays all of it.
   Going back whole loses the invoice. A payment's refusal for an unknown
   invoice comes before its command's lookup (`suppliers/invoices.py`,
   `pay`: `_locked`), saying nothing of what was recorded, so the phone
   should keep it, as an expense on a close going back lost is kept
   (kept-expense-close, 2026-12-12; owner pack № 93's (а)). Its words are
   observed; what its sections show while it waits is read, not assumed.
N. **On «Зоря»'s invoice, held by the night.** Олена pays 1 000 of it. It
   should be recorded once: 2 000 owed.

A supplier's kept operations are checked by their button alone (G11): back
on the network, each page sends nothing by itself until its «Перевірити
результат оплати» is pressed, as its words ask.

The server is installed at main, used through the API (the 2026-12-07
script's goods and people), takes a night, and goes back whole to it by the
server runbook's block as printed. Nothing typed since the night is listed
at its `# here` lines: the lost invoice is the case.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_kept_payments.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The invoices' pair of the same day, and through it the correction and
# expense pair, the 2026-12-12 collect pair and the 2026-12-10 and 2026-12-07
# kept-work scripts: the project, ports, phones, the night, going back.
ki = _load("kept_invoices", HERE.parent / "2026-12-12-kept-invoices/rehearse_kept_invoices.py")
kce, kcp, ksc, kr, kw, pages = ki.kce, ki.kcp, ki.ksc, ki.kr, ki.kw, ki.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, LARYSA_TG, OLENA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.LARYSA_TG, kr.OLENA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, state, running = kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-payments-1212d"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = kcp.WORK = kce.WORK = ki.WORK = WORK
NIGHT = ksc.NIGHT
HELD, SINCE = "Зоря", "Фортуна"

# A payment as a kind of the 2026-12-07 script: in the invoices' journal
# (suppliers/kept.ts: «Оплату ще не підтверджено», «Перевірити результат
# оплати»), checked by its button alone (G11).
kr.HEADINGS["payment"] = "Оплату ще не підтверджено"
kr.CHECKS["payment"] = "Перевірити результат оплати"
kr.JOURNALS["payment"] = "supplier-invoice-pending"
kr.PATHS["payment"] = "POST /api/v1/supplier-invoices/"
kr.BUTTON_ALONE.add("payment")


def invoice(owner: Phone, store: str, supplier: str, amount: str, note: str) -> str:
    return owner.ok("POST", "/api/v1/supplier-invoices", {
        "command_id": str(uuid.uuid4()), "store_id": store, "supplier_id": supplier, "amount": amount,
        "paid_now": "0.00", "note": note}, expect=201)["id"]


def pay(hand: Hand, supplier: str, keys: str | None) -> None:
    """«Гроші» › «Ви винні постачальникам» › «Накладні магазину …»; the
    supplier's tag, its «Сплатити»; the sum keyed in, or «Увесь залишок …»;
    «Сплатити … грн» pressed with no network."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("article", "Ви винні постачальникам"), role("button", starts("Накладні магазину")))
    hand.see(role("heading", "Накладні"))
    hand.tap(role("article", supplier), role("button", "Сплатити"))
    hand.see(role("group", "Оплата"))
    if keys is None:
        hand.tap(role("button", starts("Увесь залишок ")))
    else:
        for key in keys:
            hand.tap(css(".keypad"), role("button", key))
    hand.offline(on=True)
    hand.tap(role("group", "Оплата"), role("button", starts("Сплатити ")))


def entries(server: Server, title: str) -> list[str]:
    return [r for r in server.psql(
        "SELECT s.name || ' ' || e.kind || ' ' || e.amount FROM supplier_invoice_entry e "
        "JOIN supplier_invoice i ON i.id = e.invoice_id JOIN supplier s ON s.id = i.supplier_id "
        "ORDER BY s.name, e.amount;", title=title).splitlines() if r]


def invoices(server: Server, title: str) -> list[str]:
    return [r for r in server.psql(
        "SELECT s.name || ' ' || i.amount || ' ' || i.status FROM supplier_invoice i "
        "JOIN supplier s ON s.id = i.supplier_id ORDER BY s.name;", title=title).splitlines() if r]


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
    log.write(f"# Rehearsal: two payments on suppliers' invoices kept on phones across going back whole, one on an "
              f"invoice made since the night\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} "
              f"Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' "
              "fake bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium "
              f"pages (`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each "
              "with its own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed and used; «Зоря»'s invoice; a night ----------------
        log.write(f"\n# Part 1. Installed at main, `{new}`, and used; «{HELD}»'s invoice of 3 000; a night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        held_id = goods.supplier(HELD, "0671234569")
        since_id = goods.supplier(SINCE, "0671234568")
        invoice(owner, goods.main, held_id, "3000.00", "накладна № 31")
        log.write(f"\nUsed through the API: three models; deliveries into «Спільний склад»; the owner adds «{HELD}» "
                  f"and «{SINCE}» to MAIN, and records «{HELD}»'s invoice of 3 000.")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        at_night = state(server, "What the night holds")
        at_night_invoices = invoices(server, "What the night holds: invoices")
        pulled = collect(log, srv, server.infra / "backups", collected_dir, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected_dir)
                  and at_night_invoices == [f"{HELD} 3000.00 OPEN"]
                  and entries(server, "What the night holds: entries") == [],
                  f"the owner's computer holds {night}: «{HELD}»'s invoice of 3 000, open, nothing paid; "
                  f"{at_night_invoices}")

        # --- part 2: after the night; kept ---------------------------------------
        log.write(f"\n# Part 2. After the night: the owner records «{SINCE}»'s invoice of 4 000; kept on the phones, "
                  f"never sent: Лариса pays all of «{SINCE}»'s, Олена 1 000 of «{HELD}»'s")
        invoice(owner, goods.main, since_id, "4000.00", "накладна № 12")
        phones = Phones(log)
        for key, tg, name in (("larysa", LARYSA_TG, "Лариса"), ("olena", OLENA_TG, "Олена")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        larysa, olena = hands["larysa"], hands["olena"]
        pay(larysa, SINCE, None)
        pay(olena, HELD, "1000")
        log.check(kr.keeping(larysa, "payment") and kr.shown_kept(larysa, "payment")
                  and kr.keeping(olena, "payment") and kr.shown_kept(olena, "payment"),
                  f"{kyiv_now():%H:%M:%S} kept: «Оплату ще не підтверджено» on both pages: "
                  f"{[('Лариса', kr.keeps(larysa)), ('Олена', kr.keeps(olena))]}")
        log.write(f"\nЛариса's page: `{kw.words(larysa)[:700]}`\n\nОлена's page: `{kw.words(olena)[:700]}`")
        # In the order psql lists them (the first run had them the other way;
        # first-run.md).
        log.check(entries(server, "The entries now") == []
                  and invoices(server, "The invoices now") == [f"{HELD} 3000.00 OPEN", f"{SINCE} 4000.00 OPEN"],
                  f"the server holds both invoices, open, and neither payment")

        # --- part 3: going back whole --------------------------------------------
        log.write(f"\n# Part 3. Going back whole on the same server to the night {night}, at main's code, the block "
                  "as printed")
        shutil.copy(ksc.open_night(log, owner_pc, collected_dir, night), server.infra / "backups/birka.dump")
        server.sh(ksc.going_back_whole(srv, new), title="Going back whole, the block (nothing listed at its `# here` "
                                                        "lines: the lost invoice is the case)", timeout=2400, tail=12)
        log.check(running(server)[0] == new and state(server, "What the server holds restored") == at_night
                  and invoices(server, "Restored: invoices") == at_night_invoices
                  and entries(server, "Restored: entries") == [],
                  f"the API runs `{new}`; the night's state: «{HELD}»'s invoice alone, nothing paid")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- case S: on «Фортуна»'s ------------------------------------------------
        log.write(f"\n# Case S. Лариса's page back on the network: her payment on «{SINCE}»'s invoice, made since")
        sent, told, kept_now = kr.back_on(larysa, "Лариса", "payment", log)
        words_s = kw.words(larysa)
        log.write(f"\nЛариса's page: `{words_s[:900]}`")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/payments" in c) == 1
                  and any(c.endswith(" 404") for c in sent)
                  and entries(server, "The entries after Лариса's page") == [],
                  f"her payment sent once, at her press, and refused (404, the invoice unknown): nothing recorded; "
                  f"sent {sent}")
        log.check("supplier-invoice-pending" in kept_now and kr.shown_kept(larysa, "payment", timeout=5000),
                  f"her phone keeps it and waits, «Оплату ще не підтверджено»; it says {told[:3]}")
        checks = kr.pressed(larysa, "payment", 3)
        log.write(f"\n«{kr.CHECKS['payment']}» pressed three times more, as its words ask: {checks}")
        log.check(len(checks) == 3 and all(any("/payments" in c for c in sent_) for sent_, _ in checks)
                  and "Зверніться до менеджера" in checks[-1][1] and "supplier-invoice-pending" in kr.keeps(larysa),
                  "each check asks again and is refused; by the third, «Зверніться до менеджера»; still kept")
        # What it holds while it waits is read, not assumed (the expense's
        # held «Продаж» and «Замовлення»; kept-expense-close).
        # The payment's screen puts the menu aside (spec S21): read from
        # «Накладні» (the first run read none there; first-run.md).
        larysa.tap(role("button", "Накладні"))
        larysa.see(role("heading", "Накладні"))
        log.write(f"\nЛариса's sections while it waits, from «Накладні»: {kce_tabs(larysa)}\n\nЛариса's page: "
                  f"`{kw.words(larysa)[:900]}`")

        # --- case N: on «Зоря»'s ---------------------------------------------------
        log.write(f"\n# Case N. Олена's page back on the network: her 1 000 on «{HELD}»'s invoice, held by the night")
        sent, told, kept_now = kr.back_on(olena, "Олена", "payment", log)
        words_n = kw.words(olena)
        paid = entries(server, "The entries after Олена's page")
        owed = server.psql("SELECT i.amount - coalesce(sum(e.amount), 0) FROM supplier_invoice i "
                           "LEFT JOIN supplier_invoice_entry e ON e.invoice_id = i.id "
                           f"JOIN supplier s ON s.id = i.supplier_id WHERE s.name = '{HELD}' GROUP BY i.amount;",
                           title=f"«{HELD}»'s invoice: owed")
        log.write(f"\nОлена's page: `{words_n[:900]}`\n\nThe entries: {paid}; owed: {owed}")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/payments" in c) == 1
                  and paid == [f"{HELD} PAYMENT 1000.00"] and owed.strip() == "2000.00" and not kept_now
                  and "Оплату записано один раз" in words_n,
                  f"her payment sent once, at her press, and recorded once: 1 000 on «{HELD}», 2 000 owed; «Оплату "
                  "записано один раз»; her phone keeps nothing")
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


def kce_tabs(hand: Hand) -> list[str]:
    """«Розділи»'s tabs, each with «(недоступно)» when it is disabled (the
    expense and close pair's way of reading them)."""
    return hand.phones.do("eval", phone=hand.phone, js=(
        "[...document.querySelectorAll('nav[aria-label=\"Розділи\"] button')]"
        ".map(b => b.textContent.trim() + (b.disabled ? ' (недоступно)' : ''))"))


if __name__ == "__main__":
    sys.exit(main())

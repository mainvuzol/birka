"""Two suppliers' invoices kept on phones across going back whole: the gap the
run earlier the same day left (kept-correction-expense-rehearsal-2026-12-12-
report.md, «Not rehearsed»), on the same server at main's code.

The owner adds the supplier «Зоря» to MAIN before the night, and «Фортуна»
after it. Two managers of MAIN each record an invoice with no network:

F. **On «Фортуна», made after the night.** Лариса's 4 000. Going back whole
   loses the supplier. The invoice's refusal for an unknown supplier comes
   after its command's lookup (`nothing_recorded`), so the phone should let
   it go. Its words are those a return to a supplier is let go with
   (2026-12-07, finding 4; owner pack № 93): the second run expected
   «Накладну не записано…».
Z. **On «Зоря», held by the night.** Олена's 3 000. It should be recorded
   once.

A supplier's kept operations are checked by their button alone (G11): back
on the network, each page sends nothing by itself until its «Перевірити
результат накладної» is pressed, as its words ask.

The server is installed at main, used through the API (the 2026-12-07
script's goods and people), takes a night, and goes back whole to it by the
server runbook's block as printed. Nothing typed since the night is listed
at its `# here` lines: the lost supplier is the case.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_kept_invoices.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The correction and expense pair of the same day, and through it the
# 2026-12-12 collect pair and the 2026-12-10 and 2026-12-07 kept-work
# scripts: the project, ports, phones, the night, going back.
kce = _load("kept_correction_expense", HERE.parent / "2026-12-12-kept-correction-expense/rehearse_kept_correction_expense.py")
kcp, ksc, kr, kw, pages = kce.kcp, kce.ksc, kce.kr, kce.kw, kce.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, LARYSA_TG, OLENA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.LARYSA_TG, kr.OLENA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, state, running = kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-invoices-1212c"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = kcp.WORK = kce.WORK = WORK
NIGHT = ksc.NIGHT
BEFORE, AFTER = "Зоря", "Фортуна"

# An invoice as a kind of the 2026-12-07 script: the invoices' kept commands
# are in their `supplier-invoice-pending` journal (suppliers/kept.ts,
# shared/KeptAway.tsx: «Накладну ще не підтверджено», «Перевірити результат
# накладної»), checked by their button alone (G11).
kr.HEADINGS["invoice"] = "Накладну ще не підтверджено"
kr.CHECKS["invoice"] = "Перевірити результат накладної"
kr.JOURNALS["invoice"] = "supplier-invoice-pending"
kr.PATHS["invoice"] = "POST /api/v1/supplier-invoices"
kr.BUTTON_ALONE.add("invoice")


def invoice(hand: Hand, supplier: str, amount: str, note: str) -> None:
    """«Гроші» › «Ви винні постачальникам» › «Накладні магазину …», «Записати
    накладну» by the title, the supplier picked, the sum, nothing paid at
    once, the note; «Записати накладну» pressed with no network. (A
    manager's «Ще» has no «Накладні»: the first run looked there.)"""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("article", "Ви винні постачальникам"), role("button", starts("Накладні магазину")))
    hand.see(role("heading", "Накладні"))
    hand.tap(css(".screen-title"), role("button", "Записати накладну"))
    hand.see(role("heading", "Нова накладна"))
    hand.tap(role("button", starts("Постачальник ")))
    picking = role("dialog", "Постачальник")
    hand.settled(picking)
    hand.type_in(supplier, picking, role("searchbox", "Пошук постачальника"))
    hand.tap(picking, css(".supplier-row"), ["filter", {"hasText": supplier}])
    hand.type_in(amount, label("Сума за накладною, грн"))
    hand.type_in(note, label(starts("Примітка")))
    hand.offline(on=True)
    hand.tap(css(".order-dock"), role("button", "Записати накладну"))


def invoices(server: Server, title: str) -> list[str]:
    return [r for r in server.psql(
        "SELECT s.name || ' ' || i.amount || ' ' || coalesce(i.note, '') FROM supplier_invoice i "
        "JOIN supplier s ON s.id = i.supplier_id ORDER BY i.amount;", title=title).splitlines() if r]


def suppliers(server: Server, title: str) -> list[str]:
    return sorted(r for r in server.psql("SELECT name FROM supplier;", title=title).splitlines() if r)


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
    log.write(f"# Rehearsal: two suppliers' invoices kept on phones across going back whole, one on a supplier made "
              f"since the night\n\nOne server at main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. "
              f"Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot "
              "token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its "
              "own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed and used; «Зоря»; a night ----------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`, and used; the supplier «{BEFORE}»; a night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.supplier(BEFORE, "0671234569")
        log.write(f"\nUsed through the API: three models; deliveries into «Спільний склад»; the owner adds «{BEFORE}» "
                  "to MAIN.")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        at_night = state(server, "What the night holds")
        at_night_suppliers = suppliers(server, "What the night holds: suppliers")
        pulled = collect(log, srv, server.infra / "backups", collected_dir, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected_dir) and BEFORE in at_night_suppliers
                  and AFTER not in at_night_suppliers and invoices(server, "The night's invoices") == [],
                  f"the owner's computer holds {night}: «{BEFORE}», no «{AFTER}», no invoice; suppliers "
                  f"{at_night_suppliers}")

        # --- part 2: after the night; kept ---------------------------------------
        log.write(f"\n# Part 2. After the night: the owner adds «{AFTER}»; kept on the phones, never sent: Лариса's "
                  f"invoice of 4 000 on «{AFTER}», Олена's of 3 000 on «{BEFORE}»")
        goods.supplier(AFTER, "0671234568")
        phones = Phones(log)
        for key, tg, name in (("larysa", LARYSA_TG, "Лариса"), ("olena", OLENA_TG, "Олена")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        larysa, olena = hands["larysa"], hands["olena"]
        invoice(larysa, AFTER, "4000", "накладна № 12")
        invoice(olena, BEFORE, "3000", "накладна № 31")
        log.check(kr.keeping(larysa, "invoice") and kr.shown_kept(larysa, "invoice")
                  and kr.keeping(olena, "invoice") and kr.shown_kept(olena, "invoice"),
                  f"{kyiv_now():%H:%M:%S} kept: «Накладну ще не підтверджено» on both pages: "
                  f"{[('Лариса', kr.keeps(larysa)), ('Олена', kr.keeps(olena))]}")
        log.check(invoices(server, "The invoices now") == []
                  and AFTER in suppliers(server, "The suppliers now"),
                  f"the server holds «{AFTER}» and neither invoice")

        # --- part 3: going back whole --------------------------------------------
        log.write(f"\n# Part 3. Going back whole on the same server to the night {night}, at main's code, the block "
                  "as printed")
        shutil.copy(ksc.open_night(log, owner_pc, collected_dir, night), server.infra / "backups/birka.dump")
        server.sh(ksc.going_back_whole(srv, new), title="Going back whole, the block (nothing listed at its `# here` "
                                                        "lines: the lost supplier is the case)", timeout=2400, tail=12)
        log.check(running(server)[0] == new and state(server, "What the server holds restored") == at_night
                  and suppliers(server, "Restored: suppliers") == at_night_suppliers
                  and invoices(server, "Restored: invoices") == [],
                  f"the API runs `{new}`; the night's state: «{BEFORE}», no «{AFTER}», no invoice")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- case F: on «Фортуна» ------------------------------------------------
        log.write(f"\n# Case F. Лариса's page back on the network: her invoice on «{AFTER}»")
        sent, told, kept_now = kr.back_on(larysa, "Лариса", "invoice", log)
        words_f = kw.words(larysa)
        log.write(f"\nЛариса's page: `{words_f[:900]}`")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/supplier-invoices" in c) == 1
                  and invoices(server, "The invoices after Лариса's page") == [],
                  f"her invoice sent once, at her press, and refused: nothing recorded; sent {sent}")
        # Let go with the generic words alone, as a return to a supplier is
        # (2026-12-07, finding 4; № 93): the second run expected «Накладну не
        # записано…» (second-run.md).
        log.check(not kept_now and "Не вдалося виконати операцію. Спробуйте ще раз." in words_f
                  and "не записано" not in words_f,
                  f"her phone lets it go and keeps nothing; it says only «Не вдалося виконати операцію. Спробуйте ще "
                  f"раз.», as a return to a supplier does: {told[:3]}")

        # --- case Z: on «Зоря» ---------------------------------------------------
        log.write(f"\n# Case Z. Олена's page back on the network: her invoice on «{BEFORE}»")
        sent, told, kept_now = kr.back_on(olena, "Олена", "invoice", log)
        words_z = kw.words(olena)
        recorded = invoices(server, "The invoices after Олена's page")
        log.write(f"\nОлена's page: `{words_z[:900]}`\n\nThe invoices: {recorded}")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/supplier-invoices" in c) == 1
                  and recorded == [f"{BEFORE} 3000.00 накладна № 31"] and not kept_now
                  and "Накладну записано один раз" in words_z,
                  f"her invoice sent once, at her press, and recorded once: «{BEFORE}», 3 000, «накладна № 31»; "
                  "«Накладну записано один раз»; her phone keeps nothing")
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

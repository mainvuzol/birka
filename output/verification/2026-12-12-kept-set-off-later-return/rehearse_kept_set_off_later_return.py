"""A set-off kept on a phone across going back whole, on an invoice the night
holds, of a return made since; and the owner's «Сьогодні» while her
write-off waits: the two gaps the set-off and write-off run of the same
evening left (kept-set-off-write-off-rehearsal-2026-12-12-report.md, «Not
rehearsed»), on one server at main's code.

Before the night the owner adds «Зоря» and «Фортуна» to MAIN and records an
invoice of 3 000 on «Зоря». After it she returns two of «Лоран шоколад» L from
«Спільний склад» to «Зоря» and records an invoice of 2 000 on «Фортуна». Each
is then done with no network, from the invoice's card, «Дії з накладною»:

S. **A set-off of the return made since.** Олена, a manager of MAIN, counts
   it against «Зоря»'s invoice for 1 000 («Зарахувати повернення»).
W. **A write-off.** The owner writes off what «Фортуна»'s invoice owes
   («Списати залишок»), saying why.

Going back whole loses the return and «Фортуна»'s invoice; «Зоря»'s stays.
The set-off finds its invoice, then its command's lookup finds nothing, and
only then is the return looked up (`suppliers/invoices.py`, `set_off`): its
«Unknown return to a supplier» is said inside `nothing_recorded`, so the
phone should let it go; what it says is read, not assumed. The write-off is
refused before its lookup and waits (the evening's run); what the owner's
«Сьогодні» offers while it waits is read.

A supplier's kept operations are checked by their button alone (G11).

The server is installed at main, used through the API (the 2026-12-07
script's goods and people), takes a night, and goes back whole to it by the
server runbook's block as printed. Nothing typed since the night is listed
at its `# here` lines: the lost return and invoice are the case.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_kept_set_off_later_return.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The set-off and write-off pair of the same evening, and through it the
# payments' pair and the 2026-12-07 kept-work script: the project, ports,
# phones, the night, going back, the invoice's card and its two sheets.
ksw = _load("kept_set_off_write_off",
            HERE.parent / "2026-12-12-kept-set-off-write-off/rehearse_kept_set_off_write_off.py")
kp, ki, kce, kcp, ksc, kr, kw, pages = ksw.kp, ksw.ki, ksw.kce, ksw.kcp, ksw.ksc, ksw.kr, ksw.kw, ksw.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, OLENA_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.OLENA_TG
role = kr.role
kyiv_now, state, running = kr.kyiv_now, kr.state, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-set-off-later-1212f"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = ksc.WORK = kcp.WORK = kce.WORK = ki.WORK = kp.WORK = ksw.WORK = WORK
NIGHT = ksc.NIGHT
SET_OFF_AT, WRITE_OFF_AT, WHY = ksw.SET_OFF_AT, ksw.WRITE_OFF_AT, ksw.WHY
REFUSED = ("Не вдалося виконати операцію", "Не записано")


def sections(hand: Hand, name: str, log: Log) -> tuple[list[str], str]:
    """From the invoice's card, «Гроші» on its bar; «Розділи» read, and
    «Сьогодні» opened only where it can be pressed (the evening's second run
    tapped it disabled)."""
    hand.tap(role("button", "Гроші"), ["first"])
    hand.see(role("navigation", "Розділи"))
    tabs = kp.kce_tabs(hand)
    if "Сьогодні" in tabs:
        hand.tap(role("navigation", "Розділи"), role("button", "Сьогодні"))
        today = kw.words(hand)
    else:
        today = "(«Сьогодні» cannot be pressed)"
    log.write(f"\n{name}'s sections while it waits, from «Гроші»: {tabs}\n\nHer «Сьогодні»: `{today[:900]}`")
    return tabs, today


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
    log.write(f"# Rehearsal: a set-off kept on a phone across going back whole, on an invoice the night holds, of a "
              f"return made since; the owner's «Сьогодні» while her write-off waits\n\nOne server at main, `{new}`; "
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
        # --- part 1: installed and used; «Зоря»'s invoice; a night ------------
        log.write(f"\n# Part 1. Installed at main, `{new}`, and used; «{SET_OFF_AT}»'s invoice of 3 000; a night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        set_off_id = goods.supplier(SET_OFF_AT, "0671234569")
        write_off_id = goods.supplier(WRITE_OFF_AT, "0671234568")
        kp.invoice(owner, goods.main, set_off_id, "3000.00", "накладна № 41")
        log.write(f"\nUsed through the API: three models; deliveries into «Спільний склад»; the owner adds "
                  f"«{SET_OFF_AT}» and «{WRITE_OFF_AT}» to MAIN, and records «{SET_OFF_AT}»'s invoice of 3 000.")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        at_night = state(server, "What the night holds")
        at_night_invoices = kp.invoices(server, "What the night holds: invoices")
        pulled = collect(log, srv, server.infra / "backups", collected_dir, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected_dir)
                  and at_night_invoices == [f"{SET_OFF_AT} 3000.00 OPEN"]
                  and ksw.returns(server, "What the night holds: returns to suppliers") == [],
                  f"the owner's computer holds {night}: «{SET_OFF_AT}»'s invoice, open, no return; "
                  f"{at_night_invoices}")

        # --- part 2: after the night; kept ---------------------------------------
        log.write(f"\n# Part 2. After the night: the owner returns two of «Лоран шоколад» L to «{SET_OFF_AT}» and "
                  f"records «{WRITE_OFF_AT}»'s invoice of 2 000; kept on the phones, never sent: Олена sets 1 000 of "
                  f"the return off against «{SET_OFF_AT}»'s, the owner writes off «{WRITE_OFF_AT}»'s")
        ksw.returned(owner, goods, set_off_id)
        kp.invoice(owner, goods.main, write_off_id, "2000.00", "накладна № 42")
        phones = Phones(log)
        for key, tg, name in (("olena", OLENA_TG, "Олена"), ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        olena, her = hands["olena"], hands["owner"]
        kw.opened(olena)
        kw.opened(her, kw.MAIN_DOOR)
        ksw.set_off(olena, SET_OFF_AT, "1000")
        ksw.write_off(her, WRITE_OFF_AT, WHY)
        log.check(kr.keeping(olena, "set-off") and kr.shown_kept(olena, "set-off")
                  and kr.keeping(her, "write-off") and kr.shown_kept(her, "write-off"),
                  f"{kyiv_now():%H:%M:%S} kept: «Залік ще не підтверджено» on Олена's page, «Списання ще не "
                  f"підтверджено» on the owner's: {[('Олена', kr.keeps(olena)), ('Власниця', kr.keeps(her))]}")
        log.write(f"\nОлена's page: `{kw.words(olena)[:700]}`\n\nThe owner's page: `{kw.words(her)[:700]}`")
        log.check(kp.entries(server, "The entries now") == []
                  and ksw.returns(server, "The returns to suppliers now") == [f"{SET_OFF_AT} 2"]
                  and kp.invoices(server, "The invoices now") == [f"{SET_OFF_AT} 3000.00 OPEN",
                                                                  f"{WRITE_OFF_AT} 2000.00 OPEN"],
                  "the server holds the return and both invoices, open, and neither the set-off nor the write-off")

        # --- part 3: going back whole --------------------------------------------
        log.write(f"\n# Part 3. Going back whole on the same server to the night {night}, at main's code, the block "
                  "as printed")
        shutil.copy(ksc.open_night(log, owner_pc, collected_dir, night), server.infra / "backups/birka.dump")
        server.sh(ksc.going_back_whole(srv, new), title="Going back whole, the block (nothing listed at its `# here` "
                                                        "lines: the lost return and invoice are the case)",
                  timeout=2400, tail=12)
        log.check(running(server)[0] == new and state(server, "What the server holds restored") == at_night
                  and ksw.returns(server, "Restored: returns to suppliers") == []
                  and kp.invoices(server, "Restored: invoices") == at_night_invoices
                  and kp.entries(server, "Restored: entries") == [],
                  f"the API runs `{new}`; the night's state: «{SET_OFF_AT}»'s invoice, open, no return")
        server.sh("rm backups/birka.dump", title="birka.dump deleted")

        # --- case S: the set-off of a return made since ------------------------------
        log.write(f"\n# Case S. Олена's page back on the network: her set-off on «{SET_OFF_AT}»'s invoice, which "
                  "the night holds, of the return made since")
        sent, told, kept_now = kr.back_on(olena, "Олена", "set-off", log)
        words_s = kw.words(olena)
        log.write(f"\nОлена's page: `{words_s[:900]}`")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/set-offs" in c) == 1
                  and any(c.endswith(" 404") for c in sent)
                  and kp.entries(server, "The entries after Олена's page") == []
                  and kp.invoices(server, "The invoices after Олена's page") == at_night_invoices,
                  f"her set-off sent once, at her press, and refused (404, the return unknown): nothing recorded, "
                  f"«{SET_OFF_AT}»'s invoice still owes 3 000; sent {sent}")
        log.check(not kept_now and any(r in words_s for r in REFUSED),
                  f"her phone lets it go and keeps nothing; it says {told[:3]}; of the return: "
                  f"{'named' if 'Лоран' in words_s or 'поверн' in ' '.join(told).lower() else 'nothing'}; "
                  f"of the 1 000: {'named' if '1 000' in ' '.join(told) else 'nothing'}")

        # --- case W: the write-off, and the owner's «Сьогодні» -------------------------
        log.write(f"\n# Case W. The owner's page back on the network: her write-off of «{WRITE_OFF_AT}»'s invoice, "
                  "made since; then what «Сьогодні» offers her while it waits")
        sent, told, kept_now = kr.back_on(her, "Власниця", "write-off", log)
        log.write(f"\nThe owner's page: `{kw.words(her)[:900]}`")
        log.check(sum(1 for c in sent if c.startswith("POST") and "/write-off" in c) == 1
                  and any(c.endswith(" 404") for c in sent)
                  and kp.entries(server, "The entries after the owner's page") == [],
                  f"her write-off sent once, at her press, and refused (404, the invoice unknown): nothing recorded; "
                  f"sent {sent}")
        log.check("supplier-invoice-pending" in kept_now and kr.shown_kept(her, "write-off", timeout=5000),
                  f"her phone keeps it and waits, «Списання ще не підтверджено»; it says {told[:3]}")
        tabs, today = sections(her, "The owner", log)
        log.check(bool(tabs) and "supplier-invoice-pending" in kr.keeps(her),
                  f"«Розділи» read from «Гроші» while it waits; «Сьогодні» "
                  f"{'opened' if 'Сьогодні' in tabs else 'cannot be pressed'}; still kept: {tabs}")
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

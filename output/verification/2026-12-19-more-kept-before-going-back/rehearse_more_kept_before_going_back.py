"""Three more kinds of work kept on phones, each phone opened before going
back whole (pair B of 2026-12-19, «Not rehearsed»: «Other kinds of kept work
opened before going back: an order's step, «Розмін», an invoice's payment,
set-off or write-off (held on 2026-12-07 and 2026-12-12)»), the 2026-12-19
pick «More kept work before going back»:

K1. **An order's «Відправлено»**, on an order made after the backup, kept
    on Дарина's phone (never sent).
K2. **«Розмін»** typed after a close made after the backup, kept on
    Лариса's phone (never sent).
K3. **A payment on a supplier's invoice** made after the backup, kept on
    Олена's phone (never sent). The suppliers' kept operations are checked
    by their button alone (G11): opening the app does not send them. What
    it takes before going back is read, not assumed.

Each phone is opened again from the bot on the server being left, before
the server runbook's going back whole; then each is opened on the server
gone back. On 2026-12-07 and 2026-12-12 each of the three, sent after going
back, held its phone with «not found» (owner pack № 93).

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643), the phones' server on
58992. Staged, and only so: the backup "before the update" is the update
block's first line, as in pair B; MAIN's first count is moved a business
day back (as on 2026-12-12), so that a close can follow it today.

Usage: rehearse_more_kept_before_going_back.py <evidence dir>   (Python 3.10+, httpx, node)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Pair B of the same day: the runbooks as printed, the copy line, going back
# by the block's parts, the phones and their checks.
pbg = _load("phones_before_going_back", HERE.parent / "2026-12-19-phones-before-going-back/"
            "rehearse_phones_before_going_back.py")
ond, rcm, ne, kr, ksc = pbg.ond, pbg.rcm, pbg.ne, pbg.kr, pbg.ksc
kw, pages, gbp, bsm = pbg.kw, pbg.pages, pbg.gbp, pbg.bsm
# The drawer's «Розмін» and its day moved back (2026-12-12), and the
# suppliers' invoice and its payment on a page (2026-12-12).
kcpc = _load("kept_change_past_close", HERE.parent / "2026-12-12-kept-change-past-close/"
             "rehearse_kept_change_past_close.py")
kpay = _load("kept_payments", HERE.parent / "2026-12-12-kept-payments/rehearse_kept_payments.py")
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand, collect, nights = (rcm.Log, rcm.Server, rcm.Phone, kr.Phones, kr.Hand, rcm.collect,
                                                     rcm.nights)
REPO, DOCKER_BIN, OWNER_TG = rcm.REPO, rcm.DOCKER_BIN, rcm.OWNER_TG
READY, running, kyiv_now = rcm.READY, rcm.running, rcm.kyiv_now
STEP_7, STEP_8, BEFORE_UPDATE = pbg.STEP_7, pbg.STEP_8, pbg.BEFORE_UPDATE
SELLER_TG, CASHIER_TG, VIRA_TG, LARYSA_TG, OLENA_TG = (kr.SELLER_TG, kr.CASHIER_TG, kr.VIRA_TG, kr.LARYSA_TG,
                                                       kr.OLENA_TG)
role, starts = kr.role, kr.starts
MARCEL = kr.MARCEL
DAY_BACK = kcpc.DAY_BACK
SUPPLIER = "Беларді"
CHECK_PAYMENT = "Перевірити результат оплати"
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-more-kept-before-going-back-1219"
for module in (pbg, ond, rcm, ne, pages, gbp, kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, bsm, ne.bc.bos, ne.bc, ne.kn,
               ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
JOURNALS = {"Дарина": "pending", "Лариса": "cash-pending", "Олена": "supplier-invoice-pending"}
STATE = ("SELECT 'closes', count(*) FROM cash_close\n"
         "UNION ALL SELECT 'changes', count(*) FROM cash_movement WHERE kind = 'CHANGE'\n"
         "UNION ALL SELECT 'orders', count(*) FROM customer_order\n"
         "UNION ALL SELECT 'dispatched', count(*) FROM customer_order WHERE status = 'DISPATCHED'\n"
         "UNION ALL SELECT 'invoices', count(*) FROM supplier_invoice\n"
         "UNION ALL SELECT 'paid', count(*) FROM supplier_invoice_entry WHERE kind = 'PAYMENT';")


def state(server: Server, title: str) -> dict[str, int]:
    rows = server.psql("\\set ON_ERROR_STOP on\n" + STATE, title=title).splitlines()
    return {r.split("|")[0]: int(r.split("|")[1]) for r in rows if r}


def to_invoices(hand: Hand) -> None:
    """«Гроші» › «Ви винні постачальникам» › «Накладні магазину …» (2026-12-12)."""
    hand.tap(role("navigation", "Розділи"), role("button", "Гроші"))
    hand.tap(role("article", "Ви винні постачальникам"), role("button", starts("Накладні магазину")))
    hand.see(role("heading", "Накладні"))


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(rcm.OVERRIDE)
    commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                            capture_output=True, text=True, check=True).stdout.strip()
    remote = rcm.copy_line()
    for line in (BEFORE_UPDATE, "3. **Everything: the backup taken before the update.**"):
        ond.printed(line)
    log.write(f"# Rehearsal: an order's step, «Розмін» and an invoice's payment kept, each phone opened before going "
              f"back whole\n\nMain, `{commit}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, Caddy on 127.0.0.1:{HTTP}/{HTTPS}; `edge` and `data` internal; test secrets, the tests' "
              "fake bot token. The server's shell has a home of its own. The phones: headless Chromium pages "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its "
              "own storage, opened without a Telegram version; their storage logged by its keys alone.")
    srv = WORK / "server/srv/birka"
    home = WORK / "server/home"
    home.mkdir(parents=True)
    server = Server(log, srv, override)
    server.shell["HOME"] = str(home)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; MAIN's first count; the backup before the update -------------------------
        log.write(f"\n# Part 1. Installed at main, `{commit}`; MAIN's first count, moved a business day back; the "
                  "backup taken before an update")
        kr.install_at(log, server, srv, owner_pc, commit)
        log.check(running(server)[0] == commit, f"the API runs `{commit}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("vira", VIRA_TG, "Віра"),
                              ("larysa", LARYSA_TG, "Лариса"), ("daryna", CASHIER_TG, "Дарина"),
                              ("olena", OLENA_TG, "Олена")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        oksana, vira, larysa, daryna, olena = (hands[k] for k in ("oksana", "vira", "larysa", "daryna", "olena"))
        kw.opened(oksana)
        first = kcpc.kcp.count_drawer(oksana, True, "300")
        moved = server.psql(DAY_BACK, title="Staged: the first count moved one business day back")
        server.sh(BEFORE_UPDATE, title="The update block's first line, as printed: the backup before the update",
                  timeout=900)
        backup = nights(server.infra / "backups")[-1]
        backup_at = server.psql("SELECT now();", title="Its time, for steps 7 and 8")
        at_backup = state(server, "What the backup holds")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects it")
        log.check("Перший підрахунок записано" in first and pulled.returncode == 0 and backup in nights(collected)
                  and at_backup == {"closes": 1, "changes": 0, "orders": 0, "dispatched": 0, "invoices": 0,
                                    "paid": 0},
                  f"MAIN's first count by Оксана, 300 (`{moved}`); the backup before the update, `{backup}`, on the "
                  f"owner's computer: {at_backup}")

        # --- part 2: after the backup, work kept on three phones ---------------------------------------------
        log.write("\n# Part 2. After the backup: Віра closes the day; an order and a supplier's invoice made; then "
                  "Дарина's «Відправлено», Лариса's «Розмін» and Олена's payment, each kept, never sent")
        kw.opened(vira)
        closed = kcpc.kcp.count_drawer(vira, False, "300")
        goods.order("Марсель чорний", "48", "2300.00")
        supplier = goods.supplier(SUPPLIER, "0671234567")
        kpay.invoice(owner, goods.main, supplier, "4000.00", "накладна № 12")
        kw.opened(daryna)
        kr.dispatch(daryna, MARCEL, offline=True)
        kw.opened(larysa)
        kcpc.change_in(larysa, "500")
        kw.opened(olena)
        kpay.pay(olena, SUPPLIER, "1000")
        time.sleep(3)
        kinds = {"Дарина": daryna, "Лариса": larysa, "Олена": olena}
        left = state(server, "What the server being left holds")
        log.check("Касу закрито" in closed and all(kw.kept(h, JOURNALS[n]) for n, h in kinds.items())
                  and left == {"closes": 2, "changes": 0, "orders": 1, "dispatched": 0, "invoices": 1, "paid": 0},
                  "Віра's close recorded; kept, never sent: Дарина's «Відправлено» of the Марсель order, Лариса's "
                  "«Розмін» of 500 after that close, Олена's payment of 1 000 on Беларді's invoice of 4 000: "
                  f"{[(n, kw.keeps(h)) for n, h in kinds.items()]}; the server being left: {left}")

        # --- part 3: every phone opened before going back ---------------------------------------------------------
        log.write("\n# Part 3. Every phone opened before going back: each back on the network, the app opened again "
                  "from the bot, on the server being left")
        settled: dict[str, tuple[bool, list[str], list[str]]] = {}
        for name, hand in kinds.items():
            hand.calls()
            hand.offline(on=False)
            kw.opened(hand)
            done = bsm.settled(hand, JOURNALS[name])
            time.sleep(2)
            settled[name] = (done, kw.posts(hand.calls()), kw.said(hand)[:5])
            log.write(f"\n{name}'s app opened again: settled {done}; it sent {settled[name][1]}; it says "
                      f"{settled[name][2]}; keeps {kw.keeps(hand)}")
        opening = state(server, "What the server being left holds once every phone was opened")
        pressed: tuple[str, bool, list[str], list[str]] = ("(not needed)", True, [], [])
        if not settled["Олена"][0]:
            where = "the screen the app opened on"
            if not olena.see(role("button", CHECK_PAYMENT), timeout=5000):
                to_invoices(olena)
                where = "«Накладні»"
            found = olena.see(role("button", CHECK_PAYMENT), timeout=8000)
            olena.calls()
            if found:
                olena.tap(role("button", CHECK_PAYMENT))
            done = bsm.settled(olena, JOURNALS["Олена"])
            time.sleep(2)
            pressed = (where if found else "(no such button)", done, kw.posts(olena.calls()), kw.said(olena)[:5])
            log.write(f"\nОлена: «{CHECK_PAYMENT}» on {pressed[0]}, pressed: settled {done}; it sent {pressed[2]}; "
                      f"it says {pressed[3]}; keeps {kw.keeps(olena)}")
        before = state(server, "What the server being left holds before going back")
        log.check(settled["Дарина"][0] and settled["Лариса"][0] and opening["dispatched"] == 1
                  and opening["changes"] == 1,
                  "opened again, Дарина's «Відправлено» and Лариса's «Розмін» are each sent once and recorded on the "
                  f"server being left; neither phone keeps anything: {opening}")
        log.check(not settled["Олена"][0] and not any("/supplier-invoices/" in c for c in settled["Олена"][1])
                  and opening["paid"] == 0
                  and pressed[1] and before["paid"] == 1 and not any(kw.keeps(h) for h in kinds.values()),
                  f"Олена's payment is not sent by opening the app (G11); «{CHECK_PAYMENT}», found on {pressed[0]} "
                  f"and pressed, sends it once and it is recorded: {before}")

        # --- part 4: going back whole on the same server --------------------------------------------------------
        log.write("\n# Part 4. Going back whole on the same server, from the backup taken before the update, by "
                  "the server runbook's block")
        dump = ksc.open_night(log, owner_pc, collected, backup)
        rcm.the_copy(log, server, home, remote, dump, "The copy, from the owner's computer")
        parts = rcm.going_back(srv, commit)
        server.sh(parts[0], title="The block, to its first `# here`: the state being left kept; the code the backup "
                                  "was taken with; nothing writes", timeout=2400, tail=10)
        listed_7 = server.psql(STEP_7.format(night=backup_at), title="At its first `# here`: step 7's first query")
        listed_8 = server.psql(STEP_8.format(night=backup_at), title="At its first `# here`: step 8's query")
        server.sh(parts[1], title="The block, to its second `# here`: the database removed, restored, its rights",
                  timeout=2400, tail=10)
        server.sh(parts[2], title="The block, its end: started", timeout=600, tail=6)
        server.sh("rm ~/birka.dump", title="«Delete `birka.dump`, here»")
        dump.unlink()
        back = state(server, "What the server holds, gone back")
        log.check(listed_7 == "" and listed_8 == "" and back == at_backup,
                  f"steps 7 and 8 list nothing since the backup; gone back, the server holds the backup's: {back}")

        # --- part 5: the phones after going back -----------------------------------------------------------------
        log.write("\n# Part 5. The three phones opened again from the bot, on the server gone back")
        after: dict[str, tuple[list[str], list[str]]] = {}
        for name, hand in kinds.items():
            hand.calls()
            kw.opened(hand)
            time.sleep(6)
            after[name] = (hand.calls(), kw.said(hand)[:5])
            log.write(f"\n{name}: asked {after[name][0][:10]}; it says {after[name][1]}; keeps {kw.keeps(hand)}")
        log.check(not any(kw.keeps(h) for h in kinds.values())
                  and not any(c.endswith(" 404") or (c.startswith("POST") and "/auth/telegram" not in c)
                              for calls, _ in after.values() for c in calls)
                  and state(server, "The server, the phones opened") == at_backup,
                  "none of the three phones is held: each keeps nothing, sends nothing but its sign-in, gets no «not "
                  "found»; the server holds the backup's")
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

"""An invoice's set-off and its write-off kept on phones, each phone opened
before going back whole (the 2026-12-19 rehearsal of an order's step,
«Розмін» and an invoice's payment, «Not rehearsed»: «An invoice's set-off
or write-off opened before going back: the same journal and button as the
payment; not run»), the 2026-12-19 pick «Set-off and write-off»:

S. **A set-off.** Олена, a manager of MAIN, counts a return to «Зоря»
   against «Зоря»'s invoice for 1 000 («Зарахувати повернення»), with no
   network: never sent.
W. **A write-off.** The owner writes off what «Фортуна»'s invoice owes
   («Списати залишок»), saying why, with no network: never sent.

Both invoices are made after the backup; the return before it. On
2026-12-12 each, sent after going back whole, held its phone with «not
found» (owner pack № 93). Here each phone is opened again from the bot on
the server being left, before the server runbook's going back whole. The
suppliers' kept operations are checked by their button alone (G11): what
opening the app sends, and where its button is, are read, not assumed.
Then each phone is opened on the server gone back.

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643), the phones' server on
58992. Staged, and only so: the backup "before the update" is the update
block's first line, as in the earlier pairs of 2026-12-19.

Usage: rehearse_set_off_write_off_before_going_back.py <evidence dir>   (Python 3.10+, httpx, node)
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


# The order's step, «Розмін» and payment pair of the same day: the runbooks
# as printed, going back by the block's parts, the phones; the set-off and
# write-off of 2026-12-12 on a page.
mkb = _load("more_kept_before_going_back", HERE.parent / "2026-12-19-more-kept-before-going-back/"
            "rehearse_more_kept_before_going_back.py")
kso = _load("kept_set_off_write_off", HERE.parent / "2026-12-12-kept-set-off-write-off/"
            "rehearse_kept_set_off_write_off.py")
pbg, ond, rcm, ne, kr, ksc = mkb.pbg, mkb.ond, mkb.rcm, mkb.ne, mkb.kr, mkb.ksc
kw, pages, gbp, bsm, kpay = mkb.kw, mkb.pages, mkb.gbp, mkb.bsm, mkb.kpay
PROJECT, HTTP, HTTPS = rcm.PROJECT, rcm.HTTP, rcm.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand, collect, nights = (rcm.Log, rcm.Server, rcm.Phone, kr.Phones, kr.Hand, rcm.collect,
                                                     rcm.nights)
REPO, DOCKER_BIN, OWNER_TG, OLENA_TG = rcm.REPO, rcm.DOCKER_BIN, rcm.OWNER_TG, kr.OLENA_TG
running, kyiv_now = rcm.running, rcm.kyiv_now
STEP_7, STEP_8, BEFORE_UPDATE = pbg.STEP_7, pbg.STEP_8, pbg.BEFORE_UPDATE
role, starts = kr.role, kr.starts
SET_OFF_AT, WRITE_OFF_AT, WHY = kso.SET_OFF_AT, kso.WRITE_OFF_AT, kso.WHY
CHECK = {"Олена": "Перевірити результат заліку", "Власниця": "Перевірити результат списання"}
JOURNAL = "supplier-invoice-pending"
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-set-off-write-off-before-going-back-1219"
for module in (mkb, kso, pbg, ond, rcm, ne, pages, gbp, kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, bsm, ne.bc.bos, ne.bc,
               ne.kn, ne.rf, ne.rs, ne.rk):
    module.WORK = WORK
STATE = ("SELECT 'returns', count(*) FROM supplier_return\n"
         "UNION ALL SELECT 'invoices', count(*) FROM supplier_invoice\n"
         "UNION ALL SELECT 'set-offs', count(*) FROM supplier_invoice_entry WHERE kind = 'SET_OFF'\n"
         "UNION ALL SELECT 'write-offs', count(*) FROM supplier_invoice_entry WHERE kind = 'WRITE_OFF';")


def state(server: Server, title: str) -> dict[str, int]:
    rows = server.psql("\\set ON_ERROR_STOP on\n" + STATE, title=title).splitlines()
    return {r.split("|")[0]: int(r.split("|")[1]) for r in rows if r}


def opened_then_pressed(log: Log, name: str, hand: Hand, door: str | None) -> dict:
    """The phone back on the network, the app opened again from the bot:
    what it sends by itself; then its own button, wherever it is, pressed."""
    hand.calls()
    hand.offline(on=False)
    kw.opened(hand, door) if door else kw.opened(hand)
    alone = bsm.settled(hand, JOURNAL)
    time.sleep(2)
    seen = {"alone": alone, "sent": kw.posts(hand.calls()), "said": kw.said(hand)[:5]}
    log.write(f"\n{name}'s app opened again: settled by itself {alone}; it sent {seen['sent']}; it says "
              f"{seen['said']}; keeps {kw.keeps(hand)}")
    seen.update(where="(not needed)", done=alone, pressed=[], after=[])
    if not alone:
        seen["where"] = "the screen the app opened on"
        if not hand.see(role("button", CHECK[name]), timeout=5000):
            mkb.to_invoices(hand)
            seen["where"] = "«Накладні»"
        found = hand.see(role("button", CHECK[name]), timeout=8000)
        hand.calls()
        if found:
            hand.tap(role("button", CHECK[name]))
        else:
            seen["where"] = "(no such button)"
        seen["done"] = bsm.settled(hand, JOURNAL)
        time.sleep(2)
        seen["pressed"], seen["after"] = kw.posts(hand.calls()), kw.said(hand)[:5]
        log.write(f"\n{name}: «{CHECK[name]}» on {seen['where']}, pressed: settled {seen['done']}; it sent "
                  f"{seen['pressed']}; it says {seen['after']}; keeps {kw.keeps(hand)}")
    return seen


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
    log.write(f"# Rehearsal: an invoice's set-off and its write-off kept, each phone opened before going back whole"
              f"\n\nMain, `{commit}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, "
              f"Caddy on 127.0.0.1:{HTTP}/{HTTPS}; `edge` and `data` internal; test secrets, the tests' fake bot "
              "token. The server's shell has a home of its own. The phones: headless Chromium pages (`phones.mjs`, "
              f"on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, "
              "opened without a Telegram version; their storage logged by its keys alone.")
    srv = WORK / "server/srv/birka"
    home = WORK / "server/home"
    home.mkdir(parents=True)
    server = Server(log, srv, override)
    server.shell["HOME"] = str(home)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; two suppliers, a return; the backup before the update ------------------------
        log.write(f"\n# Part 1. Installed at main, `{commit}`; «{SET_OFF_AT}» and «{WRITE_OFF_AT}» added, two of "
                  f"«Лоран шоколад» L returned to «{SET_OFF_AT}»; the backup taken before an update")
        kr.install_at(log, server, srv, owner_pc, commit)
        log.check(running(server)[0] == commit, f"the API runs `{commit}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        set_off_id = goods.supplier(SET_OFF_AT, "0671234569")
        write_off_id = goods.supplier(WRITE_OFF_AT, "0671234568")
        kso.returned(owner, goods, set_off_id)
        server.sh(BEFORE_UPDATE, title="The update block's first line, as printed: the backup before the update",
                  timeout=900)
        backup = nights(server.infra / "backups")[-1]
        backup_at = server.psql("SELECT now();", title="Its time, for steps 7 and 8")
        at_backup = state(server, "What the backup holds")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects it")
        log.check(pulled.returncode == 0 and backup in nights(collected)
                  and at_backup == {"returns": 1, "invoices": 0, "set-offs": 0, "write-offs": 0},
                  f"the backup before the update, `{backup}`, on the owner's computer: the return, no invoice: "
                  f"{at_backup}")

        # --- part 2: after the backup, two invoices; kept on two phones --------------------------------------
        log.write(f"\n# Part 2. After the backup: the owner records «{SET_OFF_AT}»'s invoice of 3 000 and "
                  f"«{WRITE_OFF_AT}»'s of 2 000; kept, never sent: Олена sets 1 000 of the return off against "
                  f"«{SET_OFF_AT}»'s, the owner writes off «{WRITE_OFF_AT}»'s")
        kpay.invoice(owner, goods.main, set_off_id, "3000.00", "накладна № 41")
        kpay.invoice(owner, goods.main, write_off_id, "2000.00", "накладна № 42")
        phones = Phones(log)
        for key, tg, name in (("olena", OLENA_TG, "Олена"), ("owner", OWNER_TG, "Власниця")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
        olena, her = hands["olena"], hands["owner"]
        kw.opened(olena)
        kw.opened(her, kw.MAIN_DOOR)
        kso.set_off(olena, SET_OFF_AT, "1000")
        kso.write_off(her, WRITE_OFF_AT, WHY)
        time.sleep(3)
        kinds = {"Олена": (olena, None), "Власниця": (her, kw.MAIN_DOOR)}
        left = state(server, "What the server being left holds")
        log.check(all(kw.kept(h, JOURNAL) for h, _ in kinds.values())
                  and left == {"returns": 1, "invoices": 2, "set-offs": 0, "write-offs": 0},
                  f"kept, never sent: Олена's set-off of 1 000 on «{SET_OFF_AT}»'s invoice, the owner's write-off "
                  f"of «{WRITE_OFF_AT}»'s: {[(n, kw.keeps(h)) for n, (h, _) in kinds.items()]}; the server being "
                  f"left: {left}")

        # --- part 3: every phone opened before going back ---------------------------------------------------
        log.write("\n# Part 3. Every phone opened before going back: each back on the network, the app opened "
                  "again from the bot, on the server being left")
        seen = {n: opened_then_pressed(log, n, h, door) for n, (h, door) in kinds.items()}
        before = state(server, "What the server being left holds before going back")
        for n, kind, label_ in (("Олена", "set-offs", "set-off"), ("Власниця", "write-offs", "write-off")):
            s = seen[n]
            log.check(not s["alone"] and not any("/supplier-invoices/" in c for c in s["sent"])
                      and s["done"] and sum("/supplier-invoices/" in c for c in s["pressed"]) == 1
                      and before[kind] == 1 and not kw.keeps(kinds[n][0]),
                      f"{n}'s {label_} is not sent by opening the app (G11); «{CHECK[n]}», found on {s['where']} "
                      f"and pressed, sends it once and it is recorded: {s['after'][:3]}; {before}")

        # --- part 4: going back whole on the same server ----------------------------------------------------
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

        # --- part 5: the phones after going back ---------------------------------------------------------------
        log.write("\n# Part 5. Both phones opened again from the bot, on the server gone back")
        after: dict[str, tuple[list[str], list[str]]] = {}
        for name, (hand, door) in kinds.items():
            hand.calls()
            kw.opened(hand, door) if door else kw.opened(hand)
            time.sleep(6)
            after[name] = (hand.calls(), kw.said(hand)[:5])
            log.write(f"\n{name}: asked {after[name][0][:10]}; it says {after[name][1]}; keeps {kw.keeps(hand)}")
        log.check(not any(kw.keeps(h) for h, _ in kinds.values())
                  and not any(c.endswith(" 404") or (c.startswith("POST") and "/auth/telegram" not in c)
                              for calls, _ in after.values() for c in calls)
                  and state(server, "The server, the phones opened") == at_backup,
                  "neither phone is held: each keeps nothing, sends nothing but its sign-in, gets no «not found»; "
                  "the server holds the backup's")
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

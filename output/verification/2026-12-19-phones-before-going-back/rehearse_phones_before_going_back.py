"""Two items of going back whole with work kept on phones (the sweep of
2026-12-19, its pair B):

B1. **Every phone opened before going back** (kept work going back,
    2026-12-05, «Not rehearsed»). After the backup taken before an update,
    Ніна sells on her page, the owner sells to Марта on credit, Лариса
    begins a stocktake. Then each keeps work on what came after the backup:
    Ніна's return of that sale, never sent; Віра's payment on Марта's debt,
    its answer lost; Лариса's count, its answer lost. On 2026-12-05 such work
    held its phone after going back whole (owner pack № 93). Here every
    phone is opened before the block, on the server being left: does each
    settle there, and is none held after the block?
B2. **The old database gone, with a sale kept by a person given a role
    after the night** (restoring with first sign-ins, 2026-12-13, «Not
    rehearsed»). After the night, Ліна is made a seller of MAIN; Віра and
    Ліна each sell, the answer lost. The database's files break (pair A's
    staging: `pg_control` zeroed). The same server goes back whole from the
    owner's newest night by the block, as its «database lost» variant says:
    its first line left out, nothing to list at its first `# here`, the
    owner repeating what they remember — Ліна's grant — before `up -d`.

Staged, and only so: no update is made. The backup before it is the update
block's first line, run as printed; the code stays main, and the block's
checkout names it (the phones' side was the same on the old code and on
main on 2026-12-05). The failed disk as in pair A.

One server at main. Compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643), the phones' server on
58992: headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with
its own storage, opened without a Telegram version. Test secrets are made
for the run and kept out of the log. This project's images are removed at
the end; the build cache stays.

Usage: rehearse_phones_before_going_back.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
import sys
import time
import uuid
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# Pair A of the same night: the runbooks as printed, the copy line, the
# failed disk; through it the install, the night, the owner's computer, the
# API's client, the pages and the kept-work helpers of 2026-12-04 to 12-13.
ond = _load("older_night_failed_disk", HERE.parent / "2026-12-19-older-night-failed-disk/"
            "rehearse_older_night_failed_disk.py")
rcm, ne, kr, ksc = ond.rcm, ond.ne, ond.kr, ond.ksc
kw, pages, gbp, bsm, kn = ne.kw, ne.pages, kr.gbp, ne.bsm, ne.kn
PROJECT, HTTP, HTTPS, VOLUME = rcm.PROJECT, rcm.HTTP, rcm.HTTPS, rcm.VOLUME
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand, collect, nights = (rcm.Log, rcm.Server, rcm.Phone, kr.Phones, kr.Hand, rcm.collect,
                                                     rcm.nights)
REPO, DOCKER_BIN, OWNER_TG = rcm.REPO, rcm.DOCKER_BIN, rcm.OWNER_TG
NIGHT, READY, running, kyiv_now = rcm.NIGHT, rcm.READY, rcm.running, rcm.kyiv_now
STEP_7, STEP_8 = kn.STEP_7, kn.STEP_8
NINA_TG, VIRA_TG, LARYSA_TG, LINA_TG = kr.NINA_TG, kr.VIRA_TG, kr.LARYSA_TG, ne.bsp.LINA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
BEIGE, CHOC = kr.BEIGE, kr.CHOC
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-phones-before-going-back-1219"
for module in (ond, rcm, ne, pages, gbp, kw, kr, ne.bs.asp.ksc, ne.bs, ne.bsp, bsm, ne.bc.bos, ne.bc, kn, ne.rf,
               ne.rs, ne.rk):
    module.WORK = WORK
BEFORE_UPDATE = "docker compose --profile ops run --rm ops                 # a backup now, before anything changes"
GRANT_LINA = ("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
              f"  --approved-by {OWNER_TG} --telegram-user-id {LINA_TG} --store MAIN --role SELLER --name \"Ліна\"")
PEOPLE_LIST = "docker compose run --rm --no-deps api python -m scripts.people list"
ENDED = "Сесію завершено"
DEBTOR, DEBTOR_PHONE = "Марта Пізня", "0671110004"
JOURNALS = {"Ніна": "return-pending", "Віра": "credit-pending", "Лариса": "stocktake-count-pending"}
STATE = ("SELECT 'sales', count(*) FROM sale UNION ALL SELECT 'refunds', count(*) FROM refund\n"
         "UNION ALL SELECT 'credits', count(*) FROM customer_credit UNION ALL SELECT 'payments', count(*) FROM credit_entry "
         "WHERE kind = 'PAYMENT'\nUNION ALL SELECT 'stocktakes', count(*) FROM stocktake "
         "UNION ALL SELECT 'counts', count(*) FROM stocktake_count;")


def plain(value: str) -> str:
    return " ".join(value.replace(chr(0xA0), " ").replace(chr(0x202F), " ").split())


def state(server: Server, title: str) -> dict[str, int]:
    rows = server.psql("\\set ON_ERROR_STOP on\n" + STATE, title=title).splitlines()
    return {r.split("|")[0]: int(r.split("|")[1]) for r in rows if r}


def ids(server: Server, title: str) -> str:
    return server.psql(f"SELECT string_agg(telegram_user_id::text || ' ' || id::text, ', ' ORDER BY telegram_user_id) "
                       f"FROM app_user WHERE telegram_user_id IN ({VIRA_TG}, {LINA_TG});", title=title)


def sale_keys(hand: Hand) -> list[str]:
    """The phone's kept sales, by their keys alone (2026-12-13)."""
    return sorted(k for k in hand.storage() if k.startswith("birka:sale-pending:"))


def sold_lost(hand: Hand, variant: str, size: str, location: str, price: str) -> dict | None:
    """A cash sale at the till, its answer lost; the phone then off the network (2026-12-13)."""
    kr.child_sale(hand, variant, size, location, price, lose=True)
    for _ in range(400):
        if hand.lost():
            hand.offline(on=True)
            break
        time.sleep(0.02)
    return hand.lost()


def lost_then_off(hand: Hand) -> None:
    """An operation whose answer was lost: held on the page, the server's
    answer in; the phone then off the network."""
    gbp.held_seen(hand)
    hand.offline(on=True)


def broken_disk(log: Log, server: Server) -> None:
    """Pair A's failed disk: `pg_control` zeroed, the database started over it."""
    image = server.sh("docker inspect -f '{{.Config.Image}}' $(docker compose ps -q db)",
                      title="The database's image", release=False).stdout.strip()
    server.sh("docker compose stop db", title="The database stopped, as the server's reboot stops it", release=False)
    server.sh(f"docker run --rm --network none -v {VOLUME}:/data --entrypoint sh {image} -c "
              "'dd if=/dev/zero of=/data/global/pg_control bs=8192 count=1 conv=notrunc 2>&1'",
              title="The failed disk: `global/pg_control` of the data directory overwritten with zeros",
              release=False)
    server.sh("docker compose start db", title="The database started, as the server's start starts it",
              release=False, expect=None)
    time.sleep(45)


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
    for line in (BEFORE_UPDATE, "3. **Everything: the backup taken before the update.**",
                 "At its first `# here` there is nothing to list: the owner repeats what they remember, and the "
                 "people's list is read to them before `up -d`"):
        ond.printed(line)
    log.write(f"# Rehearsal: every phone opened before going back whole; the old database gone with a sale kept by a "
              f"person given a role after the night\n\nMain, `{commit}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. "
              f"Compose project `{PROJECT}`, Caddy on 127.0.0.1:{HTTP}/{HTTPS}; `edge` and `data` internal; test "
              "secrets, the tests' fake bot token. The server's shell has a home of its own. The phones: headless "
              f"Chromium pages (`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, "
              "each with its own storage, opened without a Telegram version; their storage logged by its keys alone.")
    srv = WORK / "server/srv/birka"
    home = WORK / "server/home"
    home.mkdir(parents=True)
    server = Server(log, srv, override)
    server.shell["HOME"] = str(home)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; the backup before the update --------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{commit}`; the backup taken before an update")
        kr.install_at(log, server, srv, owner_pc, commit)
        log.check(running(server)[0] == commit, f"the API runs `{commit}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        server.sh(BEFORE_UPDATE, title="The update block's first line, as printed: the backup before the update",
                  timeout=900)
        backup = nights(server.infra / "backups")[-1]
        backup_at = server.psql("SELECT now();", title="Its time, for steps 7 and 8")
        at_backup = state(server, "What the backup holds")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects it")
        log.check(pulled.returncode == 0 and backup in nights(collected) and at_backup["sales"] == 0,
                  f"the backup before the update, `{backup}`, on the owner's computer: {at_backup}")

        # --- part 2 (B1): after the backup, work kept on three phones --------------------------------------
        log.write("\n# Part 2 (B1). After the backup: Ніна sells, Марта buys on credit, Лариса begins a stocktake; "
                  "then work on each kept on a phone")
        phones = Phones(log)
        for key, tg, name in (("nina", NINA_TG, "Ніна"), ("vira", VIRA_TG, "Віра"), ("larysa", LARYSA_TG, "Лариса")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        nina, vira, larysa = hands["nina"], hands["vira"], hands["larysa"]
        gbp.new_sale(nina, BEIGE, "S", "1800")
        sold = nina.see(role("button", "Новий продаж"))
        choc, choc_sizes = goods.models["Лоран шоколад"]
        credit = owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()), "payment_method": "CASH",
            "lines": [{"product_variant_id": choc, "size_id": choc_sizes["L"], "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "2100.00"}],
            "credit": {"customer_name": DEBTOR, "customer_phone": DEBTOR_PHONE, "paid_now": "600.00"}},
            key=True, expect=201)["credit"]["credit_id"]

        def owed() -> Decimal:
            return Decimal(owner.get(f"/api/v1/credits/{credit}")["owed"])

        kw.begin_stocktake(larysa)
        kw.give_back(nina, f"{BEIGE} · S", "Лоран", offline=True)
        kw.pay_in(vira, DEBTOR, "500", lose=True)
        lost_then_off(vira)
        kw.count_at(larysa, BEIGE, "M", 7, lose=True)
        lost_then_off(larysa)
        kinds = {"Ніна": nina, "Віра": vira, "Лариса": larysa}
        left = state(server, "What the server being left holds")
        log.check(sold and all(kw.kept(h, JOURNALS[n]) for n, h in kinds.items()) and owed() == 1000
                  and left["refunds"] == 0 and left["counts"] == 1,
                  "kept: Ніна's return of the Лоран бежевий S she sold after the backup, never sent; Віра's 500 on "
                  f"{DEBTOR}'s debt of after the backup (2 100, 600 paid then), recorded, its answer lost; Лариса's "
                  "count of Лоран бежевий M, 7, in the stocktake begun after the backup, recorded, its answer lost: "
                  f"{[(n, kw.keeps(h)) for n, h in kinds.items()]}; the server being left: {left}, owed {owed()}")

        # --- part 3 (B1): every phone opened before going back ------------------------------------------
        log.write("\n# Part 3 (B1). Every phone opened before going back: each back on the network, the app opened "
                  "again from the bot, on the server being left")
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
        before = state(server, "What the server being left holds once every phone was opened")
        log.check(all(s[0] for s in settled.values()) and not any(kw.keeps(h) for h in kinds.values())
                  and before["refunds"] == 1 and before["counts"] == 1 and owed() == 1000,
                  "each phone settles on the server being left and keeps nothing: Ніна's return recorded; Віра's "
                  f"payment and Лариса's count answered as recorded, not again: {before}, owed {owed()}")

        # --- part 4 (B1): going back whole on the same server ---------------------------------------------
        log.write("\n# Part 4 (B1). Going back whole on the same server, from the backup taken before the update, "
                  "by the server runbook's block")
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

        # --- part 5 (B1): the phones after going back --------------------------------------------------------
        log.write("\n# Part 5 (B1). The three phones opened again from the bot, on the server gone back")
        after: dict[str, tuple[list[str], list[str]]] = {}
        for name, hand in kinds.items():
            hand.calls()
            kw.opened(hand)
            time.sleep(6)
            after[name] = (hand.calls(), kw.said(hand)[:5])
            log.write(f"\n{name}: asked {after[name][0][:10]}; it says {after[name][1]}; keeps {kw.keeps(hand)}")
        nina.calls()
        nina.till()
        till = plain(kw.words(nina))
        log.write(f"\nНіна's till: `{till[:400]}`")
        log.check(not any(kw.keeps(h) for h in kinds.values())
                  and not any(c.endswith(" 404") or (c.startswith("POST") and "/auth/telegram" not in c)
                              for calls, _ in after.values() for c in calls)
                  and "Кошик" in till,
                  "none of the three phones is held: each keeps nothing, sends nothing but its sign-in, gets no «not "
                  "found»; Ніна's till opens")

        # --- part 6 (B2): the night; Ліна given a role after it; two sales kept --------------------------------
        log.write("\n# Part 6 (B2). The first night here; then Ліна made a seller of MAIN; Віра and Ліна each sell, "
                  "the answer lost")
        server.sh(NIGHT, title="The night (cron's command, by hand)", timeout=900)
        night = nights(server.infra / "backups")[-1]
        at_night = (state(server, "What the night holds"), ids(server, "The people's rows at the night"))
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected)
                  and at_night[1].startswith(f"{VIRA_TG} ") and str(LINA_TG) not in at_night[1],
                  f"the owner's computer holds {night}: Віра has her row, Ліна none (`{at_night[1]}`)")
        server.sh(GRANT_LINA, title="Ліна, a seller of MAIN, on the owner's word")
        phones.do("new", phone="lina", tg=LINA_TG, name="Ліна", version=None)
        hands["lina"] = lina = Hand(phones, "lina")
        kw.opened(lina)
        beige, beige_m = goods.size("Лоран бежевий", "M")
        lost_v = sold_lost(vira, beige, beige_m, goods.shared, "2000.00")
        lost_l = sold_lost(lina, choc, choc_sizes["L"], goods.shared, "2400.00")
        old_ids = ids(server, "The people's rows before the disk fails")
        kept_sales = {"Віра": sale_keys(vira), "Ліна": sale_keys(lina)}
        sold_now = state(server, "What the server holds with the two kept")
        log.write(f"\nThe phones' kept sales, by key: {kept_sales}")
        log.check(all(bool(x) and x.get("status") == 201 for x in (lost_v, lost_l))
                  and kr.keeping(vira, "sale") and kr.keeping(lina, "sale")
                  and sold_now["sales"] == at_night[0]["sales"] + 2,
                  f"Віра's and Ліна's sales recorded, each answer lost, each kept: «{kr.HEADINGS['sale']}»")

        # --- part 7 (B2): the disk fails; going back whole, the old database gone ------------------------------
        log.write("\n# Part 7 (B2). The disk fails; the same server goes back whole from the owner's newest night, "
                  "by the block's «database lost» variant")
        broken_disk(log, server)
        seen = server.sh("docker compose ps db\n"
                         f"curl -ksS https://localhost:{HTTPS}/api/v1/ready; echo",
                         title="`docker compose ps db`, readiness", release=False, expect=None).stdout
        log.check("Restarting" in seen and "database" in seen,
                  "the database restarting over broken files; readiness says `database`")
        chosen = ond.newest_ok(collected)
        dump = ksc.open_night(log, owner_pc, collected, chosen)
        rcm.the_copy(log, server, home, remote, dump, "The copy, from the owner's computer")
        parts = rcm.going_back(srv, commit)
        lines = parts[0].strip().splitlines()
        assert lines[1].startswith("docker compose --profile ops run --rm ops"), lines
        server.sh("\n".join([lines[0], *lines[2:]]), title="The block to its first `# here`, its first line left "
                                                           "out", timeout=2400, tail=10)
        unread = server.sh("docker compose exec -T db sh -c 'psql -U \"$POSTGRES_USER\" \"$POSTGRES_DB\" -At -c "
                           "\"SELECT 1\"'", title="At its first `# here`: can the database still be read?",
                           release=False, expect=None)
        log.write("\nNothing to list from: the owner repeats what they remember — Ліна was made a seller of MAIN "
                  "after the night.")
        server.sh(parts[1], title="The block, to its second `# here`: the database removed, restored, its rights",
                  timeout=2400, tail=10)
        server.sh(GRANT_LINA, title="At its second `# here`, before the API starts: what the owner remembers, "
                                    "Ліна's grant made again")
        server.sh(PEOPLE_LIST, title="And the people's list, read to the owner")
        server.sh(parts[2], title="The block, its end: started", timeout=600, tail=6)
        server.sh("rm ~/birka.dump", title="«Delete `birka.dump`, here»")
        dump.unlink()
        new_ids = ids(server, "The people's rows, gone back")
        old_by = dict(r.split() for r in old_ids.split(", "))
        new_by = dict(r.split() for r in new_ids.split(", "))
        gone_back = state(server, "What the server holds, gone back")
        log.write(f"\nThe people's rows: before `{old_ids}`; gone back `{new_ids}`")
        log.check(chosen == night and unread.returncode != 0 and gone_back == at_night[0]
                  and old_by.get(str(VIRA_TG)) == new_by.get(str(VIRA_TG))
                  and None not in (old_by.get(str(LINA_TG)), new_by.get(str(LINA_TG)))
                  and old_by.get(str(LINA_TG)) != new_by.get(str(LINA_TG)),
                  f"from the newest night, `{chosen}`; the old database unread at the first `# here`; gone back to the "
                  f"night's {gone_back}; Віра's row as before, Ліна's made again under a new id")

        # --- part 8 (B2): the two phones --------------------------------------------------------------------
        log.write("\n# Part 8 (B2). Віра's page back on the network; Ліна's back on the network, then opened again "
                  "from the bot")
        sent, told, kept_now = kr.back_on(vira, "Віра", "sale", log)
        made = state(server, "What the server holds after Віра's page")
        log.check(sum(1 for c in sent if c.startswith("POST /api/v1/sales ")) == 1
                  and any(c.startswith("POST /api/v1/sales ") and c.endswith(" 201") for c in sent)
                  and made["sales"] == at_night[0]["sales"] + 1 and "sale-pending" not in kept_now,
                  f"Віра's kept sale sent once and recorded once; her phone keeps nothing: sent {sent}")
        lina.calls()
        lina.offline(on=False)
        ended = lina.see(text(starts(ENDED)), timeout=40000)
        time.sleep(2)
        first_calls = lina.calls()
        ended_words = plain(kw.words(lina))
        lina.calls()
        kw.opened(lina)
        time.sleep(8)
        again_calls = lina.calls()
        kept_after = sale_keys(lina)
        made = state(server, "What the server holds after Ліна's page opened again")
        hers = server.psql(f"SELECT count(*) FROM sale s JOIN app_user u ON u.id = s.seller_user_id "
                           f"WHERE u.telegram_user_id = {LINA_TG};", title="Ліна's sales on the server gone back")
        log.write(f"\nЛіна's page back on the network: asked {first_calls}; says `{ended_words[:500]}`. Opened again: "
                  f"asked {again_calls}; keeps {kept_after}; the server's sales {made['sales']}, Ліна's `{hers}`")
        log.check(ended and any(c.endswith(" 401") for c in first_calls) and "Незавершене збережено" in ended_words
                  and not any(c.endswith(" 401") for c in again_calls),
                  f"Ліна's token refused (401): «{ENDED}…», «Незавершене збережено.»; opened again, she signs in")
        log.check(kept_after == kept_sales["Ліна"] and hers == "0" and made["sales"] == at_night[0]["sales"] + 1,
                  "as on 2026-12-13 (owner pack № 105): her phone keeps the sale under her old row, neither shown "
                  "nor sent; the server holds none of hers")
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

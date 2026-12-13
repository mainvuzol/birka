"""Restoring for real while two people given a role after the night each
keep work of another kind: a return at the till, and the drawer's first
count. The item the restores of the same night left
(restore-kept-payment-rehearsal-2026-12-13-report.md, «Not rehearsed»: a
return or a count kept by such a person), on servers at main's code, both
by step 8 as written. A reading for the owner's question № 105, not a rule.

A phone keeps a return under `birka:return-pending:<organization>:<user>:
<store>`, the drawer's count under `birka:cash-pending:…`, as a sale and a
payment (`frontend/src/App.tsx`); another person's key is not theirs
(business rules, «a session's end»):

1. Installed at main. Through the API, the owner sells «Лоран бежевий» M
   at MAIN, 1 800, cash. The night, by cron's command; the owner's
   computer collects it.
2. After the night: Ліна and Соня granted sellers of MAIN. Each opens the
   app for the first time with no network: Ліна returns the coat, Соня
   makes the drawer's first count, 1 000; each kept, never sent.
3. On the old server's database: step 8's list, and whose row was made
   since the night. The old server lost; restoring for real onto a new
   server: steps 3-5, then step 8's grants of both, as written; step 6.
4. Each page back on the network, then opened again from the bot: the
   return and the count shown or sent? (By the restores of the same night,
   a sale and a payment: no.)

Not adopted anywhere: the runbook says what happens, and is unchanged
otherwise until the owner answers. The phones are headless Chromium pages,
a Pixel 7's screen in Kyiv's time, each with its own storage, opened
without a Telegram version. Everything runs in the Compose project
`birka-kept-check`, one server at a time, Caddy on this Mac's loopback
(58280/58643), the phones' server on 58992. Test secrets are made for the
run and kept out of the log; the phones' storage is logged by its keys
alone. This project's images are removed at the end; the build cache
stays.

Usage: rehearse_restore_kept_return_count.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import os
import re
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


# The same row's reading, of the same night, and through it the phones
# first signed in after the night and the kept work onto a new server.
rs = _load("restore_same_id", HERE.parent / "2026-12-13-restore-same-id/rehearse_restore_same_id.py")
rf, kn, bc, bsm, bsp, bs, kr, kw, pages, ksc = rs.rf, rs.kn, rs.bc, rs.bsm, rs.bsp, rs.bs, rs.kr, rs.kw, rs.pages, rs.ksc
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
assert kr.JOURNALS["count"] == "cash-pending" and kr.PATHS["count"] == "POST /api/v1/cash/closes"
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG
LINA_TG, SONIA_TG = rf.LINA_TG, 700_000_499
role, text, starts = kr.role, kr.text, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-restore-kept-return-count-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = kn.WORK = rf.WORK = rs.WORK = WORK
NIGHT, READY, STEP_7, STEP_8, MADE_SINCE = kn.NIGHT, kn.READY, kn.STEP_7, kn.STEP_8, rs.MADE_SINCE
plain, ENDED = rf.plain, rf.ENDED
BEIGE = kw.BEIGE
PEOPLE = ((LINA_TG, "Ліна"), (SONIA_TG, "Соня"))


def grant(tg: int, name: str) -> str:
    return ("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
            f"  --approved-by {OWNER_TG} --telegram-user-id {tg} --store MAIN --role SELLER --name \"{name}\"")


def kept_keys(hand: Hand, journal: str) -> list[str]:
    """The phone's kept work of one kind, by its keys alone."""
    return sorted(k for k in hand.storage() if k.startswith(f"birka:{journal}:"))


def back_and_again(log: Log, hand: Hand, name: str, journal: str, path: str) -> tuple[bool, str, list[str], list[str]]:
    """Back on the network: the session's end; opened again: what it asked
    and keeps."""
    hand.calls()
    hand.offline(on=False)
    ended = hand.see(text(starts(ENDED)), timeout=40000)
    time.sleep(2)
    first_calls = hand.calls()
    ended_words = plain(kw.words(hand))
    kw.opened(hand)
    time.sleep(8)
    again_calls = hand.calls()
    kept_after = kept_keys(hand, journal)
    log.write(f"\n{name}'s page back on the network: it asked {first_calls}; it says `{ended_words[:400]}`.\n\n"
              f"Opened again: it asked {again_calls}; it says `{plain(kw.words(hand))[:500]}`; keeps {kept_after}")
    return ended and "Незавершене збережено" in ended_words, ended_words, again_calls, kept_after


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    collected = owner_pc / "birka-backups"
    collected.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(kr.OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: restoring for real while two people given a role after the night keep a return and the "
              f"drawer's first count\n\nMain, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project "
              f"`{PROJECT}`, one server at a time, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake "
              "bot token; no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own "
              "storage, opened without a Telegram version; their storage logged by its keys alone.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    old: Server | None = server
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; a sale to return; the night ---------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; a sale to return; the night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        beige, beige_m = goods.size("Лоран бежевий", "M")
        owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": beige, "size_id": beige_m, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "1800.00"}], "payment_method": "CASH"}, key=True, expect=201)

        def ledger(title: str) -> str:
            return server.psql("SELECT (SELECT count(*) FROM refund) || ' returns, ' || (SELECT count(*) FROM "
                               "cash_close) || ' counts';", title=title)

        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        night_at = server.psql("SELECT now();", title="The night's time, for steps 7 and 8")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected)
                  and ledger("Returns and counts at the night") == "0 returns, 0 counts",
                  f"the owner's computer holds {night}: the sale, no return, no count")

        # --- part 2: after the night; a return and a count kept ---------------------------------
        log.write("\n# Part 2. After the night: Ліна and Соня granted; each opens the app for the first time; with no "
                  "network, Ліна returns the coat and Соня makes the drawer's first count")
        for tg, name in PEOPLE:
            server.sh(grant(tg, name), title=f"{name}, a seller of MAIN, on the owner's word")
        phones = Phones(log)
        for key, (tg, name) in zip(("lina", "sonia"), PEOPLE):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        lina, sonia = hands["lina"], hands["sonia"]
        kw.give_back(lina, f"{BEIGE} · M", "Лоран", offline=True)
        returned = lina.see(role("heading", "Повернення ще не підтверджено"))
        kr.first_count(sonia, "1000", offline=True)
        counted = kr.shown_kept(sonia, "count")
        kept_before = {"lina": kept_keys(lina, "return-pending"), "sonia": kept_keys(sonia, "cash-pending")}
        log.write(f"\nThe phones' kept work, by key: {kept_before}")
        log.check(returned and kw.kept(lina, "return-pending") and counted and kr.keeping(sonia, "count")
                  and ledger("Returns and counts with both kept") == "0 returns, 0 counts",
                  f"{kyiv_now():%H:%M:%S} each kept, never sent: «Повернення ще не підтверджено» on Ліна's page, "
                  f"«{kr.HEADINGS['count']}» on Соня's")

        # --- part 3: the rows; the old server lost; restoring for real ------------------------
        log.write("\n# Part 3. On the old database: step 8's list and whose row was made since the night; the old "
                  "server lost; restoring for real on a new server, step 8 as written")
        server.psql(STEP_7.format(night=night_at), title="7. Erasures on request since the night")
        listed_8 = server.psql(STEP_8.format(night=night_at), title="8. Access changed since the night")
        made_since = server.psql(MADE_SINCE.format(night=night_at),
                                 title="Beside 8: whose row was made since the night, and its id")
        rows = dict(line.split() for line in made_since.splitlines() if line.strip())
        sonia_id, lina_id = rows.get(str(SONIA_TG)), rows.get(str(LINA_TG))
        log.check(str(LINA_TG) in listed_8 and str(SONIA_TG) in listed_8 and None not in (sonia_id, lina_id)
                  and bool(kept_before["lina"]) and lina_id in kept_before["lina"][0]
                  and bool(kept_before["sonia"]) and sonia_id in kept_before["sonia"][0],
                  f"8 lists both grants; both rows made since the night, each the id its phone keeps its work under "
                  f"(`{' / '.join(made_since.splitlines())}`)")
        server.sh("docker compose --profile ops down -v --remove-orphans",
                  title="The old server is lost, its volumes too")
        old = None
        dump = ksc.open_night(log, owner_pc, collected, night)
        srv_new = WORK / "new-server/srv/birka"
        subprocess.run(["git", "clone", "-q", str(REPO), str(srv_new)], check=True)
        subprocess.run(["git", "-C", str(srv_new), "checkout", "-q", "--detach", new], check=True)
        server = Server(log, srv_new, override)
        shutil.copy(srv / "infra/.env", srv_new / "infra/.env")
        os.chmod(srv_new / "infra/.env", 0o600)
        (server.infra / "backups").mkdir()
        shutil.copy(dump, server.infra / "backups/birka.dump")
        log.write("\nThe new server: a fresh clone at the same commit, the old `.env` (from the password manager), "
                  "`birka.dump` copied into `infra/backups/`; built as the install's step 3 builds.")
        server.sh("docker compose build\ndocker compose --profile ops build ops", title="3. The build",
                  timeout=2400, tail=5)
        server.sh("docker compose up -d --wait db", title="3. The database alone")
        server.sh("docker compose exec -T db sh -c 'pg_restore --username=\"$POSTGRES_USER\" --dbname=\"$POSTGRES_DB\" "
                  "--exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump",
                  title="4. The restore, through the database's own container")
        server.sh("docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
                  "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role",
                  title="5. The schema (nothing to do: the code is the night's) and the app's role")
        for tg, name in PEOPLE:
            server.sh(grant(tg, name), title=f"8, before step 6: {name}'s grant made again, on the owner's word")
        server.sh(f"docker compose up -d\n{READY}", title="6. Start", timeout=600)
        server.sh("rm backups/birka.dump", title="6. The plaintext dump deleted once the shop runs")
        dump.unlink(missing_ok=True)
        owner = Phone(OWNER_TG, "Власниця")
        new_rows = server.psql(f"SELECT string_agg(telegram_user_id::text || ' ' || id::text, ', ' ORDER BY "
                               f"telegram_user_id) FROM app_user WHERE telegram_user_id IN ({LINA_TG}, {SONIA_TG});",
                               title="Their rows on the new server")
        log.check(running(server)[0] == new and f"{SONIA_TG} {sonia_id}" not in new_rows
                  and f"{LINA_TG} {lina_id}" not in new_rows
                  and ledger("Returns and counts on the new server") == "0 returns, 0 counts",
                  f"the new server runs `{new}` as the night left it; Ліна's and Соня's rows made anew, each with a new "
                  f"id (`{new_rows}`)")

        # --- part 4: each back on the network, then opened again ---------------------------------
        log.write("\n# Part 4. Each page back on the network; then the app opened again from the bot")
        lina_seen = back_and_again(log, lina, "Ліна", "return-pending", "/refunds")
        sonia_seen = back_and_again(log, sonia, "Соня", "cash-pending", "/cash/closes")
        after = ledger("Returns and counts after both pages")
        for name, seen, path, journal, kind in (("Ліна's return", lina_seen, "/refunds", "lina", "return"),
                                                 ("Соня's count", sonia_seen, "/cash/closes", "sonia", "count")):
            told, words, again_calls, kept_after = seen
            log.check(told and not any(path in c for c in again_calls if c.startswith("POST "))
                      and kept_after == kept_before[journal],
                      f"{name}: the token refused (401), «Незавершене збережено.»; opened again, signed in anew, the "
                      f"{kind} neither sent nor sent again, still kept under the old row")
        log.check(after == "0 returns, 0 counts", f"the new server: nothing recorded (`{after}`)")
        log.write(f"\nThe pages' console errors: {({k: h.errors() for k, h in hands.items()})}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        if phones:
            try:
                phones.quit()
            except Exception:  # noqa: BLE001
                pass
        for each in [s for s in (old, server) if s is not None]:
            try:
                each.sh("docker compose --profile ops down -v --remove-orphans", title="Removed", expect=None)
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

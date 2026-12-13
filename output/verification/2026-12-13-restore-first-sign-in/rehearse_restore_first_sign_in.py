"""Restoring for real while two phones keep a sale, each first signed in
after the night: one person granted before it, one granted after it and
made again by step 8. The item the kept work onto a new server left
(kept-new-server-rehearsal-2026-12-13-report.md, «Not rehearsed»: a phone
first signed in after the night), on servers at main's code.

What decides it: `scripts.people grant` makes a person's row
(`app_user`, its own id) the first time; a sign-in only refreshes its name.
A phone keeps a sale under `birka:sale-pending:<organization>:<user>:
<store>`, the user's id, and another person's key on the same phone is not
theirs (business rules, «a session's end»). Step 8 of restoring for real
makes again, with `scripts.people`, a person given a role since the night.

1. Installed at main; three models, stock. The night, by cron's command;
   the owner's computer collects it.
2. After the night: Ліна granted a seller of MAIN, on the owner's word.
   Віра, a seller of MAIN since before the night, and Ліна open the app for
   the first time. Each sells; each answer is lost, the sale recorded on the
   old server; each phone keeps it.
3. Steps 7 and 8's lists on the old server's database: step 8 names Ліна's
   grant. The old server is lost, its volumes too. Restoring for real onto
   a new server: steps 3-5, step 8's grant made again before step 6, step 6.
4. Віра's page back on the network: her kept sale sent once, recorded once,
   no sign-in asked?
5. Ліна's page back on the network, then opened again from the bot: what is
   refused, what it says, what is sent, what the phone keeps?

The phones are headless Chromium pages, a Pixel 7's screen in Kyiv's time,
each with its own storage, opened without a Telegram version. Everything
runs in the Compose project `birka-kept-check`, one server at a time, Caddy
on this Mac's loopback (58280/58643), the phones' server on 58992. Test
secrets are made for the run and kept out of the log; the phones' storage
is logged by its keys alone. This project's images are removed at the end;
the build cache stays.

Usage: rehearse_restore_first_sign_in.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import os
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


# The kept work onto a new server, of the same night, and through it the
# runs before: the project, install, people, phones, the night, the owner's
# key, steps 7 and 8.
kn = _load("kept_new_server", HERE.parent / "2026-12-13-kept-new-server/rehearse_kept_new_server.py")
bc, bsm, bsp, bs, kr, kw, pages, ksc = kn.bc, kn.bsm, kn.bsp, kn.bs, kn.kr, kn.kw, kn.pages, kn.ksc
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
assert kr.JOURNALS["sale"] == "sale-pending" and kr.PATHS["sale"] == "POST /api/v1/sales"
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG
VIRA_TG, LINA_TG = kw.VIRA_TG, bsp.LINA_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-restore-first-sign-in-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = kn.WORK = WORK
NIGHT, READY, STEP_7, STEP_8, sales = kn.NIGHT, kn.READY, kn.STEP_7, kn.STEP_8, kn.sales
GRANT_LINA = ("docker compose run --rm --no-deps api python -m scripts.people grant \\\n"
              f"  --approved-by {OWNER_TG} --telegram-user-id {LINA_TG} --store MAIN --role SELLER --name \"Ліна\"")
ENDED = "Сесію завершено"


def plain(value: str) -> str:
    return " ".join(value.replace(chr(0xa0), " ").replace(chr(0x202f), " ").split())


def ids(server: Server, title: str) -> str:
    return server.psql(f"SELECT string_agg(telegram_user_id::text || ' ' || id::text, ', ' ORDER BY telegram_user_id) "
                       f"FROM app_user WHERE telegram_user_id IN ({VIRA_TG}, {LINA_TG});", title=title)


def sale_keys(hand: Hand) -> list[str]:
    """The phone's kept sales, by their keys alone."""
    return sorted(k for k in hand.storage() if k.startswith("birka:sale-pending:"))


def sold_lost(hand: Hand, variant: str, size: str, location: str, price: str) -> dict | None:
    """A cash sale at the till, its answer lost; the phone then off the network."""
    kr.child_sale(hand, variant, size, location, price, lose=True)
    for _ in range(400):
        if hand.lost():
            hand.offline(on=True)
            break
        time.sleep(0.02)
    return hand.lost()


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
    log.write(f"# Rehearsal: restoring for real while two phones keep a sale, each first signed in after the night\n\n"
              f"Main, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, one server at "
              f"a time, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of the "
              "compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on "
              f"127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, opened "
              "without a Telegram version; their storage logged by its keys alone.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    old: Server | None = server
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; the night -------------------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; the night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран бежевий", "M", 3)
        goods.receive("Лоран шоколад", "L", 2)
        choc, choc_l = goods.size("Лоран шоколад", "L")
        beige, beige_m = goods.size("Лоран бежевий", "M")
        log.write("\nUsed through the API: three models; three Лоран бежевий M and two Лоран шоколад L into "
                  "«Спільний склад».")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        night_at = server.psql("SELECT now();", title="The night's time, for steps 7 and 8")
        at_night = (sales(server, "The night's sales"), ids(server, "The people's rows at the night"))
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected) and at_night[0] == 0
                  and at_night[1].startswith(f"{VIRA_TG} ") and str(LINA_TG) not in at_night[1],
                  f"the owner's computer holds {night}: no sale; Віра has her row, Ліна none (`{at_night[1]}`)")

        # --- part 2: after the night; first sign-ins; kept ------------------------------
        log.write("\n# Part 2. After the night: Ліна granted; Віра and Ліна open the app for the first time; each "
                  "sale's answer lost")
        server.sh(GRANT_LINA, title="Ліна, a seller of MAIN, on the owner's word")
        phones = Phones(log)
        for key, tg, name in (("vira", VIRA_TG, "Віра"), ("lina", LINA_TG, "Ліна")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        vira, lina = hands["vira"], hands["lina"]
        lost_v = sold_lost(vira, beige, beige_m, goods.shared, "2000.00")
        lost_l = sold_lost(lina, choc, choc_l, goods.shared, "2400.00")
        old_ids = ids(server, "The people's rows on the old server")
        kept_before = {"vira": sale_keys(vira), "lina": sale_keys(lina)}
        after = sales(server, "The old server's sales after the night")
        log.write(f"\nThe phones' kept sales, by key: {kept_before}")
        log.check(all(bool(x) and x.get("status") == 201 for x in (lost_v, lost_l))
                  and kr.keeping(vira, "sale") and kr.shown_kept(vira, "sale")
                  and kr.keeping(lina, "sale") and kr.shown_kept(lina, "sale") and after == 2,
                  f"{kyiv_now():%H:%M:%S} Віра's and Ліна's sales recorded on the old server, each answer lost, each "
                  f"kept: «{kr.HEADINGS['sale']}»; the old server holds {after} sales")

        # --- part 3: the old server lost; restoring for real ------------------------------
        log.write("\n# Part 3. Steps 7 and 8's lists on the old server's database; the old server lost; restoring "
                  "for real (backup runbook) on a new server, step 8's grant made again before step 6")
        listed_7 = server.psql(STEP_7.format(night=night_at), title="7. Erasures on request since the night")
        listed_8 = server.psql(STEP_8.format(night=night_at), title="8. Access changed since the night")
        log.check(listed_7 == "" and "people.granted" in listed_8 and str(LINA_TG) in listed_8
                  and str(VIRA_TG) not in listed_8,
                  "7: nobody erased; 8: Ліна's grant alone, Віра's first sign-in no line")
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
        server.sh(GRANT_LINA, title="8, before step 6: Ліна's grant made again, on the owner's word")
        server.sh("docker compose run --rm --no-deps api python -m scripts.people list",
                  title="8, before step 6: `scripts.people list` read to the owner")
        server.sh(f"docker compose up -d\n{READY}", title="6. Start", timeout=600)
        server.sh("rm backups/birka.dump", title="6. The plaintext dump deleted once the shop runs")
        dump.unlink(missing_ok=True)
        new_ids = ids(server, "The people's rows on the new server")
        restored = sales(server, "The new server's sales")
        old_by = dict(row.split() for row in old_ids.split(", "))
        new_by = dict(row.split() for row in new_ids.split(", "))
        same_vira = old_by.get(str(VIRA_TG)) is not None and old_by.get(str(VIRA_TG)) == new_by.get(str(VIRA_TG))
        lina_old, lina_new = old_by.get(str(LINA_TG)), new_by.get(str(LINA_TG))
        log.write(f"\nThe people's rows: old `{old_ids}`; new `{new_ids}`")
        log.check(running(server)[0] == new and restored == 0 and same_vira and None not in (lina_old, lina_new)
                  and lina_old != lina_new,
                  f"the new server runs `{new}`, the night's sales ({restored}); Віра's row as before; Ліна's made "
                  "again with a new id")

        # --- part 4: Віра back on the network -----------------------------------------------
        log.write("\n# Part 4. Віра's page back on the network")
        sent, told, kept_now = kr.back_on(vira, "Віра", "sale", log)
        made = sales(server, "The new server's sales after Віра's page")
        log.check(sum(1 for c in sent if c.startswith("POST /api/v1/sales ")) == 1
                  and any(c.startswith("POST /api/v1/sales ") and c.endswith(" 201") for c in sent)
                  and not any(c.endswith(" 401") for c in sent) and made == 1 and "sale-pending" not in kept_now,
                  f"Віра's sale sent once to the new server and recorded once ({made} sale); her phone keeps nothing; "
                  f"no sign-in asked: sent {sent}")

        # --- part 5: Ліна back on the network, then opened again ------------------------------
        log.write("\n# Part 5. Ліна's page back on the network; then the app opened again from the bot")
        lina.calls()
        lina.offline(on=False)
        ended = lina.see(text(starts(ENDED)), timeout=40000)
        time.sleep(2)
        first_calls = lina.calls()
        ended_words = plain(kw.words(lina))
        log.write(f"\nЛіна's page back on the network: it asked {first_calls}; it says `{ended_words[:600]}`; keeps "
                  f"{sale_keys(lina)}")
        log.check(ended and any(c.endswith(" 401") for c in first_calls) and "Незавершене збережено" in ended_words,
                  f"Ліна's token refused (401): «{ENDED}…», «Незавершене збережено.»")
        lina.calls()
        kw.opened(lina)
        time.sleep(8)
        again_calls = lina.calls()
        again_words = plain(kw.words(lina))
        kept_after = sale_keys(lina)
        made = sales(server, "The new server's sales after Ліна's page opened again")
        lina_sales = server.psql(f"SELECT count(*) FROM sale s JOIN app_user u ON u.id = s.seller_user_id "
                                 f"WHERE u.telegram_user_id = {LINA_TG};", title="Ліна's sales on the new server")
        log.write(f"\nЛіна's page opened again: it asked {again_calls}; it says `{again_words[:700]}`; keeps "
                  f"{kept_after}; the new server holds {made} sales, Ліна's: `{lina_sales}`")
        log.check(not any(c.endswith(" 401") for c in again_calls), "opened again from the bot, Ліна is signed in")
        log.check(made == 2 and not kept_after,
                  f"Ліна's kept sale sent once to the new server and recorded once ({made} sales); her phone keeps "
                  f"nothing (keeps {kept_after})")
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

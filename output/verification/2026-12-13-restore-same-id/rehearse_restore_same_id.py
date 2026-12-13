"""A reading for the owner's question № 105 (b), not a rule: restoring for
real while the phone of a person first given a role after the night keeps a
sale, that person made again under the row the old server had given them.

The kept work onto a new server with phones first signed in after the night
(restore-first-sign-in-rehearsal-2026-12-13-report.md) found that a person
given a role since the night is made again by step 8 under a new row, and
the sale their phone kept from after the night is then never sent: the
phone keeps it under the old row's id (`birka:sale-pending:<organization>:
<user>:<store>`), and another person's key is not theirs. This tries the
other way the question offers, with the old database still readable, on
servers at main's code:

1. Installed at main; stock. The night, by cron's command; the owner's
   computer collects it.
2. After the night: Ліна granted a seller of MAIN. Віра, a seller of MAIN
   since before the night, and Ліна open the app for the first time. Ліна
   sells; the answer is lost, the sale recorded on the old server; her
   phone keeps it.
3. On the old server's database, beside step 8's list: the people whose row
   was made since the night, by Telegram id and row. Ліна alone, not Віра?
4. The old server lost; restoring for real onto a new server: steps 3-5;
   before step 6, in the same `psql`, Ліна's row made again with the id the
   list gave, then step 8's grant as written; step 6.
5. Ліна's page back on the network: her kept sale sent once, recorded once,
   no sign-in asked?

Not adopted anywhere: the runbook is unchanged until the owner answers.
The phones are headless Chromium pages, a Pixel 7's screen in Kyiv's time,
each with its own storage, opened without a Telegram version. Everything
runs in the Compose project `birka-kept-check`, one server at a time, Caddy
on this Mac's loopback (58280/58643), the phones' server on 58992. Test
secrets are made for the run and kept out of the log; the phones' storage
is logged by its keys alone. This project's images are removed at the end;
the build cache stays.

Usage: rehearse_restore_same_id.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import os
import re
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


# The phones first signed in after the night, of the same night, and through
# it the kept work onto a new server and the runs before.
rf = _load("restore_first_sign_in", HERE.parent / "2026-12-13-restore-first-sign-in/rehearse_restore_first_sign_in.py")
kn, bc, bsm, bsp, bs, kr, kw, pages, ksc = rf.kn, rf.bc, rf.bsm, rf.bsp, rf.bs, rf.kr, rf.kw, rf.pages, rf.ksc
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG
VIRA_TG, LINA_TG = rf.VIRA_TG, rf.LINA_TG
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-restore-same-id-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = kn.WORK = rf.WORK = WORK
NIGHT, READY, STEP_7, STEP_8, sales = kn.NIGHT, kn.READY, kn.STEP_7, kn.STEP_8, kn.sales
GRANT_LINA, ids, sale_keys, sold_lost = rf.GRANT_LINA, rf.ids, rf.sale_keys, rf.sold_lost
# Beside step 8's list: whose row was made since the night, and its id.
MADE_SINCE = ("SELECT telegram_user_id || ' ' || id::text FROM app_user\n"
              "WHERE created_at > '{night}'\nORDER BY created_at;")
SAME_ROW = "INSERT INTO app_user (id, telegram_user_id, display_name) VALUES ('{id}', {tg}, 'Ліна');"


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
    log.write(f"# Rehearsal (a reading for № 105 (b)): a person given a role after the night, made again under the "
              f"same row\n\nMain, `{new}`; started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, "
              f"one server at a time, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; "
              "no way out of the compose network but Caddy's loopback. The phones: headless Chromium pages "
              f"(`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own "
              "storage, opened without a Telegram version; their storage logged by its keys alone.")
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
        goods.receive("Лоран шоколад", "L", 2)
        choc, choc_l = goods.size("Лоран шоколад", "L")
        log.write("\nUsed through the API: three models; two Лоран шоколад L into «Спільний склад».")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        night_at = server.psql("SELECT now();", title="The night's time, for steps 7 and 8")
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected), f"the owner's computer holds {night}")

        # --- part 2: after the night; Ліна's sale kept ----------------------------------
        log.write("\n# Part 2. After the night: Ліна granted; Віра and Ліна open the app for the first time; Ліна's "
                  "sale's answer lost")
        server.sh(GRANT_LINA, title="Ліна, a seller of MAIN, on the owner's word")
        phones = Phones(log)
        for key, tg, name in (("vira", VIRA_TG, "Віра"), ("lina", LINA_TG, "Ліна")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        lina = hands["lina"]
        lost = sold_lost(lina, choc, choc_l, goods.shared, "2400.00")
        kept_before = sale_keys(lina)
        after = sales(server, "The old server's sales after the night")
        log.write(f"\nЛіна's kept sales, by key: {kept_before}")
        log.check(bool(lost) and lost.get("status") == 201 and kr.keeping(lina, "sale")
                  and kr.shown_kept(lina, "sale") and after == 1,
                  f"{kyiv_now():%H:%M:%S} Ліна's sale recorded on the old server, its answer lost, kept: "
                  f"«{kr.HEADINGS['sale']}»")

        # --- part 3: on the old database, the rows made since the night ------------------
        log.write("\n# Part 3. On the old server's database: steps 7 and 8's lists, and the people whose row was made "
                  "since the night")
        server.psql(STEP_7.format(night=night_at), title="7. Erasures on request since the night")
        listed_8 = server.psql(STEP_8.format(night=night_at), title="8. Access changed since the night")
        made_since = server.psql(MADE_SINCE.format(night=night_at),
                                 title="Beside 8: whose row was made since the night, and its id")
        found = re.fullmatch(rf"{LINA_TG} ([0-9a-f-]{{36}})", made_since)
        lina_id = found.group(1) if found else None
        log.check(str(LINA_TG) in listed_8 and lina_id is not None and lina_id in kept_before[0]
                  and str(VIRA_TG) not in made_since,
                  f"Ліна's row alone was made since the night, its id the one her phone keeps the sale under; Віра's "
                  f"first sign-in made none (`{made_since}`)")

        # --- part 4: the old server lost; restoring for real, Ліна under the same row ---------
        log.write("\n# Part 4. The old server lost; restoring for real (backup runbook) on a new server, Ліна's row "
                  "made again with the same id before step 8's grant and step 6")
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
        server.psql(SAME_ROW.format(id=lina_id, tg=LINA_TG), title="Before 8: Ліна's row made again, the same id")
        server.sh(GRANT_LINA, title="8, before step 6: Ліна's grant made again, on the owner's word")
        server.sh("docker compose run --rm --no-deps api python -m scripts.people list",
                  title="8, before step 6: `scripts.people list` read to the owner")
        server.sh(f"docker compose up -d\n{READY}", title="6. Start", timeout=600)
        server.sh("rm backups/birka.dump", title="6. The plaintext dump deleted once the shop runs")
        dump.unlink(missing_ok=True)
        new_ids = ids(server, "The people's rows on the new server")
        restored = sales(server, "The new server's sales")
        log.check(running(server)[0] == new and restored == 0 and f"{LINA_TG} {lina_id}" in new_ids,
                  f"the new server runs `{new}`, the night's sales ({restored}); Ліна's row has the id it had "
                  f"(`{new_ids}`)")

        # --- part 5: Ліна back on the network ------------------------------------------------
        log.write("\n# Part 5. Ліна's page back on the network")
        sent, told, kept_now = kr.back_on(lina, "Ліна", "sale", log)
        made = sales(server, "The new server's sales after Ліна's page")
        log.check(sum(1 for c in sent if c.startswith("POST /api/v1/sales ")) == 1
                  and any(c.startswith("POST /api/v1/sales ") and c.endswith(" 201") for c in sent)
                  and not any(c.endswith(" 401") for c in sent) and made == 1 and "sale-pending" not in kept_now,
                  f"Ліна's sale sent once to the new server and recorded once ({made} sale); her phone keeps "
                  f"nothing; no sign-in asked: sent {sent}")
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

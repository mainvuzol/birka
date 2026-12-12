"""Kept work on the phones while the night's backup goes onto a new server:
the gap the kept work's rest of 2026-12-07 left (kept-work-rest-rehearsal-
2026-12-07-report.md, «Not rehearsed»: going back whole on the same server
only), on main's code.

The backup runbook's «Restoring for real» brings the night onto a new
server: a fresh clone, the `.env` from the password manager, the build, the
database alone, `pg_restore`, the schema and the app's role, step 8's
people, then the start. Its last paragraph says a phone keeping work is held
or settled as after going back whole. A sale recorded after the night is
lost with that day, so a phone whose answer was lost should send it again
to the new server and have it recorded once; a payment the phone never sent
should go once:

1. Installed at main; through the API, deliveries into «Спільний склад» and
   Ірина's debt at MAIN: 2 000, 500 paid now. The night runs (cron's
   command, by hand); the owner's computer collects it.
2. After the night: Оксана sells Лоран бежевий M, 2 000 in cash, and her
   answer is lost (recorded on the old server, kept on her phone); Дарина
   takes 300 from Ірина at «Внесок» with no network (kept, never sent).
3. Step 7's and step 8's lists on the old server's database before it goes;
   the old server is lost, its volumes too. Restoring for real, steps 1-6,
   on a new server as written: a fresh clone at the same commit, the old
   `.env`, `birka.dump` from the owner's computer.
4. Each page back on the network, its sign-in as it was: Оксана's sale
   recorded once on the new server; Ірина's payment recorded once, 1 200
   owed.

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992; the new server
takes the old one's project name and ports once it is gone. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Test secrets are made for
the run and kept out of the log. This project's images are removed at the
end; the build cache stays.

Usage: rehearse_kept_new_server.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
"""

from __future__ import annotations

import importlib.util
import os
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


# The blocked store's two counts of the same night, and through it the
# blocked store's runs of 2026-12-12, the stale count of 2026-12-10 (the
# night, the owner's key) and the 2026-12-07 and 2026-12-05 kept-work
# scripts: the project, install, people, phones, the till.
bc = _load("blocked_counts", HERE.parent / "2026-12-13-blocked-counts/rehearse_blocked_counts.py")
bsm, bsp, bs, kr, kw, pages = bc.bsm, bc.bsp, bc.bs, bc.kr, bc.kw, bc.pages
ksc = bs.asp.ksc
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
assert kr.JOURNALS["sale"] == "sale-pending" and kr.PATHS["sale"] == "POST /api/v1/sales"
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, CASHIER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG, kr.CASHIER_TG
role, label, text, css, starts = kr.role, kr.label, kr.text, kr.css, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-kept-new-server-1212g"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = WORK
NIGHT = ksc.NIGHT
DEBTOR, DEBTOR_PHONE = "Ірина Винна", "0671110003"
READY = f"curl -kfsS --retry 30 --retry-delay 2 --retry-all-errors https://localhost:{HTTPS}/api/v1/ready; echo"

# A debt's payment as a kind of the 2026-12-07 script (App.tsx's kept
# payment; the blocked store's money, the same night).
kr.HEADINGS["credit"] = "Внесок ще не підтверджено"
kr.CHECKS["credit"] = "Перевірити результат внеску"
kr.JOURNALS["credit"] = "credit-pending"
kr.PATHS["credit"] = "POST /api/v1/credits/"

# The backup runbook's step 7 and step 8 queries, on the old server's
# database before it goes.
STEP_7 = ("SELECT entity_id AS credit_id, created_at FROM audit_log\n"
          "WHERE action = 'credit.customer_erased' AND after->>'by' = 'request'\n"
          "  AND created_at > '{night}'\nORDER BY created_at;")
STEP_8 = ("SELECT a.created_at, a.action, s.name AS store_changed, a.after\n"
          "FROM audit_log a LEFT JOIN store s ON a.entity_type = 'store' AND s.id = a.entity_id\n"
          "WHERE (a.action LIKE 'people.%' OR a.action LIKE 'store.%') AND a.created_at > '{night}'\n"
          "ORDER BY a.created_at;")


def sales(server: Server, title: str) -> int:
    return int(server.psql("SELECT count(*) FROM sale;", title=title))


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
    log.write(f"# Rehearsal: kept work on the phones while the night goes onto a new server\n\nMain, `{new}`; "
              f"started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, one server at a time, "
              f"Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of the "
              "compose network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on "
              f"127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, opened "
              "without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    old: Server | None = server
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; Ірина's debt; the night ------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; Ірина's debt; the night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран бежевий", "M", 3)
        goods.receive("Лоран шоколад", "L", 2)
        choc, choc_l = goods.size("Лоран шоколад", "L")
        beige, beige_m = goods.size("Лоран бежевий", "M")
        credit = owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": choc, "size_id": choc_l, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "2000.00"}], "payment_method": "CASH",
            "credit": {"customer_name": DEBTOR, "customer_phone": DEBTOR_PHONE, "paid_now": "500.00"}},
            key=True, expect=201)["credit"]["credit_id"]

        def owed(by: Phone) -> Decimal:
            return Decimal(by.get(f"/api/v1/credits/{credit}")["owed"])

        log.write(f"\nUsed through the API: three models; three Лоран бежевий M and two Лоран шоколад L into "
                  f"«Спільний склад»; {DEBTOR} buys Лоран шоколад L, 2 000, 500 paid now.")
        phones = Phones(log)
        for key, tg, name in (("oksana", SELLER_TG, "Оксана"), ("daryna", CASHIER_TG, "Дарина")):
            phones.do("new", phone=key, tg=tg, name=name, version=None)
            hands[key] = Hand(phones, key)
            kw.opened(hands[key])
        oksana, daryna = hands["oksana"], hands["daryna"]
        log.write("\nОксана and Дарина, sellers of MAIN, open the app: signed in on the old server.")
        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        night_at = server.psql("SELECT now();", title="The night's time, for steps 7 and 8")
        at_night = (sales(server, "The night's sales"), owed(owner))
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected) and at_night == (1, 1500),
                  f"the owner's computer holds {night}: one sale, {DEBTOR} owes 1 500")

        # --- part 2: after the night; kept ----------------------------------------------
        log.write("\n# Part 2. After the night: Оксана's sale, its answer lost; Дарина's 300 from Ірина with no "
                  "network")
        kr.child_sale(oksana, beige, beige_m, goods.shared, "2000.00", lose=True)
        for _ in range(400):
            if oksana.lost():
                oksana.offline(on=True)
                break
            time.sleep(0.02)
        lost = oksana.lost()
        kw.pay_in(daryna, DEBTOR, "300", offline=True)
        after = (sales(server, "The old server's sales after the night"), owed(owner))
        log.check(bool(lost) and lost.get("status") == 201 and kr.keeping(oksana, "sale")
                  and kr.shown_kept(oksana, "sale") and kr.keeping(daryna, "credit") and kr.shown_kept(daryna, "credit")
                  and after == (2, 1500),
                  f"{kyiv_now():%H:%M:%S} Оксана's sale recorded on the old server, its answer lost "
                  f"({lost and lost.get('status')}), kept: «{kr.HEADINGS['sale']}»; Дарина's payment kept, never "
                  f"sent: «{kr.HEADINGS['credit']}»; the old server holds {after[0]} sales, {DEBTOR} owes {after[1]}")

        # --- part 3: the old server lost; restoring for real ----------------------------
        log.write("\n# Part 3. Steps 7 and 8's lists on the old server's database; the old server lost; restoring "
                  "for real (backup runbook), steps 1-6, on a new server")
        listed_7 = server.psql(STEP_7.format(night=night_at), title="7. Erasures on request since the night")
        listed_8 = server.psql(STEP_8.format(night=night_at), title="8. Access changed since the night")
        log.check(listed_7 == "" and listed_8 == "",
                  "7 and 8: nobody erased on request, no access changed since the night: nothing to make again")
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
        server.sh("docker compose run --rm --no-deps api python -m scripts.people list",
                  title="8, before step 6: `scripts.people list` read to the owner, as the night left them")
        server.sh(f"docker compose up -d\n{READY}", title="6. Start", timeout=600)
        server.sh("rm backups/birka.dump", title="6. The plaintext dump deleted once the shop runs")
        dump.unlink(missing_ok=True)
        # Signed in again on the new server, as the runbook's step 6 says.
        owner = Phone(OWNER_TG, "Власниця")
        restored = (sales(server, "The new server's sales"), owed(owner))
        log.check(running(server)[0] == new and restored == at_night,
                  f"the new server runs `{new}`: the night's sale, not Оксана's; {DEBTOR} owes {restored[1]}")

        # --- part 4: the pages back on the network ------------------------------------
        log.write("\n# Part 4. Each page back on the network, its sign-in as it was")
        sent, told, kept_now = kr.back_on(oksana, "Оксана", "sale", log)
        made = sales(server, "The new server's sales after Оксана's page")
        log.check(sum(1 for c in sent if c.startswith("POST /api/v1/sales ")) == 1
                  and any(c.startswith("POST /api/v1/sales ") and c.endswith(" 201") for c in sent)
                  and not any(c.endswith(" 401") for c in sent) and made == at_night[0] + 1
                  and "sale-pending" not in kept_now,
                  f"Оксана's sale sent once to the new server and recorded once ({made} sales); her phone keeps "
                  f"nothing; no sign-in asked: sent {sent}")
        sent, told, kept_now = kr.back_on(daryna, "Дарина", "credit", log)
        log.check(sum(1 for c in sent if "/payments" in c) == 1
                  and any("/payments" in c and c.endswith(" 201") for c in sent)
                  and not any(c.endswith(" 401") for c in sent) and owed(owner) == 1200
                  and "credit-pending" not in kept_now,
                  f"Дарина's payment sent once to the new server and recorded once: {DEBTOR} owes {owed(owner)}; "
                  f"her phone keeps nothing; no sign-in asked: sent {sent}")
        log.write(f"\nОксана's page: `{kw.words(oksana)[:600]}`\n\nДарина's page: `{kw.words(daryna)[:600]}`")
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

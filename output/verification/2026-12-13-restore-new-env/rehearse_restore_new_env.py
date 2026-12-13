"""Restoring for real when the `.env` is lost with the server: a new one
made, new database passwords and a new session secret, while a phone keeps
a debt's payment from after the night. The item the kept work onto a new
server left (kept-new-server-rehearsal-2026-12-13-report.md, «Not
rehearsed»: a new `.env`, the password manager's copy lost), on servers at
main's code.

The backup runbook says: «A lost session secret only signs everybody out;
a lost bot token is reissued by @BotFather.» The passwords are the new
server's own: the dump carries no owner and no grants. The bot is the same
one here; its token is kept:

1. Installed at main. Through the API, the owner sells on credit to Ганна
   Платна, 2 000, 500 paid now: she owes 1 500. The night, by cron's
   command; the owner's computer collects it.
2. After the night: Оксана, a seller of MAIN since the install, takes 300
   from Ганна with no network: kept, never sent.
3. The old server lost, its `.env` too. On a new server: a fresh clone at
   the same commit, `.env` made anew as the install's step 2 makes it (new
   `POSTGRES_PASSWORD`, `BIRKA_APP_DB_PASSWORD`, `BIRKA_SESSION_SECRET`;
   the bot's token and the owner's public key as before); steps 3-6 of the
   restore.
4. Оксана's page back on the network: refused, «Сесію завершено…
   Незавершене збережено.»? Opened again from the bot: signed in anew, her
   payment sent once?
5. The owner signs in anew: Ганна owes 1 200?

Everything runs in the Compose project `birka-kept-check`, one server at a
time, Caddy on this Mac's loopback (58280/58643), the phones' server on
58992. The phones are headless Chromium pages, a Pixel 7's screen in Kyiv's
time, each with its own storage, opened without a Telegram version. Test
secrets are made for the run and kept out of the log; the phones' storage
is logged by its keys alone. This project's images are removed at the end;
the build cache stays.

Usage: rehearse_restore_new_env.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The kept payment across a restore, of the same night, and through it the
# same row's reading, the phones first signed in after the night and the
# kept work onto a new server.
rk = _load("restore_kept_payment", HERE.parent / "2026-12-13-restore-kept-payment/rehearse_restore_kept_payment.py")
rs, rf, kn, bc, bsm, bsp, bs, kr, kw, pages, ksc = (rk.rs, rk.rf, rk.kn, rk.bc, rk.bsm, rk.bsp, rk.bs, rk.kr, rk.kw,
                                                     rk.pages, rk.ksc)
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
assert kr.JOURNALS["credit"] == "credit-pending" and kr.PATHS["credit"] == "POST /api/v1/credits/"
Log, Server, Phone, Phones, Hand, collect, nights = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand, kr.collect, kr.nights
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG, BOT_TOKEN = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG, kr.BOT_TOKEN
role, text, starts = kr.role, kr.text, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-restore-new-env-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = kn.WORK = rf.WORK = rs.WORK = rk.WORK = WORK
NIGHT, READY = kn.NIGHT, kn.READY
plain, ENDED, payment_keys = rf.plain, rf.ENDED, rk.payment_keys
DEBTOR, DEBTOR_PHONE = rk.DEBTOR, rk.DEBTOR_PHONE
MADE_ANEW = (("POSTGRES_PASSWORD", 32), ("BIRKA_APP_DB_PASSWORD", 32), ("BIRKA_SESSION_SECRET", 48))


def env_value(path: Path, key: str) -> str:
    return next((l.split("=", 1)[1] for l in path.read_text().splitlines() if l.startswith(f"{key}=")), "")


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
    log.write(f"# Rehearsal: restoring for real with a new `.env`, a phone keeping a debt's payment\n\nMain, `{new}`; "
              f"started {kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, one server at a time, Caddy "
              f"on 127.0.0.1:{kr.HTTP}/{HTTPS}; test secrets, the tests' fake bot token; no way out of the compose "
              "network but Caddy's loopback. The phones: headless Chromium pages (`phones.mjs`, on "
              f"127.0.0.1:{pages.PHONES_PORT}), a Pixel 7's screen in Kyiv's time, each with its own storage, opened "
              "without a Telegram version; their storage logged by its keys alone.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    old: Server | None = server
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; Ганна's debt; the night ---------------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; {DEBTOR}'s debt; the night")
        kr.install_at(log, server, srv, owner_pc, new)
        log.check(running(server)[0] == new, f"the API runs `{new}`")
        kr.seed(server)
        owner = Phone(OWNER_TG, "Власниця")
        goods = kr.make_goods(owner, server)
        goods.receive("Лоран шоколад", "L", 2)
        choc, choc_l = goods.size("Лоран шоколад", "L")
        credit = owner.ok("POST", "/api/v1/sales", {
            "store_id": goods.main, "command_id": str(uuid.uuid4()),
            "lines": [{"product_variant_id": choc, "size_id": choc_l, "source_location_id": goods.shared,
                       "quantity": 1, "unit_price": "2000.00"}], "payment_method": "CASH",
            "credit": {"customer_name": DEBTOR, "customer_phone": DEBTOR_PHONE, "paid_now": "500.00"}},
            key=True, expect=201)["credit"]["credit_id"]

        def owed(by: Phone) -> Decimal:
            return Decimal(by.get(f"/api/v1/credits/{credit}")["owed"])

        server.sh(NIGHT, title="The night (cron's command, by hand)")
        night = nights(server.infra / "backups")[-1]
        pulled = collect(log, srv, server.infra / "backups", collected, "The owner's computer collects the night")
        log.check(pulled.returncode == 0 and night in nights(collected) and owed(owner) == 1500,
                  f"the owner's computer holds {night}: {DEBTOR} owes 1 500")

        # --- part 2: after the night; a payment kept ---------------------------------------------
        log.write("\n# Part 2. After the night: Оксана takes 300 from Ганна with no network")
        phones = Phones(log)
        phones.do("new", phone="oksana", tg=SELLER_TG, name="Оксана", version=None)
        hands["oksana"] = oksana = Hand(phones, "oksana")
        kw.opened(oksana)
        kw.pay_in(oksana, DEBTOR, "300", offline=True)
        kept_before = payment_keys(oksana)
        log.write(f"\nThe phone's kept payments, by key: {kept_before}")
        log.check(kr.keeping(oksana, "credit") and kr.shown_kept(oksana, "credit") and owed(owner) == 1500,
                  f"{kyiv_now():%H:%M:%S} kept, never sent: «{kr.HEADINGS['credit']}»; {DEBTOR} owes {owed(owner)}")

        # --- part 3: the old server and its .env lost; a new .env; restoring for real ------------------
        log.write("\n# Part 3. The old server lost, its `.env` too; a new server with a new `.env`; restoring for real")
        old_env = {k: env_value(srv / "infra/.env", k) for k, _ in MADE_ANEW}
        server.sh("docker compose --profile ops down -v --remove-orphans",
                  title="The old server is lost, its volumes too")
        old = None
        dump = ksc.open_night(log, owner_pc, collected, night)
        srv_new = WORK / "new-server/srv/birka"
        subprocess.run(["git", "clone", "-q", str(REPO), str(srv_new)], check=True)
        subprocess.run(["git", "-C", str(srv_new), "checkout", "-q", "--detach", new], check=True)
        server = Server(log, srv_new, override)
        server.sh("cp .env.example .env && chmod 600 .env", title="Install step 2 again: .env from the example",
                  release=False)
        made = {k: server.sh(f"openssl rand -base64 {n}", title=f"{k}: `openssl rand -base64 {n}`", release=False,
                             tail=0).stdout.strip() for k, n in MADE_ANEW}
        log.secrets.extend(made.values())
        recipient = next(l.split(":", 1)[1].strip() for l in (owner_pc / "birka-backup-key.txt").read_text().splitlines()
                         if l.lower().startswith("# public key:"))
        for key, value in {"BIRKA_APP_ENV": "production", "BIRKA_DOMAIN": "localhost", **made,
                           "BIRKA_TELEGRAM_BOT_TOKEN": BOT_TOKEN, "BIRKA_SENTRY_DSN": "",
                           "BIRKA_BACKUP_AGE_RECIPIENTS": recipient}.items():
            server.set_env(key, value)
        differ = all(made[k] and made[k] != old_env[k] for k, _ in MADE_ANEW)
        log.write("\nThe new `.env`: made as the install's step 2 makes it; the bot's token kept (the same bot); the "
                  "owner's public key read from the key file's own `# public key:` line. Every secret made anew "
                  f"differs from the lost one's: {differ}. `birka.dump` copied into `infra/backups/`; built as the "
                  "install's step 3 builds.")
        (server.infra / "backups").mkdir()
        shutil.copy(dump, server.infra / "backups/birka.dump")
        server.sh("docker compose build\ndocker compose --profile ops build ops", title="3. The build",
                  timeout=2400, tail=5)
        server.sh("docker compose up -d --wait db", title="3. The database alone, with its new password")
        server.sh("docker compose exec -T db sh -c 'pg_restore --username=\"$POSTGRES_USER\" --dbname=\"$POSTGRES_DB\" "
                  "--exit-on-error --single-transaction --no-owner --no-privileges' < backups/birka.dump",
                  title="4. The restore, through the database's own container")
        server.sh("docker compose --profile ops run --rm --no-deps ops alembic upgrade head\n"
                  "docker compose --profile ops run --rm --no-deps ops python -m scripts.app_role",
                  title="5. The schema (nothing to do: the code is the night's) and the app's role, its new password")
        server.sh(f"docker compose up -d\n{READY}", title="6. Start", timeout=600)
        server.sh("rm backups/birka.dump", title="6. The plaintext dump deleted once the shop runs")
        dump.unlink(missing_ok=True)
        owner = Phone(OWNER_TG, "Власниця")
        log.check(differ and running(server)[0] == new and owed(owner) == 1500,
                  f"the new server runs `{new}` with every secret made anew; the owner signs in; {DEBTOR} owes 1 500 "
                  "as the night left her")

        # --- part 4: Оксана back on the network, then opened again ----------------------------------
        log.write("\n# Part 4. Оксана's page back on the network; then the app opened again from the bot")
        oksana.calls()
        oksana.offline(on=False)
        ended = oksana.see(text(starts(ENDED)), timeout=40000)
        time.sleep(2)
        first_calls = oksana.calls()
        ended_words = plain(kw.words(oksana))
        log.write(f"\nHer page back on the network: it asked {first_calls}; it says `{ended_words[:400]}`")
        log.check(ended and "Незавершене збережено" in ended_words
                  and any(c.endswith(" 401") for c in first_calls) and owed(owner) == 1500,
                  "her token, signed with the lost secret, refused (401): «Сесію завершено. … Незавершене "
                  f"збережено.»; {DEBTOR} owes {owed(owner)}")
        kw.opened(oksana)
        calls = kr.until_sent(oksana, kr.PATHS["credit"], timeout=30)
        pressed = "no"
        if not any(c.startswith(kr.PATHS["credit"]) for c in calls) and oksana.see(
                role("button", kr.CHECKS["credit"]), timeout=5000):
            oksana.tap(role("button", kr.CHECKS["credit"]))
            pressed = f"«{kr.CHECKS['credit']}» pressed"
            calls += kr.until_sent(oksana, kr.PATHS["credit"], timeout=30)
        time.sleep(3)
        calls += oksana.calls()
        sent = [c for c in kw.posts(calls) if "/payments" in c]
        kept_after = payment_keys(oksana)
        log.write(f"\nOpened again: it asked {calls}; {pressed}; it says `{plain(kw.words(oksana))[:500]}`; keeps "
                  f"{kept_after}")
        log.check(any(c.startswith("POST /api/v1/auth/telegram ") and c.endswith(" 200") for c in calls)
                  and len(sent) == 1 and sent[0].endswith(" 201") and not kept_after,
                  f"opened again: signed in anew, her payment sent once ({sent}; {pressed}), nothing kept")

        # --- part 5: the owner reads -----------------------------------------------------------------
        log.write("\n# Part 5. The owner reads the debt")
        log.check(owed(owner) == 1200, f"{DEBTOR} owes {owed(owner)}: the payment recorded once")
        log.write(f"\nThe page's console errors: {oksana.errors()}")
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

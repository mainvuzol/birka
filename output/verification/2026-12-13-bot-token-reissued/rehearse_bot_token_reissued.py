"""The bot's token reissued by @BotFather on a running server: do the phones
signed in before keep working, and is a sign-in taken only with the new
token? The item the new `.env` left
(restore-new-env-rehearsal-2026-12-13-report.md, «Not rehearsed»: a bot
token reissued), on one server at main's code.

The backup runbook says: «a lost bot token is reissued by @BotFather». The
token checks the sign-in's data from Telegram (`identity/service.py`); a
session is the server's own, signed with the session secret (ADR-0010). The
server reads `.env` when its containers start:

1. Installed at main. Through the API, the owner sells on credit to Ганна
   Платна, 2 000, 500 paid now. Оксана opens the app and takes 100 from
   Ганна.
2. The token reissued: `.env`'s `BIRKA_TELEGRAM_BOT_TOKEN` replaced,
   `docker compose up -d`.
3. Оксана's page left open takes 200 more: recorded once, no sign-in asked?
   The owner's session made before reads too?
4. A sign-in signed with the old token: refused? With the new one, the app
   opened again from the bot (the phones' server restarted with it): signed
   in?

Everything runs in the Compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The phones are
headless Chromium pages, a Pixel 7's screen in Kyiv's time, each with its
own storage, opened without a Telegram version. Both tokens are the tests'
fake ones, never a real bot's. Test secrets are made for the run and kept
out of the log. This project's images are removed at the end; the build
cache stays.

Usage: rehearse_bot_token_reissued.py <evidence dir>   (Python 3.10+, httpx; node with the frontend's Playwright)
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


# The new `.env`, of the same night, and through it the kept payment across a
# restore and the runs before.
rn = _load("restore_new_env", HERE.parent / "2026-12-13-restore-new-env/rehearse_restore_new_env.py")
rk, rf, kn, bc, bsm, bsp, bs, kr, kw, pages = rn.rk, rn.rf, rn.kn, rn.bc, rn.bsm, rn.bsp, rn.bs, rn.kr, rn.kw, rn.pages
PROJECT, HTTPS = kr.PROJECT, kr.HTTPS
assert PROJECT == "birka-kept-check" and HTTPS == 58643 and pages.PHONES_PORT == 58992
Log, Server, Phone, Phones, Hand = kr.Log, kr.Server, kr.Phone, kr.Phones, kr.Hand
REPO, DOCKER_BIN, OWNER_TG, SELLER_TG = kr.REPO, kr.DOCKER_BIN, kr.OWNER_TG, kr.SELLER_TG
role, text, starts = kr.role, kr.text, kr.starts
kyiv_now, running = kr.kyiv_now, kr.running
WORK = kr.HOME / ".cache/birka-runtime/rehearsal-bot-token-reissued-1213"
pages.WORK = kr.gbp.WORK = kw.WORK = kr.WORK = bs.asp.ksc.WORK = bs.WORK = bsp.WORK = bsm.WORK = bc.bos.WORK = WORK
bc.WORK = kn.WORK = rf.WORK = rk.WORK = rn.WORK = WORK
READY, plain = kn.READY, rf.plain
DEBTOR, DEBTOR_PHONE = rk.DEBTOR, rk.DEBTOR_PHONE
# Where each signer reads the token: the API phone's module and the phones'
# server's spawner.
API_SIGNS, PAGES_SIGN = kr.Phone.__init__.__globals__, kr.Phones.__init__.__globals__
OLD = API_SIGNS["BOT_TOKEN"]
NEW = "654321:TEST-TOKEN-reissued-not-a-real-secret"
assert PAGES_SIGN["BOT_TOKEN"] == OLD and OLD != NEW


def use_token(token: str) -> None:
    API_SIGNS["BOT_TOKEN"] = token
    PAGES_SIGN["BOT_TOKEN"] = token


def main() -> int:
    out = Path(sys.argv[1]).resolve()
    log = Log(out)
    shutil.rmtree(WORK, ignore_errors=True)
    owner_pc = WORK / "owners-computer"
    owner_pc.mkdir(parents=True)
    override = WORK / "override.yml"
    override.write_text(kr.OVERRIDE)
    new = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "main"],
                         capture_output=True, text=True, check=True).stdout.strip()
    log.write(f"# Rehearsal: the bot's token reissued on a running server\n\nOne server at main, `{new}`; started "
              f"{kyiv_now():%Y-%m-%d %H:%M:%S} Kyiv. Compose project `{PROJECT}`, Caddy on 127.0.0.1:{kr.HTTP}/{HTTPS}; "
              "test secrets; both bot tokens the tests' fake ones; no way out of the compose network but Caddy's "
              f"loopback. The phones: headless Chromium pages (`phones.mjs`, on 127.0.0.1:{pages.PHONES_PORT}), a "
              "Pixel 7's screen in Kyiv's time, each with its own storage, opened without a Telegram version.")
    srv = WORK / "server/srv/birka"
    server = Server(log, srv, override)
    phones: Phones | None = None
    hands: dict[str, Hand] = {}
    try:
        # --- part 1: installed; Ганна's debt; Оксана takes 100 ---------------------------------
        log.write(f"\n# Part 1. Installed at main, `{new}`; {DEBTOR}'s debt; Оксана takes 100 on her page")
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

        phones = Phones(log)
        phones.do("new", phone="oksana", tg=SELLER_TG, name="Оксана", version=None)
        hands["oksana"] = oksana = Hand(phones, "oksana")
        kw.opened(oksana)
        oksana.calls()
        kw.pay_in(oksana, DEBTOR, "100")
        oksana.see(text(starts("Внесок записано")))
        time.sleep(2)
        posted = kw.posts(oksana.calls())
        log.check(sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 1 and owed(owner) == 1400,
                  f"Оксана takes 100 on her page: recorded once; {DEBTOR} owes {owed(owner)}")

        # --- part 2: the token reissued --------------------------------------------------------
        log.write("\n# Part 2. The token reissued: `.env`'s `BIRKA_TELEGRAM_BOT_TOKEN` replaced, `docker compose up -d`")
        before = server.sh("docker compose ps --format '{{.Name}} {{.CreatedAt}}' api", title="The API's container "
                           "before", expect=None).stdout.strip()
        server.set_env("BIRKA_TELEGRAM_BOT_TOKEN", NEW)
        log.write("\n`.env`: `BIRKA_TELEGRAM_BOT_TOKEN` set to the new (fake) token, as @BotFather would give it.")
        server.sh(f"docker compose up -d\n{READY}", title="The containers started again with the new `.env`",
                  timeout=600)
        after = server.sh("docker compose ps --format '{{.Name}} {{.CreatedAt}}' api", title="The API's container "
                          "after", expect=None).stdout.strip()
        log.check(before != after and running(server)[0] == new,
                  f"the API's container made anew with the new token (`{before}` → `{after}`)")

        # --- part 3: the sessions made before ------------------------------------------------------
        log.write("\n# Part 3. Оксана's page left open takes 200 more; the owner's session made before reads")
        oksana.calls()
        kw.pay_in(oksana, DEBTOR, "200")
        oksana.see(text(starts("Внесок записано")))
        time.sleep(2)
        calls = oksana.calls()
        posted = kw.posts(calls)
        log.write(f"\nIt asked {calls}; it says `{plain(kw.words(oksana))[:400]}`")
        log.check(sum(1 for c in posted if "/payments" in c and c.endswith(" 201")) == 1
                  and not any("/auth/telegram" in c for c in calls) and not any(c.endswith(" 401") for c in calls)
                  and owed(owner) == 1200,
                  f"her page signed in before keeps working: 200 recorded once, no sign-in asked; the owner's session "
                  f"made before reads: {DEBTOR} owes {owed(owner)}")

        # --- part 4: signing in after the reissue ---------------------------------------------------
        log.write("\n# Part 4. Signing in after the reissue: with data signed by the old token, then by the new one")
        stale = Phone(OWNER_TG, "Власниця")
        log.write(f"\nSigned with the old token: {stale.signed_in}, {stale.refusal}")
        use_token(NEW)
        fresh = Phone(OWNER_TG, "Власниця")
        log.write(f"\nSigned with the new token: {fresh.signed_in}")
        phones.quit()
        time.sleep(3)
        phones = Phones(log)
        phones.do("new", phone="oksana", tg=SELLER_TG, name="Оксана", version=None)
        hands["oksana"] = oksana = Hand(phones, "oksana")
        kw.opened(oksana)
        time.sleep(2)
        calls = oksana.calls()
        opened = plain(kw.words(oksana))
        log.write(f"\nОксана's app opened again from the bot, the phones' server signing with the new token: it asked "
                  f"{calls}; it says `{opened[:400]}`")
        log.check(stale.signed_in == 401 and fresh.signed_in == 200
                  and any(c.startswith("POST /api/v1/auth/telegram ") and c.endswith(" 200") for c in calls)
                  and "Продаж" in opened and owed(fresh) == 1200,
                  f"the old token's data refused ({stale.signed_in}, `{stale.refusal.get('code')}`); the new token's "
                  f"signs in ({fresh.signed_in}); Оксана's app opened again signs in and shows the till")
        log.write(f"\nThe page's console errors: {oksana.errors()}")
    except Exception as error:  # noqa: BLE001
        log.finding(f"the rehearsal stopped: {error!r}")
    finally:
        use_token(OLD)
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

# Restoring for real with a new `.env`, the password manager's copy lost, while a phone keeps a debt's payment — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 8 checks held on the first run. The backup
runbook's word holds: a lost session secret only signs everybody out. The
app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-restore-new-env/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The kept work onto a new server, rehearsed that night, took the old `.env`
from the password manager ([report](kept-new-server-rehearsal-2026-12-13-report.md),
«Not rehearsed»: a new `.env`, the password manager's copy lost). The
backup runbook says: «A lost session secret only signs everybody out; a
lost bot token is reissued by @BotFather.» The database's passwords are the
new server's own: the dump carries no owner and no grants (`pg_restore
--no-owner --no-privileges`). The user asked, after PR #286 was merged,
for as many items as the night allows, one by one.

## How

Servers at main, compose project `birka-kept-check`, one at a time, Caddy
on this Mac's loopback (58280/58643), the phones' server on 58992. The kept
payment across a restore, of the same night, is loaded for the install,
people, phones, the night and the owner's key.

1. **Installed at main.** Through the API, the owner sells on credit to
   Ганна Платна, 2 000, 500 paid now. The night by cron's command; the
   owner's computer collects it.
2. **After the night.** Оксана, a seller of MAIN since the install, takes
   300 from Ганна with no network: kept.
3. **The old server and its `.env` lost.** On a new server, a fresh clone
   at the same commit; `.env` made as the install's step 2 makes it, with
   `openssl rand -base64`: a new `POSTGRES_PASSWORD`, `BIRKA_APP_DB_PASSWORD`
   and `BIRKA_SESSION_SECRET`, each checked to differ from the lost one's.
   The bot's token is kept (the same bot); the owner's public key is read
   from the key file's own `# public key:` line. Then the restore's steps
   3-6.
4. **Оксана's page** back on the network; then the app opened again from
   the bot.
5. **The owner** signs in anew and reads the debt.

## What held

| Part | What was done | What held |
|---|---|---|
| The night | Cron's command; collected | Ганна owes 1 500. |
| After the night | Оксана's payment with no network | Kept: «Внесок ще не підтверджено», never sent. |
| The new server | A new `.env`; steps 3-6 | Every secret made anew differs from the lost one's. The database takes its new password, the app's role its new one (`scripts.app_role`); the server runs; the owner signs in; Ганна owes 1 500, as the night left her. |
| Оксана's page | Back on the network | Her token, signed with the lost secret, refused (401) on every read and on the payment: «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.» |
| Opened again | From the bot | Signed in anew (200); **her payment sent by itself, once (201): «Внесок записано один раз … Ганна Платна: залишок боргу 1 200,00 грн.»** Nothing kept. |
| The owner | Reads the debt | Ганна owes 1 200. |

The page's console logged only the lost network and the refusals.

## What it shows

- **A new `.env` on a new server works:** the passwords are the new
  server's own, and nothing in the night's copy needs the old ones.
- **The session secret lost signs everybody out, and loses nothing:** what
  a phone kept is its person's (their row is the night's), so it goes once
  the app is opened again from the bot. Unlike a person given a role after
  the night ([report](restore-first-sign-in-rehearsal-2026-12-13-report.md),
  owner pack № 105).

## Not rehearsed

- **A bot token reissued** by @BotFather: the phones here sign with the
  tests' token; not run. Run later that night on a running server: nobody
  signed out ([report](bot-token-reissued-rehearsal-2026-12-13-report.md)).
- **`BIRKA_HEARTBEAT_URL` and `BIRKA_ADMIN_TELEGRAM_IDS`** made anew: the
  rehearsals run without them.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

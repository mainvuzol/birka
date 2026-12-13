# The bot's token reissued on a running server: the phones signed in before, and signing in after — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 5 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-bot-token-reissued/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The restore with a new `.env`, rehearsed that night, kept the bot's token
([report](restore-new-env-rehearsal-2026-12-13-report.md), «Not
rehearsed»: a bot token reissued). The backup runbook says a lost bot token
is reissued by @BotFather, and nothing of what that does to the phones. The
token checks the sign-in's data from Telegram (`identity/service.py`); a
session is the server's own, signed with the session secret (ADR-0010). The
server reads `.env` when its containers start. The user asked, after PR
#286 was merged, for as many items as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. Both tokens are the
tests' fake ones, never a real bot's. The new `.env`, of the same night, is
loaded for the install, people and phones.

1. **Installed at main.** Through the API, the owner sells on credit to
   Ганна Платна, 2 000, 500 paid now. Оксана opens the app and takes 100
   from Ганна.
2. **The token reissued.** `.env`'s `BIRKA_TELEGRAM_BOT_TOKEN` replaced,
   then `docker compose up -d` and the readiness check.
3. **The sessions made before.** Оксана's page, left open, takes 200 more;
   the owner's session made before reads the debt.
4. **Signing in after.** With data signed by the old token, then by the
   new one; Оксана's app opened again from the bot, the phones' server
   restarted signing with the new token.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | Оксана takes 100 | Recorded once; Ганна owes 1 400. |
| The reissue | `.env` changed; `docker compose up -d` | The API's container made anew with the new token. |
| The sessions made before | Оксана's page left open takes 200; the owner's session reads | **Both keep working, no sign-in asked:** 200 recorded once (201), «Внесок 200,00 грн прийнято готівкою. Залишок боргу 1 200,00 грн.» |
| The old token's data | A sign-in signed with it | Refused, 401 `INVALID_INIT_DATA` («Telegram init data could not be verified»). |
| The new token's data | A sign-in; Оксана's app opened again from the bot | Signed in (200); the app shows the till. |

The page's console logged no errors.

## What it shows

- **A reissued bot token signs nobody out:** sessions are the server's
  own, so the phones go on as they were; only a sign-in needs the new
  token, and Telegram signs each opening with the bot's current one.
- **The server takes the new token only when its containers start again**
  (`docker compose up -d` after `.env` is changed).

## Not rehearsed

- **The bot's own messages** (the owner's notices, `backup-watch`): sent
  with the token, but the rehearsals have no way out to Telegram.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

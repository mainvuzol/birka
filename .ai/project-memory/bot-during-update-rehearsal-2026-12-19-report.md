# The bot during an update, and a stocktake's message waiting while the old code runs — rehearsed 2026-12-19

Baseline: `ab4d783` (main, PR #313).
Status: rehearsed on a laptop, in Docker, on 2026-12-19 from 12:22 Kyiv.
The first run stopped at the update block's own migration: from a release
before 2026-12-14 it cannot reach the database. The server runbook now
says what to do. On the second run all 7 checks held. The app's code is
main's, unchanged.

Evidence: [the second run](../../output/verification/2026-12-19-bot-during-update/rehearsal.md),
[the first](../../output/verification/2026-12-19-bot-during-update/rehearsal-first-run.md),
and the script beside them.

## Why this was next

- **The bot's message during an update.** The server runbook says that new
  code on a schema not brought up to date fails every request, that
  `/api/v1/ready` then answers `schema`, and that the bot tells the owner
  within 5 minutes. No rehearsal had seen it: each block took seconds, and
  the watcher waits 5 minutes
  ([report](update-goback-rehearsal-2026-12-03-report.md),
  [report](update-rehearsal-report.md)).
- **A finished stocktake's message waiting while the old code runs.** The
  message is written when the stocktake is finished and the watcher sends
  it. Across going back by the code alone, nothing had reached Telegram
  ([report](update-goback-rehearsal-2026-12-03-report.md)).

The user picked it on 2026-12-19 as «Bot during an update».

## How

One server, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), every other network internal. Telegram was a
stand-in on the compose network: a small server answering as
`api.telegram.org` with a certificate of the rehearsal's own authority,
which the watcher's container trusts beside the usual ones, as on
2026-12-07. It records each call: the chat, the text, and whether the
message was silent. Telegram "not answering" is the stand-in stopped. The
administrator's Telegram ID is a test one.

1. **The shop on the release of 2026-10-16** (`7d6835db`, schema `0040`):
   installed, the places, the goods and the people of the earlier runs,
   the administrator's ID in `.env`, the watcher started again.
2. **«A new version» to main, pasted whole as into a terminal**, each line
   run whatever the one before did. Its prune was not run: on this Mac it
   reaches other projects' images (rehearsed on an engine of its own on
   2026-12-04).
3. **The administrator reads the error** and follows the runbook's new
   paragraph: the database moved, then the block again from its
   migration.
4. **A stocktake on main while Telegram does not answer.** Лариса counts
   one position of the shared warehouse, 7 against 8, and finishes it.
   Then the server goes back by the code alone to `7d6835db`, and Telegram
   answers again.
5. **Forward again from `7d6835db`**, the block with the paragraph's line
   before its migration; 7 minutes after it.

The first run left the migration line out, as if it had failed. The
rights' line after it, the first to reach the database, failed on the
network. That is how the finding below came up. The second run pasted the
block whole instead.

## What held

| Part | What was done | What held |
|---|---|---|
| The shop | `7d6835db` installed, the administrator's ID set | Its watcher started with one administrator. |
| The block pasted whole | Backup, checkout of main, build, migration, rights, `up -d`, readiness | The migration and the rights each failed (exit 1): `socket.gaierror: [Errno -3] Temporary failure in name resolution`. The build and `up -d` held. The readiness line failed (curl exit 56). From outside, `/api/v1/ready` answered `schema`. main ran on `0040`. |
| Meanwhile | The owner's app | `GET /api/v1/me` answered 200. A sale was refused 503: «Сервер тимчасово недоступний.», reason `SCHEMA`. |
| The bot | 10 minutes watched | 5.0 minutes after `up -d`, the owner and the administrator were each told once, with sound: «⚠️ База не оновлена до цієї версії застосунку: міграцію не виконано. Продавці продають на папері.» |
| The paragraph | `docker compose up -d --wait db`, then the migration, the rights, `up -d`, readiness | Every line held: main on `0041`. 0.9 minutes later each was told once, with sound: «✅ Сервер знову відповідає: продажі з паперу можна вносити. Тривало 6 хв.» |
| The stocktake | Finished on main, the stand-in stopped | The owner's message waited: `PENDING`, 2 tries, `ClientConnectorDNSError`. Nothing reached the stand-in. |
| Going back by the code alone | `7d6835db` checked out, built, `up -d` | The API and the watcher ran `7d6835d` on `0041`. The message still waited. |
| Telegram answers | The stand-in started | The older release's watcher sent it 0.5 minutes later, once, to the owner alone, silent: «Інвентаризація: склад «Спільний склад», магазин «Магазин на Ринку». Пораховано позицій: 1. Не перевірено: 8 — їхні залишки не змінювались. Нестача: 1 од. (позицій: 1). Початок: Лариса, 19.12 12:34. Завершення: Лариса, 19.12 12:34.» `SENT` after 4 tries. |
| Forward again | The block with the paragraph's line | Every line held, 14 s from the build on: main on `0041`. In the 7 minutes after it the bot said nothing, and the stocktake's message was not sent again. |

The stand-in recorded 7 messages in all. Besides those above:

- before the update, one to the owner from the older watcher, about the
  backup, sent once the stand-in was up (the shop had no night yet; its
  text was not logged);
- at `up -d`, one to the owner, silent: «✅ Резервна копія знову працює:
  копію зроблено й перевірено відновленням.» The update block's first
  line had made the shop's first backup.

## What it shows

- **The runbook's promise holds.** New code on a schema not brought up to
  date answers `schema` to readiness and refuses sales, and the bot tells
  the owner and the administrators, as the runbook prints it, after
  5 minutes. Once the schema is brought up to date, it tells them again
  within a minute, with how long it lasted. During the shop's hours both
  messages ring. Meanwhile the owner's app still read who she is, and a
  sale was refused with «Сервер тимчасово недоступний.».
- **From a release before 2026-12-14 the update block stops at its
  migration.** That release moved the database to a network of its own,
  `data` (#293). The block's `ops` lines join it, but the database keeps
  running on the network of the release being left until `up -d` moves
  it. A first install at a later release never meets this. A server
  running an older release does on its next update, and so would any
  later release that moves the database. If the rest is pasted anyway,
  `up -d` puts the new code on the old schema: the case above.
  - **Fixed in the server runbook:** a paragraph after the block's
    migration warning. `docker compose up -d --wait db` moves the
    database, then the block runs again from its migration. Rehearsed
    twice here: after `up -d` had already moved it, and before the
    migration on going forward again.
- **A stocktake's message outlives going back by the code alone.** The
  owner's message written by main waited while Telegram did not answer.
  It was sent once by the older release's watcher when Telegram answered,
  silent, to the owner alone, and was not sent again after going forward.
  The release gone back to has the stocktake's messages (since
  2026-10-11).

## Not rehearsed

- **Real Telegram:** a stand-in on the compose network, as on 2026-12-07.
  The bot's token was the tests' own.
- **The 30 tries of the readiness line:** three here.
- **Going back whole, or by the downgrade, with a stocktake's message
  waiting;** and going back by the code alone to a release from before
  2026-10-11, which has no stocktake messages.
  The latter rehearsed later that day, back to `50dbac4d`: the message
  waited and was sent once after the upgrade
  ([report](back-across-0040-rehearsal-2026-12-19-report.md)).
- **The bot during a migration that takes long:** `0041` took seconds on
  a few rows. On years of data it is pair «Older night, big dump» of the
  same day.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

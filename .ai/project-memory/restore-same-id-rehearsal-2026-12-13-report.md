# A reading for № 105 (б): a person given a role after the night, made again under the same row on a restore — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: **a reading for the owner's question, not a rule.** Rehearsed on a
laptop, in Docker, on real pages of the app, past midnight on 2026-12-13.
All 7 checks held on the first run. Nothing is adopted: the runbook does
not tell anyone to do this until the owner answers № 105. The app's code is
main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-13-restore-same-id/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was run

Restoring for real while two phones kept a sale found that a person first
given a role after the night is made again by step 8 under a new row, and
the sale their phone kept from after the night is never sent: the phone
keeps it under the old row's id
([report](restore-first-sign-in-rehearsal-2026-12-13-report.md)). The owner
is asked which way it goes (№ 105). Its option (б) makes the person again
under the row the old server had given them, read from the old database
while it can still be read. This run shows whether that works, so the owner
answers knowing.

## How

Servers at main, compose project `birka-kept-check`, one at a time, Caddy
on this Mac's loopback (58280/58643), the phones' server on 58992. The
phones first signed in after the night, of the same night, are loaded for
the install, people, phones, the night, the owner's key and steps 7 and 8.

1. **Installed at main; the night.** Stock; the night by cron's command;
   the owner's computer collects it.
2. **After the night.** Ліна granted a seller of MAIN. Віра, a seller of
   MAIN since before the night, and Ліна open the app for the first time.
   Ліна sells; the answer is lost, the sale recorded on the old server; her
   phone keeps it.
3. **On the old database,** beside step 8's list, in the same `psql`: whose
   row was made since the night, and its id.
   ```sql
   SELECT telegram_user_id || ' ' || id::text FROM app_user
   WHERE created_at > '<the night restored>'
   ORDER BY created_at;
   ```
4. **Restoring for real** onto a new server: steps 3-5; before step 6, in
   the same `psql`, Ліна's row made again with that id; then step 8's grant
   as written; step 6.
   ```sql
   INSERT INTO app_user (id, telegram_user_id, display_name) VALUES ('<the id listed>', <telegram id>, 'Ліна');
   ```
5. **Ліна's page** back on the network.

## What held

| Part | What was done | What held |
|---|---|---|
| After the night | Ліна granted; both open the app; Ліна's answer lost | Her sale recorded on the old server, kept: «Продаж ще не підтверджено». |
| The rows made since the night | The query, on the old database | Ліна's alone, `b8b0d9fe…`: the id her phone keeps the sale under. Віра's first sign-in made no row. |
| The new server | Steps 1-6, Ліна's row made again with that id before the grant | The night's state, no sale. `scripts.people grant` took the row as it found it: Ліна's id as it was. |
| Ліна's page | Back on the network | Her sale sent once (`POST /api/v1/sales 201`) and recorded once: «Продаж записано один раз». Her phone keeps nothing; no sign-in asked. |

The pages' consoles logged only the lost network (`ERR_INTERNET_DISCONNECTED`)
while Ліна's page was off it.

## What it shows

- **Made again under the same row, the person's phone works as if nothing
  happened:** her token names a row the new server holds, and what the
  phone kept is hers again. The same as a person given a role before the
  night.
- **It needs the old database to be read,** for the id: when the old server
  is gone with its disk, the owner remembers who was given a role, not the
  row's id, and the way is closed. Step 8's list is read there in the same
  way, and has the same limit.
- **It is a step by hand in `psql`,** like step 8's sign-out on old code: a
  wrong id makes a row the phone does not know, and the sale stays lost, as
  without it.

## Not rehearsed

- **The old database gone:** the way is closed then; not run. On
  2026-12-19, its files broken, nothing could read it at the block's first
  `# here`, and the person's kept sale was lost ([report](phones-before-going-back-rehearsal-2026-12-19-report.md)).
- **Other kinds kept,** a return, a payment, a count: kept under the same
  key form; not run. A payment, later that night: sent once the same way
  ([report](restore-kept-payment-rehearsal-2026-12-13-report.md)); a return
  and a count the same
  ([report](restore-same-id-return-count-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

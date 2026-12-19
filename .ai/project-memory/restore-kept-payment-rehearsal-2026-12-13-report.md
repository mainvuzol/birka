# Restoring for real while two people given a role after the night each keep a debt's payment: one made again as written, one under her old row — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 7 checks held on the first run. The loss found
for a kept sale holds for a kept payment too; made again under the old row,
the payment went once. **A reading for the owner's question № 105, not a
rule:** the runbook says what happens and is unchanged otherwise. The
app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-13-restore-kept-payment/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The two restores of the same night kept a sale
([phones first signed in after the night](restore-first-sign-in-rehearsal-2026-12-13-report.md),
[the same row](restore-same-id-rehearsal-2026-12-13-report.md), «Not
rehearsed»: other kinds kept by such a person). A phone keeps a debt's
payment under `birka:credit-pending:<organization>:<user>:<store>`, as a
sale under `sale-pending`. Both ways of № 105 that need no change to the
app are run here side by side, in one restore. The user asked, after PR
#286 was merged, for as many items as the night allows, one by one.

## How

Servers at main, compose project `birka-kept-check`, one at a time, Caddy
on this Mac's loopback (58280/58643), the phones' server on 58992. The same
row's reading, of the same night, is loaded for the install, people,
phones, the night, the owner's key, steps 7 and 8, and the query of the
rows made since the night.

1. **Installed at main; Ганна's debt; the night.** Through the API, the
   owner sells on credit to Ганна Платна, 2 000, 500 paid now. The night
   by cron's command; the owner's computer collects it.
2. **After the night.** Ліна and Соня granted sellers of MAIN, on the
   owner's word. Each opens the app for the first time and takes a payment
   from Ганна with no network, 300 and 200: each kept, never sent.
3. **Restoring for real.** On the old database: step 8's list, and whose
   row was made since the night. The old server lost. On a new server:
   steps 3-5; before step 6, Соня's row made again with the id the list
   gave (`INSERT INTO app_user …`); both grants made again as written;
   step 6.
4. **Ліна's page** back on the network, then opened again from the bot.
5. **Соня's page** back on the network.

## What held

| Part | What was done | What held |
|---|---|---|
| The night | Cron's command; collected | Ганна owes 1 500. |
| After the night | Both granted; each payment taken with no network | Each kept: «Внесок ще не підтверджено», never sent. Ганна still owes 1 500. Each phone keeps it under its person's row. |
| The rows | On the old database | Step 8 lists both grants. Both rows were made since the night, each the id its phone keeps the payment under. |
| The new server | Steps 1-6; Соня's row first, then both grants | Ганна owes 1 500, as the night left her. Соня's row has the id it had; Ліна's is new. |
| Ліна's page | Back on the network; opened again | The payment sent and refused (401) with the rest: «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.». Opened again: signed in anew (200), the till as on a first day, nothing sent; **the payment still kept under the old row, unseen. Ганна still owes 1 500.** |
| Соня's page | Back on the network | Her payment sent once (201) and recorded once: «Внесок записано один раз». Ганна owes 1 300. Her phone keeps nothing; no sign-in asked. |

The pages' consoles logged only the lost network and, on Ліна's, the
refusals (401).

## What it shows

- **№ 105's loss is not the sale's alone:** a debt's payment kept by a
  person first given a role after the night goes the same way. Here the
  money is in the drawer and the debt says it is still owed.
- **Made again under the old row, the payment goes once,** as the sale did
  in the same row's reading.

## Not rehearsed

- **A return or a count** kept by such a person: kept under the same key
  form; not run. Run later that night, step 8 as written: both lost the
  same way ([report](restore-kept-return-count-rehearsal-2026-12-13-report.md)).
- **The old database gone:** the old row cannot be read then; not run.
  A sale rehearsed so on 2026-12-19, lost as here ([report](phones-before-going-back-rehearsal-2026-12-19-report.md)); a payment not.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

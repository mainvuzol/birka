# Restoring for real while people given a role after the night keep a return and the drawer's count — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 9 checks held on the first run: **the finding
of the same night's restores holds for a return and a count too** — each
was neither shown nor sent after the restore. A reading for the owner's
question № 105, not a rule. The app's code is main's, unchanged; nothing in
the runbooks was adopted beyond saying what happens.

Evidence: [the run](../../output/verification/2026-12-13-restore-kept-return-count/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

Restoring for real, a person first given a role after the night is made
again by step 8 under a new row, and a sale and a debt's payment their
phone kept were lost ([report](restore-first-sign-in-rehearsal-2026-12-13-report.md),
[report](restore-kept-payment-rehearsal-2026-12-13-report.md)). Their «Not
rehearsed» held a return and a count. A phone keeps a return under
`birka:return-pending:<organization>:<user>:<store>` and the drawer's count
under `birka:cash-pending:…` (`frontend/src/App.tsx`), the same key form as
a sale and a payment; another person's key is not theirs (business rules,
«a session's end»). The user asked, after PR #286 was merged, for as many
items as the night allows, one by one.

## How

Main, compose project `birka-kept-check`, one server at a time, Caddy on
this Mac's loopback (58280/58643), the phones' server on 58992. The
payment's restore, of the same night, is loaded for the install, people,
phones, the night, step 8's lists and restoring for real.

1. **Installed at main.** Through the API, the owner sells «Лоран
   бежевий» M at MAIN, 1 800, cash. The night, by cron's command; the
   owner's computer collects it.
2. **After the night.** Ліна and Соня granted sellers of MAIN. Each opens
   the app for the first time with no network: Ліна returns the coat, Соня
   makes the drawer's first count, 1 000; each kept, never sent.
3. **Restoring for real.** Step 8's list and whose row was made since the
   night, on the old database; the old server lost, its volumes too; a new
   server from the night: steps 3-5, step 8's grants of both, as written;
   step 6.
4. **Back on the network,** each page; then the app opened again from the
   bot.

## What held

| Part | What was done | What held |
|---|---|---|
| Kept | Ліна's return, Соня's count, no network | «Повернення ще не підтверджено» and «Підрахунок ще не підтверджено»; nothing recorded. |
| Step 8 | On the old database | Both grants listed; both rows made since the night, each the id its phone keeps its work under. |
| The new server | Steps 3-6, step 8 as written | Runs as the night left it; Ліна's and Соня's rows made anew, each with a new id. |
| Ліна's return | Back on the network; opened again | The return sent with the old token: 401, «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.» **Opened again, signed in anew: the return neither shown nor sent, still kept under the old row.** |
| Соня's count | The same | The same: 401, the same words; **opened again, the count neither shown nor sent.** |
| The new server | — | Nothing recorded: no return, no count. The coat stays sold (M 7). |

The pages' consoles logged no errors but the refusals' own answers.

## What it shows

- **The loss holds for every kind a phone keeps,** a return and the
  drawer's count as a sale and a debt's payment: all are kept under the
  person's row, which step 8 as written makes anew. The money is in the
  drawer, the coat back on the rail, and Бірка has neither.

## Not rehearsed

- **Reading (б)** for a return or a count: the payment's restore showed it
  for a payment; not run here. Run later that night: each sent once
  ([report](restore-same-id-return-count-rehearsal-2026-12-13-report.md)).
- **The old database gone:** the old row cannot be read then; not run.
  A sale rehearsed so on 2026-12-19, lost as here ([report](phones-before-going-back-rehearsal-2026-12-19-report.md)); a return and a
  count not.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

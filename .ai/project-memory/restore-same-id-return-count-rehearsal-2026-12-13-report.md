# Restoring for real while people given a role after the night keep a return and the drawer's count, each made again under the old row — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 9 checks held on the first run. **A reading for
the owner's question № 105, option (б), not a rule:** made again under the
row the old database gave them, each person's kept return and count were
sent once. The app's code is main's, unchanged; the runbook is unchanged
until the owner answers.

Evidence: [the run](../../output/verification/2026-12-13-restore-same-id-return-count/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

By step 8 as written, a return and the drawer's count kept by people first
given a role after the night were lost on a restore, as a sale and a
payment were ([report](restore-kept-return-count-rehearsal-2026-12-13-report.md),
«Not rehearsed»: reading (б) for a return or a count). Reading (б) was run
for a sale and a payment the same night
([report](restore-same-id-rehearsal-2026-12-13-report.md),
[report](restore-kept-payment-rehearsal-2026-12-13-report.md)). A phone
keeps a return under `birka:return-pending:<organization>:<user>:<store>`
and the drawer's count under `birka:cash-pending:…`
(`frontend/src/App.tsx`); another person's key is not theirs (business
rules, «a session's end»). The user asked, after PR #286 was merged, for as
many items as the night allows, one by one.

## How

Main, compose project `birka-kept-check`, one server at a time, Caddy on
this Mac's loopback (58280/58643), the phones' server on 58992. The loss's
run, of the same night, is the script's base; the only change is reading
(б) before step 8.

1. **Installed at main.** Through the API, the owner sells «Лоран
   бежевий» M at MAIN, 1 800, cash. The night, by cron's command; the
   owner's computer collects it.
2. **After the night.** Ліна and Соня granted sellers of MAIN. Each opens
   the app for the first time with no network: Ліна returns the coat, Соня
   makes the drawer's first count, 1 000; each kept, never sent.
3. **Restoring for real.** On the old database: step 8's list, and whose
   row was made since the night, with its id. The old server lost; a new
   server from the night: steps 3-5; before step 6, both rows made again
   with the ids the list gave (`INSERT INTO app_user …`); step 8's grants;
   step 6.
4. **Back on the network,** each page left open.

## What held

| Part | What was done | What held |
|---|---|---|
| Kept | Ліна's return, Соня's count | «Повернення ще не підтверджено», «Підрахунок ще не підтверджено»; nothing recorded. |
| Step 8 and its rows | On the old database | Both grants listed; both rows made since the night, each the id its phone keeps its work under. |
| The new server | Steps 3-6, the rows made again | Runs as the night left it; Ліна's and Соня's rows have the ids they had. |
| Ліна's return | Back on the network | **Sent once (201), no sign-in asked:** «Повернення записано один раз»; her phone keeps nothing of it. |
| Соня's count | Back on the network | **Sent once (201), no sign-in asked:** «Перший підрахунок записано», «Підрахунок записано один раз.»; her phone keeps nothing of it. |
| The new server | — | One return, one count. |

## What it shows

- **Option (б) holds for every kind rehearsed:** a sale, a debt's
  payment, a return and the drawer's count, each sent once by itself. It
  is still a step by hand, and only while the old database can be read.

## Not rehearsed

- **The old database gone:** the old row cannot be read then; not run.
  On 2026-12-19, its files broken, nothing could read it, and a sale
  kept by a person made again was lost ([report](phones-before-going-back-rehearsal-2026-12-19-report.md)); a return and a count not.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

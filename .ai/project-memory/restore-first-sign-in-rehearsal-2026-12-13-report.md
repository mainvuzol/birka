# Restoring for real while two phones keep a sale, each first signed in after the night — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. **One finding:** a sale kept on the phone of a
person first given a role after the night is never sent once the night is
restored: step 8 makes that person again under a new row, and the phone
keeps the sale under the old one. 9 of the second run's 10 checks held; the
tenth is the finding. The app's code is main's, unchanged; nothing was
fixed: how to recover it is the owner's question № 105.

Evidence: [the run](../../output/verification/2026-12-13-restore-first-sign-in/rehearsal.md),
[the first run](../../output/verification/2026-12-13-restore-first-sign-in/first-run.md)
and the script beside them. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The kept work onto a new server, earlier that night, had both phones signed
in before the night ([report](kept-new-server-rehearsal-2026-12-13-report.md),
«Not rehearsed»: a phone first signed in after the night). What decides
it, read in the code first:
- `scripts.people grant` makes a person's row (`app_user`, its own id) the
  first time they are given a role; a sign-in only refreshes its name
  (`identity/service.py`, `_upsert_user`). A person given a role before the
  night has their row in the night's copy, whenever they first sign in.
- A phone keeps a sale under `birka:sale-pending:<organization>:<user>:
  <store>`, the user being the row's id (`App.tsx`). Another person's key
  on the same phone is not theirs (business rules, «a session's end»).
- Step 8 of restoring for real makes again, with `scripts.people`, a person
  given a role since the night ([backup runbook](backup-restore-runbook.md)).

The user asked, after PR #286 was merged, for as many items as the night
allows, one by one.

## How

Servers at main, compose project `birka-kept-check`, one at a time, Caddy
on this Mac's loopback (58280/58643), the phones' server on 58992. The kept
work onto a new server, of the same night, is loaded for the install,
people, phones, the night, the owner's key and steps 7 and 8.

1. **Installed at main; the night.** Three models, stock; the night by
   cron's command; the owner's computer collects it.
2. **After the night.** Ліна granted a seller of MAIN, on the owner's word.
   Віра, a seller of MAIN since before the night, and Ліна open the app for
   the first time. Each sells at the till; each answer is lost, the sale
   recorded on the old server; each phone keeps it.
3. **Restoring for real.** Steps 7 and 8's lists on the old server's
   database; the old server lost, its volumes too. On a new server: steps
   3-5, step 8's grant of Ліна made again before step 6, as the runbook
   says, then step 6.
4. **Віра's page** back on the network.
5. **Ліна's page** back on the network; then the app opened again from the
   bot, as its words ask.

## What held, and what did not

| Part | What was done | What held |
|---|---|---|
| The night | Cron's command; the owner's computer collects it | No sale yet. Віра has her row in it; Ліна none. |
| After the night | Ліна granted; both open the app for the first time; each sale's answer lost | Both sales recorded on the old server (2), each kept: «Продаж ще не підтверджено». Each phone keeps it under its person's row: Віра's `c152d4a0…`, Ліна's `1691ee17…`. |
| Steps 7 and 8 | On the old database | 7: nobody erased. 8: Ліна's grant alone; Віра's first sign-in has no line. |
| The new server | Steps 1-6, Ліна's grant made again before 6 | The night's state: no sale. Віра's row as it was; Ліна's made again under a new id, `a1cf86eb…`. |
| Віра's page | Back on the network | Her sale sent once (`POST /api/v1/sales 201`) and recorded once; her phone keeps nothing; no sign-in asked. |
| Ліна's page | Back on the network | Each request refused (401): «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.» |
| Ліна, opened again | From the bot | Signed in anew (200); the till as on a first day, «Кошик порожній — знайдіть модель угорі.», nothing of a kept sale. Nothing sent. **Her phone still keeps the sale under `1691ee17…`; the new server holds none of hers.** |

## Findings

1. **A sale kept by a person first given a role after the night is lost
   on a restore, and the phone that promised to keep it says nothing.**
   Step 8 makes the person again, as written, under a new row. Their
   phone's token names the old row, which the new server does not hold:
   refused, «Незавершене збережено.». Signed in anew under the new row, the
   phone keeps the sale under the old one, which is no longer theirs: it is
   neither shown nor sent. The sale is gone from the server like everything
   after the night (owner pack № 97), its goods back on the shelf in Бірка,
   but here the phone had kept it and said so. Віра, given her role before
   the night, first signed in after it: her row came back with the night,
   and her phone sent the sale once, as before.
   - Rare: a person given a role, then selling, then the server lost, all
     on the same day. The runbook's step 8 now says what happens (below).
   - Not fixed: which way it goes is the owner's question **№ 105**
     ([owner pack](redesign/2026-11-19-owner-pack.md), section 2є). A
     reading for its option (б), the person made again under the row the
     old database gave them, was run the same night
     ([report](restore-same-id-rehearsal-2026-12-13-report.md)).

**The first run's checks** found the same. One more of its checks did not
hold on the script's own mistake: the people's rows are listed by Telegram
id, Ліна's first, and the check took the first row for Віра's. The rows
themselves were as in the second run. Its full log was overwritten by
mistake when the corrected script was started; `first-run.md` keeps the
lines read from it before that, and says so.

## Changed

- [backup runbook](backup-restore-runbook.md), step 8: what happens to a
  kept operation of a person first given a role since the night, with this
  report and № 105.
- [owner pack](redesign/2026-11-19-owner-pack.md): № 105, and its row for
  development.
- [known risks](known-risks.md): the loss, beside the restore's sign-ins.
- [release checklist](release-checklist.md): row 20 and the batch's entry.
- [kept work onto a new server](kept-new-server-rehearsal-2026-12-13-report.md):
  its «Not rehearsed» item points here.

## Not rehearsed

- **Other kinds kept by such a person** (a return, a payment, a count):
  they are kept under the same key form; not run. A payment, later that
  night: lost the same way
  ([report](restore-kept-payment-rehearsal-2026-12-13-report.md)); a
  return and a count the same ([report](restore-kept-return-count-rehearsal-2026-12-13-report.md)).
- **The old database gone:** step 8's list then comes from the owner's
  memory; not run. Rehearsed on 2026-12-19 on the same server, its
  database's files broken: Ліна made again from the owner's memory, her
  kept sale lost the same way ([report](phones-before-going-back-rehearsal-2026-12-19-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the scripts beside their evidence: no code,
script or test of the app.

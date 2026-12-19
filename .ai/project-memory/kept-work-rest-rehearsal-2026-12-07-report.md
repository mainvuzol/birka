# Deliveries, stock corrections, an order's step, returns to a supplier and the drawer's first count kept on phones while the server goes back, and a store archived with goods of its own and an open order — rehearsed 2026-12-07

Baseline: `115c4055` (the second store's drawer across a real 06:00 Kyiv,
PR #274).
Status: rehearsed end to end on a laptop, in Docker, with real pages of the
app open beside the server. One server went from main on 2026-10-16
(`7d6835db`, `0040`) to main (`0041`), back by the downgrade, forward
again, back whole from the backup the update took, and forward once more.
Each time, phones kept a delivery, a stock correction, an order's
«Відправлено», a return to a supplier and the drawer's first count. Then a
store with goods of its own and an open order was archived, refused,
cleared and archived, while phones kept a sale, a cancel and a delivery
there, and opened again. Every command held, and so did every check of the
run (37 of 37).

One finding adds to the owner's question № 93. **After going back whole, a
phone that keeps an order's step on an order made after the backup is held
in that store,** as one that keeps a return, a payment or a count is
(2026-12-05). Two other kinds are not held: **a delivery of a model made
after the backup, and a return to a supplier made after it once main
runs, are let go as not recorded.** That is № 93's reading (б), already
built for these. Its words, though, end with «Спробуйте ще раз», which the
owner ruled out for a write (В-П1 (б)).

Evidence: [the run](../../output/verification/2026-12-07-kept-work-rest/rehearsal.md),
two earlier runs that failed on the script's own slips
([first](../../output/verification/2026-12-07-kept-work-rest/first-run.md),
[second](../../output/verification/2026-12-07-kept-work-rest/second-run.md)),
and the script beside them (`rehearse_kept_rest.py`). Branch:
`docs/rehearsals-gaps-1207`.

## Why this was next

The user chose it on 2026-12-07, after PR #274, with the drawer's gaps of
that day and the restore's gaps of 2026-12-06. The kept work of 2026-12-05
([report](kept-work-going-back-rehearsal-2026-12-05-report.md)) listed as
not rehearsed: «An order's step, a delivery, a stock correction, a return
to a supplier or a drawer close kept across going back», and «A store
archived with goods of its own, or with an open order».

## How

One script (`rehearse_kept_rest.py`, beside the evidence) loads the
2026-12-05 script and its chain with `importlib`, unchanged, and rebinds
their project, ports and work directory. It runs the runbook's blocks
whole, each in `/bin/sh -e` from the server's `infra/`. The compose project
is `birka-kept-check`, with Caddy on loopback 58280/58643 and the phones'
server on 58992, so that it never touches the drawer's run beside it
(`birka-edge-check`, 58080/58443).

**The phones** are pages of the app in a headless Chromium (`phones.mjs`),
a Pixel 7's screen in Kyiv's time, each with its own storage, opened
without a Telegram version. "Reopened" is a fresh load, as from the bot,
with the storage kept. The people:
- Оксана, Дарина, Ніна and Віра, sellers of `MAIN`;
- Лариса, Олена and Богдана, its managers;
- Тетяна and Зоряна, sellers of `SECOND`;
- Марко, a seller of both stores.

`SECOND` has a warehouse of its own (the seed's `--with-child-warehouse`)
besides the shared one.

**Kept** means one of two things, as on 2026-12-05:
- **never sent:** the phone had no network when the button was pressed;
- **answer lost:** the server recorded it, and the answer was cut on its
  way back. The page then resends at once; the phone is taken off the
  network as soon as the answer is cut, so the resend is never answered.

**The old release:** `7d6835db`, `0040`. All five operations are in it:
deliveries, corrections, order steps, returns to a supplier and the
drawer's «Перший підрахунок». None was missing. Before the update, it had
the seed's places and people, deliveries through the API, orders A and B of
`MAIN` by «Нова пошта» (Марсель чорний 48 and 50), and the supplier
«Беларді».

**Time.** The directive said to finish by 22:00 Kyiv. The work began at
22:37, so the runs fell after that: 22:50–22:58, 22:58–23:05 and
23:05–23:11 Kyiv, all on 2026-12-07. The script refuses to start between
04:00 and 07:30 Kyiv, wider than the 05:00–07:30 asked, so it can never run
into the drawer rehearsal's morning. The first two runs each failed one
check on the script's own slip, not the app's:
- **Run 1:** the script cut answers on `/api/v1/cash/closes`, but the page
  sends `/api/v1/cash/closes?age=N`. Тетяна's answer was not cut, and her
  phone kept nothing.
- **Run 2:** her answer was cut, but the page resent at once and settled
  before the script took the phone off the network.

Both runs are kept. The third is the run this report reads.

## What held

| Part | What was done | What held |
|---|---|---|
| The downgrade, with kept work | Kept: Оксана's delivery (Лоран шоколад L, 2), never sent. Дарина's «Відправлено» of order B, answer lost. Лариса's correction (Лоран бежевий M, «Втрачено», −1), never sent. Олена's return to «Беларді» (Лоран бежевий S, 1), answer lost. Ніна's first count of `MAIN` (500), never sent. The block whole (10.0 s) | Nothing lost by the downgrade. Back on the network, the pages resent all five to the old code. The delivery, the correction and the count were recorded («Приймання записано один раз», «Коригування записано один раз», «Перший підрахунок записано»). The dispatch and the return were answered as recorded, not again: order B was dispatched once, and Лоран бежевий S holds 5 of 6. The count went 71 s after «Так, закрити». No phone keeps anything. Each phone reopened on the old page. |
| Forward again | The update's block whole (8.9 s) | Its first line took the backup the next part restores. |
| Going back whole, kept work on what the backup holds | Дарина's «Відправлено» of order A, answer lost. Оксана's delivery of Марсель 50, never sent. Лариса's correction of Лоран шоколад M, answer lost. Олена's return of Лоран бежевий L to «Беларді», never sent. Тетяна's first count of `SECOND` (300), answer lost. The backup was collected, opened with the owner's key and its SHA-256 checked; then the block (15.1 s) | The ledger is the backup's. Back on the network, each operation was recorded, or recorded again where the restore had taken it (Олена's at its button, finding 5): order A «У посилці», «Приймання записано один раз», «Коригування записано один раз», «Повернення постачальнику записано один раз», and «Перший підрахунок записано» for `SECOND`'s one close, 98 s after the tap. No phone keeps anything. |
| Going back whole, kept work on what came after it | After the backup, a new model (Бернар сірий 46 and 48), a new supplier «Фортуна» and order C. Kept: Віра's «Відправлено» of C, never sent. Ніна's delivery of Бернар 48, answer lost. Богдана's return of Бернар 46 to «Фортуна», answer lost | All three things are gone with the rest (0, 0, 0). **Віра:** `dispatch` 404; the phone keeps it (finding 1). **Ніна:** `receipts` 404 with `recorded: false`; the phone lets it go, «Приймання не записано. Не вдалося виконати операцію. Спробуйте ще раз.» (finding 2). **Богдана:** `supplier-returns` 404 with no `recorded`; the phone keeps it (finding 3). Three presses each: the same. Reopened on the old page, each saw its old banner, «Незавершена операція» or «Незавершене повернення», with the menu. |
| Fixed forward | The update's block whole (9.4 s); the two reopened on main | **Віра:** 404 again; still kept, now with «Зверніться до менеджера: нехай перевірить, чи записано.». **Богдана:** pressed «Перевірити результат повернення»; main answered 404 with `recorded: false`, and the phone let it go, saying only «Не вдалося виконати операцію. Спробуйте ще раз.». |
| A store archived with goods of its own and an open order | Тетяна delivered one Марсель 52 into `SECOND`'s own warehouse; order D of `SECOND` was left open. The owner archived `SECOND` on «Магазини» | **Refused**, naming both: «Закрити в архів можна лише порожній магазин. Спершу продайте, перемістіть чи спишіть те, що лишилось, і завершіть замовлення:», then under «Що лишилось у магазині»: «Власний склад «Власний склад другого магазину» · 1 шт.» and «Відкриті замовлення · 1». Then Зоряна sold the coat (answer lost, kept), and Марко kept D's cancel, never sent. **Archived again: refused** for the open order alone, since the shelf was empty from the sale the phone still kept. Марко came back on the network and the cancel was recorded. He then kept a delivery into that warehouse (Марсель 50), never sent. **The archive went through.** Both resends were refused (403) with «Магазин закрито, він в архіві: операції в ньому не проводяться.», and both phones kept theirs. Зоряна, reopened, saw only «Магазин закрито, в архіві з 07.12.2026» and «Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника.». The owner opened `SECOND` again. Each phone, reopened there, settled once: the sale was answered as recorded («Продаж записано один раз»), and the delivery was recorded («Приймання записано один раз»). The warehouse holds Марсель 50 again. |

The update took 8.7 s. Every block exited 0.

## Findings

**1. An order's step on an order made after the backup holds its phone.**
This is a fourth kind beside № 93's three. On the old code and on main,
`POST /orders/{id}/dispatch` answers 404 before the command is looked up:
the order is loaded first (`modules/orders/service.py:852`, «Order not
found» at :693), and the replay lookup comes after. With no `recorded`, the
journal keeps the attempt as unknown:
- on main's page against the old code: «Операцію «Відправлено» ще не
  підтверджено: сервер не зміг відповісти. Перевірте результат ще раз —
  двічі вона не запишеться.»;
- reopened on the old page: «Незавершена операція» with «Не вдалося
  виконати операцію. Спробуйте ще раз.», and the menu;
- reopened on main, after three checks: the same words, plus «Зверніться
  до менеджера: нехай перевірить, чи записано.».

The orders journal is one of those that hold every other screen of the
store on that phone (`frontend/src/App.tsx:2266-2330`). That was read in
the code, not tried on the page. The order itself is gone with everything
since the backup. `/cancel` and `/arrive` take the same path
(`transition_order`), but they were not tried after a going back.

**2. A delivery of a model made after the backup lets its phone go.** The
delivery is looked up first, and «not found» comes after it with
`recorded: false` (`api/v1/inventory.py`, ADR-0013 §1). The old code did
this, and main's code does the same. Ніна's phone settled at once:
«Приймання не записано. Не вдалося виконати операцію. Спробуйте ще раз.».
This is № 93's (б), already built for deliveries.

**3. A return to a supplier made after the backup holds its phone on the
old code, and is let go after the next update.** The old code answers 404
before the lookup. Main looks the command up first and refuses with
`recorded: false` (`modules/suppliers/service.py:585-609`). On the old code,
Богдана's phone kept it, three presses included:
- «Повернення постачальнику ще не підтверджено: сервер не зміг відповісти.
  Перевірте результат ще раз — двічі воно не запишеться.»;
- the screen also said «За «Бернар» на складі «Спільний склад» вільного
  товару немає.»;
- reopened on the old page: «Незавершене повернення».

On main, one press let it go.

**4. The words when a kept write is let go as not recorded say «Спробуйте
ще раз».** Owner decision В-П1 (б) (2026-11-11, `business-rules.md`): «Never
«спробуйте ще раз» on a write». Two places break it:
- **The delivery:** «Приймання не записано. Не вдалося виконати операцію.
  Спробуйте ще раз.» `receiptErrorText` (`frontend/src/cash/errors.ts:518`)
  puts the 404's generic `FAILED_TEXT` (`frontend/src/shared/api.ts:291`)
  after its lead.
- **The return to a supplier:** `FAILED_TEXT` alone, «Не вдалося виконати
  операцію. Спробуйте ще раз.». Nothing on the screen says the return was
  not recorded.

Trying again would make a new delivery or return of goods the server no
longer has. The words for «the thing it was on is gone» are not chosen.
That is the owner's, with № 93. Nothing was changed.

**5. A return to a supplier is not checked by itself.** Back on the
network, Олена's and Богдана's pages sent nothing. Reopened, they sent
nothing either, and opened on «Постачальникам» with its banner. Only
«Перевірити результат повернення» sends it. That is as built: supplier
returns and invoices are checked at their button alone (G11;
`frontend/src/App.tsx:1909`). The server runbook, though, says of every
kept operation that the app «checks it by itself once the store is
chosen».

**6. Archiving reads the server's ledger, not the phones.** The second
refusal named only the open order. The coat a phone still kept as
unconfirmed had already left the shelf, because its sale was recorded. A
cancel kept unsent left its order open, and named. A delivery into the
store's own warehouse kept across the archive lands once the store is
opened again: the store then holds goods, and would be refused again. All
as designed; the runbook does not say it yet.

**Not explained.** In each of the three runs, Лариса's page logged four
422 answers in the console. The harness records only POSTs, and each of
hers was answered 201. Which read was refused was not found.

## For the owner's question № 93

Nothing new to ask; № 93 grows:
- **(а), as now, also holds an order's step** on an order made since the
  backup.
- **(б) is already what happens to a delivery** of a model made since, on
  both releases. It is also what happens to a return to a supplier once
  main runs.
- **(б)'s words are not right yet:** the phone says «Спробуйте ще раз»
  where В-П1 (б) says not to.

## Not rehearsed

- **A count kept past ten minutes** (`COUNT_IS_STALE`, `STALE_AFTER =
  600` in both releases). The two kept counts went back 71 s and 98 s
  after «Так, закрити», and a real going back takes longer than that.
  Rehearsed on 2026-12-10, across going back whole
  ([report](kept-stale-cancel-rehearsal-2026-12-10-report.md)).
- **A stock correction on a model made since the backup,** an ordinary
  day's close, an expense or a supplier's invoice kept across going back.
  The correction and an expense rehearsed on 2026-12-12
  ([report](kept-correction-expense-rehearsal-2026-12-12-report.md)); the
  day's close and the invoice not.
- **Order steps other than «Відправлено»** across going back:
  «Скасувати замовлення» was tried only across the archive. Rehearsed
  across going back whole on 2026-12-10, the same report.
- **Whether a kept order step holds the till on the page:** read in the
  code only. Rehearsed on 2026-12-13: «Продаж», «Замовлення» and «Каса»
  unavailable while it waited, free once it was sent
  ([report](kept-step-holds-till-rehearsal-2026-12-13-report.md)).
- **Restoring for real onto a new server:** going back whole on the same
  server only. Rehearsed on 2026-12-13: a sale whose answer was lost after
  the night and a payment never sent each went once to the new server, no
  sign-in asked ([report](kept-new-server-rehearsal-2026-12-13-report.md)).
- **A store archived with a stocktake open,** borrowed goods, a transfer
  on its way or open debts: only goods of its own and an open order. A
  stocktake open and borrowed goods sold, not marked sold, rehearsed on
  2026-12-10 ([report](archive-mid-work-rehearsal-2026-12-10-report.md));
  a transfer is never on its way in this release.
- **Opening every phone before going back,** and a phone in Telegram, as
  on 2026-12-05. Opening every phone rehearsed on 2026-12-19 for a
  return, a payment and a count ([report](phones-before-going-back-rehearsal-2026-12-19-report.md)); the kinds of this report not.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

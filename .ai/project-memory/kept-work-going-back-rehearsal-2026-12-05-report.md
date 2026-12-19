# Returns, debt payments and counts kept on phones while the server goes back, and a store archived under kept work — rehearsed 2026-12-05

Baseline: `3a45e9a2` (the three rehearsals, merged as PR #268).
Status: rehearsed end to end on a laptop, in Docker, with real pages of the
app open beside the server. One server went from main on 2026-10-16
(`7d6835db`, `0040`) to main (`0041`), back by the downgrade, forward
again, back whole from the backup the update took, and forward once more.
Each time, phones kept returns, debt payments and stocktake counts. Then a
store was archived while two phones kept operations there, and opened
again. Every command held, and so did every check of the one run (34 of
34).

One finding needs the owner. **After going back whole, a phone that keeps
an operation on something made after the backup is held in that store.**
That covers a return of a sale made since, a payment on a debt made since,
and a count in a stocktake started since. The server answers «not found»
on every check, on the old code and on main. The phone keeps the
operation, which holds that store's screens on that phone as a blocked
store's does, and nothing in the app lets it go. The runbook and the risk
register now say so. The question is at the end.

Evidence: [the run](../../output/verification/2026-12-05-kept-work/rehearsal.md)
and the script beside it. Branch: `docs/kept-work-restore-drawer-1205`.

## Why this was next

The user chose it on 2026-12-05, after PR #268, with the restore that has
both erasures and access changes and the second store's drawer across
06:00. The going-back rehearsal of 2026-12-04
([report](going-back-pages-rehearsal-2026-12-04-report.md)) kept only sales
on its pages, and listed as not rehearsed: «returns, debt payments and
stocktake counts kept on a phone across the downgrade or the restore». The
second store's screens of the same day
([report](second-store-screens-rehearsal-2026-12-04-report.md)) listed «a
store archived while a phone keeps an operation there».

## How

One script (`rehearse_kept_work.py`, beside the evidence) runs the
runbook's blocks whole, each in `/bin/sh -e` from the server's `infra/`.
It takes the update, the downgrade, the whole restore's block and the
pages from the going-back rehearsal's script. It takes the shop, the
ledger and the server's shell from the scripts that one builds on.

**The phones** are pages of the app in a headless Chromium (`phones.mjs`),
a Pixel 7's screen in Kyiv's time, each with its own storage. They are
opened without a Telegram version, so each screen's one action is on the
page. "Reopened" is a fresh load, as from the bot, with the storage kept.
The people:
- Оксана, Дарина, Ніна and Віра, sellers of `MAIN`;
- Лариса, its manager, who counts;
- Тетяна, a seller of `SECOND` alone;
- Марко, a seller of both stores.

The two stores share one warehouse.

**Kept** means one of two things:
- **never sent:** the phone had no network when the button was pressed;
- **answer lost:** the server recorded it, and the answer was cut on its
  way back (the page's request is fetched, then aborted).

**The old release:** `7d6835db` (#93), `0040`, set up through the API. It
had an opening list approved, deliveries, two cash sales (Лоран бежевий XL
for 2 000, Лоран шоколад M for 2 300), and Ірина's debt: 1 500 of 2 000
owed for Лоран бежевий L.

## What held

| Part | What was done | What held |
|---|---|---|
| The downgrade, with kept work | Kept: Оксана's return of the XL, never sent; Дарина's 300 on Ірина's debt, answer lost; Лариса's count of Лоран шоколад L (19 of 20) in a stocktake begun on her page, never sent. The block whole (9.5 s) | Nothing lost by the downgrade. Back on the network, each page resent its operation to the old code. The return was recorded, the count was recorded (L holds 19), and the payment was answered as recorded, not taken again: Ірина owes 1 200. No phone keeps anything. |
| Forward again | The update's block whole (9.7 s) | Its first line took the backup that the next part restores. |
| Going back whole, kept work of what the backup holds | Оксана's return of the M (sold before the backup), answer lost; Дарина's 200 on Ірина's debt, never sent. The backup collected, opened with the owner's key, its SHA-256 checked; steps 7 and 8 asked (nothing since); the block (15.5 s) | The ledger is the backup's. Back on the network, Оксана's return was recorded again («Повернення записано один раз»), since the restore had taken it. Дарина's payment was recorded («Внесок записано один раз»), and Ірина owes 1 000. Neither phone keeps anything. |
| Going back whole, kept work of what came after it | After the backup: Ніна sold the S, then kept its return, never sent; Віра paid 500 on Марта's new debt, answer lost; Лариса began a new stocktake and counted beige M (7 of 8), answer lost | The sale, the debt and the stocktake are gone with the rest. Each resend got **404**. Each phone keeps its operation: «… ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз — двічі … не запишеться.» From the third check it adds «Зверніться до менеджера: нехай перевірить, чи записано.» On the old page the restore brought back, Ніна's «Продаж» did not answer a tap in 15 s. |
| Fixed forward | The update's block whole (9.8 s); the three reopened on main | The same: 404 on each check; each still kept, with the same words. |
| A store archived under kept work | At `SECOND`, Тетяна sold Марсель 48 on her page, then kept its return, never sent. Марко sold Марсель 50 there, answer lost. The owner archived `SECOND` on «Магазини»: it sells from the shared warehouse, so it holds nothing of its own | Both resends were refused (403), with «Магазин закрито, він в архіві: операції в ньому не проводяться.», and both phones kept their operations. Тетяна, reopened, saw only «Магазин закрито, в архіві з 05.12.2026». Марко sold in `MAIN` meanwhile. Once the owner opened `SECOND` again, each phone, reopened there, settled once: the return was recorded («Повернення записано один раз»), and the sale was answered as recorded, not again («Продаж записано один раз»). |

## Findings

**A phone that keeps an operation on something made after the backup is
held after going back whole.** The finding, by kind:
- **A return** of a sale made since the backup: `POST /sales/{id}/refunds`
  answers 404, because the sale is not there.
- **A debt payment** on a debt made since: `POST /credits/{id}/payments`,
  404.
- **A count** in a stocktake started since: `POST /stocktakes/{id}/counts`,
  404.

Each 404 comes before the command is looked up, with no `recorded`. The
journal therefore keeps the attempt as unknown, and counts each «not
found» towards a manager (owner, 2026-10-19). The words say «сервер не
зміг відповісти» although the server answered. From the third check they
add «Зверніться до менеджера: нехай перевірить, чи записано.», but no
screen lets a manager or anyone else let the attempt go. The attempt
holds that store's screens on that phone, as a blocked store's attempt
does (risk register). On the old page, Ніна's «Продаж» did not answer a
tap.

The operation itself is gone, with everything recorded since the backup.
Restoring for real is the same for anything made after its night.

Fixed in the documents:
- the server runbook's going back whole says so, beside the kept sales;
- restoring for real's last paragraph points to it;
- the risk register has it, under the server being unreachable.

The app is not changed. That needs the owner (below).

**Kept work of what the backup holds behaves as kept sales do.** Kept
returns, payments and counts were resent across the downgrade, and kept
returns and payments across the whole restore. Each was recorded once, or
answered as recorded. A store archived holds the phone as a blocked one
does, and lets it go once it is opened again. The runbook says this now,
beside the blocked store.

**The old page's words, after the restore to the old code.** Reopened from
the bot on `7d6835db`, a phone holding one of the three showed the old
release's banner: «Незавершене повернення» (or «Незавершений внесок»,
«Незавершений підрахунок») with «Не вдалося виконати операцію. Спробуйте
ще раз.». Main's words never say «спробуйте ще раз» for a kept operation
(owner, 2026-10-18 and 2026-10-19); that release's do. On main, reopened,
the words were the kept ones above. Nothing to change: going back brings
back the old page too.

## A question for the owner

**What should a phone do with an operation it keeps on something the
server no longer has** (after going back whole, or restoring for real)?

The reading proposed is not built. The server would look the command up,
under its lock, before refusing «not found». Finding nothing, it would say
so (`recorded: false`), as it already does when a person's right or a
warehouse is gone (owner, 2026-10-18 and 2026-10-21). The phone would then
settle the operation as not recorded: «Повернення не записано…»,
«Внесок не записано…», «Підрахунок не записано…». The store's paper of it
goes to the manager, like everything lost since the backup.

The alternative is to keep it as now: the phone stays held in that store
for good.

## Not rehearsed

- **Opening the app on every phone before the database goes back,** so
  that each kept operation is sent to the server being left. That would
  settle it there; the restore then takes it with the rest. It was not
  tried, and the runbook does not ask for it. Rehearsed on 2026-12-19
  for a return, a payment and a count on what came after the backup: each
  settled there, and after going back no phone was held
  ([report](phones-before-going-back-rehearsal-2026-12-19-report.md)).
- **Kept work of what came after the backup, across the downgrade:** the
  downgrade loses nothing, so there is nothing such.
- **An order's step, a delivery, a stock correction, a return to a
  supplier or a drawer close** kept across going back: returns, payments
  and counts only, as asked. Rehearsed on 2026-12-07 (a first count for
  the drawer)
  ([report](kept-work-rest-rehearsal-2026-12-07-report.md)).
- **A store archived with goods of its own,** or with an open order: the
  refusal of the archive was tried on 2026-12-04. Rehearsed on 2026-12-07
  ([report](kept-work-rest-rehearsal-2026-12-07-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

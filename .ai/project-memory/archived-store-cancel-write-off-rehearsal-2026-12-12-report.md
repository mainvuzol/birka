# An archived store's invoice: a payment cancelled, the rest written off — rehearsed 2026-12-12

Baseline: `8f92bf3` (main, PR #279).
Status: rehearsed on a laptop, in Docker, through the API, in one run in
the night of 2026-12-12. All 4 checks held. The app's code is main's,
unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-archived-store-cancel-write-off/rehearsal.md),
with its script beside it. Branch: `docs/rehearsals-pairs-1212`.

## Why this was next

The run of 2026-12-11
([report](archived-store-money-rehearsal-2026-12-11-report.md)) paid an
archived store's open invoice through the main store. It listed as not
rehearsed a payment cancelled while the store that owes is archived, and
the owner's write-off of what is left. The user chose this pair on
2026-12-12 with three more.

## How

One server at main, compose project `birka-restore-check`, Caddy on this
Mac's loopback (58180/58543), nothing else published. Through the API, as
the phones send it; no pages. Another rehearsal ran in `birka-kept-check`
at the same time; this one stayed out of its project, ports and volumes.

The people:
- Ліна, a manager of `SECOND` (Магазин у ТЦ); Тетяна, its seller;
- Лариса, a manager of `MAIN`;
- the owner.

What the code says:
- A payment is cancelled where the invoice may be paid now
  (`suppliers.invoices._paying_store`): in the store that owes while it
  trades; while it does not, through a store of the network that trades.
- What is still owed is written off by the owner alone, with a reason
  (owner decision 2026-10-01): `supplier:write_off` is the owner role's.
  For a store that does not trade, the network's owner.
- What was written off stays written off.

Before the cases: Ліна takes two Марсель 52 «Позичено» from «Сусідня
крамниця», 2 000 each, into `SECOND`'s own warehouse; Тетяна sells both;
Ліна marks them sold, an invoice of 4 000, and pays 1 000 of it at
`SECOND`. The owner archives `SECOND`, 3 000 owed.

## What held

| Part | What was done | What held |
|---|---|---|
| I, a payment cancelled | Лариса pays 1 500 through `MAIN`. Ліна's 1 000, paid at `SECOND` before the archive, is to be cancelled as a mistake, «Оплату внесли помилково»: by the owner at `SECOND`, by Ліна through `MAIN`, by Лариса through `MAIN`, and by Лариса again. | 1 500 owed after Лариса's payment. At `SECOND`, even the owner is refused: 403 `STORE_NOT_TRADING`. Ліна through `MAIN`: 403 `FORBIDDEN_STORE`, not her store. Лариса: 200, 2 500 owed, `OPEN`, the payment marked cancelled with its reason. Again: 200, the invoice as it was. |
| J, the rest written off | Лариса, then Ліна, then the owner writes off the 2 500 left: «Сусідня крамниця простила решту». Then Лариса's 1 500 is to be cancelled. | Лариса and Ліна: 403 `PERMISSION_DENIED` (`supplier:write_off`). The owner: 200, `WRITTEN_OFF`, 0 owed, 2 500 written off, the write-off's note her reason. Лариса's payment after: 422 `WRITTEN_OFF`, «What was written off stays written off». `SECOND` owes its suppliers nothing. |

## Findings

None. What the run shows:
- **A payment on an archived store's invoice is cancelled where the
  invoice is paid now:** through a store that trades, by its manager,
  even when the payment was made in the archived store before the
  archive. The archived store refuses it, the owner too; its own manager
  cannot reach it unless she works in a store that trades.
- **The rest is written off by the owner alone**, as for a store that
  trades, and a write-off closes the invoice for good: no payment on it
  can be cancelled after.

## Not rehearsed

- **A set-off** against goods returned to the supplier: a store that does
  not trade returns nothing.
- **A payment cancelled through a blocked store** (`BLOCKED`, not
  archived): the same rule, not run. Rehearsed on 2026-12-12
  ([report](blocked-store-rehearsal-2026-12-12-report.md)).
- **Pages:** this pair went through the API; the main store's «Накладні»
  of the stores that do not trade were seen on a phone the same night
  ([report](archived-store-pages-rehearsal-2026-12-12-report.md)). The
  owner's write-off on her phone on 2026-12-19
  ([report](archived-store-phones-rehearsal-2026-12-19-report.md)).

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

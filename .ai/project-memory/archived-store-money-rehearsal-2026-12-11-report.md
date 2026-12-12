# An archived store's money: consignment sold and not marked sold, and its open invoice paid through the main store — rehearsed 2026-12-11

Baseline: `6ed6347` (main, PR #277).
Status: rehearsed on a laptop, in Docker, through the API, in one run on
the evening of 2026-12-11. All 5 checks held. The app's code is main's,
unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-11-archived-store-money/rehearsal.md),
with its script beside it. Branch: `docs/rehearsals-pairs-1211`.

## Why this was next

The archive run of 2026-12-10
([report](archive-mid-work-rehearsal-2026-12-10-report.md)) archived the
second store with borrowed goods sold and not marked sold, asked as owner
pack № 103. It listed as not rehearsed goods under consignment, and paying
an archived store's open invoice. The user chose this pair on 2026-12-11
with three more.

## How

One server at main, compose project `birka-restore-check`, Caddy on this
Mac's loopback (58180/58543), nothing else published. Through the API, as
the phones send it; no pages.

The people:
- Ліна, a manager of `SECOND` (Магазин у ТЦ); Тетяна, its seller;
- Лариса, a manager of `MAIN`;
- the owner.

`SECOND` has a warehouse of its own besides the shared one.

What the code says: an invoice is paid in the store that owes it while
that store trades; while it does not, any store of the network that
trades pays it (owner decision 2026-10-01;
`suppliers.invoices._paying_store`). Setting an invoice off against goods
returned to the supplier was not tried: a store that does not trade
returns nothing.

## What held

| Part | What was done | What held |
|---|---|---|
| Before the archive | Ліна takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each, and one Марсель 50 «Під реалізацію» from «Ательє на Подолі», 1 800, into `SECOND`'s own warehouse. Тетяна sells all three. Ліна marks the two borrowed sold; nobody marks the consigned one. | The invoice to «Сусідня крамниця»: 4 000 owed. `SECOND`'s warehouse is empty; «Позичене» holds both lots. |
| The archive | The owner archives `SECOND`. | `ARCHIVED`. Neither the consigned jacket sold and not marked sold nor the open invoice keeps it. |
| G, consignment | The owner reads `SECOND`'s «Позичене» and marks the consigned jacket sold. | The list reads (200), the consigned lot in it. Marking it sold is refused: 403 `STORE_NOT_TRADING`. «Ательє на Подолі»'s invoice is not written, as for borrowed goods on 2026-12-10. |
| H, where owed | The owner pays 1 000 of the invoice in `SECOND`. | Refused: 403 `STORE_NOT_TRADING`. |
| H, through `MAIN` | `MAIN`'s invoices of the stores that do not trade (`elsewhere=true`); Лариса pays 1 500 through `MAIN`; the owner pays the 2 500 left through `MAIN`. | The list names the invoice: «Магазин у ТЦ», archived, 4 000 owed. Both payments recorded (201): 2 500 owed after the first, `SETTLED` after the second. `SECOND` owes its suppliers nothing. |

## Findings

None in the app or the documents. What the run shows:
- **Goods under consignment go as borrowed goods do:** a store is
  archived with a consigned jacket sold and not marked sold, and archived,
  its supplier's invoice cannot be written. Owner pack № 103 asks about
  both kinds; it now says this one was run too.
- **An archived store's invoice is paid through a store that trades**, by
  its manager or the owner, until nothing is owed. So what № 103's (а)
  leaves is the invoice not yet written for goods nobody marked sold, not
  an invoice that cannot be paid.

## Not rehearsed

- **Pages:** «Позичене», «Постачальники» and «Магазини» were not seen on
  phones; the main store's view of others' invoices was read through the
  API. Seen on phones on 2026-12-12, all but «Постачальники»
  ([report](archived-store-pages-rehearsal-2026-12-12-report.md)).
- **A payment cancelled while the store that owes is archived**
  (`EntryCancelRequest.store_id`): not tried.
- **A write-off of an archived store's invoice** by the owner: not tried.
  Both rehearsed on 2026-12-12
  ([report](archived-store-cancel-write-off-rehearsal-2026-12-12-report.md)).

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

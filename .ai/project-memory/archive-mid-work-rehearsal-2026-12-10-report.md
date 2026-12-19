# The second store archived mid-work: a stocktake open, borrowed goods sold and not marked sold — rehearsed 2026-12-10

Baseline: `2e5978d` (main, PR #276).
Status: rehearsed on a laptop, in Docker, through the API, in one run on
the evening of 2026-12-10. Of its 8 checks 7 held. The one that did not
was written wrong in part: it expected the archived store's «Позичене»
to be unreadable too, and the owner reads an archived store, as its state
says. What it found besides is a question for the owner (owner pack
№ 103). The app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-10-archive-mid-work/rehearsal.md),
with its script beside it. Branch: `docs/rehearsals-pairs-1210`.

## Why this was next

The kept-work run of 2026-12-07
([report](kept-work-rest-rehearsal-2026-12-07-report.md)) archived the
second store with goods of its own and an open order: refused, naming
both. It listed as not rehearsed a store archived «with a stocktake open,
borrowed goods, a transfer on its way or open debts». The user chose this
pair on 2026-12-10 with three more.

A transfer is never on its way in this release: it is sent and received
in one step (`TransferStatus`, assumption A8). So the pair is the other
two.

## How

One server at main, compose project `birka-restore-check`, Caddy on this
Mac's loopback (58180/58543), nothing else published. Through the API, as
the phones send it; no pages.

The people:
- Ліна, a manager of `SECOND` (Магазин у ТЦ); Тетяна, its seller;
- Лариса, a manager of `MAIN`;
- the owner.

`SECOND` has a warehouse of its own besides the shared one.

The archive's rule today is «Only an empty store is archived»: units in
its own warehouses or its «Брак», and open orders, refuse it
(`stores.service._leftovers`). Nothing written says whether an open
stocktake or borrowed goods should. What the app does is recorded.

## What held

| Part | What was done | What held |
|---|---|---|
| Borrowed goods | Ліна takes two Марсель 52 «Позичено» from the supplier «Сусідня крамниця», 2 000 each, into `SECOND`'s own warehouse. Тетяна sells both at the till, 2 600 each. Nobody marks them sold. | The receipt 201, both sales 201. `SECOND`'s own warehouse is empty; «Позичене» holds the lot. |
| A stocktake open | Ліна starts a stocktake of the shared warehouse through `SECOND` and counts Марсель 48, 4 as on hand. | Started (201), counted (201); open. |
| The archive | The owner archives `SECOND`. | `ARCHIVED`. Neither the open stocktake nor the borrowed goods sold and not marked sold keep it. |
| E, from `MAIN` | Лариса starts a stocktake of the shared warehouse through `MAIN`, counts Марсель 50 (3 against 4), finishes it, and starts another. | One stocktake is open per warehouse, so she joins Ліна's (200, «started by Ліна»), counts (201) and finishes it (200). The next one starts (201). The owner's message is queued: «Інвентаризація: склад «Спільний склад», магазин «Магазин у ТЦ». … Початок: Ліна, 10.12 20:34. Завершення: Лариса, 10.12 20:34.» |
| F, while archived | The owner reads `SECOND`'s «Позичене» and marks the two sold. | The list reads (200), the lot in it. «Позначити проданими» is refused: 403 `STORE_NOT_TRADING`. The supplier's invoice for the two sold is not written. |
| F, opened again | The owner opens `SECOND` again, marks the two sold, and archives it again. | `ACTIVE`; the invoice written (201): 4 000 to «Сусідня крамниця», owed. Archived again (`ARCHIVED`) with that invoice open. |

## The check written wrong in part

The case F check asked that, while `SECOND` is archived, nobody reads its
«Позичене» and nobody marks the jackets sold. The owner reads it: a
blocked or archived store «is read by the owner and the network's
managers and changed by nobody» (`StoreState`). What the check was for,
whether the supplier's invoice can be written, held as read: refused
until the store is opened again. The script and its record are left as
they ran.

## Findings

None in the app's code. What the run shows:
- **A store is archived while it owes for borrowed goods it sold.** The
  archive names its own goods and open orders, not a lot whose sold
  jackets nobody marked. Archived, the store's «Позичене» still shows the
  lot, but the invoice for them cannot be written, nor anything else
  changed, until the store is opened again. Opened, marked and archived
  again, all held. Whether the archive should name such a lot, or the
  owner mark it sold in the archive, is the owner's reading: asked as
  [owner pack](redesign/2026-11-19-owner-pack.md) № 103.
- **A store is archived with its supplier's invoice open**, 4 000 owed.
  Whether it can be paid in the archive was not tried (below).
- **A stocktake left open by an archived store is finished by the other
  store's manager.** One is open per warehouse, and starting one joins it.
  The owner's message names the store that started it, «Магазин у ТЦ»,
  archived, though `MAIN`'s manager finished it. It says who started and
  who finished, so nothing is hidden.

## Not rehearsed

- **Paying or setting off an archived store's open invoice** to a supplier,
  and its debts to customers. Paying it rehearsed on 2026-12-11, through
  the main store ([report](archived-store-money-rehearsal-2026-12-11-report.md)).
- **Goods under consignment** («Під реалізацію»): the same lot rules as
  borrowed goods, not run. Rehearsed on 2026-12-11, the same report.
- **Pages:** «Позичене», the stocktake and «Магазини» were not seen on
  phones. The stocktake left open, continued and finished by `MAIN`'s
  manager on her phone on 2026-12-19
  ([report](archived-store-phones-rehearsal-2026-12-19-report.md)).
- **The stocktake's message sent:** no Telegram here; it was read queued.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

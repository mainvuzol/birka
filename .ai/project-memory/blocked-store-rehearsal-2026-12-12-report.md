# A blocked store's invoice — paid on a phone through the main store, a payment cancelled — rehearsed 2026-12-12

Baseline: `80c8430` (main, PR #280).
Status: rehearsed on a laptop, in Docker, on a real page of the app and
through the API, on the morning of 2026-12-12. All 4 checks of the second
run held. The first run's one check that did not hold was the script's
(below). The app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-blocked-store/rehearsal.md),
[the first run](../../output/verification/2026-12-12-blocked-store/first-run.md),
with the script beside them. Branch: `docs/rehearsals-pairs-1212b`.

## Why this was next

The runs of 2026-12-12 before it paid
([report](archived-store-pages-rehearsal-2026-12-12-report.md)) and
cancelled ([report](archived-store-cancel-write-off-rehearsal-2026-12-12-report.md))
an archived store's invoice. Both listed a store `BLOCKED`, not archived, as
not rehearsed: its plate says «заблоковано», and a payment cancelled
through it follows the same rule. The user chose this pair on 2026-12-12
with three more.

## How

One server at main, compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The 2026-12-12
archived-store pages script is loaded for its install, people and page
reading; the cancel's call is the same night's API pair's.

What the code says: an invoice of a store that does not trade, archived or
blocked, is paid by a store that trades (`supplier:debt` there). Its plate
names the state, «закрито» or «заблоковано» (`OtherStoreInvoice.tsx`). A
payment is cancelled where a payment may be made now
(`EntryCancelRequest.store_id`).

1. **Installed at main, used through the API.** Ліна, a manager of SECOND,
   takes two Марсель 52 «Позичено» from «Сусідня крамниця», 2 000 each,
   into SECOND's own warehouse. Тетяна sells both, and Ліна marks them
   sold: an invoice of 4 000. Ліна pays 1 000 of it at SECOND.
2. **The block.** The owner blocks SECOND through the API, with a reason.
3. **Case M, on Лариса's phone.** Лариса is a manager of MAIN. She opens
   «Гроші» › «Накладні магазину «Магазин на Ринку»» › «Накладні магазинів,
   що не працюють» and SECOND's invoice. She presses «Сплатити» and pays
   1 500 on the keypad.
4. **Case N, through the API.** Ліна's 1 000 is cancelled as a mistake:
   first by the owner at SECOND, then by Ліна through MAIN, then by
   Лариса through MAIN.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | The invoice, 1 000 paid at SECOND; the block. | 3 000 owed; the block's answer `200`, SECOND `BLOCKED`. |
| M, the list | Лариса's «Накладні магазинів, що не працюють». | SECOND's invoice is listed: «Сусідня крамниця 3 000,00 грн … магазин «Магазин у ТЦ»». |
| M, the card | Its row tapped. | «Накладна магазину «Магазин у ТЦ» (заблоковано). Сплачуєте ви, борг — за «Магазин у ТЦ».» Its history shows Ліна's 1 000 with «Скасувати». |
| M, the payment | 1 500 on the keypad. | «Оплату записано 1 500,00 грн … Залишок 1 500,00 грн.» The server: `OPEN`, 1 500 owed. Two payments: Ліна's 1 000, and Лариса's 1 500 paid at «Магазин на Ринку». |
| N | Ліна's 1 000 cancelled. | At SECOND: 403 `STORE_NOT_TRADING`, state `BLOCKED`. By Ліна through MAIN: 403 `FORBIDDEN_STORE`. By Лариса through MAIN: cancelled with its reason; 2 500 owed, `OPEN`. |

The page's console was clean.

## The first run

The script expected Ліна's 1 000 to name SECOND as the store that paid. A
payment made at the invoice's own store names no other store: `paid_at` is
set only for a payment made elsewhere (`suppliers/invoices.py`). The list,
the plate, the payment and the 1 500 owed matched in the first run too.
The rerun expects `None`.

## Findings

None. What the run shows:
- **A blocked store's invoice is paid as an archived one's is**, through a
  store that trades. Its plate says «заблоковано», not «закрито».
- **A payment cancelled while the store is blocked follows the archive's
  rule**: refused at the store that does not trade; through MAIN, only by
  someone who may pay there.

## Not rehearsed

- **The cancel on a phone:** Лариса's card offers «Скасувати» on Ліна's
  payment; it was cancelled through the API. Pressed on her phone that
  afternoon ([report](blocked-store-people-rehearsal-2026-12-12-report.md)).
- **A blocked store's own people:** what Ліна's and Тетяна's phones show in
  SECOND while it is blocked was not opened. Opened that afternoon, with a
  sale kept across the block
  ([report](blocked-store-people-rehearsal-2026-12-12-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

# An order's step, «Розмін» and an invoice's payment kept, each phone opened before going back whole — rehearsed 2026-12-19

Baseline: `ab4d783` (main, PR #313).
Status: rehearsed on a laptop, in Docker, on 2026-12-19. The first run's
one miss was the check's own: it counted the phone's sign-in as an
operation sent. With the check corrected, all 9 checks held on the second
run. The app's code is main's, unchanged.

Evidence: [the second run](../../output/verification/2026-12-19-more-kept-before-going-back/rehearsal.md),
[the first](../../output/verification/2026-12-19-more-kept-before-going-back/rehearsal-first-run.md),
and the script beside them.

## Why this was next

Pair B of the same day opened every phone before going back whole, with a
return, a debt's payment and a stocktake's count kept
([report](phones-before-going-back-rehearsal-2026-12-19-report.md)). Its
«Not rehearsed» named the other kinds: an order's step, «Розмін», an
invoice's payment. Each of them, sent after going back, had held its phone
with «not found» on 2026-12-07 and 2026-12-12 (owner pack № 93). The user
picked it on 2026-12-19 as «More kept work before going back».

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
phones: headless Chromium pages, a Pixel 7's screen in Kyiv's time, each
with its own storage.

1. **Before the update.** MAIN's first count by Оксана, 300, moved a
   business day back (staging, as on 2026-12-12, so that a close could
   follow it today). Then the update block's first line, as printed: the
   backup before the update, collected by the owner's computer.
2. **After the backup.** Віра closed the day, 300. The owner made an order
   (Марсель чорний 48) and a supplier's invoice of 4 000 (Беларді).
   Then, each with no network, never sent: Дарина's «Відправлено» of that
   order, Лариса's «Розмін» of 500 after Віра's close, and Олена's payment
   of 1 000 on that invoice.
3. **Every phone opened before going back:** back on the network, the app
   opened again from the bot, on the server being left.
4. **Going back whole** on the same server, from that backup, by the
   server runbook's block as printed.
5. **The three phones opened again** on the server gone back.

## What held

| | |
|---|---|
| Before the update | MAIN's first count; the backup on the owner's computer holds one close and nothing else of these |
| Kept | Дарина `pending`, Лариса `cash-pending`, Олена `supplier-invoice-pending`; the server being left holds two closes, the order not dispatched, the invoice unpaid |
| Opened again: the order's step and «Розмін» | each sent once and recorded; «Внесення записано один раз: 500,00 грн.»; neither phone keeps anything |
| Opened again: the invoice's payment | not sent: the app opened on «Накладні» with «Оплату ще не підтверджено». Its own «Перевірити результат оплати», pressed, sent it once: «Оплату записано один раз»; nothing kept |
| Gone back whole | steps 7 and 8 list nothing; the server holds the backup's: one close, no order, no invoice |
| After going back | none of the three phones is held: each sends nothing but its sign-in, gets no «not found», keeps nothing |

## What it shows

- **The order's step and «Розмін» go as pair B's kinds did.** Opened
  before the block, the phone sends what it keeps to the server being
  left; after going back it holds nothing, and those operations are gone
  with the rest since the backup, nothing on the phone saying so.
- **The invoice's payment waits for its button**, as the suppliers' kept
  operations are built (checked by their button alone). Opening the app
  is not enough: the person must press «Перевірити результат оплати»
  before the block. The server runbook said so of a return to a supplier,
  and of an invoice «by the code»; it now says it was rehearsed for an
  invoice's payment.

## Not rehearsed

- **An invoice's set-off or write-off** opened before going back: the
  same journal and button as the payment; not run.
  Rehearsed later that day: each went at its own button, as the payment
  did ([report](set-off-write-off-before-going-back-rehearsal-2026-12-19-report.md)).
- **A phone that was opened but whose button was not pressed** before
  going back: on 2026-12-12 such a payment held its phone with «not found».
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

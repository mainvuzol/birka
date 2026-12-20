# An invoice's set-off and its write-off kept, each phone opened before going back whole — rehearsed 2026-12-19

Baseline: `d9877b7` (main, PR #314).
Status: rehearsed on a laptop, in Docker, on 2026-12-19 from 14:08 Kyiv.
All 9 checks held on the first run. The app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-19-set-off-write-off-before-going-back/rehearsal.md)
and the script beside it.

## Why this was next

Earlier the same day an invoice's payment kept on a phone was opened before
going back whole. It was not sent by opening the app, and went at its own
button, «Перевірити результат оплати»
([report](more-kept-before-going-back-rehearsal-2026-12-19-report.md)). That
report's «Not rehearsed» named an invoice's set-off and write-off: the same
journal and the same kind of button, not run. Each had been kept and checked
at its button on 2026-12-12, but not before going back
([report](kept-set-off-write-off-rehearsal-2026-12-12-report.md)). The user
picked it on 2026-12-19 as «Set-off and write-off».

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
phones: headless Chromium pages, a Pixel 7's screen in Kyiv's time, each
with its own storage.

1. **Before the update.** The owner returned two coats to «Зоря». Then the
   update block's first line, as printed: the backup before the update,
   collected by the owner's computer.
2. **After the backup.** Invoices of 3 000 from «Зоря» and of 2 000 from
   «Фортуна». Then, each with no network and never sent: Олена's set-off of
   1 000 on «Зоря»'s invoice against the return, and the owner's write-off
   of «Фортуна»'s invoice.
3. **Each phone opened before going back:** back on the network, the app
   opened again from the bot, on the server being left. If the operation
   was not sent by itself, its own button was pressed where the app showed
   it.
4. **Going back whole** on the same server, from that backup, by the
   server runbook's block as printed.
5. **Both phones opened again** on the server gone back.

## What held

| | |
|---|---|
| Before the update | The backup on the owner's computer holds the return and no invoice. |
| Kept | Олена and the owner each keep `supplier-invoice-pending`. The server being left holds both invoices, no set-off, no write-off. |
| Opened again: the set-off | Not sent: the app opened on «Накладні» with «Залік ще не підтверджено». Its own «Перевірити результат заліку», on that screen, pressed, sent it once (`201`): «Залік записано один раз». Nothing kept. |
| Opened again: the write-off | Not sent: the app opened on «Накладні» with «Списання ще не підтверджено». Its own «Перевірити результат списання», pressed, sent it once (`200`): «Списання записано один раз». Nothing kept. |
| Before going back | The server being left holds one set-off and one write-off. |
| Gone back whole | Steps 1–2 opened the copy with the owner's key, its SHA-256 as in its manifest. `~/birka.dump` was `-rw-------`, with no other plaintext copy. Steps 7 and 8 list nothing. The server holds the backup's: the return, no invoice. |
| After going back | Neither phone is held: each sends nothing but its sign-in, gets no «not found», keeps nothing. Both open on «Сьогодні». |

## What it shows

- **A set-off and a write-off wait for their buttons, as a payment does.**
  Opening the app is not enough. The app opens on «Накладні» with the
  operation's own words, and the person must press its button before the
  block. Then the server being left records it once, and after going back
  the phone holds nothing.
- **What was recorded since the backup is gone with the rest**: both
  invoices, the set-off and the write-off. Nothing on the phones says so.
  This is as going back whole is printed.
  - **The server runbook** said this of an invoice's payment; its two
    passages now name the set-off and the write-off too, with their
    buttons.

## Not rehearsed

- **A phone that was opened but whose button was not pressed** before
  going back: on 2026-12-12 such a payment held its phone with «not found».
- **A set-off or write-off of a store that does not trade**, kept: the
  same journal, not run.
  Rehearsed later that day: the set-off held until the store traded again,
  and a write-off beside it went at its own button
  ([report](non-trading-set-off-kept-rehearsal-2026-12-19-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

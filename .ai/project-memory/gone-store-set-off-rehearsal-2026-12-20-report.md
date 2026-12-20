# A set-off kept on a manager's phone, then the store blocked and archived for good — rehearsed 2026-12-20

Baseline: `b10b81d` (main, PR #319).
Status: rehearsed on a laptop, in Docker, on 2026-12-20 from 21:52 Kyiv.
All 3 checks held on the first run. What it showed is put to the owner as
question № 113.

The app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-20-gone-store-set-off/rehearsal.md)
and the script beside it.

## Why this was next

A set-off kept for a store then archived was rehearsed on 2026-12-19, on
the owner's phone
([report](non-trading-set-off-kept-rehearsal-2026-12-19-report.md)). A
set-off kept on a manager's phone, her store then blocked, was rehearsed on
2026-12-20 ([report](blocked-set-off-manager-rehearsal-2026-12-20-report.md)).
Their «Not rehearsed» named two cases:
- **A store that never trades again:** the set-off stays kept on the
  phone, and nothing tells the owner to cancel it.
- **A store blocked and then archived** with the set-off still kept.

The user picked «Store gone for good, kept set-off» on 2026-12-20: both
cases, and an owner question with proposed words if nothing tells anyone
to cancel the set-off.

The rule rehearsed is the owner's, decided 2026-10-08
([report](credits-kept-right-report.md)). A store that does not trade is
refused before the lookup, and the phone keeps the command until the store
trades again.

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. Ліна,
SECOND's manager and SECOND's alone, had a headless Chromium page, a Pixel
7's screen in Kyiv's time.

The setup went through the API, in SECOND: a model; the supplier «Зоря»;
one coat received by Ліна into SECOND's own warehouse and returned to
«Зоря», so the store holds nothing and may be archived; an invoice to
«Зоря», 3 000. The sizes are the rehearsal's own.

1. **G1, blocked, then archived.**
   - At SECOND's door, «Гроші» › SECOND's «Накладні» › «Зоря»:
     «Зарахувати повернення», 1 000, offline. The phone kept it.
   - The owner blocked SECOND through the API, then archived it.
   - Ліна's page back on the network: what it sent by itself; its button
     pressed three times.
   - The app opened again: what it shows her, what buttons it offers, what
     the phone keeps.
2. **G2, the debt settled another way.**
   - The owner wrote «Зоря»'s invoice off from MAIN, as an archived
     store's invoices are settled, with SECOND still archived.
   - SECOND opened again through the API (`ACTIVE`).
   - Ліна's set-off, still kept, at its button.

## What held

| Check | Held |
|---|---|
| The setup: Ліна manages SECOND alone; SECOND holds nothing and owes «Зоря» 3 000 | yes |
| **G1.** The set-off kept; SECOND blocked (`200`), then archived (`200`). Back on the network, nothing sent by itself. Each of 3 presses: `403`, «Магазин закрито, він в архіві: операції в ньому не проводяться.», under «Залік ще не підтверджено». The phone still keeps it after the app is opened again. Nothing recorded, 3 000 owed | yes |
| **G2.** Written off from MAIN (`200`), 0 owed. SECOND opened again, the set-off's stub shown. At its button: `422`, «За цією накладною вже нічого не винні.». Nothing recorded against the invoice; the phone keeps nothing after | yes |

## What it shows

- **A store gone for good holds a kept set-off as a blocked one does.**
  Refused in the archive's words at each press; nothing recorded; kept on
  the phone. Blocking first changes nothing.
- **Behind the archived store's plate the person sees nothing of it.** The
  app opened again on SECOND alone, her only store: «Магазин закрито, в
  архіві з 20.12.2026. Продажі, приймання, повернення й оплати тут
  зупинено. Зверніться до власника.», and the one button «Спробувати ще
  раз». The set-off is on the phone (`supplier-invoice-pending`), and no
  screen says so. The owner cannot see it either: it is on her phone
  alone. That is the plate as built: it stands in place of the store's
  screens (`App.tsx`), whose journals hold what is kept.
- **Nothing offers to cancel it.** A kept set-off has its check button
  alone (`shared/Kept.tsx`, `workspace/journals/suppliers.tsx`). It ends
  only if the store is opened again and it is pressed.
- **A debt settled meanwhile ends it safely.** With the invoice written off
  from MAIN, the set-off pressed after SECOND opened again was refused
  (`422`) and the phone forgot it. Nothing was set off against an invoice
  already written off. Had the invoice still been owed, it would have
  recorded at its button once the store traded again, as on 2026-12-19.

Whether the person should be told of it behind the plate, and be able to
forget it, is the owner's to decide: owner pack № 113, with proposed
words ([owner pack](redesign/2026-11-19-owner-pack.md), section 2к).

## Not rehearsed

- **Other kept work behind the plate:** the set-off alone here. Every
  operation of that store's screens is kept the same way, read from the
  code.
- **A store archived without a block first:** the 2026-12-19 rehearsal, on
  the owner's phone.
- **A phone in Telegram:** a Chromium page, as before.

## CI

For the rehearsal, documents and the script beside its evidence: no code
of the app. The same change carries the backups' re-check and the credits
cap, with their tests.

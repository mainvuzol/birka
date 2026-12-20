# A set-off and a write-off kept for a store that does not trade — rehearsed 2026-12-19

Baseline: `6976f6b` (main, PR #315).
Status: rehearsed on a laptop, in Docker, on 2026-12-19 from 16:31 Kyiv.
All 4 checks held on the fourth run.

The three runs before it are kept beside it. Each stopped or missed on the
script, not the app:
- **The first** received into SECOND's own warehouse as the network's
  owner. Only that store's people may receive into it (`403`,
  `PRIVATE_WAREHOUSE`), so SECOND's manager Ліна does it now.
- **The second** looked for SECOND's «Накладні» under MAIN's «Гроші».
  «Гроші» leads only to the open store's invoices, so the set-off is now
  made at SECOND's own door.
- **The third** missed two checks:
  - it took the held set-off for the write-off still kept, though the
    phone keeps them under their stores' keys apart;
  - once SECOND traded again, it read the invoice from the non-trading
    list, and expected `200` where a set-off answers `201`.

The app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-19-non-trading-set-off-kept/rehearsal.md),
[first](../../output/verification/2026-12-19-non-trading-set-off-kept/rehearsal-first-run.md),
[second](../../output/verification/2026-12-19-non-trading-set-off-kept/rehearsal-second-run.md),
[third](../../output/verification/2026-12-19-non-trading-set-off-kept/rehearsal-third-run.md),
and the script beside them.

## Why this was next

An invoice's set-off and write-off, kept on a phone before going back, were
rehearsed earlier the same day
([report](set-off-write-off-before-going-back-rehearsal-2026-12-19-report.md)).
Its «Not rehearsed» named this case: the same journal, for a store that
does not trade. The user picked it on 2026-12-19 as «Non-trading store
set-off».

The rule rehearsed is the owner's, decided 2026-10-08
([report](credits-kept-right-report.md)). A store that does not trade is
refused before the lookup, and the phone keeps the command until the store
trades again.

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
owner's two phones were headless Chromium pages (`owner` and
`owner-laptop`), a Pixel 7's screen in Kyiv's time.

The setup went through the API, in SECOND:
- a model; the suppliers «Зоря» and «Фортуна»;
- one coat received by Ліна into SECOND's own warehouse and returned to
  «Зоря», so the store holds nothing and may be archived;
- two invoices: «Зоря» 3 000, «Фортуна» 2 000.

The sizes are the rehearsal's own.

1. **N1, the set-off.**
   - At SECOND's door, «Гроші» › SECOND's «Накладні» › «Зоря»: «Зарахувати
     повернення», 1 000, offline. The phone kept it.
   - SECOND archived through the API.
   - The phone back on the network: what it sent by itself; its button
     pressed three times.
   - The app opened again, at SECOND's door.
2. **N2, the write-off, on the same phone.** At MAIN's door, «Накладні» ›
   «Накладні магазинів, що не працюють» › «Фортуна»: «Списати залишок»,
   «Постачальник пробачив борг», offline. Back on the network, its button.
3. **SECOND opened again** through the API (`ACTIVE`, «Відкрили знову»).
   The set-off's button at SECOND's door.

## What held

| Check | Held |
|---|---|
| The setup: SECOND owes «Зоря» 3 000 and «Фортуна» 2 000, holds nothing | yes |
| **N1.** The set-off kept, then SECOND archived. Back on the network, nothing sent by itself. Each of 3 presses: `403`, «Магазин закрито, він в архіві: операції в ньому не проводяться.», under «Залік ще не підтверджено». The app reopened: SECOND's door reads «Закрито, в архіві з 19.12.2026», and behind it the stub is still shown. Nothing recorded, 3 000 owed. | yes |
| **N2.** The write-off kept beside the held set-off. Nothing sent by itself; at its button `200` once, «Списання записано один раз». «Фортуна» written off, 0 owed, its reason kept. The phone keeps nothing of it, and the set-off is still kept. | yes |
| **SECOND trading again.** The set-off at its button: `201` once, «Залік записано один раз». «Зоря» owes 2 000; the phone keeps nothing. | yes |

## What it shows

- **A store archived under a kept set-off holds the set-off, not the
  phone.** It is refused in the archive's words each time it is pressed. It
  stays kept through the app reopened. It records itself once the store
  trades again. That is the 2026-10-08 rule as built.
- **It blocks nothing else.** The same phone kept and wrote off another
  invoice of the same archived store, from MAIN's door. The invoice journal
  is one per open store (`workspace/journals/suppliers.tsx`), so the two
  were kept apart.
- **The archive asks nothing about kept work.** The store was archived
  with a set-off kept on a phone, as it is when only the server's state is
  read. The owner learns of it only from the phone.

## Not rehearsed

- **A store blocked rather than archived:** the same refusal before the
  lookup, read from the code, not run.
- **A seller's or manager's phone:** only the network's owner here.
  Both rehearsed on 2026-12-20, on a manager's phone with her store
  blocked: held the same way, behind the store's plate
  ([report](blocked-set-off-manager-rehearsal-2026-12-20-report.md)).
- **A store that never trades again:** the set-off stays kept on the phone.
  Nothing tells the owner to cancel it.
  Rehearsed on 2026-12-20 on a manager's phone, the store blocked then
  archived: behind the archive's plate nothing tells her of it either, and
  nothing offers to cancel it. A write-off from another store meanwhile
  ends it safely, refused once the store trades again. Put to the owner as
  № 113 ([report](gone-store-set-off-rehearsal-2026-12-20-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

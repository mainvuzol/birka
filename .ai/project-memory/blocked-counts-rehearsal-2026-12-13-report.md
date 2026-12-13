# A blocked store: a stocktake's count and the drawer's close kept there — rehearsed 2026-12-13

Baseline: `f1bcbd5` (main, PR #285).
Status: rehearsed on a laptop, in Docker, on real pages of the app, around
midnight of 2026-12-12 and 2026-12-13. All 14 checks held on the third run;
the first two failed on the script, not on the app (both kept beside it).
The app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-blocked-counts/rehearsal.md),
its [first](../../output/verification/2026-12-13-blocked-counts/first-run.md)
and [second](../../output/verification/2026-12-13-blocked-counts/second-run.md)
runs, and the script beside them. Branch: `docs/rehearsals-pairs-1212g`.

## Why this was next

The blocked store's delivery and correction that evening
([report](blocked-delivery-correction-rehearsal-2026-12-12-report.md))
listed a stocktake's count kept at a blocked store as not rehearsed. The
stale count of 2026-12-10
([report](kept-stale-cancel-rehearsal-2026-12-10-report.md)) listed a count
past ten minutes of an ordinary close, not the first. A drawer's count kept
across a block joins both: a block lasts longer than ten minutes. The user
chose this pair first on 2026-12-12, after PR #285, with two more, for one
batch.

The server asks whether the store trades before it asks the count's age
(`cash/service.py`: `_not_trading`, then `COUNT_IS_STALE`). So the close was
expected to be held while SECOND was blocked, then refused as too late once
it traded again, with the words of the same evening (owner decision
2026-10-21, В3): «Підрахунок не записано — він дійшов надто пізно.
Перерахуйте касу ще раз і закрийте.»

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The blocked store's
order-step script of that evening is loaded for its install, people, phones
and the block; the stocktake's screens are the role change's of that
morning, the drawer's the drawer rehearsals'.

1. **Installed at main.** Through the API, Ліна, a manager of SECOND, takes
   two Марсель 48 into SECOND's own warehouse. On her page Зоряна, a seller
   of SECOND alone, makes SECOND's first count, 500. It is moved one
   business day back, so that her next close is an ordinary one, not the
   first.
2. **Kept.** With no network:
   - Ліна begins a stocktake of SECOND's own warehouse («Ще» ›
     «Інвентаризація», «Почати») and counts Марсель 48: one of two;
   - Зоряна closes SECOND's drawer, 500 («Каса» › «Закрити касу», «Так,
     закрити»).

   The owner blocks SECOND, «Перевірка в магазині у ТЦ».
3. **Back on the network.** Each page, then each app opened again.
4. **SECOND trades again** («Перевірку закінчено»), 10½ minutes after
   Зоряна's count. Each app is opened in SECOND; Зоряна closes again if her
   count is refused.

Three runs:
- **the first** (from 23:50) held everything up to Зоряна's app opened
  after the block, Ліна's count recorded once. It opened her app the way
  that waits for «Розділи», and a count refused as too late leaves her on
  the count's own screen, with no menu, as the stale count of 2026-12-10
  found;
- **the second** opened her app as from the bot and held all but one check:
  the script took the refusal for a 409, and a drawer refusal after its
  lookup is `422 VALIDATION_ERROR` with its reason, `COUNT_IS_STALE`, and
  `recorded: false` (`cash/service.py`, `refuse`; ADR-0012, B4). The app
  did what the check meant;
- **the third** (from 00:21) looks for 422.

## What held

| Part | What was done | What held |
|---|---|---|
| First count | Зоряна on her page; moved a business day back | «Перший підрахунок записано», 500; SECOND's next close is an ordinary one. |
| Kept | The stocktake's count and the close with no network, 00:22:27 | «Підрахунок ще не підтверджено» on each page; the server holds no count and one close. |
| Block | The owner, with a reason | SECOND `BLOCKED`. |
| Back on the network | Each page | Each sent once and refused (403): nothing recorded. Each phone keeps its own and says «Магазин заблоковано власником: операції в ньому зупинено.». |
| Opened again | Each app | SECOND's plate: «Магазин заблоковано власником з 13.12.2026», «Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника.», «Спробувати ще раз»; no sections. Each still kept. |
| Trades again, 10½ minutes on | Ліна's app opened in SECOND | Her count sent once by itself: «Підрахунок записано один раз», «Облік 2 → 1»; her phone keeps nothing. |
| | Зоряна's app opened in SECOND | Her close sent 637 s after it was taken: refused, `422`, `COUNT_IS_STALE`; nothing recorded; her phone keeps nothing. Her page, on «Підрахунок каси» with no menu: «Підрахунок не записано — він дійшов надто пізно. Перерахуйте касу ще раз і закрийте.» |
| Counted again | 500 on the same screen, «Закрити касу», «Так, закрити» | «Касу закрито», «закриття 12.12», «Мало бути 500,00 грн», «Збіглося до копійки»: recorded once; SECOND has two closes, one ordinary. |

The pages' consoles logged only their requests with no network, the
refusals (403) while SECOND was blocked and Зоряна's refusal (422).

## Findings

None. What the runs show:
- **A blocked store holds a kept stocktake count as it holds the other
  kinds,** and sends it once when the store trades again: six kinds now.
- **A drawer's close kept across a block is held while the store is
  blocked, and is too late once it trades again,** if the block outlasted
  ten minutes, as any real block does. Nothing of it is recorded; the
  seller is told to count again and close, on a screen with only the
  count, and that count is recorded. A close never goes through on an old
  count, so the drawer is not closed on a sum that no longer describes it
  (G31). The day the close names is the drawer's day, from 06:00: at 00:32
  it closed 12.12.
- **A count past ten minutes of an ordinary close** is refused with the
  same words as a first count's (2026-12-10).

## Not rehearsed

- **A block that outlasts 06:00:** the count is then of another drawer's
  day, and the page says to close as usual in the evening (`cash/errors.ts`);
  not run. Rehearsed later that night, a phone's clock moved past 06:00
  ([report](blocked-drawer-hours-rehearsal-2026-12-13-report.md)).
- **A block shorter than ten minutes:** the close would go through once the
  store trades; not run. Rehearsed later that night, the same report.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

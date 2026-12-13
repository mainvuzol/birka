# A blocked store's debt paid in cash at another store, marked «Картка», found at that store's close and fixed by the owner afterwards — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 8 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-elsewhere-close-explained/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The way changed at another store, rehearsed earlier that night, was changed
before the close by the seller who took the payment
([report](elsewhere-way-fix-rehearsal-2026-12-13-report.md), «Not
rehearsed»: the correction after the close, by a manager or the owner,
explaining a past close's difference). The rules: a card and cash mix-up
found after the close is fixed by a manager or the owner, not the seller,
and explains that close's difference (G43); a correction of a closed day
is dated the day it is made and does not change what the drawer should
hold now (business rules, «A correction of a closed day explains that
day's difference»); a payment's drawer is the store that took it
(`cash/service.py`). The user asked, after PR #286 was merged, for as many
items as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The way changed
elsewhere, of the same night, is loaded for the install, people, phones,
the debt, the block and the first counts.

1. **SECOND's debt; each store's first count.** Through the API, Ліна, a
   manager of SECOND, sells on credit to Олена Винна, 2 600, 600 paid now.
   Зоряна makes SECOND's first count, 500, and Оксана MAIN's, 1 000; both
   moved a business day back.
2. **Paid in cash, marked «Картка».** The owner blocks SECOND. Оксана, a
   seller of MAIN alone, at MAIN's till takes 300 for Олена's debt in cash
   and taps «Картка».
3. **MAIN's close.** Оксана counts 1 300 and writes why: «Внесок прийняли
   готівкою, а позначили картку». Then her own «Змінити спосіб оплати».
4. **The owner's fix, SECOND still blocked.** «Гроші» › «Каса · Магазин на
   Ринку», «Змінити спосіб оплати · Будь-яка операція, будь-який день»,
   today, the payment, «Готівка», «Змінити на «Готівка»».
5. **The close read again,** through the API and in «Закриття · Усі
   закриття й різниці» on the owner's page.
6. **Today's «Звіт про продажі»,** through the API and on the owner's
   page; the owner then lets SECOND trade again.

## What held

| Part | What was done | What held |
|---|---|---|
| Paid, marked «Картка» | Оксана at MAIN's till, SECOND blocked | One payment (201). Олена owes 1 700. |
| MAIN's close | Оксана counts 1 300 | «Мало бути 1 000,00 грн», «Порахували 1 300,00 грн», «Надлишок 300,00 грн», «Картка звірте з чеком терміналу 300,00 грн». The reason asked: «Чому не збігається? (обов’язково)», the other sections held until it is written. Written: «Причину записано. Власник отримає повідомлення.» |
| The seller's own list | Оксана, «Змінити спосіб оплати» after the close | «Після останнього закриття ви ще нічого не провели.»: **the fix is not hers to make.** |
| The owner's fix | SECOND still blocked | The day's operations: «Внесок · 01:58 · Оксана». Its card: «Зараз: Картка», «**Пояснить різницю закриття 12.12**». One correction (`POST /api/v1/cash/corrections 201`): «Спосіб оплати змінено: Картка → Готівка. Пояснює різницю закриття 12.12.». In the database: the payment, `CARD` → `CASH`, 300, at MAIN's drawer, explaining MAIN's close. |
| The close read again | The API; the owner's «Закриття» | Difference 300, **explained 300, unexplained 0**; the explanation a correction by the owner; Оксана's reason kept. The close's card line stays as counted (came in 300, corrected 0). On the page: «12.12 · Оксана, Надлишок 300,00 грн, 01:58 · порахували 1 300,00 · мало бути 1 000,00 · **пояснено +300,00**». |
| «Звіт про продажі» | Today | At «Магазин на Ринку», «Внески за борг» 300,00; «Готівка» 300,00 · 600,00 · 900,00, «Картка» 0,00 everywhere; beneath, «Виправлення способу оплати: картка −300,00 грн, готівка +300,00 грн («Магазин на Ринку»)». SECOND trades again. |

The pages' consoles logged no errors.

## What it shows

- **A payment taken at another store is that store's in its close too:**
  MAIN's count found the 300, and MAIN's close is what the owner's fix
  explained, the debt's store blocked and untouched.
- **G43 holds across stores:** after the close the seller has nothing to
  change; the owner's fix names the close it explains before it is sent,
  and the close then says «пояснено +300,00».

## Not rehearsed

- **The same fixed by a manager of MAIN** rather than the owner: the same
  screen, not run. Run later that night, a transfer marked: her fix
  explained MAIN's close as the owner's did ([report](elsewhere-transfer-manager-rehearsal-2026-12-13-report.md)).
- **What the drawer should hold next:** the next close, after 06:00, was
  not reached; the correction is tied to the closed day's close in the
  database. Run later that night: the next close expected what was
  counted, the fix not counted again ([report](elsewhere-fix-next-day-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

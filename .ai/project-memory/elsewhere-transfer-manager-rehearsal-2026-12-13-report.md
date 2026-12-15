# A blocked store's debt paid in cash at another store's till but marked «Переказ», fixed after the close by that store's manager — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 7 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-elsewhere-transfer-manager/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

Two runs of the same night left an item each. A payment taken at another
store's till by card and fixed at its «Каса»
([report](elsewhere-card-report-rehearsal-2026-12-13-report.md), «Not
rehearsed»: the same by transfer); and a mix-up found as a surplus at that
store's close, fixed by the owner afterwards
([report](elsewhere-close-explained-rehearsal-2026-12-13-report.md), «Not
rehearsed»: by a manager). The rules: a payment's drawer is the store that
took it (`cash/service.py`); a close shows the card's and the transfer's
sums beside the cash (owner, answer 11); a mix-up found after the close is
fixed by a manager or the owner, not the seller, and explains that close's
difference (G43). The user asked, after PR #286 was merged, for as many
items as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The owner's fix after
the close, of the same night, is loaded for the install, people, phones,
the close with a reason and the card of «Змінити спосіб оплати».

1. **Installed at main.** Through the API, Ліна, a manager of SECOND, sells
   on credit to Олена Винна, 2 600, 600 paid now. Зоряна makes SECOND's
   first count, 500, and Оксана MAIN's, 1 000; both moved a business day
   back.
2. **SECOND blocked; the payment.** Оксана, at MAIN's till, takes 300 for
   Олена's debt in cash and taps «Переказ».
3. **MAIN's close.** Оксана counts 1 300 and writes why.
4. **Лариса's fix, SECOND still blocked.** Лариса, a manager of MAIN, at
   «Гроші» › «Каса · Магазин на Ринку», «Змінити спосіб оплати», today:
   the payment, «Готівка».
5. **Read again.** The close, through the API and in «Закриття»; today's
   «Звіт про продажі»; the owner lets SECOND trade again.

## What held

| Part | What was done | What held |
|---|---|---|
| The payment | 300 at MAIN's till, «Переказ» | Recorded once: «Перевірте, що переказ надійшов», «Внесок 300,00 грн прийнято переказом. Залишок боргу 1 700,00 грн.» |
| MAIN's close | 1 300 counted | «Мало бути 1 000,00 грн», «Надлишок 300,00 грн», «Переказ 300,00 грн» beside the drawer, the card 0; the reason written. |
| Лариса's fix | Transfer to cash, SECOND blocked | The card says «Зараз: Переказ» and «Пояснить різницю закриття 12.12»; recorded once (201), at MAIN's drawer, explaining MAIN's close, by her: «Спосіб оплати змінено: Переказ → Готівка. Пояснює різницю закриття 12.12.» |
| The close again | Through the API; «Закриття» | 300 explained by her correction, nothing unexplained; «Надлишок 300,00 грн», «пояснено +300,00». The close's transfer line keeps the 300 it had. |
| Today's report | — | At «Магазин на Ринку» the 300 in «Готівка», «Переказ» 0,00. SECOND traded again. |

The pages' consoles logged no errors.

## What it shows

- **A manager of the store that took the payment fixes it as the owner
  does,** while the debt's store is blocked: the correction is that
  store's, at its drawer, explaining its close (G43).
- **By transfer it goes as by card did:** «Переказ» beside the drawer at
  the close, then the report's «Готівка» after the fix.

## Not rehearsed

- **A manager of the blocked store** fixing it: not run. Run on
  2026-12-15: a manager of that store alone has no way to it — her app
  shows the block, then her «Каса» lists her own store's operations only —
  and sent through the API it is refused as a store not hers, blocked or
  not ([report](elsewhere-blocked-manager-rehearsal-2026-12-15-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

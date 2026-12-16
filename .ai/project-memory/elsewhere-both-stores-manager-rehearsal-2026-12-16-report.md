# A blocked store's debt paid at another store's till, marked «Переказ»: a manager of both stores fixes it at that store — rehearsed 2026-12-16

Baseline: `2e1a876` (main, PR #299).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in the
night of 2026-12-16. All 7 checks held on the first run. The app's code is
main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-16-elsewhere-both-stores-manager/rehearsal.md)
and the script beside it.

## Why this was next

A run of 2026-12-15 had a manager of the blocked store alone set out to fix
a payment another store took for its debt: she had no way to it, blocked or
not ([report](elsewhere-blocked-manager-rehearsal-2026-12-15-report.md),
«Not rehearsed»: a manager of both stores). The rules: a payment's drawer is
the store that took it (`cash/service.py`); a way of paying is corrected by
the owner or a manager at that drawer (B6.2); a mix-up found after the close
is fixed by a manager or the owner and explains that close's difference
(G43); a person of two stores, one blocked, finds the blocked one named so
at the door and the other whole (the rehearsal of 2026-12-12,
[blocked-store-more](blocked-store-more-rehearsal-2026-12-12-report.md)).
So a manager of both should fix it at MAIN, as Лариса, MAIN's manager, did
on 2026-12-13, while the store the debt is owed to stays blocked. The user
picked the next rehearsal pair after PRs #299 and #300 were merged.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The run of 2026-12-15
is loaded for the install, people, phones, the payment elsewhere and the
close with a reason; 2026-12-13's for the change of way on the page.

1. **Installed at main.** Ліна is made a manager of SECOND, then of MAIN
   too (install step 7, twice). Through the API she sells at SECOND on
   credit to Олена Винна, 2 600, 600 paid now. Зоряна makes SECOND's first
   count, 500, and Оксана MAIN's, 1 000; both moved a business day back.
2. **SECOND blocked; the payment.** Оксана, at MAIN's till, takes 300 for
   Олена's debt in cash and taps «Переказ».
3. **MAIN's close.** Оксана counts 1 300 and writes why.
4. **Ліна, SECOND still blocked.** Her app opened: the door; into MAIN;
   «Гроші» › «Каса · Магазин на Ринку» › «Змінити спосіб оплати»; the 300;
   «Готівка», «Змінити на «Готівка»».
5. **Read again.** MAIN's close through the API, the payment's way, the
   debt and SECOND's state.

## What held

| Part | What was done | What held |
|---|---|---|
| The payment | 300 at MAIN's till, «Переказ», SECOND blocked | Recorded once; Олена owes 1 700. |
| MAIN's close | 1 300 counted | «Надлишок 300,00 грн», «Переказ 300,00 грн» beside the drawer; the reason written. |
| Ліна's door | Her app opened | «Де ви сьогодні? … Магазин на Ринку MAIN · Магазин у ТЦ SECOND Заблоковано власником з 16.12.2026». |
| Her «Гроші», in MAIN | Opened | «Звіт про продажі», «Закриття · Магазин на Ринку», «Каса · Магазин на Ринку»: the drawer of the store she is in. |
| Her «Змінити спосіб оплати» | «Каса · Магазин на Ринку» | The 300 listed («Внесок … Марсель чорний … Оксана 300,00 грн … Переказ»); its card: «Зараз: Переказ», «Пояснить різницю закриття 15.12». |
| The change | «Готівка», «Змінити на «Готівка»» | «Спосіб оплати змінено: Переказ → Готівка. Пояснює різницю закриття 15.12.» Recorded once (201): a payment, transfer to cash, 300, at MAIN's drawer, explaining MAIN's close, by Ліна. |
| Read again | — | MAIN's close: 300 explained by Ліна's correction, nothing unexplained; the payment now cash; Олена still owes 1 700; SECOND still blocked. |

The pages' consoles logged no errors.

## What it shows

- **The fix follows the drawer, whoever makes it.** A manager of both
  stores makes it at MAIN, where the money was taken, exactly as MAIN's own
  manager did on 2026-12-13; being a manager of the blocked store too
  neither stops nor widens it.
- **The block holds the debt's store, not the drawer that took its
  payment.** SECOND stays blocked throughout, and its debt is untouched:
  the correction changes the way, never what is owed.

## Not rehearsed

- **SECOND's own door, tapped while blocked,** by a person of both stores:
  2026-12-12's Марко showed it; not run again here.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

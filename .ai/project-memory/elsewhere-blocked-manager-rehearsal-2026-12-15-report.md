# A blocked store's debt paid at another store's till, marked «Переказ»: the blocked store's own manager cannot fix it — rehearsed 2026-12-15

Baseline: `25a1291` (main, PR #298).
Status: rehearsed on a laptop, in Docker, on real pages of the app, on the
evening of 2026-12-15. All 8 checks of the second run held. The first run
stopped short on the script's own miss and is kept beside the evidence
(below). The app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-15-elsewhere-blocked-manager/rehearsal.md)
and the script beside it;
[first run](../../output/verification/2026-12-15-elsewhere-blocked-manager/first-run.md).

## Why this was next

A run of 2026-12-13 had a payment taken in cash at MAIN's till for a debt
of SECOND, blocked, marked «Переказ», and fixed after MAIN's close by
MAIN's manager ([report](elsewhere-transfer-manager-rehearsal-2026-12-13-report.md),
«Not rehearsed»: a manager of the blocked store fixing it). The rules: a
payment's drawer is the store that took it (`cash/service.py`); a way of
paying is corrected by the owner or a manager at that drawer, or by a
seller their own operation (B6.2); a mix-up found after the close is fixed
by a manager or the owner and explains that close's difference (G43); a
blocked store's own people see «Магазин заблоковано власником…» and nothing
else ([report](blocked-store-people-rehearsal-2026-12-12-report.md)). So
a manager of the debt's store alone should have no way to it, blocked or
not. The user picked the next rehearsal pair after PRs #297 and #298 were
merged.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The run of
2026-12-13 is loaded for the install, people, phones, the payment
elsewhere and the close with a reason.

1. **Installed at main.** Through the API, Ліна, a manager of SECOND alone,
   sells on credit to Олена Винна, 2 600, 600 paid now. Зоряна makes
   SECOND's first count, 500, and Оксана MAIN's, 1 000; both moved a
   business day back.
2. **SECOND blocked; the payment.** Оксана, at MAIN's till, takes 300 for
   Олена's debt in cash and taps «Переказ».
3. **MAIN's close.** Оксана counts 1 300 and writes why.
4. **Ліна, SECOND still blocked.** Her app opened again; the change to cash
   sent through the API as her phone would send it.
5. **Ліна, SECOND trading again.** «Гроші»; «Каса · Магазин у ТЦ» ›
   «Змінити спосіб оплати»; the change sent again. MAIN's close, the
   payment's way and the debt read again.

## What held

| Part | What was done | What held |
|---|---|---|
| The payment | 300 at MAIN's till, «Переказ», SECOND blocked | Recorded once; Олена owes 1 700. |
| MAIN's close | 1 300 counted | «Надлишок 300,00 грн», «Переказ 300,00 грн» beside the drawer; the reason written. |
| Ліна's app, SECOND blocked | Opened again | «Магазин у ТЦ · Ліна Магазин заблоковано власником з 15.12.2026 … Зверніться до власника. Спробувати ще раз»; no sections. |
| The change, SECOND blocked | Sent as Ліна | Refused, 403 «FORBIDDEN_STORE» («You do not have access to this store»): MAIN is not her store. Nothing recorded. |
| Ліна's «Гроші», SECOND trading | Opened | «Звіт про продажі», «Закриття · Магазин у ТЦ», «Каса · Магазин у ТЦ»: SECOND's drawer alone. |
| Her «Змінити спосіб оплати» | «Каса · Магазин у ТЦ» | Today's one operation, her own sale's 600 («Продаж · … · Ліна 600,00 грн … Готівка»); not the 300, which is MAIN's. |
| The change, SECOND trading | Sent as Ліна again | Refused the same, 403 «FORBIDDEN_STORE»; nothing recorded. |
| Read again | — | MAIN's close: 300 unexplained, nothing explained; the payment still «Переказ»; Олена owes 1 700. |

The pages' consoles logged no errors.

## What it shows

- **The fix is the drawer's, not the debt's.** A manager of the debt's
  store alone has no way to a payment another store took: her app shows the
  block while it lasts, and afterwards her «Каса» lists her own store's
  operations only. Sent through the API, it is refused as a store not hers,
  blocked or not.
- **So the surplus waits for that store's manager or the owner,** as the
  run of 2026-12-13 had Лариса fix it; until then MAIN's close keeps its
  300 unexplained.

## The run before

The first run's checks held but one, which the script got wrong: it
expected the refusal «PERMISSION_DENIED», and the app answers a store
outside the person's with «FORBIDDEN_STORE» before any right is looked at
(`authz/scope.py`). The script now expects that code, twice.

## Not rehearsed

- **A manager of both stores:** she would have MAIN's «Каса» and fix it
  there, as Лариса did; not run. Run on 2026-12-16: she did, SECOND still
  blocked, and MAIN's close was explained
  ([report](elsewhere-both-stores-manager-rehearsal-2026-12-16-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

# A blocked store's debt paid by card at another store, its way changed there while the store is blocked: where the corrected money lands — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 7 checks of the second run held. The first run
held 6 of 7; the one that did not was the script's own expectation of a
close's words, not the app (below). The app's code is main's, unchanged;
nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-elsewhere-way-fix/rehearsal.md),
[the first run](../../output/verification/2026-12-13-elsewhere-way-fix/first-run.md)
and the script beside them. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

A blocked store's debt paid by card at another store's till was rehearsed
that night, and «Змінити спосіб оплати» on such a payment was not
([report](elsewhere-card-report-rehearsal-2026-12-13-report.md), «Not
rehearsed»). The rules: a correction of the way counts on the day it is
made, at the drawer of the money it corrects (owner decisions 2026-10-04;
ADR-0012); for a debt's payment that is the store that took it
(`cash/service.py`: `taken_at_store_id`, else the debt's store); a seller
may change the way of their own operations of the drawer's open period
(«Ваші операції до закриття», G16), and that list holds the payments taken
at their drawer toward any debt (`cash/read.py`). The user asked, after PR
#286 was merged, for as many items as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The card paid
elsewhere, of the same night, is loaded for the install, people, phones,
the block, the first counts and the closes.

1. **SECOND's debt; each store's first count.** Through the API, Ліна, a
   manager of SECOND, sells on credit to Олена Винна, 2 600, 600 paid now.
   On their pages Зоряна makes SECOND's first count, 500, and Оксана MAIN's,
   1 000; both moved a business day back.
2. **Paid by card elsewhere.** The owner blocks SECOND. Оксана, a seller of
   MAIN alone, at MAIN's till takes 300 for Олена's debt by «Картка», as
   that night's run did.
3. **The way changed, SECOND still blocked.** Оксана, MAIN's «Каса»:
   «Змінити спосіб оплати · Ваші операції до закриття», her payment,
   «Готівка», «Змінити на «Готівка»». Then the owner lets SECOND trade
   again.
4. **The closes.** Оксана closes MAIN's drawer, counting 1 300; Зоряна
   closes SECOND's, counting 500.
5. **Today's «Звіт про продажі»,** through the API and on the owner's page.

## What held

| Part | What was done | What held |
|---|---|---|
| Paid by card elsewhere | Оксана at MAIN's till, SECOND blocked | One payment (201). Олена owes 1 700. |
| The way changed | Оксана at MAIN's «Каса», SECOND still blocked | Her list, «Ваші операції після останнього закриття», holds the payment: «Внесок · Марсель чорний чорний × 1». Its card: «Внесок · 01:52, 300,00 грн, Зараз: Картка». One correction (`POST /api/v1/cash/corrections 201`): «Спосіб оплати змінено: Картка → Готівка.». In the database: the payment, `CARD` → `CASH`, 300, at MAIN's drawer. |
| MAIN's close | Оксана counts 1 300 | «Мало бути 1 300,00 грн», «Збіглося до копійки», «Картка оплати 300,00 грн · повернення 0,00 грн · виправлено −300,00 грн · звірте з чеком терміналу 0,00 грн»: the 300 in its cash. |
| SECOND's close | Зоряна counts 500 | «Мало бути 500,00 грн», «Збіглося до копійки»: nothing of the payment or its correction. |
| «Звіт про продажі» | The API; the owner's page, today | «Внески за борг» 300,00 at «Магазин на Ринку», 600,00 at «Магазин у ТЦ» (paid at its sale). «Готівка» 300,00 · 600,00 · 900,00; «Картка» 0,00 everywhere; beneath, «Виправлення способу оплати: картка −300,00 грн, готівка +300,00 грн («Магазин на Ринку»)». |

The pages' consoles logged no errors.

**The first run's one miss was the script's.** It expected MAIN's close to
say «Картка звірте з чеком терміналу 0,00 грн», as a close with no
correction does. With the card corrected, the close says the card's line
in full, its payments, returns and correction before what to check against
the terminal. The figures were as expected. The check was corrected and
run again.

## Findings

None. What the run shows:
- **A payment taken at another store is that store's to correct,** at its
  own «Каса», by the seller who took it, even while the debt's store is
  blocked: the correction is the money's, not the debt's.
- **The corrected money lands where the money is:** in the close and the
  «Звіт» of the store that took it; the debt's store sees none of it.

## Not rehearsed

- **The same corrected by a manager or the owner**, any operation, any day
  («Будь-яка операція, будь-який день»): not run. The owner's, after the
  close, later that night
  ([report](elsewhere-close-explained-rehearsal-2026-12-13-report.md)).
- **The correction after MAIN's close**, explaining a past close's
  difference: not run here. Run later that night: it explains MAIN's
  close, «пояснено +300,00» (the same report).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

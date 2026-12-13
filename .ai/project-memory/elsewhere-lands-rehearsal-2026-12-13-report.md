# Where a blocked store's debt paid at another store's till lands: that store's drawer, and the debt's history — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 8 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-elsewhere-lands/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

Earlier that night Оксана took a blocked store's debt at MAIN's till
([report](blocked-elsewhere-rehearsal-2026-12-13-report.md)). That run left
two items unrun:
- MAIN's close counting the 300, and SECOND's not;
- the blocked store's own list of the debt after it trades again, with the
  payment taken by MAIN.

No rehearsal had read either. The user asked, after PR #286 was merged, for
as many items as the night allows, one by one.

The drawer counts a payment where it was taken
(`coalesce(taken_at_store_id, credit.store_id)`, `cash/service.py` and
`cash/read.py`). A debt's history names the store that took it, «прийняв
магазин «…»» (`credits/Debt.tsx`, `entryMeta`). The debt stays the selling
store's (owner decisions, 2026-10-01).

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The buyer paying
elsewhere of the same night is loaded for its install, people, phones, the
block, the first count and the till's «Внесок» elsewhere.

1. **Installed at main, used through the API.** Ліна, a manager of SECOND,
   sells on credit to Олена Винна: 2 600, 600 paid now, 2 000 owed. On their
   pages Зоряна makes SECOND's first count, 500, and Оксана MAIN's, 1 000.
   Both are moved a business day back (the counts pair's staging), so that
   the next closes are ordinary ones.
2. **Paid elsewhere.** The owner blocks SECOND. Оксана, a seller of MAIN
   alone, takes 300 in cash for Олена's debt at MAIN's till, as before. The
   owner lets SECOND trade again.
3. **MAIN's close.** Оксана counts 1 300: the 1 000 and the 300.
4. **SECOND's close.** Зоряна counts 500.
5. **SECOND's «Покупці».** Ліна, «Ще» › «Покупці», Олена's card.

## What held

| Part | What was done | What held |
|---|---|---|
| Debt | Ліна, through the API | Олена owes SECOND 2 000. |
| First counts | Зоряна and Оксана on their pages | SECOND 500, MAIN 1 000; a business day back. |
| Paid elsewhere | SECOND blocked; Оксана at MAIN's till | One payment (201); the database has it on SECOND's debt, taken by MAIN. Олена owes 1 700. SECOND trades again. |
| MAIN's «Каса» before the close | Оксана | «Каса відкрита · останнє закриття 12.12, 01:21 · Оксана», «Скільки мало бути — покажемо після підрахунку». |
| MAIN's close | Оксана counts 1 300 | «Касу закрито · закриття 12.12», «Мало бути 1 300,00 грн», «Порахували 1 300,00 грн», «Збіглося до копійки»; the close: 1 300 of 1 300, no difference. |
| SECOND's close | Зоряна counts 500 | «Мало бути 500,00 грн», «Порахували 500,00 грн», «Збіглося до копійки»; 500 of 500. |
| SECOND's «Покупці» | Ліна | «Магазину «Магазин у ТЦ» винні 1 700,00 грн · 1 покупець · 1 борг»; Олена's row, «останній внесок 13.12». |
| Олена's card | Ліна | «Сплачено 900,00 грн з 2 600,00 грн». Under «Історія»: «Внесок · готівка · 01:21 · Оксана · прийняв магазин «Магазин на Ринку» · 300,00 грн», then Ліна's 600 at the sale, then the debt, «Частинами», 2 600. |

The pages' consoles logged no errors.

## Findings

None. What the run shows:
- **The money goes into the drawer of the store that took it:** MAIN's
  close expects the 300, SECOND's does not.
- **The debt stays SECOND's,** read in SECOND's «Покупці» with the payment
  named as taken by «Магазин на Ринку», by Оксана, who has no role in
  SECOND.

## Not rehearsed

- **«Гроші»'s other reads** of either store, past «Каса» and «Покупці»:
  not opened. «Звіт про продажі» was read later that night: its figures
  hold a debt's payments as «Внески за борг», by the store that took them;
  its list «Продажі й повернення» holds sales and returns only
  ([report](elsewhere-card-report-rehearsal-2026-12-13-report.md)).
- **The same paid by card or transfer** at the other store: the drawer
  counts only cash; not run. By card, rehearsed later that night, the same
  report; by transfer, not run. By transfer, later that night: «Переказ»
  beside the drawer at the close
  ([report](elsewhere-transfer-manager-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

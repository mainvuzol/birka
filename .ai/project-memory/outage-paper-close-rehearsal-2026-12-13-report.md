# A sale of an outage typed from paper after the drawer's close: its mark, its money, and the pair on two closes — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, with a
real outage (the API stopped), past midnight on 2026-12-13. All 6 checks
held on the second run. The first went through every part, and the pair
held there too, but two checks failed on the script (kept beside it). The
app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-outage-paper-close/rehearsal.md),
its [first run](../../output/verification/2026-12-13-outage-paper-close/first-run.md),
and the script beside them. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The server runbook says to «Expect the pair» if a close came between: a
cash sale of the outage typed after that day's close shows +X on that close
and −X on the next, each with its reason «Продаж під час збою». No rehearsal
had seen it: the e2e journey shows the close's quick reasons against a stub
(`outage.spec.ts`). The 2026-12-03 install also left the paper sale's day
and money unread ([report](install-restore-rehearsal-2026-12-03-report.md),
«Not rehearsed»). The user asked, after PR #286 was merged, for as many
items as the night allows, one by one.

The money was in the drawer at the first close but not yet in the app.
Typed after it, the sale belongs to the next period (`drawer_period`, the
last close's number and one), where the drawer no longer holds that money
apart. Under «Чому не збігається?» one tap fills the reason (G8).

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The blocked store's two
counts of the same night are loaded for the install, people, phones, the
first count and the staging of a business day.

1. **Installed at main.** Оксана, a seller of MAIN, makes MAIN's first
   count, 1 000, on her page. It is moved a business day back, so that the
   next close is an ordinary one.
2. **The outage.** `docker compose stop api`. Her app opened as from the
   bot. On paper: Лоран бежевий M, 2 300, cash. `docker compose start api`,
   then the readiness check.
3. **The close before the paper.** Оксана closes the drawer, counting
   3 300: the 1 000 and the 2 300. «Продаж під час збою», «Записати
   причину».
4. **The paper typed.** At the till: «Продати», «Вношу продаж з паперу»,
   «Сервер не відповідав» in «З паперу», the paper's time, the size, 2 300,
   «З паперу · Готівка».
5. **The next evening.** The closes are moved a business day back again.
   Оксана counts 3 300 again, the drawer as she left it, and taps the same
   reason.

**Staged:** the business days (step 1 and 5), as in the drawer pairs
before. The outage is real.

The first run (from 01:24) went through every part. The pair held there as
here. Two checks failed on the script:
- with the API stopped, her page left open drew the till from what it had
  read and asked the server nothing, so it said nothing of the outage
  within the 30 s the check waited; the second run opens the app as from the
  bot while the API is stopped;
- the reminder on the count's screen was read before that screen was drawn;
  the second run waits for the count's field.

The second run (from 01:27) has both fixed.

## What held

| Part | What was done | What held |
|---|---|---|
| First count | Оксана on her page | «Перший підрахунок записано», 1 000; a business day back. |
| The outage | The API stopped; her app opened | «Сервер не відповідає. Продавайте на папері: модель, розмір, ціна, як оплачено, час. Коли сервер відповість — внесіть продажі до закриття каси.», «Спробувати ще раз». Ready again within a minute of the start. |
| The count's screen | «Закрити касу» | «Спершу внесіть усе з паперу й перевірте, чи нічого не чекає на інших телефонах.» above the field. |
| The close before the paper | She counts 3 300 | «Мало бути 1 000,00 грн», «Порахували 3 300,00 грн», «Надлишок 2 300,00 грн». Under «Чому не збігається? (обов’язково)» three quick reasons: «Продаж під час збою», «Повернення чи внесок під час збою», «Продажі з паперу перших днів». One tap fills the field with «Продаж під час збою»; «Записати причину»: «Причина: «Продаж під час збою» · Оксана». The close: 3 300 of 1 000, +2 300. |
| The paper typed | The till, «З паперу · Готівка» | One sale (201). Its receipt: «Продаж записано», «Продано під час збою · за папером 13.12, 01:27», 2 300,00 грн. In the database: marked as of an outage (not the first days'), cash, typed at 01:27 with the paper's time beside it, and in period 3, the one after the close. |
| The next evening | She counts 3 300 again | «Мало бути 5 600,00 грн», «Порахували 3 300,00 грн», «Нестача 2 300,00 грн». The same tap, recorded. The closes: +2 300, then −2 300, each «Продаж під час збою». |

Her page's console logged one 502, from the app opened while the API was
stopped.

## Findings

None. What the run shows:
- **The pair is as the runbook says:** a cash sale of the outage typed
  after the close shows +X on that close and −X on the next. Each reason
  is one tap.
- **The paper sale's money is in the drawer from the moment it is typed:**
  in the period after the close, not the one its paper's time falls in.
- **The count's screen says to type the paper first,** always; the pair is
  what follows when that is not done.

## Not rehearsed

- **By card or transfer:** run later that night; the cash is left alone,
  and the pair is by eye against the terminal's slip
  ([report](outage-paper-card-close-rehearsal-2026-12-13-report.md)).

- **A paper sale of an earlier day** («Це було вчора»), and that a past
  day's «Звіт» does not change: at 01:27 the paper's time and the typing
  fell on the same business day. Rehearsed later that night
  ([report](outage-earlier-day-rehearsal-2026-12-13-report.md)).
- **The sales list and «Звіт»** with the mark: only the receipt was read.
  Read later that night, the same report.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

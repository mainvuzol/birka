# An expense and a day's close, each kept after a close the night does not hold, rehearsed across going back whole — 2026-12-12

Baseline: `1f6ef6f` (main, PR #281).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in the
afternoon of 2026-12-12. All 14 checks of the fifth run held. The four runs
before it stopped on the script, or on one check the script expected wrongly
(below). The app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-kept-expense-close/rehearsal.md),
with the [first](../../output/verification/2026-12-12-kept-expense-close/first-run.md),
[second](../../output/verification/2026-12-12-kept-expense-close/second-run.md),
[third](../../output/verification/2026-12-12-kept-expense-close/third-run.md)
and [fourth](../../output/verification/2026-12-12-kept-expense-close/fourth-run.md)
runs and the script beside it. Branch: `docs/rehearsals-pairs-1212c`.

## Why this was next

The morning's run ([report](kept-correction-expense-rehearsal-2026-12-12-report.md))
kept an expense typed after a close the night holds, and it was recorded
once. It listed as not rehearsed an expense typed after a close the night
does not hold, and an ordinary day's close kept across going back. Read from
the code before the run, the expense is refused before its command is looked
up (`_closes_of`, 404 «Unknown close»), so the refusal does not say nothing
was recorded. The user chose this pair first on 2026-12-12, after PR #281,
with three more.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The morning's
correction-and-expense script is loaded for its install, phones, night,
going back and expense.

1. **Installed at main, used through the API.** Оксана makes MAIN's first
   count, 300, on her page. The night is taken and collected.
2. **After the night.** Віра, a seller of MAIN, closes the drawer, 300. Then,
   with no network:
   - Ніна takes 150 out for «Витрати», «Пакети»: kept;
   - Оксана counts the drawer, 300, and presses «Так, закрити»: kept.

   Both screens showed Віра's close as the newest.
3. **Going back whole** to the night, by the server runbook's block as
   printed (13.6 s). Віра's close is lost with the day.
4. **Each page back on the network.**

Only one thing was staged, and the log prints it. Each close was moved one
business day back right after it was made (`business_day` and `closed_at`),
so the next close could be made the same day. The 2026-12-10 drawer scripts
did the same.

## What held

| Part | What was done | What held |
|---|---|---|
| Before the night | Оксана's first count | The night holds it, and no movement of the drawer. |
| After the night | Віра's close; then Ніна's expense and Оксана's close, each with no network | Two closes on the server. «Видачу ще не підтверджено» and «Підрахунок ще не підтверджено» on the pages; the server holds neither. |
| Going back | The block as printed | The night's state: the first count alone. |
| E, the expense | Ніна's page back on the network | Sent once, refused: 404, the close it names unknown; nothing recorded. Her phone keeps it, as owner pack № 93's (а) says now: «Видачу ще не підтверджено: сервер не зміг відповісти. Перевірте результат ще раз…». Each press of «Перевірити видачу» asks again and is refused; from the third check, «Зверніться до менеджера: нехай перевірить, чи записано.». While it waits, «Продаж» and «Замовлення» of MAIN are unavailable on her phone; «Каса» and «Ще» are not. |
| C, the close | Оксана's page back on the network | Sent once, refused (422 `CLOSED_BY_ANOTHER`, `recorded: false`); nothing recorded. Her phone lets it go: «Касу вже закрито о 13:20 · Оксана. Ваш підрахунок не записано.» |
| C, after | Оксана counts again and closes | «Касу закрито», 300 expected and counted: recorded once, after the night's first count. |

The pages logged their requests while they had no network, and the
refusals; nothing else.

## The runs before

- **The first** gave the second close to Лариса, a manager. A manager's
  section bar has «Гроші», not «Каса». Віра, a seller, makes it now.
- **The second** had Оксана's page stay on «Каса» from her first count,
  before the night. A page does not read the drawer again by itself, so it
  offered no «Закрити касу». She now opens the app again first, as she would
  the next day.
- **The third** held case E's three checks. Then it tapped «Продаж» on
  Ніна's page while the expense waits, and found that tab disabled. The tabs
  are now read, not tapped.
- **The fourth** held every check of the app but one, which was the script's
  own expectation: that every section but «Каса» would be unavailable. «Ще»
  is not. The check now says what was seen.

## Findings

1. **An expense typed after a close that going back loses waits on its
   phone, as owner pack № 93's (а) has it now, and holds the till.** The
   server refuses it before it looks the command up, so nothing tells the
   phone it was not recorded. This kind joins the order step and the others
   that № 93 lists as waiting. «Продаж» and «Замовлення» of that store stay
   unavailable on that phone until it is let go, and with (а) nothing lets
   it go. Its words say the server could not answer, though it answered 404,
   as № 93 already describes. № 93's text and its developer row now name
   this kind. The answer is still the owner's; nothing was changed.
2. **A day's close kept after a close that going back loses is let go, but
   its words name the night's close by its time alone.** The alert «Касу вже
   закрито о 13:20 · Оксана. Ваш підрахунок не записано.» stands under
   «Каса відкрита · останнє закриття 11.12, 13:20 · Оксана». The 13:20 is
   the night's close, the day before, and the drawer is still open: she
   counted again and closed. Written down for the owner's reading with
   № 93, not asked as a new question.

## Not rehearsed

- **Another kind of the drawer kept the same way:** change put in
  («Розмін») takes the expense's path; not run. Rehearsed that evening: it
  waits, as the expense does
  ([report](kept-change-past-close-rehearsal-2026-12-12-report.md)).
- **A manager's expense** of a past close (`for_close_id`) kept across going
  back. Rehearsed that evening on a close the night holds: recorded once
  against it ([report](kept-change-past-close-rehearsal-2026-12-12-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

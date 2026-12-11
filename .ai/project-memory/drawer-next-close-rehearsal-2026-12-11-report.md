# The next business day's close after a close, and a difference under 1 грн — rehearsed 2026-12-10 to 2026-12-11

Baseline: `2e5978d` (main, PR #276).
Status: rehearsed on a laptop, in Docker, on real pages of the app, from
the evening of 2026-12-10 to the morning of 2026-12-11, across a real
06:00 Kyiv. All 14 checks held. The app's code is main's, unchanged;
nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-10-drawer-next-close/rehearsal.md),
with its script and the stand-in Telegram's calls beside it. Branch:
`docs/rehearsals-pairs-1210`.

## Why this was next

The drawer runs of 2026-12-09 and 2026-12-10
([report](drawer-gaps-rehearsal-2026-12-09-report.md),
[report](drawer-kept-across-six-rehearsal-2026-12-10-report.md)) listed
as not rehearsed:
- **the close of the next business day**, holding the trade sold after
  the day's close: it takes another night;
- **a difference under 1 грн**, recorded, with no reason and no message
  (owner decisions 2026-10-04; ADR-0012, G41; `SMALL_DIFFERENCE`).

The user chose this pair on 2026-12-10 with three more.

## How

The server runbook as printed, on one server at main: compose project
`birka-edge-check`, Caddy on this Mac's loopback, the phones' server on
58991. Telegram is a stand-in on the compose network, reached over TLS as
Telegram is, recording each call. The 2026-12-07 drawer script is loaded
unchanged for its stand, people, goods and screens.

The phones are pages of the app in a headless Chromium, a Pixel 7's
screen in Kyiv's time, each with its own storage. Тетяна is a seller of
`SECOND` (Магазин у ТЦ), selling from its child warehouse; the owner reads
«Закриття».

1. **The evening of 10.12, 20:29.** Тетяна's first count, 500, moved to
   09.12 in the database so 10.12 can have a close. She sells Марсель 48,
   2 100 cash, closes the drawer, and sells Марсель 50, 2 200 cash, after
   the close. The stand is stopped for the night, its database kept.
2. **The morning of 11.12, 07:00.** The stand is started again. Тетяна opens
   «Каса» and closes the drawer, 4 799,50 counted.
3. **17 minutes on**, the stand-in's calls are read, and the owner opens
   «Закриття».

## What held

| Part | What was done | What held |
|---|---|---|
| 10.12, the close | Тетяна counts 2 600. | The close of 10.12: «Збіглося», 2 600 as expected (500 + 2 100). |
| 10.12, after the close | Тетяна sells Марсель 50, 2 200 cash. | The sale is recorded. The drawer reads closed today, by tonight's close; the 2 200 waits for the next one. |
| 11.12, before the count | Her phone reads the drawer. | Last closed 10.12, not closed today, no day unclosed. |
| 11.12, the close | She types 4 799,50 and closes. | Her page: «Касу закрито», «закриття 11.12», «Мало бути 4 800,00 грн», «Порахували 4 799,50 грн», «Нестача 0,50 грн». Through the API: business day 11.12, its period from tonight's close, its float tonight's 2 600, cash in 2 200, 4 800 expected, no day unclosed. |
| Under 1 грн | The same close. | The difference, −0,50, is recorded; no reason is asked, neither on her page («Чому не збігається» is not shown) nor by the API (`reason_required: false`). |
| The bot | The stand-in's calls, 17 minutes on. | Nobody was told of the close. |
| The owner | «Гроші» › «Закриття · Магазин у ТЦ». | «11.12 · Тетяна Нестача 0,50 грн 07:00», «10.12 · Тетяна Збіглося 20:29», «09.12 · Тетяна Перший підрахунок»; no «не закрито». |

The bot's one message in the run is the watcher's own «⚠️ Резервне
копіювання ще не налаштоване…», at 07:00:09, to the owner: this stand
sets up no backups, as in the runs before. Neither page logged an error.

## Findings

None. What the run shows:
- **A sale after the day's close goes into the next day's close**, which
  starts from that close and its count. Nothing is lost between them, and
  the next morning is not taken for an unclosed day.
- **A difference under 1 грн is recorded and nothing more:** the
  seller's page names it, the owner's «Закриття» shows it, and nobody is
  asked or told.

## Not rehearsed

- **A difference of exactly 1 грн**, the first one that asks a reason
  and is reported; under it, the code's `>=` and the tests decide.
  Rehearsed on 2026-12-11
  ([report](drawer-one-grn-rehearsal-2026-12-11-report.md)).
- **A surplus under 1 грн:** a shortage was run; the code takes the
  difference's absolute value. Rehearsed on 2026-12-11, the same report.
- **Telegram itself and its MainButton:** the stand-in, and pages opened
  without a Telegram version, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

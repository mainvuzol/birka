# The drawer on both sides of 1 грн: exactly 1,00 short, and 0,40 over — rehearsed 2026-12-11

Baseline: `6ed6347` (main, PR #277).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in one
run on the evening of 2026-12-11. All 9 checks held. The app's code is
main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-11-drawer-one-grn/rehearsal.md),
with its script and the stand-in Telegram's calls beside it. Branch:
`docs/rehearsals-pairs-1211`.

## Why this was next

The drawer run of 10-11 December
([report](drawer-next-close-rehearsal-2026-12-11-report.md)) recorded a
shortage of 0,50 with no reason and no message (G41). It listed as not
rehearsed the line itself, a difference of exactly 1 грн, the first that
asks a reason and is reported (`SMALL_DIFFERENCE = 1.00`, compared with
`>=`), and a surplus under 1 грн. The user chose this pair on 2026-12-11
with three more.

## How

The server runbook as printed, on one server at main: compose project
`birka-edge-check`, Caddy on this Mac's loopback, the phones' server on
58991. Telegram is a stand-in on the compose network, reached over TLS as
Telegram is, recording each call. The 2026-12-09 drawer script is loaded
unchanged for its stand, people, goods and screens.

The phones are pages of the app in a headless Chromium, a Pixel 7's
screen in Kyiv's time, each with its own storage. Оксана is a seller of
`MAIN` (Магазин на Ринку); Тетяна, of `SECOND` (Магазин у ТЦ).

1. **The first counts**, 300 at `MAIN` and 500 at `SECOND`, then moved
   one business day back in the database so today can have a close, as
   in the drawer runs before: the one thing staged.
2. **The day's trade:** Оксана sells Марсель 52 at `MAIN`, 2 300 cash;
   Тетяна sells Марсель 48 at `SECOND`, 2 100 cash. Each drawer should
   hold 2 600.
3. **Case B:** Тетяна closes `SECOND`'s drawer, 2 600,40 counted.
4. **Case A:** Оксана closes `MAIN`'s, 2 599 counted, and writes why.
5. **17 minutes** after Тетяна's close, the stand-in's calls are read.

## What held

| Part | What was done | What held |
|---|---|---|
| B, 0,40 over | Тетяна counts 2 600,40 and closes. | Her page: «Касу закрито», «Мало бути 2 600,00 грн», «Порахували 2 600,40 грн», «Надлишок 0,40 грн», «Готово». No reason is asked, on the page or by the API (`reason_required: false`). |
| A, exactly 1,00 short | Оксана counts 2 599 and closes. | Her page: «Нестача 1,00 грн», then «Чому не збігається? (обов’язково)» and «Поки причину не записано, інші розділи недоступні.» The API: `reason_required: true`. |
| A, the reason | She writes «Дала зайву решту», «Записати причину». | «Причину записано». The bot tells the owner, silently, 0,7 minutes after the close: «Каса «Магазин на Ринку», 11.12: нестача 1,00 грн. Підрахунок: Оксана, 19:58 — 2599,00 грн; мало бути 2600,00 грн. Причина: «Дала зайву решту».» |
| B, the bot | Her phone off the network; the calls read 17 minutes after her close. | Nobody was told of the 0,40 over. |

The bot's other message in the run is the watcher's own «⚠️ Резервне
копіювання ще не налаштоване…», to the owner: this stand sets up no
backups, as in the runs before. Neither page logged an error.

## Findings

None. What the run shows:
- **The line is where the owner put it:** a difference of exactly 1,00
  asks a reason on the page, keeps the other sections closed until it is
  written, and is reported to the owner with it.
- **Under it, a surplus goes as a shortage does:** recorded, named on the
  seller's page, nobody asked or told.

## Not rehearsed

- **Exactly 1,00 with no reason written:** the bot's 15-minute message
  «Причину не вказано.» was rehearsed on 2026-12-09 for 50 over
  ([report](drawer-gaps-rehearsal-2026-12-09-report.md)).
- **Telegram itself and its MainButton:** the stand-in, and pages opened
  without a Telegram version, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

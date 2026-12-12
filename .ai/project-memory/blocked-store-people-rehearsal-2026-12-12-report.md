# A blocked store's own people on their phones, and a payment cancelled on a phone — rehearsed 2026-12-12

Baseline: `1f6ef6f` (main, PR #281).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in the
afternoon of 2026-12-12. All 8 checks of the second run held. The first run
held its first six, then stopped on the script (below). The app's code is
main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-blocked-store-people/rehearsal.md),
with [the first run](../../output/verification/2026-12-12-blocked-store-people/first-run.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1212c`.

## Why this was next

The morning's blocked-store run ([report](blocked-store-rehearsal-2026-12-12-report.md))
listed two things as not rehearsed:
- what SECOND's own people's phones show while it is blocked;
- the «Скасувати» that Лариса's card offers on Ліна's payment, pressed on
  the phone (it was cancelled through the API).

The server runbook says a blocked store holds a phone's kept operation
there until the store trades again («A store blocked, or a warehouse closed,
while a phone keeps an operation there»; owner, 2026-10-08). An archived
store was rehearsed that way on phones on 2026-12-05; a blocked one had
not been. The user chose this pair third on 2026-12-12, after PR #281.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The morning's
blocked-store script is loaded for its install, people, the invoice's plate
and its calls.

1. **Installed at main, used through the API.** Ліна, a manager of SECOND,
   takes two Марсель 52 «Позичено» from «Сусідня крамниця» into SECOND's own
   warehouse, and two Марсель 50 of the shop's own. Тетяна sells both 52.
   Ліна marks them sold, which makes an invoice of 4 000, and pays 1 000 of
   it at SECOND.
2. **Case B.** Тетяна, a seller of SECOND alone, sells a Марсель 50 at her
   till with no network: kept. The owner blocks SECOND
   (`POST /api/v1/stores/{id}/state`, with a reason, as «Магазини» sends
   it). Her page goes back on the network. Then her app and Ліна's (a
   manager of SECOND alone) are opened again.
3. **Case X.** With SECOND still blocked, Лариса, a manager of MAIN, opens
   its invoice on her phone: «Гроші» › «Накладні магазину «Магазин на
   Ринку»» › «Накладні магазинів, що не працюють». She presses Ліна's
   payment in its history. In the sheet she gives a reason and presses
   «Так, скасувати».
4. **SECOND trades again.** The owner lets it, with a reason, and Тетяна
   opens her app again.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | Goods, sales and the invoice through the API | 4 000 invoiced, 1 000 paid at SECOND, 3 000 owed. |
| B, kept | Тетяна's sale with no network | «Продаж ще не підтверджено»; the server holds the two sales of before. |
| B, blocked | The owner blocks SECOND; Тетяна's page back on the network | Sent once, refused (403); nothing recorded. Her page keeps it. It says «Магазин заблоковано власником: операції в ньому зупинено.» under its kept sale, whose words ask for paper marked «у телефоні — Тетяна». |
| B, reopened | Тетяна's app and Ліна's opened again | Each opens on SECOND's plate alone, with no sections: «Магазин заблоковано власником з 12.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника.» and «Спробувати ще раз». Тетяна's phone still keeps the sale. |
| X | Лариса on her phone, SECOND blocked | The card says «Накладна магазину «Магазин у ТЦ» (заблоковано). Сплачуєте ви, борг — за «Магазин у ТЦ».» Its history offers Ліна's payment as «Скасувати: 12.12 Оплата 1 000,00 грн Ліна». The sheet asks «Оплата 1 000,00 грн записано помилково? Борг зросте на цю суму.» With the reason: «Оплату 1 000,00 грн скасовано. Залишок 4 000,00 грн.». The history keeps the payment, marked «Скасовано 12.12 · Оплату внесли помилково · Лариса». On the server, 4 000 is owed again. |
| Trades again | The owner lets SECOND trade; Тетяна's app opened | It sends the sale once by itself: «Продаж записано один раз. Разом 2 600,00 грн готівкою.». Three sales; her phone keeps nothing. |

Only Тетяна's page logged anything: her requests while she had no
network, and the refusals.

## The run before

**The first** held cases B and X. Then it asked to let SECOND trade again
with no reason. The server refuses that (422, `reason` required), as it
does a block, so SECOND stayed blocked and Тетяна's app opened on its plate.
The rerun gives a reason.

## Findings

None. What the run shows:
- **A blocked store holds its people's kept work and lets it go once it
  trades again**, as the server runbook says. The page left open keeps the
  sale under the block's words. Opened again, the app shows the store's
  plate and nothing else. Once the store trades, the app opened there
  settles the sale by itself.
- **A payment made at a blocked store is cancelled on a phone of the
  store that pays**, with its reason, and its history says who cancelled it
  and why.

## Not rehearsed

- **Someone of a blocked store who also has another store:** their app
  would open the other one; not run here (Марко, taken out on 2026-12-04, is
  the nearest). Run that evening: the door names the store blocked, and the
  other opens whole ([report](blocked-store-more-rehearsal-2026-12-12-report.md)).
- **A kept operation other than a sale** while the store is blocked (a
  return, an order's step): not run. A return, that evening: held, then
  recorded once ([report](blocked-store-more-rehearsal-2026-12-12-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

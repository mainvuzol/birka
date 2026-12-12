# A blocked store, two more kinds: a return kept there, and a seller of both stores with a sale kept there — rehearsed 2026-12-12

Baseline: `6b1642f` (main, PR #282).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in the
evening of 2026-12-12. All 9 checks of the second run held. The first run
stopped on the script before any phone opened (below). The app's code is
main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-blocked-store-more/rehearsal.md),
with [the first run](../../output/verification/2026-12-12-blocked-store-more/first-run.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1212d`.

## Why this was next

The run of a blocked store's own people that afternoon
([report](blocked-store-people-rehearsal-2026-12-12-report.md)) listed two
things as not rehearsed:
- someone of a blocked store who also has another store;
- a kept operation other than a sale there.

The server runbook says a blocked store holds a phone's kept operation
there until it trades again, and that the phone works in other stores
meanwhile (owner, 2026-10-08). An archived store was rehearsed that way on
2026-12-05 (part 7 of [its report](kept-work-going-back-rehearsal-2026-12-05-report.md)):
a return and a sale kept, Марко selling in MAIN meanwhile. A blocked one had
been rehearsed with a sale and its own people only. The user chose this pair
third on 2026-12-12, after PR #282.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The blocked store's
people's script of that afternoon is loaded for its install, people, phones,
the block and its words. The 2026-12-05 script's return at the till is
reused.

1. **Installed at main, used through the API.** Three models, deliveries
   into «Спільний склад». Ліна, a manager of SECOND, takes two Марсель 48 and
   two 50 into SECOND's own warehouse. The shared warehouse waits for its
   opening list, so nothing is sold from it here. Тетяна, a seller of SECOND
   alone, sells a Марсель 48 from SECOND's own warehouse at her till, 2 400,
   on the network.
2. **With no network:**
   - Тетяна's return of it: «Повернути», the sale, its one unit, «Повернути
     покупцю». Kept.
   - Марко, a seller of both stores, opens SECOND and sells a Марсель 50,
     2 500. Kept.

   Then the owner blocks SECOND through the API, with a reason, as
   «Магазини» sends it.
3. **Back on the network**, each page left open; then each app opened
   again. Марко goes into MAIN and records a delivery of one Марсель 48 into
   «Спільний склад», on the network.
4. **SECOND trades again**: the owner lets it, with a reason. Each app is
   opened in SECOND.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | Goods; Тетяна's sale on the network | One sale, no refund. |
| Kept | Тетяна's return; Марко's sale; with no network | «Повернення ще не підтверджено», «Продаж ще не підтверджено». The server holds neither. |
| Blocked | The owner blocks SECOND | `200`, SECOND `BLOCKED`. |
| Back on the network | Both pages left open | Each sent once, refused (403); nothing recorded. Each page keeps its own under «Магазин заблоковано власником: операції в ньому зупинено.» |
| Opened again | Тетяна's app | SECOND's plate alone, no sections: «Магазин заблоковано власником з 12.12.2026 Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника.» Her phone still keeps the return. |
| Opened again | Марко's app | Its door, «Де ви сьогодні?», offers «Магазин на Ринку MAIN» and «Магазин у ТЦ SECOND», the latter «Заблоковано власником з 12.12.2026». In MAIN, every section is open. His delivery there is recorded: «Прийшло 1 шт. · склад «Спільний склад»», 4 → 5 on the server. His phone still keeps SECOND's sale. |
| Trades again | Each app opened in SECOND | Each sends its own once by itself. Тетяна's: «Повернення записано один раз», with «Якщо гроші ще не повернули — поверніть покупцю 2 400,00 грн готівкою. Якщо вже повернули, поки сервер не відповідав, — не повертайте вдруге.» Марко's: «Продаж записано один раз. Разом 2 500,00 грн готівкою.» Two sales, one refund; neither phone keeps anything. |

The pages logged their requests while they had no network, and the
refusals (403); nothing else.

## The run before

**The first** had the owner take the goods into SECOND's own warehouse
through the API. Only someone of that store directly may do that: 403,
«Private stock location requires a direct managing-store permission»
(`PRIVATE_WAREHOUSE`). The afternoon's script had Ліна do it; the rerun
does the same.

## Findings

None. What the run shows:
- **A blocked store holds a kept return as it holds a kept sale**, and lets
  it go once it trades again, as the server runbook says.
- **A seller of two stores works in the other meanwhile.** The door names
  the blocked store as blocked and since when. The other store opens whole,
  and its work is recorded while the blocked store's sale stays kept on the
  same phone. That is what the runbook says for a blocked store, and what an
  archived one showed on 2026-12-05.

## Not rehearsed

- **A kept order's step at a blocked store:** not run. Run later that
  evening: held, then sent once
  ([report](blocked-order-step-rehearsal-2026-12-12-report.md)).
- **The blocked store chosen at Марко's door:** its plate was not opened
  from there. Opened later that evening: the same plate, with «Змінити
  магазин» (the same report).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

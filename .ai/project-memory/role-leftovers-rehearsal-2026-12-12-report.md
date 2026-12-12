# «Завершити» pressed by a seller on a stocktake left open, and a delivery kept while its person is taken out — rehearsed 2026-12-12

Baseline: `1f6ef6f` (main, PR #281).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in the
afternoon of 2026-12-12. All 9 checks of the second run held. The first run
held its first two, then stopped on the script (below). The app's code is
main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-role-leftovers/rehearsal.md),
with [the first run](../../output/verification/2026-12-12-role-leftovers/first-run.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1212c`.

## Why this was next

The morning's run of a role changed under kept work
([report](role-changed-mid-work-rehearsal-2026-12-12-report.md)) saw that
Ліна's page, after she was made a seller, still offered «Завершити», a
manager's step. It listed two things as not rehearsed:
- that «Завершити», pressed;
- a delivery kept while its person is taken out. A sale, a return and an
  order's step had been rehearsed that way (2026-12-04; the step again that
  morning).

The user chose this pair fourth on 2026-12-12, after PR #281.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The morning's script is
loaded for its install, people, phones and the stocktake's steps.

1. **Installed at main, used through the API.** Ліна, a manager of SECOND,
   makes Марсель in SECOND and takes three of 50 and two of 52 into its own
   warehouse.
2. **Case F.** Ліна begins a stocktake of that warehouse on her page and
   counts both positions, on the network. The owner makes her a seller of
   SECOND (`scripts.people grant … --role SELLER`). On her page, left open,
   she presses «Завершити», then «Так, завершити».
3. **Case D.** Марко, a seller of both stores, opens SECOND, «Ще» › «Прийшов
   товар», and records two Марсель 48 into SECOND's own warehouse with no
   network: kept. The owner takes him out of SECOND (`scripts.people remove …
   --store SECOND`). His page goes back on the network, and his app is
   opened again. Then the owner gives SECOND back (`grant … --role SELLER`)
   and he opens it.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | Goods through the API | 50: 3, 52: 2 in SECOND's own warehouse. |
| F, counted | The stocktake begun and both positions counted on her page | Both recorded; one stocktake open. |
| F, «Завершити» | Made a seller; her page left open: «Завершити», «Так, завершити» | Still offered to her. The sheet asks «Завершити інвентаризацію складу «Власний склад другого магазину»? Розбіжностей немає». The press is refused (403). The stocktake stays open, the stock as it was. The sheet stays, with «Немає доступу до цієї операції або складу. Зверніться до менеджера.» |
| D, kept | Марко's delivery with no network | «Приймання ще не підтверджено»; the server holds Ліна's delivery alone. |
| D, taken out | Out of SECOND; his page back on the network | Sent once, refused (403): «Немає доступу до цієї операції або складу. Зверніться до менеджера.» The delivery stays kept; nothing recorded. |
| D, reopened | His app opened again | SECOND is not offered; it opens into MAIN's till. |
| D, given back | SECOND given back; he opens it | His app sends the delivery once by itself: «Приймання записано один раз». Two Марсель 48 are in SECOND's own warehouse; his phone keeps nothing. |

The pages logged the refusals (403) and their requests while they had no
network; nothing else.

## The run before

**The first** counted Марсель 50, then tapped 52's cell. But the count's
sheet goes on to the next position by itself (`inventory/Stocktake.tsx`,
`count`) and covered it. The rerun counts 52 in the sheet.

## Findings

None. What the run shows:
- **A manager's step left on a page after the role is taken is refused,
  and nothing changes.** «Завершити» stays offered on the page left open,
  as the morning's run saw. Pressed, it is refused for the right, the stocktake stays open, and
  whoever may still finish it can. The words are the generic ones for no
  access, «… Зверніться до менеджера.», said to someone who was the manager
  that morning. The words for a right lost, «… у вас більше немає права
  проводити інвентаризацію…», are written for a kept count only
  (`countErrorText`). Written down for the next review of the words, not
  asked as a question. Asked later that evening as owner pack № 104,
  together with «Зверніться до менеджера» said to the owner after three
  checks ([report](kept-set-off-write-off-rehearsal-2026-12-12-report.md)).
- **A delivery kept by someone taken out of the store waits, and is
  recorded once when the store is given back**, as a sale, a return and an
  order's step did (2026-12-04, and the step that morning).

## Not rehearsed

- **«Завершити» after the app is opened again as a seller:** not run. Run
  that evening: the app has no way to the stocktake for her then
  ([report](two-leftovers-rehearsal-2026-12-12-report.md)).
- **A count of the drawer kept across a role change:** a seller keeps the
  right to close, so nothing would change (as the morning's report said).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

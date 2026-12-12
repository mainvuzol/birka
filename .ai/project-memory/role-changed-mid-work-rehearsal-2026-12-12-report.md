# A person's place in the second store changed while their phone keeps an operation there — rehearsed 2026-12-12

Baseline: `80c8430` (main, PR #280).
Status: rehearsed on a laptop, in Docker, on real pages of the app, on the
morning of 2026-12-12. All 8 checks of the fourth run held. The three runs
before it each stopped on the script; none of them had a check that did
not hold (below). The app's code is main's, unchanged; nothing needed
fixing. **This pair was not new:** the second store's screens were
rehearsed the same way on 2026-12-04, with the same outcomes (below). This
run repeats them on main, eight days and twelve pull requests later; two
of those changed the app (#272, #276).

Evidence: [the run](../../output/verification/2026-12-12-role-changed-mid-work/rehearsal.md),
with [the first](../../output/verification/2026-12-12-role-changed-mid-work/first-run.md),
[the second](../../output/verification/2026-12-12-role-changed-mid-work/second-run.md)
and [the third](../../output/verification/2026-12-12-role-changed-mid-work/third-run.md)
runs and the script beside it. Branch: `docs/rehearsals-pairs-1212b`.

## Why this was next

The second-store rehearsal of 2026-12-04
([report](second-store-deeper-rehearsal-2026-12-04-report.md)) took three
people out of `SECOND` while each phone kept a sale there. It listed as not
rehearsed a role changed rather than taken away (a manager made a seller
while a count waits), and other operations than a sale kept while a person
is taken out. The user chose this pair on 2026-12-12 with three more.

Both had been rehearsed the same day, 2026-12-04, on the app's pages
([report](second-store-screens-rehearsal-2026-12-04-report.md), «Kept
while people change»). Ліна was made a seller while her stocktake's count
was kept, and Марко was taken out of `SECOND` while his «Відправлено» was
kept. Тетяна was taken out of her last store while a return was kept. The
server runbook's step 7 says so. The deeper report's list was never
pointed at it, and it was offered as open from that list. It now points at
both reports.

## How

One server at main, compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The 2026-12-12
archived-store pages script is loaded for its install, people and phones;
the 2026-12-05 kept-work script for the stocktake's screens.

What should happen is the owner's rule of 2026-12-01 (owner pack, section
2б):
- someone whose role changed is told whether a kept operation they may no
  longer make was recorded, and their phone works again;
- someone taken out of a store has their phone wait in that store, and
  that store no longer opens for them.

A stocktake's count is a manager's right (`inventory:adjust`).

1. **Installed at main, used through the API.** Ліна, a manager of
   `SECOND`, makes Марсель in `SECOND`. She takes three of 50 and two of 52
   into «Власний склад другого магазину». She makes an order of `SECOND`
   from it: one Марсель 52, 2 600, by «Нова пошта».
2. **Case R.** Ліна opens «Ще» › «Інвентаризація» on her page. She picks
   her store's own warehouse and presses «Почати інвентаризацію» and
   «Почати». She counts Марсель 50, 2 of 3, with no network: kept. The
   owner makes her a seller of `SECOND`
   (`scripts.people grant … --role SELLER`, which takes the old role away).
   Her page goes back on the network.
3. **Case S.** Марко is a seller of both stores. He opens `SECOND`, the
   order's card, «Відправити» and «Відправлено» with no network: kept. The
   owner takes him out of `SECOND` (`scripts.people remove … --store
   SECOND`), and his page goes back on the network. Then his app is opened
   again.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | Goods and the order through the API. | The order is `READY_TO_DISPATCH`. |
| R, kept | The stocktake begun on Ліна's page; her count with no network. | «Підрахунок ще не підтверджено»; the server holds no count. |
| R, back | Made a seller; her page back on the network. | It sends the count once: 403. Nothing recorded. Her page says «Підрахунок не записано: у вас більше немає права проводити інвентаризацію. Зверніться до власника.» It keeps nothing. |
| R, after | Back to «Розділи», «Продаж». | The till opens to her, a seller of `SECOND`. |
| S, kept | Марко's «Відправлено» with no network. | «Операцію «Відправлено» ще не підтверджено». |
| S, back | Taken out of `SECOND`; his page back on the network. | It sends the step once: 403. Its alert: «Немає доступу до цієї операції або складу. Зверніться до менеджера.» The step stays kept: «… Поки чекаємо, інші дії недоступні.» The order is still `READY_TO_DISPATCH`. |
| S, reopened | His app opened again. | No door, and `SECOND` is not offered: he has one store left, and the app opens into `MAIN`'s till. |

The pages logged the refusals (403) and their requests while they had no
network; nothing else.

## The runs before

- **The first** stopped before either case. The script read `SECOND`'s
  order as the network's owner, and an order from `SECOND`'s own warehouse
  is private to it (403 `PRIVATE_WAREHOUSE`, as on 2026-12-03). The order's
  status is now read from the database.
- **The second** looked for «Інвентаризація»'s warehouse chips while they
  were still being read. `SECOND` reaches two warehouses and none was
  chosen, so «Почати інвентаризацію» never showed. The script now waits.
- **The third** held case R's two checks on the refusal, then looked for
  «Розділи» on the stocktake's own screen, which has only «← Інвентаризація»,
  as in the stale count's first run of 2026-12-10. The script now goes
  back first.

## Findings

None in the app: every outcome is 2026-12-04's, word for word. In the
documents: the deeper report of 2026-12-04 listed as not rehearsed what
its sister report of the same day had done; both are pointed at now. What
the run shows:
- **A manager's kept count, the role changed under it, is settled as the
  owner decided on 2026-12-01**: not recorded, in the words for a right
  lost, and the phone works again for what the person may still do.
- **An order step kept by someone taken out of the store waits**, as a sale
  did on 2026-12-04. The store is gone from their app; the others still
  open.
- After the refusal, Ліна's page stays on the stocktake she began. It still
  offers «Завершити», a manager's step. The app reads a person's stores and
  rights as it opens (the server runbook's step 7 says so since
  2026-12-03), and the page was not reopened.

## Not rehearsed

- **«Завершити» pressed by Ліна as a seller** on the page left open: the
  server would refuse it; not tried. On 2026-12-04 the owner finished such
  a stocktake with «Продовжити» on its tag. Pressed that afternoon: refused,
  the stocktake open ([report](role-leftovers-rehearsal-2026-12-12-report.md)).
- **A delivery** kept while its person is taken out: a sale, a return and
  an order step were (2026-12-04; the step again here). Rehearsed that
  afternoon: it waits, and is recorded once when the store is given back
  ([report](role-leftovers-rehearsal-2026-12-12-report.md)).
- **A count of the drawer kept across a role change:** a seller keeps the
  right to close, so nothing would change.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

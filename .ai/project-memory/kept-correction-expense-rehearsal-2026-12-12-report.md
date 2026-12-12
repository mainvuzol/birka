# A stock correction on a model made since the backup, and an expense, kept on phones across going back whole — rehearsed 2026-12-12

Baseline: `80c8430` (main, PR #280).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in one
run on the morning of 2026-12-12. All 9 checks held. The app's code is
main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-12-kept-correction-expense/rehearsal.md),
with its script beside it. Branch: `docs/rehearsals-pairs-1212b`.

## Why this was next

The run of 2026-12-07 ([report](kept-work-rest-rehearsal-2026-12-07-report.md))
kept deliveries, corrections, returns to suppliers, order steps and counts
across going back. It listed as not rehearsed a stock correction on a
model made since the backup, and an expense or a supplier's invoice. The
user chose this pair on 2026-12-12 with three more; of the expense and the
invoice, the expense was run.

## How

One server at main, compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. The 2026-12-12
collect script is loaded for its people, goods, the night and going back
whole; the 2026-12-07 script for the correction's screens.

What the code says: a stock correction's refusals after its command's
lookup say `recorded: false` (`nothing_recorded`, `api/v1/inventory.py`).
So a phone whose correction was kept should let it go, as a kept delivery
of goods gone after a restore does (owner pack № 93, 2026-12-07). A kept
order step instead waits. The drawer's refusals say the same
(`cash/service.py`).

1. **Installed at main and used through the API.** Оксана makes `MAIN`'s
   first count on her page, 300. A night, collected by the owner's
   computer: no movement of the drawer, no «Бернар».
2. **After the night.** The owner makes «Бернар сірий» and receives three
   of size 50 into «Спільний склад».
3. **Kept, never sent.** Лариса, a manager of `MAIN`, opens Бернар 50 in
   «Спільний склад» with «Виправити залишок». She marks one «Втрачено» and
   presses «Записати · −1 шт.». Ніна, a seller, opens «Каса» › «Видати з
   каси» and picks «Витрати». She types 150 and «Пакети», and presses
   «Видати 150,00 грн».
4. **Going back whole on the same server** to the night, at main's code,
   the server runbook's block as printed. Nothing is listed at its
   `# here` lines: the lost model is the case.
5. **Each page back on the network**, left open.

## What held

| Part | What was done | What held |
|---|---|---|
| Before the night | First count 300; a night. | The owner's computer holds the night: the first count, no movement, no «Бернар». |
| Kept | Лариса's correction and Ніна's expense; neither phone has a network. | «Бернар сірий» 50 holds 3 on the server. The pages say «Коригування ще не підтверджено» and «Видачу ще не підтверджено». The server holds neither. |
| Going back whole | The block, as printed. | The archive's SHA-256 matched; the API runs main; the night's state, no «Бернар». |
| P, the correction | Лариса's page back on the network. | It sends the correction once: 404. The server records nothing. Her page says «Коригування не записано. Не вдалося виконати операцію. Спробуйте ще раз.» and keeps nothing. |
| Q, the expense | Ніна's page back on the network. | It sends the expense once (201). Her page says «Видачу записано один раз: Витрати, 150,00 грн.» `MAIN`'s movements: one, 150 out, «Витрати», «Пакети», by Ніна. Her phone keeps nothing. |

Each page logged its requests while it had no network
(`ERR_INTERNET_DISCONNECTED`), and Лариса's the correction's 404; nothing
else.

## Findings

None in the app. What the run shows:
- **A stock correction on a model lost with the day is let go**, as a
  delivery of such goods is (owner pack № 93), not kept as an order step
  is. Its words carry the same «Спробуйте ще раз» that № 93 notes for the
  delivery, against В-П1 (б). That is added to № 93's paragraph of 7
  December for the owner's reading, not asked as a new question.
- **An expense kept across going back is recorded once**, with its note and
  its person, when the night holds the close it was typed after.
- After the refusal, Лариса's page stays on «Бернар сірий сірий»'s own
  screen. It says «Зараз цієї моделі немає на складах магазину.», though
  the model itself is gone from the server. The page is the one she left;
  a new search on it was not tried.

## Not rehearsed

- **A supplier's invoice kept across going back:** the expense was run in
  its place. A supplier's kept operations are checked by their button alone
  (G11). Rehearsed that afternoon: one on a supplier the night holds is
  recorded once; one on a supplier made since is let go, with the generic
  words alone ([report](kept-invoices-rehearsal-2026-12-12-report.md)).
- **An expense typed after a close the night does not hold:** its
  `after_close_id` would name a close that is gone. Rehearsed that
  afternoon: it waits, as № 93's (а)
  ([report](kept-expense-close-rehearsal-2026-12-12-report.md)).
- **An ordinary day's close kept across going back:** only first counts and
  stale counts were. Rehearsed that afternoon, after a close going back
  loses: let go («Касу вже закрито о …»), and closed again
  ([report](kept-expense-close-rehearsal-2026-12-12-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

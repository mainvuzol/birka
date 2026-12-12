# A drawer count kept past ten minutes and an order's cancel kept, across going back whole — rehearsed 2026-12-10

Baseline: `2e5978d` (main, PR #276).
Status: rehearsed on a laptop, in Docker, on real pages of the app, in two
runs on the evening of 2026-12-10. All 9 checks of the second run held.
The first run failed one check and then stopped, both on the script's own
slips, not the app's (below). The app's code is main's, unchanged; nothing
needed fixing.

Evidence: [the run](../../output/verification/2026-12-10-kept-stale-cancel/rehearsal.md)
and [the first run](../../output/verification/2026-12-10-kept-stale-cancel/first-run.md),
with the script beside them. Branch: `docs/rehearsals-pairs-1210`.

## Why this was next

The kept-work run of 2026-12-07
([report](kept-work-rest-rehearsal-2026-12-07-report.md)) listed as not
rehearsed:
- **a count kept past ten minutes** (`COUNT_IS_STALE`): its two kept
  counts went back 71 s and 98 s after «Так, закрити»;
- **order steps other than «Відправлено»** across going back.

The user chose this pair on 2026-12-10 with three more.

A count over ten minutes old was refused in the drawer run of 2026-12-09,
but the next day: its page said to close in the evening. The same
evening, with the drawer still to close, the page is to say to count again
(owner decision 2026-10-21, В3). That had not been seen.

## How

One server at main, compose project `birka-kept-check`, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992. Another
rehearsal waited overnight in `birka-edge-check` with its containers
stopped; this one stayed out of its project, ports and volumes. The
2026-12-07 kept-work script is loaded unchanged for its people, goods,
screens and checks.

The phones are pages of the app in a headless Chromium, a Pixel 7's
screen in Kyiv's time, each with its own storage, opened without a
Telegram version. «Never sent»: the phone had no network when the button
was pressed.

1. **Installed at main and used through the API:** the 2026-12-07
   script's people and goods; order A of `MAIN` by «Нова пошта», Марсель
   48. `MAIN`'s drawer has no count yet. A night, collected by the owner's
   computer.
2. **Kept, never sent:** Оксана's first count of `MAIN`, 300; Ніна's
   «Скасувати замовлення» of order A.
3. **Going back whole on the same server** to the night, at main's code,
   the server runbook's block as printed. Nothing changed since the night
   but the two kept operations, so nothing was listed at its `# here`
   lines.
4. **Ніна's page back on the network** at once; **Оксана's** 10 min 30 s
   after her count.

## What held

| Part | What was done | What held |
|---|---|---|
| Kept | Оксана presses «Так, закрити» on her first count, 300, with no network. Ніна presses «Так, скасувати» on order A, with no network. | Each page says it is kept: «Підрахунок ще не підтверджено», «Операцію «Скасувати замовлення» ще не підтверджено». The server holds neither. |
| Going back whole | The block, as printed. | The API runs main; the server holds the night's state. |
| B, the cancel | Ніна's page, left open, back on the network. | It sends the cancel once (200). Order A is `CANCELLED`; her phone keeps nothing; no order added or lost. |
| A, the count | Оксана's page, left open, back on the network 639 s after her count. | The count is sent and refused (422), recorded nowhere, kept nowhere. Her page stays on «Підрахунок каси» and says «Підрахунок не записано — він дійшов надто пізно. Перерахуйте касу ще раз і закрийте.», the keypad and «Закрити касу» before her. |
| A, counted again | On the same screen she types 300 and presses «Закрити касу», «Так, закрити». | «Перший підрахунок записано»: one close on the server, the opening count, 300. |

Оксана's page logged its requests while it had no network
(`ERR_INTERNET_DISCONNECTED`); nothing else.

## The first run

The first run, kept as `first-run.md`, ran the same steps.
- **The cancel's check failed on its own count.** It compared the
  server's state whole, and the 2026-12-07 script counts every order no
  longer ready to dispatch as `dispatched`, a cancelled one too. The
  cancel had been sent once (200), and order A was `CANCELLED`.
- **It stopped at the count again.** It looked for the menu to reach
  «Каса», but the refusal leaves the count screen open, and that screen
  has no menu: «← Каса» and the keypad. The refusal itself had held, word
  for word, at 639 s.

The second run checks the state with the cancelled order counted, and
counts again on the screen the refusal leaves.

## Findings

None in the app or the documents. What the runs show:
- **A count kept past ten minutes, the same evening, asks to be counted
  again**, and nothing of it is recorded. The page keeps nothing, and the
  new count is the one recorded. Going back whole in between changes
  nothing of that: the count names its own age.
- **A cancel kept across going back whole is sent once** when the page is
  back on the network, against the order the night holds.

## Not rehearsed

- **The other order steps** across going back: «Прибув на пошту», «Клієнт
  забрав» and «Повернено на склад». The first two rehearsed on 2026-12-11
  ([report](kept-order-steps-rehearsal-2026-12-11-report.md)).
- **A count past ten minutes of an ordinary close**, not the first: the
  same refusal and words in the code. Rehearsed on 2026-12-13, kept across
  a block: the same refusal and words, and counted again it was recorded
  ([report](blocked-counts-rehearsal-2026-12-13-report.md)).
- **Going back by the downgrade**, or to an older release.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

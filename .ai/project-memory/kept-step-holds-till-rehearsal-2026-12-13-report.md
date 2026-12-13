# An order's «Відправлено» kept on a seller's phone holds the till and the drawer until it is sent — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 6 checks of the second run held. The first run
stopped on the script's own miss and is kept beside the evidence (below).
The app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-kept-step-holds-till/rehearsal.md)
and the script beside it;
[first run](../../output/verification/2026-12-13-kept-step-holds-till/first-run.md).
Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The kept-work run of 2026-12-07 left whether a kept order step holds the
till on the page, read in the code only
([report](kept-work-rest-rehearsal-2026-12-07-report.md), «Not
rehearsed»). What the code says (`frontend/src/App.tsx`): every kept
journal but a stock correction's and a store state's holds the other
screens; an order step kept in `birka:pending:<organization>:<user>:<store>`
is one of them, so «Сьогодні», «Продаж» and «Замовлення» (`blocked`) and
«Каса» (`otherThanCash`) are held until it is settled. A kept step goes by
itself once the network is back (the kept-work rehearsals of 2026-12-05 and
2026-12-07). The user asked, after PR #286 was merged, for as many items as
the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The past day's fix on
the page, of the same night, is loaded for the install, people and phones;
the order's card is reached as the blocked order step's run of 2026-12-12
reaches it.

1. **Installed at main.** Through the API, the owner makes an order at MAIN
   of «Лоран бежевий» M from «Спільний склад», to be sent by Nova Poshta.
2. **Kept.** Ніна, a seller of MAIN, opens the order's card, «Відправити»,
   and presses «Відправлено» with no network. Her sections («Розділи»'s
   tabs) read while it waits.
3. **Back on the network,** her page left open.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | — | Her sections: «Продаж», «Замовлення», «Каса», «Ще», all open. |
| Kept | «Відправлено» with no network | «Операцію «Відправлено» ще не підтверджено» on the order's card; the order unsent on the server. |
| While it waits | Her sections read | **«Продаж», «Замовлення» and «Каса» unavailable; «Ще» open**, as the code reads. |
| Back on the network | — | The step sent once by itself (200); the order «Відправлено»; her phone keeps nothing of it. |
| After | Her sections read | All open again. |

Her page logged only the request it could not make with no network.

## The run before

- **First run:** everything the app was asked held, but the script
  expected the step to be answered 201; a step is answered 200, as the
  kept-work runs of 2026-12-07 and the blocked order step of 2026-12-12
  read it.

## What it shows

- **A kept order step holds the seller's till and drawer** until it is
  sent, as a kept expense or set-off did (2026-12-12); the order's own
  card says what waits, and nothing else can be started meanwhile but
  «Ще».

## Not rehearsed

- **A debt's payment kept at the till:** run later that night; its own
  screen holds the seller, «← До боргів» held ([report](kept-payment-holds-till-rehearsal-2026-12-13-report.md)).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

# A debt's payment kept at the till holds the seller on its own screen until it is sent — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 6 checks of the second run held. The first run
stopped on the script's own miss and is kept beside the evidence (below).
The app's code is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-kept-payment-holds-till/rehearsal.md)
and the script beside it;
[first run](../../output/verification/2026-12-13-kept-payment-holds-till/first-run.md).
Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The order step's run of the same night read the holds of a kept order step
on the page ([report](kept-step-holds-till-rehearsal-2026-12-13-report.md));
a debt's payment, the kept kind a seller makes most, had never been read
there. What the code says: the sections bar is out of the way while a
payment's form stands at the till (`frontend/src/App.tsx`, `TabBar
away={taskScreen}`; spec S21), and the payment's screen's «← До боргів» is
held while its command is kept (`credits/Debt.tsx`, `working = busy ||
pending !== null`). A kept payment goes by itself once the network is back
(the kept-work rehearsals). The user asked, after PR #286 was merged, for
as many items as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. The order step's run
of the same night is the script's base.

1. **Installed at main.** Through the API, the owner sells on credit at
   MAIN to Ірина Боржник, 2 000, 500 paid now.
2. **Kept.** Оксана, a seller of MAIN, at the till's «Внесок», Ірина's debt,
   300 in cash with no network. Its screen read while it waits.
3. **Back on the network,** her page left open.

## What held

| Part | What was done | What held |
|---|---|---|
| Before | — | Her sections: «Продаж», «Замовлення», «Каса», «Ще», all open. |
| Kept | 300, «Готівка», no network | «Внесок ще не підтверджено» on the debt's screen; nothing recorded. |
| While it waits | Its screen read | **No sections on it** (a payment's form at the till, by design) **and «← До боргів» held:** she stays on the payment's screen. |
| Back on the network | — | Sent once by itself (201), recorded once: «Внесок записано один раз»; her phone keeps nothing of it. |
| After | Her sections read | All open again. |

Her page logged only the request it could not make with no network.

## The run before

- **First run:** everything the app was asked held, but the script
  expected «Розділи» on the payment's screen while it waited; the bar is
  out of the way there by design, so the tabs read empty. The second run
  reads the screen's «← До боргів» instead.

## What it shows

- **A kept payment holds the seller on its own screen** until it is sent:
  no way back to the debts and no sections, where a kept order step leaves
  its card and «Ще» open. Either way nothing else is started meanwhile.

## Not rehearsed

- **A phone in Telegram:** Chromium pages, as before; there the back is
  Telegram's own button.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

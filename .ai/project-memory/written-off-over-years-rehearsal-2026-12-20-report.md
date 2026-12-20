# Written-off debts over five years, and the customers' pages before the names are erased — rehearsed 2026-12-20

Baseline: `132a69e` (main, PR #316).
Status: rehearsed on a laptop, in Docker, on 2026-12-20 from 17:14 Kyiv,
twice:
- **at main:** 2 of 3 checks held. «Сплачені» before the erasure missed:
  the phone gave up on it at 20 s;
- **with the fix that loads a page's debts in a few queries**
  (`fix/credits-page-few-queries`): all 3 held.

The fix was not committed when this ran. It was applied from its patch,
kept beside the evidence, in a throwaway clone of main and installed from
there. The user's checkout was not touched.

Evidence: [with the fix](../../output/verification/2026-12-20-written-off-over-years/rehearsal.md),
[at main](../../output/verification/2026-12-20-written-off-over-years/rehearsal-at-main.md),
[the patch](../../output/verification/2026-12-20-written-off-over-years/credits-page-few-queries.patch),
and the script beside them.

## Why this was next

The owner's longer reads on five years were rehearsed on 2026-12-19
([report](longer-reads-five-years-rehearsal-2026-12-19-report.md)). Its
«Not rehearsed» named «Списані» over years: a written-off debt keeps its
customer 3 years, and that rehearsal wrote none off. It also found the
page of customers slow before the erasure:
- a `500` past asyncpg's 32 767 arguments, fixed by PR #317;
- a few queries for each debt on the page (`credit/service.py`, `view`).

The user picked «Two more rehearsals» on 2026-12-20, this one among them.
They also picked ««Сплачені» too slow»: the fix this rehearsal timed.

The rules rehearsed are the owner's, decided 2026-10-09 (ADR-0015):
- a paid debt keeps its customer's name and phone a year after it closed;
- a written-off debt keeps them three years after the write-off;
- then the name and phone are erased, and a write-off's reason with them.
  Every sum stays.

## How

One server, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
owner's phone was a headless Chromium page, a Pixel 7's screen in Kyiv's
time.

The years were made as the 2026-12-19 five years were made (staging): one
day through the API, copied for the 1 824 days before it. Both stores sold
150 times a day each, with the evening's closes, orders, invoices and a
stocktake. Each day:
- 10 customers at each store bought on credit and paid, as on 2026-12-19;
- 2 more at each store bought a coat on credit, paid 500 of 3 000, and the
  owner wrote the rest off: «Не відповідає на дзвінки».

The same customers came back every day. So each store had 18 250 paid
debts and 3 650 written off, and each written-off customer 1 825 debts.
That is the rehearsal's choice, an upper bound, not a shop's figure.

Each screen was timed from the tap until it was drawn, as on 2026-12-19.
The phone gives up on a read after 20 s (`api.ts`).

1. **W2, before the erasure.** Every debt of the five years still named,
   as on a server whose watcher stopped for years.
   - MAIN's «Сплачені» and «Списані» through the API.
   - On the phone: «Ще» › «Покупці», then «Сплачені», then «Списані».
2. **W1, the erasure, then «Списані» over years.**
   - The watcher started again; its erasure runs at once, as it does every
     hour.
   - The database read: which written-off debts were erased, and their
     reasons.
   - On the phone: «Покупці» › «Списані», the first customer's card, one
     of their debts.

## What held

| Check | At main | With the fix |
|---|---|---|
| The years: 558 450 sales over 1 825 days; at each store 3 650 debts written off by 2 customers; 1.8 GiB | yes | yes |
| **W2.** Before the erasure, «Сплачені» and «Списані» drawn on the phone within its 20 s | **no**: «Сплачені» given up at 21.1 s | yes |
| **W1.** After the erasure, written-off debts erased only past 3 years, with their reasons; «Списані», a card and a debt drawn | yes | yes |

**W2, the readings:**

| Reading | At main | With the fix |
|---|---|---|
| MAIN's «Сплачені» through the API, 18 250 debts, 18.5 MiB | `200` in 16.95 s | `200` in 3.05 s |
| MAIN's «Списані» through the API, 3 650 debts, 3.9 MiB | `200` in 2.84 s | `200` in 0.40 s |
| «Сплачені» on the phone, both stores | not drawn: both reads given up at 21.1 s | 4.6 s |
| «Списані» on the phone, both stores | 5.3 s | 0.7 s |

At main, the phone said what it says when the server does not answer:
«Сервер не відповідає. Продавайте на папері: …», and «Сервер не
відповідає.» with «Спробувати ще раз» in each store's block. The server
was up and logged no error: each read was still being answered.

**W1:** the same in both runs.

| At each store | |
|---|---|
| Written-off debts erased | 1 458, every one written off more than 3 years before; no reason left on any |
| Written-off debts still named | 2 192, every one written off within 3 years; each keeps «Не відповідає на дзвінки» |
| Paid debts erased / still named | 14 600 / 3 650 (a year) |

| Reading | At main | With the fix |
|---|---|---|
| «Покупці» | 0.2 s | 0.2 s |
| «Списані», both stores | 2.6 s | 0.5 s |
| A written-off customer's card | 1.0 s | 0.2 s |
| One of their debts | at once, from what the card read | at once |
| MAIN's «Списані» through the API, 2 210 debts | 1.71 s | 0.22 s |
| MAIN's «Сплачені» through the API, 3 660 debts | 2.97 s | 0.54 s |

«Списані» listed 40 rows over the two stores. At each store the 2
customers came first, by name («Боржниця 00» and «01», «10» and «11»).
Then came 18 debts reading «Покупця стерто», one row each. The debt's
history showed its reason.

## What it shows

- **The terms hold over years.** A written-off debt kept its customer and
  reason for 3 years and lost both after, on the day. A paid debt lost its
  customer after a year. Every sum stayed.
- **At main, a page of customers grows slower with its debts, and past 20
  s the phone calls it an outage.** Five years of named paid debts, 10
  customers a store, took 17 s through the API. With both stores read at
  once, the phone gave up. A shop reaches that only with years of named
  debts: the watcher stopped for years, or customers coming back daily.
- **The fix takes the same page to 3 s, and to 0.5 s once names are
  erased as a server erases them.** It reads the page's debts in a few
  queries, whatever their number. Its test counts the queries: the same
  for 2 debts as for 5 (`test_a_page_of_customers_is_read_in_the_same_queries_however_many_debts`).
- **Erased debts each take a row.** After the 2 named customers, «Списані»
  shows each erased debt alone as «Покупця стерто», up to the page's 20.
  That is the list as built: an erased debt has no phone to be grouped by
  (`credit/service.py`, `_GROUP`).

## Not rehearsed

- **«Показати ще» on «Списані»:** the older erased debts on later pages,
  not pressed.
  Pressed later that day, 72 times to the list's end, 1 460 rows, each
  press 0.2 s at most ([report](show-more-five-years-rehearsal-2026-12-20-report.md)).
- **A customer who asks to be erased at once,** on the owner's word: the
  term alone here.
- **A real shop's mix:** one day's pattern, copied, the same customers
  every day.
- **A phone in Telegram, or on a mobile network; a hosting's disk and
  CPU:** a Chromium page and a laptop.

## CI

Only documents changed, and the script, its patch and evidence beside
them: no code, script or test of the app. The fix itself goes in its own
change, with its test.

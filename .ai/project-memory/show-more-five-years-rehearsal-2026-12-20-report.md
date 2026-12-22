# «Показати ще» over five years, and the app shown again — rehearsed 2026-12-20

Baseline: `b10b81d` (main, PR #319).
Status: rehearsed on a laptop, in Docker, on 2026-12-20 from 21:41 Kyiv.
3 of 4 checks held on the third run. The miss is a finding: through the
API, a store's «Сплачені» stops at its 10 020th row.

The two runs before it are kept beside it. Each stopped or missed on the
script, not the app:
- **The first** stopped at the same `422` the third run reports, as an
  error, before the phone was opened. The walk now takes a refused page as
  a reading.
- **The second** missed S2. «Сплачені» opened again showed every page read
  before it was left, and the script then pressed 25 more on top. The
  phone's re-read was the same as in the third run: every page read again,
  51 of them, in 1.9 s, rows kept. The script now tops the list up to 26
  pages only if it shows fewer.

The app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-20-show-more-five-years/rehearsal.md),
[first](../../output/verification/2026-12-20-show-more-five-years/rehearsal-first-run.md),
[second](../../output/verification/2026-12-20-show-more-five-years/rehearsal-second-run.md),
and the script beside them.

## Why this was next

The owner's longer reads on five years were rehearsed on 2026-12-19
([report](longer-reads-five-years-rehearsal-2026-12-19-report.md)), and
written-off debts over five years on 2026-12-20
([report](written-off-over-years-rehearsal-2026-12-20-report.md)). Both
named the lists' later pages in «Not rehearsed»: ««+ ще 17» and «Показати
ще» on these screens: not pressed», and «Показати ще» on «Списані». The
user picked «Five years: «Показати ще»» on 2026-12-20.

The same pick's other half, a period chosen on the screen, was rehearsed
on 2026-12-19: a year chosen, 0.5 s
([longer reads](longer-reads-five-years-rehearsal-2026-12-19-report.md)).
It was not run again.

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
owner's phone was a headless Chromium page, a Pixel 7's screen in Kyiv's
time.

The years were made as on the written-off rehearsal (staging): one day
through the API, copied for the 1 824 days before it; both stores 150
sales a day, with the evening's work. Each day at each store 10 customers
bought on credit and paid, and 2 had a debt written off. Then the watcher
ran its erasure, as a server does every hour. At each store that left:
- «Сплачені»: 10 customers named, 14 600 debts erased;
- «Списані»: 2 customers named, 1 458 debts erased.

An erased debt has no phone to be grouped by, so each is its own row
(`credit/service.py`, `_GROUP`). That is what makes these lists long. The
sizes are the rehearsal's choice, an upper bound, not a shop's figure.

1. **S1, through the API.** Every page of MAIN's «Списані» and «Сплачені»,
   20 rows a page, as the phone asks for them.
2. **S1, on the phone.** «Ще» › «Покупці»:
   - «Списані», «Показати ще» pressed in MAIN's block until it was gone;
   - «Сплачені», pressed 25 times, to 26 pages;
   - «Інвентаризація», its «+ ще 17» pressed.
3. **S2, the app shown again.** «Покупці» left and opened again,
   «Сплачені» with its 26 pages; then the page hidden and shown, as a phone
   does when the person comes back to Telegram (`refetchOnWindowFocus`).

Each press was timed from the tap until its rows were drawn.

## What held

| Check | Held |
|---|---|
| The years: 558 450 sales over 1 825 days, 1.80 GiB | yes |
| **S1, the API.** Every row on one page, once; every named customer reached; «Списані» whole: 1 460 rows in 73 pages. «Сплачені» whole | **no**: 10 020 of 14 610 rows; the next page refused, `422`, «Input should be less than or equal to 10000» |
| **S1, the phone.** «Списані» pressed 72 times to its end, 1 460 rows, «Показати ще» gone. «Сплачені» pressed 25 times, 520 rows. «Інвентаризація» 3 rows and «+ ще 17», pressed: 20. No console errors | yes |
| **S2.** Shown again with 26 pages read: all 26 read again in 1.3 s, the rows kept in place (520 throughout), «Показати ще» held while it read. No console errors | yes |

| Reading | |
|---|---|
| MAIN's «Списані» through the API, 73 pages | first 0.38 s, the deepest 0.01 s |
| MAIN's «Сплачені» through the API, 501 pages | first 0.48 s, the slowest 1.27 s (page 358), the deepest 0.02 s |
| «Покупці» | 0.3 s |
| «Списані» / «Сплачені» drawn | 0.6 s / 1.0 s |
| Each press of «Показати ще», «Списані» | 0.1–0.2 s, the 72nd 0.2 s |
| Each press of «Показати ще», «Сплачені» | 0.1 s |
| «+ ще 17» | at once: the 20 were read with the screen |
| «Сплачені» opened again, 26 pages | 1.4 s |
| The app shown again, 26 pages read again | 1.3 s; 38 requests, none refused |

## What it shows

- **«Показати ще» stays quick to the end of a list.** A press on the 72nd
  page took as long as on the first, and through the API the deepest page
  of either list answered in 0.02 s at most.
- **A list longer than 10 000 rows cannot be read to its end.** The API
  takes an offset of at most 10 000 for a page of customers
  (`api/v1/credits.py`, `list_customers` and `list_debts`; cash and orders
  take 100 000). A store whose erased paid debts number more than that
  shows its first 10 020 rows. On the phone that is the 501st press of
  «Показати ще», so nobody reaches it by hand. The phone would then put a
  refusal in place of «Показати ще», the rows read staying (`Credits.tsx`,
  `Unread`): «Перевірте дані та поточний статус замовлення.», an order's
  words. Read from the code, not pressed. With 10 paid debts a day, a
  store passes 10 000 erased ones in under four years: a year kept named,
  then 3 650 erased a year.
  Raised the same day to 100 000, as cash's and orders' lists, in the
  change this report comes with: both lists' page after the 10 000th is read,
  and an offset past 100 000 is still refused
  (`test_both_lists_of_debts_are_read_past_their_ten_thousandth_row`).
  Not rehearsed again. The phone's words for a refused page are unchanged.
  Which lists can still show an order's words, and what they could say
  instead, wait for the owner: owner pack № 114 (2026-12-21).
  Four more lists that kept 10 000 take 100 000 since 2026-12-21: supplier
  invoices, supplier returns, borrowed goods, stock lists
  (`test_list_offsets.py`). So do the phone's three readers that stopped
  where the server did (`LAST_OFFSET` in `suppliers/findPaged.ts`,
  `suppliers/InvoiceActions.tsx`, `openings/Openings.tsx`). The catalog's
  five searches keep 10 000, and their screens stop there too.
- **Showing the app again reads every page held.** 26 pages read again in
  1.3 s; the list stayed as it was meanwhile. It grows with what was
  pressed: 51 pages took 1.9 s on the second run. That is the list as
  built (`main.tsx`, `refetchOnWindowFocus`), and it held.

## Not rehearsed

- **The phone at the 10 000th row:** 501 presses; the refusal read from
  the code.
- **Counts older than the latest 20 on «Інвентаризація»:** the server
  lists a warehouse's latest 20 (`stocktake/service.py`), so older ones
  are not offered; there is no page to press. Since 2026-12-22 there is
  ([report](older-stocktakes-2026-12-22-report.md)).
- **A phone in Telegram, or on a mobile network; a hosting's disk and
  CPU:** a Chromium page and a laptop.

## CI

For the rehearsal, documents and the script beside its evidence. The cap's
raise and its test are in the same change, with the backups' re-check.

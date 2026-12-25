# Real touches, steadier pages, tests that failed at random — 2026-12-25

Four points the user picked after #331: try the rule of the tap on simulated
phones; the pages that still jump; a review of the code changed since the
last one; and the journeys that fail for no reason. No migration, right or
rule of the shops changes.

## The tap, with real touches

The rule of 2026-12-23 — a tap presses what the finger came down on — had
been tried with Chrome's imitated touch and a mouse. Now with the touches the
system itself sends: an Android 17 web view in an emulator, and an iPhone's
(iOS 27.0) in a simulator, each in a stand-in for Telegram's window. A panel
of every kind of control was moved while the finger was down, then the app's
own screens ([what was pressed](../../output/verification/2026-12-25-real-touches/README.md)).

The rule held for every kind on both. Without it, both phones press the
button beside, the iPhone too: it had been thought to lose the tap. Around it,
Android had five cases more:

| What happened | Before | Now |
|---|---|---|
| A field pressed as the page moved | It was pressed, and the phone then put the cursor in the button beside: no keyboard | The cursor stays |
| A size low on the till, while the search's keyboard is up | The keyboard went, the menu came back over the size, and the tap was lost: the lowest 65 px of the till | The size goes in the basket |
| The app itself scrolled the page under the finger | The rule let go, and the button beside was pressed | The right one |
| A finger that came down on nothing, a button arriving under it | The button was pressed | Nothing is |
| A sheet opened by an answer under the finger | The button behind it could be pressed | Nothing is |

A date or a time pressed so opens its calendar, a list its choices. An
iPhone gives a page no way to open a list: there it takes a second tap, on
the one list the app has, in «Каса». A finger that stops a running page still
presses nothing.

Fifteen buttons of the app's sections were then pressed on Android and two on
the iPhone, with the answers 0.7 s late and the page moving under each: all
went where they should.

## Pages that jumped

| Where | Before | Now |
|---|---|---|
| «Прийшов товар», a model looked for | «Як надійшов» was pushed down by 202 px, then up again | It comes under the models found |
| «Постачальникам», «Накладні» | The ways under the lists went by up to a thousand px | They come with the list |
| «Повернути» | «Шукати там» moved at every search | It comes under the sales found |
| Choosing a supplier | The sheet grew as they came and shrank with every letter, its search with it | It stands at one height |
| A line of an old list | «Розмір» went up by 128 px as its model was found | It stands, when one model is found |

**A correction.** The jump told of before as «a delivery while a count is
running» was the search's own: the recorder names the last answer before a
move, and the count's only happened to be it.

**Left on purpose:** «Гроші», which shrinks where nobody owes. «Каса» and
«Закриття» stand at its foot; hiding them until five answers came would hold
the evening's close on a weak line, for a jump the rule already makes safe.

## The review

Everything changed since 2026-12-16, 18 files of the server and 57 of the
app, was read for faults and holes. No security gap was found. On the server,
two small faults:

- **A backup stopped at the wrong moment was later called damaged.** Were the
  server to go down between the encrypting and the manifest's rewriting, every
  night after would say the copy is damaged and tell the owner to delete it,
  though it was whole. The plaintext is deleted last now; a unit test stops
  the night at each of its five writes.
- **`check-server.sh` passed a session secret of which the API would get a
  part:** a comment after it, or a dollar sign in it. It says so now.

In the app, four, all in the rule above and its keyboard: they are the first
four rows of the table.

## Tests that failed at random

The whole set was run in CI's five parts at once, then again with every
answer of the server late by a random time up to 0.4 s. The first run showed
nothing new; the second, four journeys failing for one cause; and the files
put right, run so once more, a fault of the app's own. Safari's engine then
ran the whole set the same way, and showed the last cause but one.

| Cause | Where it could show | Now |
|---|---|---|
| A journey ending as two answers were still on their way failed with «Route is already handled»: the test driver takes its hand off every request once the first is answered | any journey with a stand-in for the server | the shared ending (`unrouted`) keeps one route of nobody's on |
| A journey lost an answer while another was still coming. That other one then told the app the server was back, and it took the outage's words away, or asked again by itself, before the journey looked | 35 places in 13 files, and 21 more through the shared `loseOnce`; four failed | the answer is lost last, after all else has come (`alone`, `lose`, `loseOnce`) |
| «Wait until nothing is asked» was no wait at all: the driver's own, once met, stays met | seven places in four files | one honest wait (`quiet`) |
| In Safari's engine a page left with a request on its way writes an error of its own, and the journeys' guard let it by — or was meant to: the driver cuts the words at the first colon, the address's, and the exception never matched | any journey that opens the page again, in the nightly run (1 of 20 of the one that failed) | matched as the driver gives it; 20 of 20 |
| **The app's:** a return to a supplier refused as more than is free; the model found again before the warehouse was read again kept the old number, «вільно 3» where one is left, for good | one journey | the sizes follow what was read last |

The last one could happen in a shop on a weak line. No goods could go wrong:
the server refuses what is not there. But the person was shown a wrong number
and refused twice.

The one journey that still fails on this stand (`backups.spec`, fourteen
nights shown for three) fails on the stand's own state: shops made earlier
left their nights in the same database. CI's is always new.

## Checks

Journeys: 1 444, eleven more. Five are taps as the page moves, five are pages
that stand still, one is the model found again.

| What | Chrome | Safari's engine |
|---|---|---|
| The whole set, five parts at once | 1 442 of 1 443 | — |
| The whole set, every answer up to 0.4 s late | 1 438 of 1 443, before the causes were put right | 1 442 of 1 444; one was then put right |
| The files put right, answers late | 417 of 418; that one was the app's fault, put right after | in the row above |
| The four that had failed, ten times each, answers late | 40 of 40 | — |
| The changed screens, final code | 417 of 417 | 316 of 316 |

What is left in each whole run is `backups.spec`; on a new database it passes
8 of 8 in both engines.

- The new journeys fail on the app as it was: each of the eleven, in
  Chrome.
- The server's unit tests: 2 204 pass. With the plaintext deleted first, as
  before, two of the five new cases fail.
- ESLint, the types, the build, Ruff, mypy: clean.
- **Not run here:** the backup's integration tests want `age`, which is not
  on this laptop. CI runs them.

## Not done

- Nobody has tapped this on a phone in a hand, nor in Telegram itself:
  [the phone card](phone-test-card-uk.md), part 5.

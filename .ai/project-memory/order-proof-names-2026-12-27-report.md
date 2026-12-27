# Journeys that stand whatever ran before, and the 22 names told by whose they are — 2026-12-27

The user's pick after #335: "Both in one batch — Order-proof the journeys
and write the lint rule for the 22 names". No screen, word, right or rule of
the shops changes; no migration; nothing on the server.

## The 22 names

**Why.** The lint of #335 refuses what the oldest phones lack by its name.
Twenty-two members it could not refuse: their names are common words, or
some other object's too. `size` is a `Map`'s since ever and a
`URLSearchParams`'s since Chrome 113 and iOS 17; the list called them
`unguarded`, and a reader had to know them.

**Now the compiler is asked whose it is.** `frontend/eslint.old-phones.rule.js`
is a rule of the project's own, `old-phones/member-of`. For `owner.member`,
`owner["member"]` and `const { member } = owner` it takes the owner's type
from the compiler and refuses the member when that type is the web's own
type of the listed name, or one built on it:

| Written | Refused? |
|---|---|
| `new URLSearchParams(q).size` | yes: `URLSearchParams.size` |
| `new Map().size` | no: a `Map`'s |
| `document.body.role` | yes: a `<body>` is an `Element` |
| `form?.rel`, the form being `HTMLFormElement \| null` | yes: one of the things it may be |
| `value.size`, the value some `T extends URLSearchParams` | yes: by what `T` must be |
| `new Response().body` | no: only a `Request`'s came late |
| `.direction` of the app's own type named `Selection` | no: not the web's |

The list is `owned` now (`unguarded` before), made by the same script as the
others. **The app uses none of the twenty-two.**

**Proved the same way as the rest.** The proof file holds six refused
forms, each let off by name, and three it must leave alone with no let-off.
Nine mutants of the rule — the rule off, the list emptied, what a type is
built on not asked, the owner not asked, the app's own type taken for the
web's, one of several not taken apart, an open type not asked, a name taken
out by destructuring not read, a name in quotes not read — each fail the
lint.

**Still not seen:** these members in a library's built code, where there are
no types; and an attribute of one element written in JSX (`<button
command>`). `role` is why the second is left out: it has been an attribute
since ever, and only the property of that name came late.

## Journeys that stand whatever ran before

**Why.** «Шукати там» (#335) passed in CI only by the order the files ran
in. In CI a file sees what the alphabetically earlier files of its part
left, never what a later one leaves; a new file, or new journeys in an early
one, change that for every file after.

**How it was looked for.** All the journey files, one at a time, in reverse
alphabetical order on one fresh seed: each file after everything the later
ones leave (`reverse-run.sh` in the evidence).

| Run | What | Result |
|---|---|---|
| 1 | 75 files in reverse, 12:24–23:02. The Mac slept from 13:00 with its lid closed | 62 files passed before the sleep and 5 after it. Seven ran across it: 46 journeys failed there, 41 of them by the 30-second limit. One more failed awake, in `backups` |
| 2 | Those eight files again, awake, on the same crowded seed | Four files clean (136 journeys). Nine journeys in four files still failed |
| 3 | 76 files in reverse on a fresh seed, with the changes below, 23:23–00:08, awake | 75 files passed: 1 455 journeys. One failed, `backups`:93, which is the stand's own (below) |

**The nine, one by one:**

| Journey | Why it failed | What was done |
|---|---|---|
| `catalog` × 6 | **Other files' leftovers.** Each typed words with nothing of the seed's model in them and chose «Лоран шоколад 70 см» among the models offered. The server offers the nearest of the catalogue, and other files' journeys add models by the dozen: the model was offered only while the catalogue was small | Fixed, below |
| `cash`:992, a blocked store's day | Its own second telling: run 1 had counted and closed that day («Сьогодні закрито о 22:08»). In run 1 it passed after everything | Nothing |
| `correct`:444, found goods | Its own second telling: it cannot be told twice on one seed, and run 1 lost it to the sleep. In run 3 it passed after everything | Nothing |
| `backups`:93 | The stand's database, where every seed adds nights (14 for 3). A fresh database, as CI's, has three | Nothing |

**`catalog.spec.ts`.** The six journeys' words begin with the model's own
now («Лоран шоколад для перевірки …»), as three journeys of the file already
typed. The journey of the proposal's screen at 360 px also stages its list
as not cut: see the next point. On the crowded seed where six failed, and
alone on a fresh one: 40 passed each.

**Found on the way, in the app, and not changed: a catalogue of more than
200 models always has its list cut.** The server ranks every model of the
network against the words and keeps 201 (`matching.py`, `_POOL_LIMIT`); with
more than 200 models every proposal therefore says «Список кандидатів
обмежено. Не обирайте товар лише через схожість назви.», and gives
«Показано обмежену вибірку…» as its reason in place of any other. A shop's
real catalogue is past 200. Two things follow, both for the owner or the
user to weigh, neither decided here:

- the warning is on every proposal, so it warns of nothing;
- at 360×640 the plate pushes the first model offered under the docked
  «Підтвердити» (the model's button from 545 px, the dock from 496 px), so
  "the words, the first model and the button in sight" (audit 2026-11-24,
  goods P1-1) holds only on a small catalogue.

**The night's run was red on 2026-12-27, and why.** Safari's engine lost one
navigation of its own accord («WebKit encountered an internal error») inside
«Оля»'s day at «Каса» (`cash.spec.ts`), the one group of journeys told as a
single story. The night tells a failed journey again, twice; this story
cannot be told again on the same database — the day is already counted —
so both retries failed. Now every journey's page asks once more for a
navigation lost so (`patient` in `fixtures.ts`): the same address, once; a
second loss and any other failure stay the journey's. `fixtures.spec.ts`
holds it, and four mutants are each caught.

## Checks

Evidence: `output/verification/2026-12-27-order-proof-names/`.

| Check | Result |
|---|---|
| `npx eslint . --max-warnings 0` | exit 0 |
| `npx tsc --noEmit -p .` | exit 0 |
| Prettier, on the new files and those it owns | clean |
| `npx vite build` | exit 0; every built file the same as main's (SHA-256) |
| The rule's mutants | 9 of 9 fail the lint |
| The lint's earlier mutants (#335), with the new rule in the config | 11 of 11 fail the lint |
| `e2e/catalog.spec.ts`: on the crowded seed where six failed; alone on a fresh seed | 40 passed; 40 passed |
| `e2e/fixtures.spec.ts` | 2 passed |
| The patient page's mutants | 4 of 4 caught |
| CI's own check of the parts (`sharding.ts --check`), of 5 and of 8 | exit 0 |
| All 76 files in reverse order on one fresh seed, awake | 1 455 passed, 1 failed (`backups`:93, the stand's) |
| Backend unit tests that read the repository, the new files in a temporary index | `test_config.py` 47 passed; seventeen other files 723 passed |

Not run: Safari's engine (the night's run does), the backend's integration
tests (nothing of the server changed).

## Not done

- **What a catalogue past 200 models should say** — the warning on every
  proposal, the first model under the dock at 360×640. Found, written into
  [known risks](known-risks.md), put to the user.
- **«Оля»'s day still cannot be told twice.** One cause of a failed night
  is gone; any other failure inside the story fails the night as before.
  Giving the story a store of its own at each telling is a change to the
  seed.
- **That Safari's engine opens the address at the second asking** is how
  the engine is known to behave, not something seen here: the loss cannot
  be made to happen. The night's runs will show.
- **`backups`:93 on the stand.** It needs a database seeded once.
- **Nothing runs the journeys in another order again by itself.** The
  runner is in the evidence; a run takes 45 minutes with the Mac awake.
- **An attribute of one element in JSX, and a library's use of the 22
  names**, as above.

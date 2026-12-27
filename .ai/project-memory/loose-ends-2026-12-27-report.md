# Loose ends — 2026-12-27: what the oldest phones lack kept out of the scripts, and a journey that stands alone

The user's pick after #334, of three offered: "Loose ends batch — Guard
scripts against too-new web APIs; make one journey stand alone". No screen,
word, right or rule of the shops changes; no migration; nothing on the
server.

## What the oldest phones lack

**Why.** On 2026-12-26 an Android web view of 95 took `inert` and did nothing
by it. The app is served from Chrome 93 and iOS 15.4 (`target` in
`vite.config.ts`). The compiler's own ES2022 keeps the language's newer
methods out of the app's code; of the web's it knows every one, whatever its
age. Two names were refused by hand, `AbortSignal.timeout` and `.any`, and
nothing at all read a library's code.

**The lists.** `frontend/eslint.old-phones.js`, made by
`frontend/scripts/old-phones.mjs` — not written. It reads MDN's
browser-compat-data (8.1.14) and asks the project's own compiler which of
the names the code could use at all. A name is listed when the compiler
would take it and Android's web view or Chrome of 93, or iOS 15.4 in the
browser or in a web view, does not have it. A Mini App runs in a web view,
so what only the web view lacks is here too: `navigator.share`,
`Notification`.

| List | Names | Refused by |
|---|---|---|
| Globals — `structuredClone`, `requestIdleCallback`, `CompressionStream` | 203 | `no-restricted-globals`, and as `window.…` |
| A member of a global — `URL.canParse`, `navigator.share`, `document.startViewTransition` | 135 | `no-restricted-properties`, the two together |
| A member by its name alone — `.checkVisibility`, `.requestSubmit`, `.showPopover` | 79 | `no-restricted-properties` |
| Events never sent — «scrollend», «beforetoggle»; on an iPhone «contextmenu», «wheel» | 36 | `addEventListener`'s first word, `.on…`, React's `onScrollEnd` |
| Attributes taken and nothing done by — `inert`, `popover` | 2 | a JSX attribute, `setAttribute`, `toggleAttribute` |
| Made only of late — `new CSSStyleSheet()` | 1 | `new …` |
| The language's own — `.findLast`, `.toSorted`, `Object.groupBy` | 50 | the built files only: the compiler keeps them out of the app |

**What the lint found in the app: three uses, each already safe.** Each is
now let off on its own line, by name, with the reason:

- `inert` on the screen behind a sheet (`shared/Sheet.tsx`) — the fallback of
  2026-12-26 stands in where an engine does nothing by it;
- `showPicker()` in the tap rule (`shared/press.ts`) — tried, and the `catch`
  is the phone that has none;
- «wheel» in the tap rule — a mouse's, which an iPhone never sends; a
  finger's scroll comes as `pointercancel`.

`shared/timeout.ts` was let off as a whole file; it is one line now, like
the others.

**The lint proves itself.** `src/shared/old-phones.proof.tsx`, never
imported and so never built, holds one refused use of each kind, each let
off by name. A let-off that lets nothing off is an error from now on
(`reportUnusedDisableDirectives`), so a list emptied, or one rule's list
taken over by another's — two blocks of the config set
`no-restricted-syntax` for the same files — fails the lint.

**The built files, the libraries' among them.** A new journey in
`e2e/start.spec.ts` reads every script the page names, and every script
those name, for the same lists and the language's own. It holds exactly:

- in the app's own files, the four names of the three uses above and
  `AbortSignal.timeout`;
- in the libraries' file, nineteen names, all React's: asked for first
  (`typeof reportError`, `typeof navigation`, `'movementX' in event`), a
  hint handed on from a prop (`fetchPriority`), or a word in a table of
  attributes and events, or in an error's text.

A name added by a later version of a library fails the journey, and so does
a name left on the list that no file holds any more.

**Nothing unsafe was found,** in the app or in the libraries.
`timeout.ts`'s own `abort(reason)` gives no reason before Chrome 98; the app
goes by `signal.aborted`, not by the reason, so nothing changes there.

**The floor is said once more than before, and held.** The script that
makes the lists says Chrome 93 and iOS 15.4, the lists carry it to the
lint's words, and a journey fails when `target` in `vite.config.ts` says
otherwise.

**What a phone runs is the same.** Every file of the build is the same as
main's, byte for byte: the changes in `src` are comments, and the proof
file is never imported.

**What this does not see** is in [known risks](known-risks.md): members
named by a common word (22, listed in the file as `unguarded` then and
`owned` since), an argument
or an option an older engine does not take, a library's use judged once by
a person, and MDN's own mistakes.

## The journey «Шукати там»

`steady.spec.ts`, «a return: «Шукати там» comes under the sales once they
are read». It failed on 2026-12-26 in a run of thirteen files and passed
alone.

**It stood on the server's own lists, and so on what other files had sold
that day:**

- on a fresh seed the seller's store has no sale at all — the offer came
  inside the blank tag, and «under the sales» was not tried;
- after a file that sold «Лоран», that sale stood at another place in the
  search's answer than in the store's list, and the journey took it for a
  row the offer had moved. Seen again on purpose: six files, then the
  journey — `moved under a finger`, «Оформити повернення: Лоран шоколад
  70.0 см · M, 01:57».

**Now the store's sales are the journey's own,** three of them, one all come
back, and the search finds the same three: only the offer is new. It also
holds the offer under the last sale. Two mutants of the screen, the offer
shown while the search is read and the offer over the sales, are each
caught.

## Checks

Evidence: `output/verification/2026-12-27-loose-ends/`.

| Check | Result |
|---|---|
| `npx eslint . --max-warnings 0` | exit 0; before the three let-offs, exactly those three errors |
| `npx tsc --noEmit -p .` | exit 0 |
| Prettier, on the new files and those it owns | clean |
| `npx vite build` | exit 0; nine files, each the same as main's (SHA-256) |
| Lint mutants: a list emptied, a rule dropped, one list over another's | 11 of 11 fail the lint |
| `e2e/start.spec.ts`, fresh seed | 15 passed |
| Built-files journey's mutants | 8 of 9 caught; the ninth — only the files the page names read — changes nothing today, the page names all six |
| The floor's mutants: the build's moved alone, the lists' moved alone | 2 of 2 caught |
| «Шукати там» as it was, after six other files on one seed | failed, as on 2026-12-26 |
| «Шукати там» now: alone on a fresh seed; after the same six files | 1 passed; 1 passed |
| Its mutants: the offer while the search is read, the offer over the sales | 2 of 2 caught |
| `e2e/steady.spec.ts` alone | 26 passed |
| `start`, `steady`, `till-tray` together, on the crowded seed | 55 passed |
| Backend unit tests that read the repository, the new files in a temporary index | `test_config.py` 47 passed; sixteen more files 528 passed |

Not run: the whole of the journeys and Safari's engine (CI's), the
backend's integration tests (nothing of the server changed).

## Not done

- **A run on an old engine.** This batch reads names. The web view of 95
  was run on 2026-12-26, and what a phone runs has not changed since.
- **The 22 `unguarded` members, and arguments and options.** A type-aware
  rule could tell `URLSearchParams.size` from a `Map`'s; it is a rule of
  its own to write and keep. *Written the same day: the list is `owned`
  now, and the [next report](order-proof-names-2026-12-27-report.md) has
  it. Arguments and options are still not read.*
- **Why CI has passed «Шукати там» so far** was not looked into: which
  files share its part of the run, and in what order, kept the lists as
  the journey needed them.
- **The whole run of journeys, Safari's engine:** CI runs them.

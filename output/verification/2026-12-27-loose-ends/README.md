# Loose ends — 2026-12-27

What stands behind the [report](../../../.ai/project-memory/loose-ends-2026-12-27-report.md).

- `built-files-same.txt` — every file of the build, from main's sources and
  from this branch's: the same, byte for byte. The batch changes what is
  checked, not what a phone runs.
- `built-files-scan.txt` — which of the lists' names the built files hold:
  four in the app's own, React's in the libraries'.
- `mutants.txt` — what every mutant below came to.
- `mutants98.py.txt` — eleven ways to blind the lint (a list emptied, a rule
  dropped, one rule's list taken over by another's): each fails the lint,
  through the proof file's let-offs.
- `mutants99.py.txt` — nine changes against the journey that reads the built
  files: eight caught; the ninth, reading only the files the page names, is
  no change today, when the page names all six.
- `mutants101.py.txt` — the build's floor moved alone, the lists' floor moved
  alone: each caught.
- `there-before.sh.txt`, `there-before.txt` — «Шукати там» as it was, run
  after six other files on one fresh seed: `moved under a finger`.
- `there-after.sh.txt`, `there-after.txt` — the same six files, then the
  journey as it now is, then the three files this batch touched.
- `mutants100.py.txt` — the offer shown while the search is read, and the
  offer over the sales: each caught by the journey.

The lists themselves are made by `frontend/scripts/old-phones.mjs`, which
reads MDN's public compatibility data; nothing of MDN's is kept here but the
versions in `frontend/eslint.old-phones.js`.

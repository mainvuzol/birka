# The release checklist swept — 2026-12-03

Baseline: `9bb83828` (main with #260, the hot path's reading).
Branch: `docs/release-sweep-1203`. Chosen in chat after #260: check every
row of the [release checklist](release-checklist.md) the agent can prove
itself (1–14, 22, 27) against what changed since it was last checked,
refresh the stale ones, and rerun what a row needs.
Status: rows refreshed, one journey extended and its mutants caught, the
runbook given `0041`, an independent check's findings acted on. Not
committed.

## What each row says now

| Row | Last checked | Verdict | What was done |
|---|---|---|---|
| 1 | 2026-10-01 | holds | The gate tests are where the row says; #258 only extended `shelf.py`. |
| 2 | 2026-10-11 | **stale, refreshed** | Ten flows or ways in since, from a sale's return from its receipt (2026-10-15) to a new model from the empty search (2026-11-08), each named with its report. The kept commands answered to whoever lost the right are split: the owner's rule (2026-10-18, 10-21, 12-01) and the extension of 2026-12-02, ours, for the owner to confirm. |
| 3 | 2026-12-02 | holds | 1371 journeys; the outside-text journey grew a step, not a journey. |
| 4 | 2026-10-08 | holds | `backend` on PostgreSQL 17 with compose's initdb, on pull requests and pushes to main. |
| 5 | 2026-10-01 | holds | `restore-drill` restores at head (`0041`); passed on main at `9bb83828`. |
| 6 | 2026-10-01 | holds | CI's step for the owner's section and `backups.spec.ts` still cover a failed night, a stopped schedule, a server never backed up. |
| 7 | 2026-10-01 | holds | `scripts/people.py` unchanged since 2026-10-03. |
| 8 | 2026-10-04 | **stale, refreshed** | `POST /sales` changed four more times (2026-10-08, 10-15, 10-16, 12-01) and the catalogue read twice (10-15, 10-17); it points to row 22's reading of 2026-12-03. |
| 9 | 2026-10-01 | **no longer true as it stood, rewritten** | See below. |
| 10 | 2026-10-15 | **stale, refreshed** | The count is `till-taps.spec.ts`'s since 2026-10-30 — 3, 3 with two warehouses, 5 paid in parts — run again at `9bb83828`: 4 of 4 passed. `till-search.spec.ts`, which the row cited, names three taps but counts none. The two taps from opening that «Сьогодні» first adds are named as the owner's reading they are. |
| 11 | 2026-10-10 | holds | `require_runtime_secrets` refuses a missing bot token or a short session secret; the docs are off in production. |
| 11a | 2026-10-10 | **stale, refreshed; a gap narrowed** | The body check's evidence is GitHub's `edge` job on every change since 2026-10-28, last on main at `9bb83828`; nothing takes a larger body. "On every screen" had no journey on «Сьогодні»: its search is read whole now, its day still is not, and the row says so. |
| 11b | 2026-10-03 | holds | «Щось пішло не так», «Перезапустити», the request's number, `/ready` and compose's healthcheck. |
| 12 | 2026-10-10 | holds | The kept commands' exception (#257, #258) waives a right only; a store not theirs or not trading still refuses. |
| 13 | 2026-10-09 | holds | `infra/` unchanged since the digests (2026-10-10); 10 MB × 5 and a memory limit on all six services. |
| 14 | 2026-10-11 | **stale, refreshed; a gap closed** | The runbook stopped at `0040`; `0041` (2026-10-16) is head. Its update, going back by the code alone and by its downgrade are written now, read from the migration and the code before it, not rehearsed. The runbook's «Резервні копії» under «Ще» and its «Борги» are named as the app shows them now. |
| 22 | 2026-12-03 | holds | Taken with #260. |
| 27 | 2026-10-10 | holds, evidence added | The erasure behind «⋯» in «Покупці», and an erased customer never shown by «Сьогодні»'s search, both with journeys since. |

## Row 9: six sellers in CI

The row said six sellers asking back to back stay within budget in CI, by
as little as 3 %. CI's `hot-path` job, read in the last 195 runs that
finished it (2026-11-07 to 2026-12-02, UTC), on GitHub's four-CPU runner:
- the five one-seller cases, which CI gates, never failed: ten times or
  more inside their budgets at the median, 3.8 times at the worst run;
- the reads by six sellers went over 300 ms — the search in 128 runs,
  every warehouse in 121, the plain read in 84; about half the runs since
  the harness let idle connections go on 2026-11-17;
- the sales by six sellers stayed within 500 ms but once (the same coat,
  523.2).

Mostly the runner's noise: the same code reads 114 to 368 ms, #260 (docs
alone) was the ninth worst, and the laptop's release reading at head has
the search by six sellers at 91.2 ms. But the reads did grow since
2026-10-01, on the laptop too. What it means for the runbook's "2 vCPU"
estimate was left open here: no reading had been taken on a machine of
the server's size ([hot path report](hot-path-budget-report.md#update--2026-12-03-cis-six-sellers-over-195-runs);
[known risks](known-risks.md)). *(Taken the same day after the sweep, on
the server's own stack pinned to two CPUs:
[report](hot-path-budget-report.md#update--2026-12-03-the-servers-own-stack-on-two-cpus).)*

## Going back across `0041`

Read from the migration and the code before it (`911bcd39^`):
- the code before it leaves the new column to its default, and refuses a
  first days' mark from a page of the new version: its sale's and its
  return's or payment's marks take no field they do not know;
- it reads the first days' paper already typed as an outage's: the column
  it ignores is the only difference, and the database keeps the first
  days' mark only beside the outage's;
- a phone still keeping a first days' sale, return or payment is held:
  the new page left open is refused on resending; reopened on the old
  build, the page cannot read it (its checks of a kept mark know only the
  outage's fields) and holds its other operations, until the upgrade;
- the downgrade refuses once any row carries the mark.

## The outside-text journey on «Сьогодні»

`outside-text.spec.ts` now opens «Сьогодні» as whoever reads the report,
types the model's mark into its search, waits for both its reads, finds
the model in «Товар» by its marked name and colour, and reads the whole
screen with the customer's marked name. Run three times on the unchanged
tree, all passed; two ways of breaking it, each caught by the new step
([mutants](../../output/verification/2026-12-03-release-sweep/outside-text-mutants.txt)):
- the search's model row drawn without `visible()` — «Товар» never shows
  the marked name; only this step could catch it;
- a customer's row drawn without it — the row is shared with «Покупці»,
  whose step already caught it; the new one fails first.

A first version read the screen before the goods' read answered, and the
first mutant passed: the marked name it found was the customer's goods.
Waiting for both reads, and finding the name inside «Товар», fixed it.

## Review

An independent check of every added claim against its source found, all
acted on:
- going back across `0041`: the old build, reopened, cannot read a kept
  first days' command at all — the entry said it stayed kept;
- row 2 mixed the owner's rule with our extension, and dated «Сьогодні»'s
  news a day early;
- row 14 counted three migrations since 2026-10-11 (two), and missed the
  runbook's five edits since and its stale «Борги» and «Ще ⚠»;
- row 9 and the report: ten times' headroom held only at the median; six
  sellers' sales were read from one case only (the same coat went over
  500 once); the harness changed inside the window; "the runner's, not the
  code's" overreached;
- row 11a still claimed every screen, though «Сьогодні»'s day is read by no
  journey; row 10's reading was worded as if «Сьогодні» were it; dates in
  UTC and of the reports, not the merges.

It recomputed every figure from the evidence and found them right, and
spot-checked rows 5, 7, 11, 11b, 12 and 13: they hold.

## Evidence

- [`output/verification/2026-12-03-release-sweep/`](../../output/verification/2026-12-03-release-sweep/):
  `till-taps.txt` (row 10), `outside-text-mutants.txt` (row 11a),
  `ci-hot-path-p95-runs.jsonl` and the script that read it (row 9).
- CI on main at `9bb83828`
  ([run](https://github.com/mainvuzol/birka/actions/runs/46987904273)):
  every job passed, `e2e`'s 1371 journeys among them.

## Not covered here

- **The per-person limit** (row 11a: 300 requests a minute, 20 heavy)
  rests on the 2026-10-10 measure over 265 journeys. «Сьогодні» opening
  first and the till's search reading the other stores came after; nothing
  says it is stale, and re-measuring it needs the whole suite's requests.
- **Going back across `0041`** is written, not rehearsed.
- **«Сьогодні»'s day itself** — what waits, the news — is read by no
  journey: only its search, where the planted text is found.
- **CI on main** went from green on 2026-11-29 (`064901d6`) to green
  again at `9bb83828`; between, a backend timing flake, the npm audit fixed
  by #258's lock, one journey's measure (`design-system.spec.ts:1663`) and
  a run cancelled, none looked into here.

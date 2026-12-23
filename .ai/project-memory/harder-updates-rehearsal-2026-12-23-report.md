# Two harder updates, by the Ukrainian page — 2026-12-23

Baseline: `d085b0d` (main, PR #327). Status: rehearsed on a laptop, in
Docker, the blocks taken from [the administrator's page](server-update-uk.md)
as printed. Every check held on the last run of each part: 28 for
[an update that moves the sorting rules](../../output/verification/2026-12-23-harder-updates/rules.md),
20 for [the next release, with a migration](../../output/verification/2026-12-23-harder-updates/next.md).
No code changed. Both guides' advice on the sorting rules did.

## Why

The user chose it after PR #327. The rehearsal of 2026-12-22 had only changed
the version in PostgreSQL's catalogue, and the Ukrainian page had never been
followed across a migration nor met a `REINDEX` that refuses.

## The sorting rules, moved for real

A shop installed on PostgreSQL 17.0 (`postgres:17.0-alpine3.19`, ICU 74.1)
was updated to the release's own 17.12 (ICU 78.3).

**What moved between the two** ([figures](../../output/verification/2026-12-23-harder-updates/compare_rules.txt)):
1 769 of the 78 878 characters, none of them a letter, a digit or a sign a
shop types; 200 000 made-up names (Ukrainian, Latin, mixed, with signs) keep
their order. What moved is rare: `₨`, the old Roman `ↂ`, Chinese characters
and other scripts' old numerals.

**One such name is enough.** With a model «Лоран ₨» and another «Лоран ↂ» in
the shop, the index of names was wrong after the update, and looking through
it missed «Лоран 1» and «Лоран 9» too: they were in the table and not found.
«Лоран шоколад» and «Лоран ґранатовий» were. The app said it was ready
throughout; the page's question answered `f`.

**A name written meanwhile was written twice.** The unique index did not
refuse a second «Лоран ₨», and the page's `REINDEX` then did. Back by the
code alone, the shops worked. With the second one taken away, the same block
ran on the previous release, then the update and the block once more: every
index held and every name was found.

## What the guides had wrong

1. **«Two rows are the same by the new rules».** They cannot be: PostgreSQL
   tells apart any two texts that differ by a byte. A refusal means one name
   was written twice while the index was wrong. PostgreSQL's last line says
   which; the guides now say to read it, and the Ukrainian one to send it.
2. **«The same night».** Every hour the shops work on a wrong index is a
   chance to write a name twice. Both guides now say: at once, before the
   shops work.
3. **Going back was the end of the advice.** On the previous release the
   question answers `t`, though what was written by the new rules stands
   where they put it. The runbook now has the four steps, as rehearsed.

## The next release, with a migration

No release after `0041` exists yet, so one was made for this: `0042`, a
column more.

| Part | What held |
|---|---|
| Its migration fails | the block stops there; the database is unchanged and the old version sells on; the code put back by «Лише код» |
| The update | the schema at `0042`, nothing lost |
| Back by «Лише код» | the old code works on `0042`, says it is ready, sells |
| Back by «Код і схема», something written that only `0042` holds | the downgrade refuses and says why; the new version works on |
| The same once it is let go | the old code on `0041`, nothing lost |

**One thing to know:** after going back by the code alone the schema stays
new, so the copy made before the next update names `0042`, not `0041`. The
page's «newest before the update» would then take the schema nowhere, and the
old code would work on the new schema, as it did before. Nothing is lost.

## Not rehearsed

- **A real server**, `ssh`, and an administrator reading the page.
- **A shop's own names.** Nobody has seen them; if none has a rare sign, a
  move like this one changes nothing for it. The question is asked anyway.
- **PostgreSQL 18.** Its files are another format; that is a move of its own.
- **The third way back**, «Усе з копії», after either update: it was
  followed on 2026-12-22 on an update without a migration
  ([report](launch-guide-uk-report.md)).

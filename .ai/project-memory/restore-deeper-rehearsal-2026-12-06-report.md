# Going back whole with the people first, a customer erased whose debts were then paid, and restoring with the old database gone — rehearsed 2026-12-06

Baseline: `1ab38c20` (the two rehearsals, merged as PR #269).
Status: rehearsed end to end on a laptop, in Docker. One server went from
`7d6835db` (schema `0040`) to main, was changed on the owner's word, and
went back whole by the server runbook's block as it prints it, the people
first. It went forward again, ran a night, was changed again, and was lost
unread; a new server was restored from the owner's computer with only what
the owner remembered, and then the rest. Every command and every check
held (26).

Two findings, both written into restoring for real (backup runbook) and
the risk register. Neither needs a change to the app.

- **A customer erased since the night whose debt was paid off since stays
  named.** The restore brings the debt back open, its payment lost with
  the night; step 7's «Стерти дані покупця» is refused («Борг ще не
  закрито…»), and the name stays in «Покупці», the sellers' too, until the
  payment is recorded again. How a payment lost with the night is recorded
  again is a question for the owner (below).
- **With the old database gone, what the owner forgets mostly shows, but
  not a sign-out.** `scripts.people list`, run before the start, showed a
  grant, a removal and a role the owner forgot; «Магазини» a store's
  state; «Покупці» an erased name among the rest. A lost phone's sign-out
  has no line anywhere. Step 8 now says to read the list to the owner and
  to ask about lost phones.

Evidence: [the run](../../output/verification/2026-12-06-restore-deeper/rehearsal.md)
and the script beside it. Branch: `docs/restore-more-1206`.

## Why this was next

The user chose it on 2026-12-06, while the second store's drawer waits
overnight for 06:00 Kyiv. Three cases were listed as not rehearsed on
2026-12-05 ([report](restore-erasures-access-rehearsal-2026-12-05-report.md)):
- **going back whole on the same server** (the server runbook's way 3)
  with step 8's people first: its block had been edited, not run;
- **a customer erased after the night whose debt was then paid or
  changed:** the two erased then had paid in full before the night;
- **the old database gone:** the owner repeats what they remember. Only
  the listing from the old database had been run.

## How

One script (`rehearse_restore_deeper.py`, beside the evidence) runs the
runbooks' blocks, each in `/bin/sh -e` from the server's `infra/`. It takes
the install's shell, the phones and the shop from the second store's
rehearsal of 2026-12-03. Going back whole runs the block **as the server
runbook prints it**: read from the runbook, with this server's path, its
volume and Caddy's loopback port put in, and cut at its two `# here` lines.
What those lines ask was done between the parts: steps 7's and 8's queries
while the database can be read, then step 8's people, the sign-out first,
before `up -d`.

It ran in its own compose project, `birka-restore-check`, with Caddy on
the loopback ports 58180/58543. The drawer rehearsal waits in
`birka-edge-check` until 05:30 Kyiv, and this one kept out of its
project, its ports and its volumes. The script refuses to start
between 05:00 and 07:30 Kyiv. Its images were removed at the end; the build
cache stays.

The people, on `MAIN` (Магазин на Ринку):
- Оксана, Дарина and Ніна, sellers; Оксана's phone is lost first, Ніна's
  later;
- Лариса, its manager;
- Віра, given `MAIN` only after the last night.

The shop, at `7d6835db` (main on 2026-10-16, schema `0040`): an opening
list approved; Лоран шоколад and бежевий delivered; three sales in parts,
of 2 000 with 500 paid. Марія Пізня paid hers off. Ірина Винна, one phone,
owes 1 500 on each of two.

## What held

| Part | What was done | What held |
|---|---|---|
| The old release | Installed at `7d6835db` (`0040`); the owner, the stores, the four people; the shop through the API | Марія's debt closed; Ірина's two open, 1 500 each; Оксана's phone signed in. |
| A new version | "A new version"'s block whole; its first line took the backup (8.9 s) | The API runs main (`1ab38c20`) on `0041`. |
| Since that backup | Ірина paid off her first debt; the owner erased her on request («erased 1, still open 1»: the open one keeps her); she paid off the second; erased again («erased 1, still open 0»). Марія erased. On the owner's word: Оксана's phone signed out; Дарина taken out of `MAIN`, the last store she had; Ніна given `SECOND`; Лариса made a seller. `SECOND` blocked; one more sale | Each held on the server being left: the lost phone refused (401), Дарина cannot sign in, Ніна has `SECOND`, all three debts closed with no name. The owner's computer collected the backup; it was opened with the owner's key, its SHA-256 equal to `archive_sha256`. |
| Going back whole, as printed | The block read from the server runbook, cut at its two `# here` lines. To the first (5.3 s): the state being left backed up, `7d6835db` checked out and built, the API and the watcher stopped. There: step 7's first query (three erasures, Ірина's two among them) and step 8's (the sign-out, the removal, two grants, the block, in that order). To the second (6.9 s): the database removed and restored, its rights. There: step 8's people, the sign-out first, with `7d6835db`'s `scripts.people` (3.9 s). The end: `up -d`, readiness (2.9 s) | The API runs `7d6835db` on `0040`. **From the first answer** the lost phone was refused, its «Покупці» too; Дарина could not sign in; Ніна had both stores. The ledger is the backup's: the later sale gone, Ірина's two debts open again, 1 500 each, with her name. |
| Step 7, the rest | The names of the three listed read on the restored database; «Стерти дані покупця» pressed on each, as step 7 says | Марія erased again. **Ірина's two refused**, each open again: «Борг ще не закрито: дані покупця з нього не стирають. Коли його закриють, стерти можна так само.» Meanwhile «Покупці» read «Ірина Винна» for the owner and for Ніна, a seller. With both payments recorded again (the owner, through the API), one press erased her from both debts («erased 2»), and a second erased nothing more. `SECOND` blocked again on «Магазини». |
| Forward, a night, changes | "A new version"'s block again; Олена Нова's debt paid off; cron's command by hand. Since the night: Ніна's phone signed out, Ніна taken out of `SECOND`, Віра given `MAIN`, Лариса a manager again; `SECOND` trading again; Олена erased on request; one more sale | Each held. The owner's computer collected the night. The server was then lost with its volumes, **nothing listed on it**. |
| Restoring, the old database gone | Steps 1–5 on a new server at main. The owner remembered only Ніна's lost phone: signed out before step 6. Then, still before it, `scripts.people list` read to the owner; then `up -d` | The night's stock and sales are back, the later sale is not. Ніна's phone refused. **What the owner forgot showed:** the list had Ніна a seller of `SECOND` and Лариса a seller, and no Віра (refused at sign-in); «Магазини» had `SECOND` blocked; «Покупці» had «Олена Нова» among three «—». Made again: Ніна out of `SECOND`, Віра in `MAIN`, Лариса a manager, `SECOND` trading, Олена erased. A sale recorded (201). |

The first run held too (`first-run.md`); its check of the people's list
read who could open what, not the list's own lines, so the check was made
to read the lines and the script was run again. Each run took about two
minutes: every build came from the build cache.

## Findings

**A customer erased since the night whose debt was paid off since stays
named.** Erasing on request is refused on an open debt by design (owner,
2026-10-09, reading C-c): the customer's open debts keep them. After a
restore, a debt paid off since that night is open again, its payment lost
with the rest of that day. Restoring's step 7 said to find the name and
press «Стерти дані покупця» again; for such a debt the press is refused.
The name stays readable in «Покупці» to the owner and the store's sellers
until the payment is recorded again. Then one press erases the
customer from every closed debt under the phone. Step 7, the server
runbook's going back whole and the risk register now say so. How the
payment is recorded again is not the agent's to decide (below).

**With the old database gone, a forgotten sign-out shows nowhere.** The
runbook said only that the owner repeats what they remember. On the
restored server, before step 6, `scripts.people list` shows each person's
role in each store as the night left them, and who was taken out. Read to
the owner, it showed each forgotten grant, removal and role change.
«Магазини» showed the store's state, and «Покупці» the erased name among
the rest, for the owner to recognise. A sign-out is a session ended and
has no line in the list: a lost phone the owner forgets works again for as
long as its session lasts (12 hours by default). Step 8 now says to read
the list to the owner before step 6 and to ask whether any phone was lost
since the night; the risk register says a sign-out shows nowhere.

## A question for the owner

**How is a debt payment lost with the night recorded again after a
restore?** Everything written after the night is lost, at most a day, by
the policy. The runbooks do not say whether what was lost is recorded
again, by whom, or with which mark. For most of it the shop can live with
the loss. For a customer who asked to be erased, it cannot: until the
payment is recorded again, the debt stays open and the customer stays
named. In this rehearsal the owner recorded it again as an ordinary
payment, which made the erasure possible. Whether that is the way, or a
mark like «з паперу» should be used, is the owner's to say.

## Not rehearsed

- **A customer erased since whose debt was returned, not paid,** since the
  night: the same shape (open again until recorded again), not run.
  Rehearsed on 2026-12-07: open again until the return is made again
  ([report](restore-gaps-rehearsal-2026-12-07-report.md)).
- **A forgotten sign-out, run:** the list's lines were read, and the lost
  phone working again after a restore was rehearsed on 2026-12-04; the two
  together were not run. Rehearsed on 2026-12-07
  ([report](restore-gaps-rehearsal-2026-12-07-report.md)).
- **The old database gone on the same server** (going back whole after a
  failed disk): only a new server was restored. Rehearsed on 2026-12-07
  ([report](restore-gaps-rehearsal-2026-12-07-report.md)).
- **Pages:** the phones were the API through Caddy, as in the restore
  rehearsals before.
- **A real server, a real phone in Telegram:** release checklist, row 20.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

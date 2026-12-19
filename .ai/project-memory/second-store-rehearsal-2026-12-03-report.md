# The install beyond the main store, rehearsed — 2026-12-03

Baseline: `3160b00e` (the update and going back, merged as PR #265).
Status: rehearsed end to end on a laptop, in Docker. The rehearsal covered
the server runbook's steps 6, 7 and 9 for:
- the second store and its people;
- a manager in one store and a manager in every store;
- the second store's own warehouse (`--with-child-warehouse`), added by a
  later seed, and its opening list (Q5).

Every command held. The server did what the runbook says of the second
store and its own warehouse, as far as it was tried (below). Four things in
the guides were fixed:
- **Step 7** now gives the roles the second store's own warehouse needs, in
  both guides. Before, step 6 sent the administrator there, and step 7
  showed only a seller in `MAIN`.
- **Step 6** now says the flag may come on a later run, once the shops
  trade.
- **Step 6** now also says to keep the first run's `--org-name` exactly when
  the seed runs again. This came from the review after the run, not from
  the run.
- **The Ukrainian guide's step 9** now says who fills and who approves that
  warehouse's list.

Evidence: [the third run](../../output/verification/2026-12-03-second-store-rehearsal/rehearsal.md),
with the first two runs and the script beside it.
Branch: `docs/second-store-rehearsal-1203`.

## Why this was next

The user chose it on 2026-12-03, after PR #265. The install was rehearsed
twice, on 2026-10-09 ([report](install-rehearsal-report.md)) and earlier
today ([report](install-restore-rehearsal-2026-12-03-report.md)), with the
main store alone. Today's report listed what lies beyond it as not
rehearsed:
- `SECOND` and a manager's role;
- a child store's own warehouse and its list.

The owner said on 2026-10-01 that both stores sell from one shared
warehouse (release checklist, "decided not to block the release"). The
second store's own warehouse is the runbook's way in for when that changes.

## How

One script (`rehearse_second_store.py`, beside the evidence) ran the
runbook's blocks, each in `/bin/sh -e` from the server's `infra/`, in a
shell that has not read `.env`. It takes the log, the server's shell and the
signed sign-in from the install rehearsal's script of the same day.

**The server:** main at `3160b00e`, installed by steps 1-4 as written. The
install rehearsal of the same day ran them with every check; this run
checked only the migration, the app's role, readiness and the API's
database role. Steps 8 and 8a, backups and being told, were rehearsed that
morning and were not run.

**The people:**
- the owner;
- Оксана, a seller in `MAIN`;
- Тетяна, a seller in `SECOND`;
- Галина, a manager in every store (`--all-stores`);
- Ліна, a manager in `SECOND` alone.

**Stand-ins, where a laptop is not a server:** the same as the install
rehearsal's:
- a clone of this checkout for `/srv/birka`;
- an override file in `COMPOSE_FILE` that keeps the containers on an
  internal network, with Caddy alone on this Mac's loopback;
- Caddy's own certificate, accepted with `curl -k`;
- the tests' fake bot token.

The app was used through its API, through Caddy, as its screens call it,
with a signed sign-in for each person.

**Three runs:**
1. **The first stopped at the child list's approval,** on the script's
   mistake, not a check. To ask the network-wide owner for the approval
   meant to be refused, its helper first read the list as that owner, for
   its revision. That read was refused, as the runbook says: the network's
   owner does not reach that warehouse. The script now reads the revision
   as Ліна. All 27 checks before it held.
2. **The second had one wrong check.** The seed's third run was checked by
   comparing two `scripts.people list` outputs. Compose's own lines in them
   name each run's container, which differs every time. The lists
   themselves were the same, and so were the warehouses. The script now
   compares the people's lines alone.
3. **The third held all 43 of its checks.**

Each run took about a minute. The script removed the containers and the
volumes after each run. The run's folder, with its `.env` and the backup
key, was removed by hand after the third. The kept images were built at
`3160b00e`.

## What held

| Step | What was done | What held |
|---|---|---|
| 6 | The seed as the runbook writes it, without the flag | The owner sees both stores. Each offers the shared warehouse and its own «Брак». |
| 7 | `grant`: a seller in `MAIN`, a seller in `SECOND`, a manager in every store; `people list` | Оксана works in `MAIN` alone, Тетяна in `SECOND` alone, Галина in both. |
| 9, the shared warehouse | The owner starts its list through `MAIN`. Галина, through `SECOND`: sees it, adds a file, answers its four lines. Then the approval. | «Початкові залишки» through `SECOND` show the list, named by `MAIN`. While it waits, a sale is refused in both stores (409, `OPENING_LIST_PENDING`). Галина may not approve it (403, `snapshot:approve`); the owner approves it through `SECOND`. Both sellers then see the same 9 coats, and each store sells from it. |
| 6 again, after trading | The same seed with `--with-child-warehouse` | One warehouse is added, controlled by `SECOND`. The other warehouses and the shared stock are as they were. Тетяна, a seller in `SECOND` itself, is offered it, still awaiting its first stock. The owner and Галина are not offered it: their roles are network-wide. `MAIN` does not offer it to Оксана. |
| 7 again | Галина tries to start its list; then a manager's role in `SECOND` for Ліна | Галина is refused (403, `PRIVATE_WAREHOUSE`). Ліна works in `SECOND` alone and is offered the warehouse. |
| 9, the second store's own | Ліна creates the model through `SECOND`, starts the list and answers its two lines. Approval is asked of Ліна and of the owner. Then the owner's own role in `SECOND`, `--role OWNER`, and the approval again. | «Початкові залишки» through `SECOND` show the list to Ліна, not to Галина nor to the owner, who may not open it either (403). Ліна may not approve it (403, `snapshot:approve`), and the owner may not (403, `PRIVATE_WAREHOUSE`). With the role, the owner approves it at once, without signing in again, and is offered the warehouse. It holds the list's 4 suits, and the till no longer says to sell on paper there. |
| 9.7–9.8 | Тетяна types a first days' paper sale there, two days back, then sells. Галина and Ліна each try to receive a delivery. Оксана tries to sell from it through `MAIN`. | The paper sale is taken, «з паперу», and so is the sale. Галина is refused (403, `PRIVATE_WAREHOUSE`); Ліна's delivery of 2 is taken. The sale through `MAIN` is refused (403, `LOCATION_ACCESS_DENIED`). |
| 6, a third time | The same seed with the flag again | The same warehouses, controlled as they were; the same stock in both; the same people in the same stores. |
| 10 | «Залишки» through the sellers' and the owner's phones | The shared warehouse: the list's 9, less a sale in each store, the same from both. The second store's own: the list's 4, less the paper sale and a sale, plus the delivery. The owner and Тетяна see the same. |

## Findings

**Step 7 gave no command for the second store's own warehouse.** Step 6
said that even the owner reaches it only with a role in `SECOND` itself,
and sent the administrator to step 7 for it. Step 7 showed a seller in
`MAIN` alone. The rehearsal used three roles in `SECOND`:
- the owner's, to approve its list (Q5);
- a manager's, to fill it;
- a seller's, to sell from it.

The default owner's role holds the manager's and the seller's rights, so
one person with it could do all three. The rehearsal also showed that
without a role in `SECOND` nobody reaches the warehouse, the owner
included. **Fixed, in both guides:** step 7 says so, and names the three
roles. It also gives `--store SECOND` and a manager's `--role MANAGER`,
with `--store` or `--all-stores`. Step 9's paragraph points to step 7.

**Step 6 did not say the flag may come later.** It said the seed is safe to
run again, and the README that the flag may come on a later run. The
rehearsal added the warehouse once the shared warehouse had traded, and ran
the seed a third time. What was checked:
- after the second run, the warehouses and the shared stock;
- after the third, the warehouses, the stock in both, and the people.

The stores' names were not read back; the code keeps an existing store's
name. **Fixed, in both guides:** step 6 says the flag may come later, and
what it keeps.

**Step 6 did not say that a later run needs the same `--org-name`.** The
review after the run found it in the code. The seed finds the organization
by that name (`scripts.seed_organization`). Another name makes a second
organization and gives the owner a role in it. A person in two
organizations is refused at every sign-in (`authz/service.py`, assumption
A2), so the owner would be locked out. Not run. **Fixed, in both guides:**
step 6 says to keep the first run's name, which `scripts.people list`
shows in brackets.

**The Ukrainian guide's step 9 said only that the owner approves the
list.** For the second store's own warehouse, that is whoever holds the
owner's role in `SECOND` itself (Q5), and the network's owner alone cannot.
**Fixed:** its step 9 says who fills that list and who approves it. The
English runbook said so already.

**What the runbook says of the second store's own warehouse held, as far as
it was tried:**
- it is private to `SECOND`;
- the network's owner and managers do not reach it through their
  network-wide roles: not offered it, its list not shown, a list, an
  approval and a delivery refused;
- its list is filled by a manager of `SECOND` and approved by whoever holds
  the owner's role there;
- on the server, a role given counts at once, with no new sign-in.

The app reads a person's stores when it opens (`frontend/src/App.tsx`).
So someone given a store sees it once they open the app again, which
both guides now say. The screens were not tried.

**The script made two mistakes,** one in each of the first two runs
(above). The values were right each time.

## Not rehearsed

- **The screens:** the store switch, «Початкові залишки» and the till on a
  phone. Only the API was used, as they call it.
  On pages on 2026-12-04: «Початкові залишки» through `SECOND`, and its till
  ([report](second-store-screens-rehearsal-2026-12-04-report.md)).
- **The flag on the seed's first run.** It creates the warehouse the same
  way as a later run (`_create_warehouse` in `scripts.seed_organization`),
  but was not run on its own.
  Rehearsed on 2026-12-04
  ([report](second-store-deeper-rehearsal-2026-12-04-report.md)).
- **A sale from that warehouse by someone whose role is network-wide:**
  only its list and a delivery were tried. Also not tried: a seller of
  every store (`--all-stores --role SELLER`).
  Rehearsed on 2026-12-04
  ([report](second-store-deeper-rehearsal-2026-12-04-report.md)).
- **A role in `SECOND` taken away,** and a kept operation then refused as
  «no longer theirs» (owner decision, 2026-10-18).
  Rehearsed on 2026-12-04
  ([report](second-store-deeper-rehearsal-2026-12-04-report.md)).
- **What else happens at that warehouse:**
  - a stocktake there;
  - returns and orders;
  - its money at the second store's till and its close;
  - the sales report;
  - moving goods between it and the shared warehouse, which has no screen
    (owner, 2026-10-01).

  Rehearsed on 2026-12-04 through the API, its close only as a first count
  ([report](second-store-deeper-rehearsal-2026-12-04-report.md)); the
  expected sum on 2026-12-07
  ([report](drawer-over-days-rehearsal-2026-12-07-report.md)).
- **A store that stops trading while its list waits:** the runbook's
  paragraph on it was not tried here.
  Rehearsed on 2026-12-04
  ([report](second-store-deeper-rehearsal-2026-12-04-report.md)).
- **Who holds the owner's role in `SECOND`** in the real shops is not
  recorded. Q5 says that role approves that warehouse's list, and people are
  given roles on the owner's word (business rules, Q5 and "people"). The
  rehearsal gave it to the owner.
- **Steps 5, 8 and 8a, and the server's own:** Telegram, backups, being
  told, `sudo`, a domain, cron.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app. `check_guides.py` (2026-10-11) finds each of
the Ukrainian page's 57 command lines in the English runbooks.

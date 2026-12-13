# Kept work on the phones while the night goes onto a new server — rehearsed 2026-12-13

Baseline: `f1bcbd5` (main, PR #285).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. All 8 checks held on the first run. The app's code
is main's, unchanged; nothing needed fixing.

Evidence: [the run](../../output/verification/2026-12-13-kept-new-server/rehearsal.md)
and the script beside it. Branch: `docs/rehearsals-pairs-1212g`.

## Why this was next

The kept work's rest of 2026-12-07
([report](kept-work-rest-rehearsal-2026-12-07-report.md)) listed restoring
for real onto a new server as not rehearsed: every kept-work run since went
back whole on the same server. The backup runbook's «Restoring for real»
ends by saying a phone that keeps work is held or settled as after going
back whole. The restore itself was rehearsed onto a new server on
2026-10-09 and 2026-12-03, through the API, with no phone keeping
anything. The user chose this pair third, after PR #285, in the same batch.

A new server restored from the night has that night's rows and the old
`.env`, from the password manager: the same session secret. So a phone's
sign-in was expected to hold. A sale recorded after the night is lost with
that day, so a phone whose answer was lost should send it again and have it
recorded once; a payment never sent should go once.

## How

Compose project `birka-kept-check`, one server at a time, Caddy on this
Mac's loopback (58280/58643), the phones' server on 58992; the new server
takes the old one's project name and ports once the old one is gone, as a
new machine takes the domain. The blocked store's two counts of the same
night are loaded for the install, people and phones; the night and the
owner's key are the stale count's of 2026-12-10, the new server's steps the
2026-12-03 restore's, as the runbook prints them.

1. **Installed at main, used through the API.** Deliveries into «Спільний
   склад»; Ірина Винна buys Лоран шоколад L, 2 000, 500 paid now, 1 500
   owed. Оксана and Дарина, sellers of MAIN, open the app. The night runs
   (cron's command, by hand); the owner's computer collects it.
2. **After the night, kept.**
   - Оксана sells Лоран бежевий M, 2 000 in cash; her answer is lost: the
     old server records it, her phone keeps it.
   - Дарина takes 300 from Ірина at «Внесок» with no network: kept, never
     sent.
3. **The old server lost; restoring for real.** Steps 7 and 8's queries on
   the old database first. Then the old server goes, its volumes too, and
   steps 1-6 run on a new server: the night opened with the owner's key and
   its SHA-256 checked; a fresh clone at the same commit, the old `.env`,
   `birka.dump` in `infra/backups/`; the build; the database alone;
   `pg_restore`; the schema and the app's role; `scripts.people list`; the
   start; the plaintext dump deleted.
4. **Each page back on the network**, its sign-in as the old server gave it.

## What held

| Part | What was done | What held |
|---|---|---|
| The night | Cron's command, by hand; the owner's computer collects it | `birka-20261212T222109Z` on the owner's computer: one sale, Ірина owes 1 500. |
| Kept | Оксана's sale, its answer lost; Дарина's payment with no network | The old server records Оксана's sale (201), her phone keeps it: «Продаж ще не підтверджено». Дарина's phone keeps hers, never sent: «Внесок ще не підтверджено». The old server: two sales, Ірина owes 1 500. |
| Steps 7 and 8, on the old database | The runbook's two queries, since the night | Nothing: nobody erased on request, no access changed. |
| The old server lost | `down -v` | Its containers and volumes gone. |
| Steps 1-2 | The night opened on the owner's computer | Opened with the owner's key; its SHA-256 equals `archive_sha256`. |
| Steps 3-6, the new server | A fresh clone at the same commit, the old `.env`, the build, the database alone, `pg_restore`, the schema and the app's role, `scripts.people list`, the start, the dump deleted | Each held as printed; `pg_restore --single-transaction` into the new, empty database. The new server runs `f1bcbd5` with the night's state: one sale, not Оксана's; Ірина owes 1 500. `scripts.people list` reads everyone as the night left them. |
| Оксана's page back on the network | Nothing pressed | Sent once: `POST /api/v1/sales 201`, «Продаж записано один раз», «Разом 2 000,00 грн готівкою.» Two sales on the new server; her phone keeps nothing. |
| Дарина's page back on the network | Nothing pressed | Sent once: the payment, 201, «Внесок записано один раз», «Ірина Винна: залишок боргу 1 200,00 грн.» Her phone keeps nothing. |

Neither page asked to sign in again: no `POST /api/v1/auth/telegram`, no
401. Their sign-ins, made on the old server before the night, hold on the
new one, which has the night's people and the same session secret. The
pages' consoles logged only their requests with no network. Оксана's page,
off the network since her answer was lost, also said «Сервер знову
відповідає: продажі з паперу можна вносити. Внесіть їх до закриття каси.»,
as it does after any time without the server.

## Findings

None. What the run shows:
- **The backup runbook's last paragraph holds onto a new server, not only
  on the same one:** a sale whose answer was lost after the night is sent
  again and recorded once there, and a payment never sent goes once. Every
  kept-work run before this one went back whole on the same server.
- **A phone needs no new sign-in after a restore onto a new server**, when
  the `.env` is the old one from the password manager, as step 3 says, and
  the person was signed in before the night.
- **Steps 3-6 held as printed again**, as on 2026-12-03, now at
  `f1bcbd5`.

## Not rehearsed

- **A phone first signed in after the night:** not run; both pages here
  signed in before it. Run later that night: for a person given a role
  before the night it holds; for one given a role after it, the kept sale
  is lost ([report](restore-first-sign-in-rehearsal-2026-12-13-report.md);
  the owner's question № 105).
- **Step 9, backups on the new server:** rehearsed on 2026-12-03
  ([report](install-restore-rehearsal-2026-12-03-report.md)); not run here.
- **A new `.env`** (the password manager's copy lost): not run; the runbook
  does not offer it. Run later that night: everybody signed out, a kept
  payment sent once on opening again
  ([report](restore-new-env-rehearsal-2026-12-13-report.md)).
- **A real second machine and a domain moved by DNS:** the new server took
  the old one's ports on the same laptop.
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

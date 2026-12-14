# Security review of the whole app — 2026-12-14

Before real customers' names and phones go onto a public domain: one pass
over the whole app, not one feature at a time as each report's own review
did. Branch `security/review-1214`, from `main` at `2f3c37f`.

## How

Five read-only audits ran at once, each on one area, each told to trace a
finding from the route to the query before calling it one, and to list what
it checked and found sound:

| Area | What it covered |
|---|---|
| Sign-in and sessions | Telegram's launch data, the session token and its epoch, limits per address and per person, who is let in, unauthenticated routes, the bot |
| Boundaries and roles | all 115 routes: the permission each needs, how every store, location and object id is tied to the caller, store states, people and store management |
| Commands, money, uploads | command ids and replays, money and quantity validation, fields the server decides, times a phone sends, erasure, the stock file, lists and search |
| Edge, containers, CI | Caddy, compose, images, configuration, the app's database role, backups, the public CI, secrets in the tree and its history, the runbooks |
| Data leaving the server | what each answer carries and to whom, logs and Sentry, error answers, rendering, what a phone keeps, the bundle |

Every finding below was then read again in the code and reproduced by a
test that fails without its fix (a mutant run for each). Nothing was taken
from an audit's word alone.

## Findings

| # | Severity | What | Now |
|---|---|---|---|
| INFRA-1 | medium | The owner's collecting key may read the whole backup directory (`rrsync -ro`), and each night's plaintext archive was written there world-readable, kept there when encryption failed, and copied there by both restore procedures | **Fixed.** The archive is 0600 from its first byte (`backup_database.private`), so the collecting user cannot read it; both runbooks keep the opened copy out of `backups/`, 0600 in the administrator's home, deleted on the server and the owner's computer |
| AUTH-1 | medium | A seller who renames their Telegram account to a colleague's name has every record of theirs, past ones too, and the owner's message about a short drawer read the colleague's name: sign-in overwrites the stored name every time, where the record says Telegram's name replaces the given one at the first sign-in | **The owner's question № 106.** Which name a record shows is hers to decide; no code change |
| LOGIC-1 | medium | A seller may name new sizes (50 a model, no limit in all), and the till's search ordered by a CASE of two parameters a size: past some 16 000 sizes every search in every store failed (asyncpg's 32 767), and nothing removes a size | **Fixed.** One array parameter orders the sizes whatever their number; an organization keeps at most 1 000 sizes (`SIZE_LIMIT`, a safety limit far above a shop's few dozen), a model that would pass it refused whole |
| DATA-1 | low | A payment taken at a store that trades on the debt of one that does not, resent later, answered the whole debt as it was then — the customer's phone, colleagues' entries, a write-off's reason — after the debt stopped being that store's to read | **Fixed.** Once the store that sold trades again, or nothing is owed, the resend is answered as `read_credit` would answer: its own entry, no phone |
| AUTHZ-1 | low | Cancelling an entry of another store's supplier invoice, asked again from one's own store, answered the whole invoice even after that store traded again; the payment's own resend did the same (found in reading the fix) | **Fixed.** Both answer what is left with no colleague's entry once the owing store trades; a cancel asked from there by anyone but its canceller is refused as a new one would be |

One owner decision with a consequence nobody had written down: the invoices
of the stores that do not trade, listed for another store's managers, carry
every status and their whole history, where the decision needs only the open
ones and a customer's debt elsewhere was narrowed to what is owed. The
owner's question № 107.

## Hardening done

- The bot sends with link previews off: a seller's reason for a short drawer
  reaches the owner's chat, and a link in it is no longer drawn as a preview.
- A validation error's repeated value (`input_value=…`, FastAPI's `'input':
  {…}`) is cut from the log and Sentry, as PostgreSQL's DETAIL already was.
- `offset` is bounded on the three lists that had no bound (a value past
  2⁶³ was a 500 for its sender alone).
- `infra/.env.example` leaves the database owner's password empty, so
  compose refuses to start until one is set.
- The server runbook asks for Docker Engine 28 or later: an older engine
  lets a machine on the server's network reach an unpublished port.
- minimatch 11.0.9 → 11.0.10 in the frontend's lock (Dependabot alert 8,
  low, development only).

## Recorded, not done

In `known-risks.md`, «Security review — 2026-12-14». None is exploitable today
by someone outside the network; each says why it waits.

## Sound

The audits' own lists, in short: launch data is verified as Telegram
documents it and kept for an hour; the token is HS256 with its claims
checked, held in memory only, sent as a Bearer header, and its scope, epoch
and person re-read on every request; no development shortcut reaches
production; every route but five public ones takes the scope, every object
is loaded with its organization and its permission checked against its own
store; people and stores change only through server scripts; command ids are
bound to the organization and fingerprinted with the person and the store;
money is finite decimals with the server computing totals; times from a
phone are shown, never counted; erasure is the owner's and stays erased;
only Caddy publishes a port, every container is read-only with its
capabilities dropped; the app's role cannot alter the schema or rewrite the
ledger; CI runs no fork's secrets and pins every action; no secret is in the
tree or its history; no answer carries a Telegram id, and a phone's kept
work is keyed by its person.

## Checked

- Each fix's test, and a mutant of each that the test kills: the archive's
  mode (0644 seen without it), a resend's trimming for a debt and for an
  invoice's payment and cancel, the 17 000-size search (the driver's
  «cannot exceed 32767» without it), the size limit.
- Locally on PostgreSQL 16: the backup, debt, invoice, till search and
  catalogue files whole; unit tests for log privacy and bot messages.
  `age` is not installed here: the encrypted night's test runs in CI.
- CI runs everything on PostgreSQL 17.

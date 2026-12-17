# A return typed from paper naming who took it; a paper sale naming a person who has left the store — rehearsed 2026-12-13

Baseline: `1a8a2bb` (main, PR #286).
Status: rehearsed on a laptop, in Docker, on real pages of the app, past
midnight on 2026-12-13. 6 of 7 checks of the second run held. **One
finding, for development:** after the server refuses a person who has left,
the till's sheet still offers her until the app is opened again. The first
run found the same; the second run adds the app opened again. The app's
code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-13-outage-paper-left/rehearsal.md),
[the first run](../../output/verification/2026-12-13-outage-paper-left/first-run.md)
and the script beside them. Branch: `docs/rehearsals-pairs-1213`.

## Why this was next

The paper that names, rehearsed that night, left two items
([report](outage-paper-named-rehearsal-2026-12-13-report.md), «Not
rehearsed»): a return from paper naming who took it, and a person named who
has since left the store. The rules: the mark may name who sold, or for a
return who took it, a person of the store from a list (ADR-0013 §5.1,
ADR-0021). The check and the list are one function, «who may be named»: an
active person whose membership of the store holds the permission (§5.3,
G4). Naming someone else is refused with nothing recorded: «Цієї людини
немає серед продавців магазину. Оберіть іншу або залиште «не вказано».»,
and the seller fixes the mark and sends it again. The user asked, after PR
#286 was merged, for as many items as the night allows, one by one.

## How

One server at main, compose project `birka-kept-check`, Caddy on this Mac's
loopback (58280/58643), the phones' server on 58992. No outage was staged:
the paper says «Сервер не відповідав», as the paper that names did. That
run is loaded for the install, people, phones and the paper's sheet.

1. **A sale to return.** Through the API, the owner sells «Лоран бежевий»
   M at MAIN, 1 800, cash. Дарина is a seller of MAIN.
2. **The return from paper.** Оксана: the till's «Повернути», the sale,
   «Вношу повернення з паперу», «Сервер не відповідав», who took it:
   «Дарина», the paper's time a quarter of an hour back; «З паперу ·
   Повернути покупцю».
3. **A person who has left.** Оксана starts a paper sale, «Лоран бежевий»
   L, 1 900, naming Дарина; her sheet was read with Дарина in it. The owner
   then takes Дарина out of MAIN (`scripts.people remove … --store MAIN`).
   Оксана presses «З паперу · Готівка».
4. **The sheet again.** Оксана opens «З паперу» again, chooses «Не
   вказано», and presses again.
5. **The app opened again** from the bot; «Продати», «Вношу продаж з
   паперу»: the sheet.

## What held

| Part | What was done | What held |
|---|---|---|
| The return from paper | Naming Дарина as who took it | One return (201): «Повернено під час збою · хто прийняв: Дарина · за папером 13.12, 01:47», «готівкою повернули під час збою — вдруге не повертайте». In the database: taken by Дарина on the paper, typed by Оксана. |
| A person who has left | Дарина taken out of MAIN; the sale sent naming her | Refused (422): «Цієї людини немає серед продавців магазину. Оберіть іншу або залиште «не вказано».». Nothing recorded; the basket and the paper's choices stay. |
| The sheet again | Opened after the refusal | **Did not hold: it still offers Дарина** (below). |
| Nobody named | «Не вказано», pressed again | One sale (201), marked «Продано під час збою · за папером 13.12, 01:47», no seller named, typed by Оксана, the paper's time kept. |
| The app opened again | The till's paper switch on | The list read anew (`GET /stores/…/sellers 200`): Дарина no longer offered. |

The pages' consoles logged no errors but the refusal's own answer.

## Findings

- **After the refusal the sheet still offers the person refused, until the
  app is opened again.** The till reads who may be named once, when the
  paper switch turns on (`frontend/src/sales/Sale.tsx`, the `sale-sellers`
  query), and not again after `OUTAGE_SELLER_UNKNOWN`. The server and the
  list agree (§5.3); the phone's copy is old. Harm is small: the refusal
  says to choose another or leave «не вказано», and nothing is recorded
  under a wrong name; a seller who picks the same name again is refused
  again. A fix for development, not a rule: read the list again on that
  refusal, as for any answer that says the list changed. Not adopted;
  recorded in [known risks](known-risks.md). **Fixed afterwards** on
  `fix/paper-people-refresh-1213`: the till, a return and a payment read
  the list again on that refusal; checked in `e2e/outage.spec.ts` and
  `e2e/outage-mark-debts-returns.spec.ts`.

What else the run shows:
- **A person who has left cannot be named on a paper typed after she
  left,** even if the paper says she sold: the paper is typed with «Не
  вказано» (G4, by design).
- **A return from paper names who took it** as a sale names who sold,
  with the paper's time.

## Not rehearsed

- **The same for a return or a payment** from paper (`frontend/src/sales/paperMark.tsx`,
  the `paper-people` query): not run. By the code, the same: the list is
  read again only after a read that failed, and `returns/Returns.tsx` and
  `credits/Debt.tsx` say the refusal («Ця людина не може приймати це в
  цьому магазині…») without reading it again. Run later that night: the
  same ([report](outage-paper-left-more-rehearsal-2026-12-13-report.md)).
- **A person whose role changed** to one that may not sell, rather than
  taken out of the store: the same check; not run. Looked at on
  2026-12-16, not run: no such change can be made. Every role the install
  makes — owner, manager, seller — may sell, take a return and take a
  debt's payment (`authz/permissions.py`, `DEFAULT_ROLE_PERMISSIONS`), and
  nothing the app or its scripts offer composes another; a person's role
  changed among those three keeps the right. A role that sells nothing,
  named on paper, and a role that loses the right to take returns while a
  return waits are the server's tests
  (`test_outage_mark.py::test_only_someone_who_may_sell_here_now_is_named`,
  `test_outage_mark_returns_payments.py::test_a_marked_return_replays_to_whoever_took_it_once_they_may_not`).
- **A phone in Telegram:** Chromium pages, as before.

## CI

Only documents changed, and the script beside its evidence: no code, script
or test of the app.

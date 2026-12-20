# A set-off kept on a manager's phone, then the store blocked — rehearsed 2026-12-20

Baseline: `132a69e` (main, PR #316).
Status: rehearsed on a laptop, in Docker, on 2026-12-20 from 17:09 Kyiv.
All 3 checks held on the first run.

The app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-20-blocked-set-off-manager/rehearsal.md)
and the script beside it.

## Why this was next

A set-off kept on the owner's phone for a store then archived was
rehearsed on 2026-12-19
([report](non-trading-set-off-kept-rehearsal-2026-12-19-report.md)). Its
«Not rehearsed» named two cases, rehearsed here together:
- a store blocked rather than archived;
- a seller's or manager's phone.

The user picked them on 2026-12-20 as «Two more rehearsals».

The rule rehearsed is the owner's, decided 2026-10-08
([report](credits-kept-right-report.md)). A store that does not trade,
blocked or archived, is refused before the lookup. The phone keeps the
command until the store trades again.

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets.
Ліна's phone was a headless Chromium page, a Pixel 7's screen in Kyiv's
time.

Ліна is a manager of SECOND alone: she has no other store and no door to
choose. The setup went through the API, in SECOND:
- a model and the supplier «Зоря»;
- two coats received by Ліна into SECOND's own warehouse, one of them
  returned to «Зоря»;
- an invoice to «Зоря» of 3 000, recorded by Ліна.

The sizes are the rehearsal's own.

1. **B1, the set-off, then the block.**
   - On Ліна's phone, «Гроші» › SECOND's «Накладні» › «Зоря»: «Зарахувати
     повернення», 1 000, offline. The phone kept it.
   - The owner blocked SECOND through the API («Перевірка каси»).
   - The page left open, back on the network: what it sent by itself; its
     button pressed three times in all.
   - The app opened again.
2. **B2, the block lifted.** The owner let SECOND trade again through the
   API (`ACTIVE`, «Перевірку закінчено»). The app opened again; the
   set-off's button.

## What held

| Check | Held |
|---|---|
| The setup: the API runs `132a69e`; Ліна manages SECOND alone; SECOND owes «Зоря» 3 000 | yes |
| **B1.** The set-off kept, then SECOND blocked (`200`, `BLOCKED`). Back on the network, nothing sent by itself. Each of 3 presses: `403`, «Магазин заблоковано власником: операції в ньому зупинено.», under «Залік ще не підтверджено». The app opened again shows SECOND's plate alone: «Магазин заблоковано власником з 20.12.2026. Продажі, приймання, повернення й оплати тут зупинено. Зверніться до власника.» The phone still keeps the set-off. Nothing recorded, 3 000 owed. | yes |
| **B2.** SECOND trading again (`200`, `ACTIVE`). The set-off at its button: `201` once, «Залік записано один раз». «Зоря» owes 2 000, one `SET_OFF`; the phone keeps nothing. | yes |

## What it shows

- **A blocked store holds a manager's kept set-off as an archived one holds
  the owner's.** It is refused in the block's words each time it is
  pressed, and it records itself once at its button after the block is
  lifted.
- **The manager does not see it while the store is blocked.** Ліна has no
  other store, so the app opens on SECOND's plate alone. The kept set-off
  is behind it, kept on the phone, and comes back with the store. That is
  the plate as built: the store's own people learn the state and since
  when, never why (owner decision, 2026-10-01). The same plate was read in
  the earlier blocked-store rehearsals, with other kept work behind it
  ([report](blocked-store-people-rehearsal-2026-12-12-report.md)).
- **The block asks nothing about kept work.** The owner blocked SECOND
  with a set-off kept on Ліна's phone, and only her phone knew of it.

## Not rehearsed

- **A seller's phone:** a seller never sees supplier invoices
  (`SUPPLIER_DEBT`: the owner and managers), so there is nothing of this
  kind for a seller to keep.
- **A store blocked and then archived** with the set-off still kept: the
  same refusal, read from the code, not run.
  Rehearsed later that day: refused in the archive's words, kept on the
  phone behind the archive's plate ([report](gone-store-set-off-rehearsal-2026-12-20-report.md)).
- **A phone in Telegram:** a Chromium page, as before.

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

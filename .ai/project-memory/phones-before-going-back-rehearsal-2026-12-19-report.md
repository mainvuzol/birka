# Every phone opened before going back whole; the old database gone with a sale kept by a person given a role after the night — rehearsed 2026-12-19

Baseline: `e70f298` (main, PR #312).
Status: rehearsed on a laptop, in Docker, on real pages of the app, on
2026-12-19 from 11:38 Kyiv. All 17 checks held on the first run. The app's
code is main's, unchanged. Nothing in the app needed fixing.

Evidence: [the run](../../output/verification/2026-12-19-phones-before-going-back/rehearsal.md)
and the script beside it.

## Why this was next

- **Every phone opened before going back.** On 2026-12-05 work kept on a
  phone about something made after the backup held that phone after going
  back whole: «not found» on every check, and nothing lets it go (owner
  pack № 93). That report, and the one of 2026-12-07, listed as not tried
  opening the app on every phone before the database goes back, so that
  each kept operation is sent to the server being left
  ([report](kept-work-going-back-rehearsal-2026-12-05-report.md),
  [report](kept-work-rest-rehearsal-2026-12-07-report.md)). The runbook
  does not ask for it.
- **The old database gone.** On 2026-12-13 a person given a role after the
  night was made again by step 8 under a new row, and the sale her phone
  kept under the old one was lost (№ 105). There the old database could
  still be read for steps 7 and 8; with it gone, not run
  ([report](restore-first-sign-in-rehearsal-2026-12-13-report.md)). The
  same row, read from the old database, is closed then
  ([report](restore-same-id-rehearsal-2026-12-13-report.md)).

The sweep of 2026-12-19 put them together as one pair; the user picked it
as «B».

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643), the phones' server on
58992: headless Chromium pages, a Pixel 7's screen in Kyiv's time, each
with its own storage.

Staged, and only so: no update was made. The backup "before the update" is
the server runbook's update block's first line, run as printed, and the
going-back block's checkout names main's own commit. What an older release
adds, its answers to what the phones resend, was rehearsed on 2026-12-05
(`0041` down to `0040`).

1. **Installed at main;** the places, the goods and the people of the
   earlier runs. The update block's first line: a backup with no sales,
   collected by the owner's computer.
2. **After the backup:** Ніна sells Лоран бежевий S for 1 800 on her page;
   through the API, Марта Пізня buys Лоран шоколад L for 2 100 on credit,
   600 paid; Лариса begins a stocktake on hers. Then each keeps work on
   what came after the backup: Ніна's return of that sale, her phone off
   the network, never sent; Віра's payment of 500 on Марта's debt,
   recorded, its answer lost; Лариса's count of Лоран бежевий M, 7,
   recorded, its answer lost.
3. **Every phone opened before going back:** each back on the network and
   the app opened again, on the server being left.
4. **Going back whole on the same server** from that backup, by the server
   runbook's block in its three parts: the archive opened on the owner's
   computer, the copy line, steps 7's and 8's queries at its first
   `# here`.
5. **The three phones opened again.**
6. **The first night here;** then Ліна is made a seller of MAIN. Віра (a
   seller before the night) and Ліна open the app and each sell at the
   till, the answer lost, the phone then off the network.
7. **The disk fails** as in pair A: `global/pg_control` zeroed, the
   database started over it. The same server goes back whole from the
   owner's newest night by the block's «database lost» variant: its first
   line left out, nothing to list at its first `# here`. The owner
   remembers Ліна, and her grant is made again at the second `# here`,
   before `up -d`; the people's list is read to the owner.
8. **Віра's page back on the network; Ліна's** back on the network, then
   opened again.

## What held

| Part | What was done | What held |
|---|---|---|
| Kept after the backup | The sale, the debt, the stocktake; then a return, a payment and a count kept | The server being left: 2 sales, 1 debt owing 1 000, the stocktake with Лариса's count, nothing returned. Kept: Ніна's return, Віра's payment, Лариса's count. |
| Every phone opened | Back on the network, the app opened again | Ніна: the return sent once (201), «Повернення записано один раз». Віра: the payment sent again, answered as recorded (201), «Внесок записано один раз», the debt still 1 000. Лариса: the count sent again (201), «Підрахунок записано один раз». Each keeps nothing; the server: 1 return, the payments of 600 and 500 once each, 1 count. |
| Going back | The block, the backup before the update | Steps 7's and 8's queries listed nothing since the backup. Restored: no sales, returns, debts, payments, stocktakes or counts, as the backup. |
| The phones after | Each opened again | Each signed in (200) and read its screens. None sent anything, none was answered «not found», none keeps anything. Ніна's till: Лоран бежевий S 6, Лоран шоколад L 20, as at the backup. Лариса's «Сьогодні»: «Вас нічого не чекає.» |
| The night, Ліна, two sales | The night; Ліна's grant; a sale each, the answer lost | The night holds Віра's row, not Ліна's. Both sales recorded, each answer lost, each phone «Продаж ще не підтверджено». |
| The disk fails | `pg_control` zeroed, the database started | `docker compose ps db`: `Restarting (1)`; readiness from outside `{"status":"not_ready","reason":"database"}`. |
| Going back, the old database gone | The block, its first line left out; Ліна's grant at its second `# here` | Restoring for real's step 1 chose the night. At the first `# here`, `psql` refused: «Container … is restarting». The people's list read Ліна, a seller of MAIN. Restored to the night: no sales. Віра's row the same as before; Ліна's made again under a new id. |
| Віра's page | Back on the network | Her sale sent once (201), «Продаж записано один раз»; she keeps nothing; the server 1 sale. |
| Ліна's page | Back on the network, then opened again | Her sale sent with her old sign-in, refused (401) like her reads: «Сесію завершено. Закрийте Бірку й відкрийте знову кнопкою в боті. Незавершене збережено.» Opened again: signed in (200) under the new row. Her phone keeps the sale under the old row, neither shown nor sent; the server holds none of hers. |

The pages' consoles logged only `ERR_INTERNET_DISCONNECTED` while off the
network, and Ліна's refused requests.

## What it shows

- **Opening every phone before going back lets each kept operation settle
  on the server being left,** even one about something made after the
  backup: each phone said it was recorded once and kept nothing. After
  going back no phone was held, unlike 2026-12-05 (№ 93). Those
  operations are gone with everything since the backup, and nothing on
  the phone says so, as with a sale answered before going back
  (2026-12-04). Their paper goes to a manager like the rest. It needs each
  phone in hand before the block: one not opened is held as on
  2026-12-05.
- **The old database gone, the same as a new server.** A person given a
  role after the night, remembered by the owner and made again before
  `up -d`, signs in under a new row, and the sale their phone kept is lost
  as on 2026-12-13 (№ 105, as it stands now, (а)). Someone with a role
  before the night keeps their row, and their kept sale goes once. № 105
  (б), the same row read from the old database, has nothing to read
  here.

## Not rehearsed

- **An update in between:** the code was the same on both sides. The older
  release's answers to resent work were rehearsed on 2026-12-05.
- **Other kinds of kept work opened before going back:** an order's step,
  «Розмін», an invoice's payment, set-off or write-off (held on 2026-12-07
  and 2026-12-12). Only a return, a debt's payment and a stocktake's count
  here. *(An order's step, «Розмін» and an invoice's payment rehearsed
  later that day
  ([report](more-kept-before-going-back-rehearsal-2026-12-19-report.md)).)*
- **A phone in Telegram:** Chromium pages, as before.
- **The watcher on the failed disk:** not read here; pair A of the same
  day read it ([report](older-night-failed-disk-rehearsal-2026-12-19-report.md)).

## CI

Only documents changed, and the script beside its evidence: no code,
script or test of the app.

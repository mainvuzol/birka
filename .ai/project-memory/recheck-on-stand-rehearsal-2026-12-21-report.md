# The night's re-check of its kept copies, on a stand — rehearsed 2026-12-21

Baseline: `58d08e3` (main, PR #322).
Status: rehearsed on a laptop, in Docker, on 2026-12-21 from 00:28 Kyiv.
All 5 checks held on the first run.

The app's code is main's, unchanged.

Evidence: [the run](../../output/verification/2026-12-21-recheck-on-stand/rehearsal.md)
and the script beside it.

## Why this was next

PR #322 made each night read again every earlier night still on the
server, and fail, naming it, when one no longer matches what its night
wrote. Its tests ran against a database. The two-keys rehearsal of
2026-12-20 ran its nights with the re-check applied, but nothing there was
damaged ([report](two-keys-failed-month-rehearsal-2026-12-20-report.md)).
The user picked «Re-check on a stand» on 2026-12-21.

The rules rehearsed are the owner's: the keeping of 2026-09-30
([business rules](business-rules.md)), and «a failed night deletes
nothing». The words the owner hears wait for the owner: owner pack № 112.

## How

One server at main, compose project `birka-kept-check`, `edge` and `data`
internal, Caddy on this Mac's loopback (58280/58643); test secrets. The
owner's computer was a folder on this Mac, collecting with
`infra/pull-backups.sh`. The owner's phone was a headless Chromium page, a
Pixel 7's screen in Kyiv's time.

1. **Three good nights**, the second collected by the owner's computer.
   The first was then moved 100 days back (staging: its files renamed, its
   manifest with them), past its 7 days and its month's 3 months. So only a
   night that deletes nothing would keep it.
2. **R1, a kept copy damaged.** One byte of the second night's archive
   changed on the server's disk. Then:
   - the next night, by hand, as cron runs it;
   - what the owner hears: the watcher's state, the bot's queued message,
     «Резервні копії» through the API and on the owner's phone;
   - the owner's computer collecting;
   - another night, nothing done yet;
   - the administrator deleting that night's files, as the runbook says
     (`rm /srv/birka/infra/backups/birka-<time>.*`); the next night.
3. **R2, a kept copy gone.** The third night's archive deleted alone, its
   manifest left; the next night; the rest of that night deleted; the next
   night.

## What held

| Check | Held |
|---|---|
| Three good nights; the third read 2 earlier nights again and found nothing wrong | yes |
| **R1.** The next night failed (exit 1), `kept_damaged`, naming the damaged night: «…dump.age: its SHA-256 is no longer the one its night wrote». Its own copy made, proven and kept. Nothing deleted: the night 100 days old kept | yes |
| **R1, heard.** The same night, in Kyiv's date: «Копія за 21.12.2026 на сервері пошкоджена: з неї вже не відновитися. Видаліть її з сервера за інструкцією з резервних копій.» The watcher `FAILED`; the API's reasons; the bot's queued message; the owner's phone | yes |
| **R1, ended.** Another night failed the same way and deleted nothing. Once that night's files were deleted, the next night held (the watcher `OK`, no reasons) and deleted the night 100 days old | yes |
| **R2.** The archive gone: the next night failed, «…dump.age: missing», the owner told the same words. Once the rest of that night was deleted, the next night held | yes |

What the owner's phone showed, «Ще» › «Резервні копії»:
- «Остання нічна копія не вдалася»;
- «Остання вдала копія: 21.12.26, 00:28.», the night before the damage
  was found;
- the words above, then «Попередні копії не видалено.»;
- in «Останні ночі», the failed night with the same words.

The bot's message, queued: «⚠️ Нічна резервна копія не вдалася.», the
words, «Попередні копії не видалено. Подробиці — у застосунку, розділ
«Резервні копії».» No console errors.

## What it shows

- **The server finds a damaged copy the night after, and says which.** The
  damaged night was taken at 22:28 UTC on 20 December. The owner was told
  «за 21.12.2026», its date in Kyiv, as built.
- **Nothing is deleted until someone acts.** Two nights failed and kept
  everything, the night 100 days old included. Deleting the named night's
  files, as the runbook says, ended it: the next night held and deleted
  what the keeping no longer keeps.
- **A copy gone is told as a damaged one.** The words say «пошкоджена»
  for an archive that is no longer there. Added to owner pack № 112 as a
  fact; the words stay the owner's to choose.
- **The owner's computer does not notice.** It had collected the damaged
  night before the damage, whole, and never fetches a night it has: «5
  encrypted backups here are whole». The server's message is the one that
  tells. The runbook says so since PR #322.

## Not rehearsed

- **A copy damaged before the owner's computer collected it:** the
  collector's own check, rehearsed on 2026-12-19
  ([report](server-copy-damaged-rehearsal-2026-12-19-report.md)).
- **The message sent by a real bot:** this stand has none. It was read
  where the watcher queues it, `PENDING`.
- **A phone in Telegram:** a Chromium page, as before.

## CI

For the rehearsal, documents and the script beside its evidence: no code
of the app.

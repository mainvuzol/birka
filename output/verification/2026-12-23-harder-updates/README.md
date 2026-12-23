# Two harder updates, by the Ukrainian page — 2026-12-23

What [the report](../../../.ai/project-memory/harder-updates-rehearsal-2026-12-23-report.md)
stands on. Baseline `d085b0d`. A laptop, Docker, test secrets.

- `rules.md`: PostgreSQL 17.0 with ICU 74.1 → the release's 17.12 with 78.3,
  for real; the index that misses names, a name written twice, the `REINDEX`
  that refuses, the way out.
- `next.md`: a release made for this, with a migration `0042`; forward, back
  by code, back by code and schema, a downgrade that refuses, a migration
  that fails.
- `rehearse_harder_updates.py`: both. It reads the blocks from
  `server-update-uk.md` by their headings and runs them as printed. Uses its
  own Compose project, ports and address range, so another stand may run
  beside it.
- `compare_rules.py`, `compare_rules.txt`: what the two images sort
  otherwise, over every character and 200 000 made-up names.

Both parts stopped once at the start: the address range was another stand's.
`rules` was then run four times. Two stopped on the rehearsal's own mistake,
asking the index in a way that reads all of it; the third read the wrong line
of PostgreSQL's error, and two checks after going back were added to the
fourth, which is the one kept.

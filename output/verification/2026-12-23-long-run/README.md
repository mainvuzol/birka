# An hour under steady traffic — 2026-12-23

What [the report](../../../.ai/project-memory/hot-path-budget-report.md#update--2026-12-23-an-hour-under-steady-traffic)
stands on. `d085b0d`, the server's own stack in Docker on a laptop, two CPUs.

- `soak.py`: six sellers, sixty requests a second between them: the till's
  search, stock, sales, returns, debts paid in parts, the lists, the drawer,
  a new sign-in now and then. The night's backup runs beside it twice. At the
  end one more minute, the API started again, and one more.
- `minutes.jsonl`: every minute's speed by kind of request, and the API's
  memory, open files and threads.
- `table.md`: the same, ten minutes a row (`read_minutes.py`).

The laptop was not idle: the browser journeys and an update rehearsal ran
beside it, so the milliseconds are an upper bound and differ from one ten
minutes to the next. The memory is what this run was for.

# What six sellers see on CI's runner, the short freezes gone — 2026-12-23

What [the report](../../../.ai/project-memory/hot-path-budget-report.md#update--2026-12-23-six-sellers-fail-ci-too)
stands on. One code (`d085b0d`, and PR #327's head, the same tree) read on
GitHub's runner several times over.

- `runs/<run id>/`: the `hot-path` artifact of each run, as CI kept it: the
  figures and the API's log.
- `runs.md`: every case's p95 in every run, made by `read_runs.py`.
- `collect.sh`: starts CI on main by hand, waits for the `hot-path` job
  alone, keeps its artifact and stops that run; the last is let through to
  its end. The stopped ones show as cancelled in the repository's Actions.
- `51179017245` is the pull request's run and `51185545970` the merge's; the
  other eight were started by hand, one after another, within half an hour.

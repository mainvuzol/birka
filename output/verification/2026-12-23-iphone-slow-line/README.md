# Opening on a slow line, and Safari's own words — 2026-12-23

What [the report](../../../.ai/project-memory/iphone-old-phones-slow-line-2026-12-23-report.md)
stands on. `fcf2219` is "before"; the branch of this note is "after".

- `open.mjs <dist> <plain|br>`: the built app opened in Chromium on five slow
  lines, its processor slowed four times: when the app is drawn, when the
  page says it is loading and when it names the server, and a second open.
  `plain` sends gzip as Caddy did before, `br` the packed files as it does
  now.
- `opening.txt`: both builds, one after the other, nothing else running.
- `abort.mjs`: what each engine calls a request's own timeout. Chromium says
  `TimeoutError`; Safari's engine `AbortError`, whoever set the time.

Both scripts run with the frontend's own packages; `PLAYWRIGHT_BROWSERS_PATH`
names the browsers.

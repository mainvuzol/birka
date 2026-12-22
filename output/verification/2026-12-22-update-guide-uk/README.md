# The Ukrainian page for updating, going back and restoring, followed — 2026-12-22

`rehearse_update_guide_uk.py` reads each block from
`.ai/project-memory/server-update-uk.md` by its heading and runs it on the
server's own stack in Docker (Compose project `birka-edge-check`), on a shop
with data. `5a07375` is the old release, `5427c94` the new one, both at
`0041`.

| Part | What | Held | Log |
|---|---|---|---|
| `page` | A new version; the sorting-rules question and its remedy; back by code; a new version again; back by code and schema | 13 of 13 | [page.md](page.md) |
| `copy` | A copy opened with the owner's key and sent; everything back on the same server; the same on a new one; each with a phone lost, a role given and a customer erased after the copy | 17 of 17 | [copy.md](copy.md) |

What stood in for a server is in the script's first lines: a clone for
`/srv/birka`, `localhost` with Caddy's own certificate, no `ssh`, and the
prune, `sudo chown` and the monthly fresh `ops` build left out.

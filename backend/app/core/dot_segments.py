"""A path with a dot segment is answered as one that names nothing, before
its body is read (hardening pass 5).

Caddy measures a request's body against the limit of its path cleaned of
`.` and `..` (infra/Caddyfile), but passes the path on as it came, and the
router takes `..` for a path parameter. So `/api/v1/orders/../snapshots`
was let through the edge with the stock file's 1 MB and reached
`POST /orders/{order_id}/{action}`, which reads its body before anything
refuses it: every other path's 64 000 bytes did not hold there. No route of
this API has a dot segment, so such a path is answered as an unknown one is,
404 `{"detail": "Not Found"}`, and its body is never read. Percent-encoded
dots are caught too: the server decodes the path before the app sees it.
"""

from __future__ import annotations

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send


def has_dot_segment(path: str) -> bool:
    return any(segment in (".", "..") for segment in path.split("/"))


class DotSegmentMiddleware:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and has_dot_segment(scope["path"]):
            # What the router answers a path it does not know.
            await JSONResponse({"detail": "Not Found"}, status_code=404)(scope, receive, send)
            return
        await self.app(scope, receive, send)

"""A path with a dot segment is answered as an unknown path is, and its body
is never read (app/core/dot_segments.py): Caddy measures the body against
the cleaned path's limit, so `/api/v1/orders/../snapshots` came through with
the stock file's 1 MB and reached an endpoint that reads its body first."""

from __future__ import annotations

import asyncio
from typing import Any

import pytest

from app.core.dot_segments import DotSegmentMiddleware, has_dot_segment
from app.main import create_app

BODY = b'{"x": "' + b"a" * 200_000 + b'"}'


def answered(app: Any, path: str) -> tuple[int | None, bytes, dict[str, str], int]:
    """The status, body and headers `app` answers a POST of BODY to `path`
    with, and how many bytes of BODY it read."""
    sent: list[dict[str, Any]] = []
    chunks = [BODY]
    read = 0

    async def receive() -> dict[str, Any]:
        nonlocal read
        if chunks:
            chunk = chunks.pop()
            read += len(chunk)
            return {"type": "http.request", "body": chunk, "more_body": False}
        return {"type": "http.disconnect"}

    async def send(message: dict[str, Any]) -> None:
        sent.append(message)

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": "POST",
        "scheme": "http",
        # As uvicorn passes it: percent-encoding already decoded.
        "path": path,
        "raw_path": path.encode(),
        "query_string": b"",
        "root_path": "",
        "headers": [
            (b"content-type", b"application/json"),
            (b"content-length", str(len(BODY)).encode()),
        ],
        "client": ("127.0.0.1", 1),
        "server": ("127.0.0.1", 80),
    }
    asyncio.run(app(scope, receive, send))
    start = next((m for m in sent if m["type"] == "http.response.start"), None)
    body = b"".join(m.get("body", b"") for m in sent if m["type"] == "http.response.body")
    headers = {k.decode().lower(): v.decode() for k, v in (start or {}).get("headers", [])}
    return (start or {}).get("status"), body, headers, read


@pytest.mark.parametrize(
    "path",
    [
        "/api/v1/orders/../snapshots",
        "/api/v1/orders/./snapshots",
        "/api/v1/../v1/sales",
        "/api/v1/sales/..",
        "/api/v1/snapshots/./",
    ],
)
def test_a_dot_segment_is_answered_as_an_unknown_path_with_its_body_unread(path: str) -> None:
    app = create_app()
    status, body, headers, read = answered(app, path)
    unknown_status, unknown_body, _, _ = answered(app, "/api/v1/nothing/here")
    assert (status, body) == (404, b'{"detail":"Not Found"}')
    assert (status, body) == (unknown_status, unknown_body)
    assert read == 0
    assert headers.get("x-request-id")


@pytest.mark.parametrize(
    ("path", "dotted"),
    [
        ("/api/v1/orders/../snapshots", True),
        ("/api/v1/orders/./snapshots", True),
        ("..", True),
        ("/api/v1/orders/a.b/arrive", False),
        ("/api/v1/orders/.../arrive", False),
        ("/api/v1/orders/..x/arrive", False),
        ("/api/v1/sales/", False),
        ("/api/v1//sales", False),
    ],
)
def test_only_a_whole_segment_of_dots_counts(path: str, dotted: bool) -> None:
    assert has_dot_segment(path) is dotted


def test_any_other_path_is_passed_on_untouched() -> None:
    seen: list[str] = []

    async def inner(scope: dict[str, Any], receive: Any, send: Any) -> None:
        seen.append(scope["path"])
        message = await receive()
        await send({"type": "http.response.start", "status": 204, "headers": []})
        await send({"type": "http.response.body", "body": message["body"][:0]})

    status, _, _, read = answered(DotSegmentMiddleware(inner), "/api/v1/orders/a.b/arrive")
    assert (status, read, seen) == (204, len(BODY), ["/api/v1/orders/a.b/arrive"])

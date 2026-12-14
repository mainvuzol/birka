"""Structured logging.

JSON in deployed environments so logs are queryable; human-readable locally.
Every line carries the correlation id of the request that produced it.

The customers' phones and names are kept out of the logs
(`.ai/project-memory/known-risks.md`, customer credit). They reach a log by two
paths that no call site chooses: the query string of a debt search
(`GET /credits/customers?query=<name or phone>`), which uvicorn's access line
repeats, and the values PostgreSQL repeats in an error's DETAIL, which a
traceback carries. Both are cut here, where every line passes.

So is the bot's token. Telegram's address for a bot holds it
(`https://api.telegram.org/bot<token>/<method>`), and an error from a call
to Telegram can repeat that address. The token controls the bot and is the
key that signs every launch of the app, so whoever reads a log holding it
could sign in as anyone (found on 2026-10-03, making failures visible).
"""

from __future__ import annotations

import logging
import re
import sys
from typing import Any

import structlog

from app.core.config import Settings
from app.core.correlation import get_correlation_id

# PostgreSQL repeats the values it refused. A CHECK or NOT NULL violation
# prints the whole row ("Failing row contains (…)"); a unique, foreign-key or
# exclusion violation prints the key ("Key (phone_digits)=(0671234567) already
# exists"). For a debt that row is the customer's name and phone. The first line
# of the error, which names the table and the constraint, says what went wrong
# without them, so only the values are cut: from the opening parenthesis to the
# end of the DETAIL, not of its first line, since a value may hold a line
# break. The DETAIL ends where SQLAlchemy's statement, a HINT, the next
# chained exception (after a blank line) or the text itself ends.
# `hide_parameters` on the engine (app/core/db.py) does not touch this text,
# because PostgreSQL, not SQLAlchemy, writes it.
_DETAIL_END = r"(?=\n\[SQL: |\nHINT: |\n\(Background on this error|\n\n|\Z)"
_FAILING_ROW = re.compile(r"([Ff]ailing row contains )\(.*?" + _DETAIL_END, re.DOTALL)
_KEY_VALUES = re.compile(r"([Kk]ey \(.*?\)=)\(.*?" + _DETAIL_END, re.DOTALL)
_HIDDEN = r"\1(values hidden)"

# A validation error repeats the value it refused too: Pydantic as
# `[type=…, input_value='0671…', input_type=str]`, and FastAPI, when an answer
# breaks its own model, the whole object as `{'type': …, 'input': {…}}`, one
# error a line. A bug in a debt's answer would put the customer's name and
# phone into the log and Sentry, so the value is cut, the error's type and
# place kept (security review 2026-12-14).
_INPUT_VALUE = re.compile(r"(input_value=).*?(, input_type=)")
_INPUT_KEY = re.compile(r"('input': ).*")

# A query string inside free text: the "?" that follows a path, up to the next
# space or quote. A "?" ending an ordinary sentence has no path before it and is
# left alone.
_QUERY_AFTER_PATH = re.compile(r"(/[^\s?\"']*)\?[^\s\"']*")


# A bot's token, `<bot id>:<secret>`, where Telegram's address names the bot:
# `/bot<token>/`. The "bot" before it keeps times such as 10:00 untouched.
# Nothing is asked of what precedes "bot", and the colon may be %3A: an
# address encoded inside another writes its slash as %2F and its colon so.
_BOT_TOKEN = re.compile(r"bot\d+(?::|%3[Aa])[A-Za-z0-9_-]+")


def without_bot_token(text: str) -> str:
    """`text` with any bot token in it cut, the word "bot" kept."""
    return _BOT_TOKEN.sub("bot(token hidden)", text)


def redact_database_values(text: str) -> str:
    """`text` without the row or key values PostgreSQL repeats in an error,
    nor the value a validation error repeats."""
    text = _KEY_VALUES.sub(_HIDDEN, _FAILING_ROW.sub(_HIDDEN, text))
    return _INPUT_KEY.sub(r"\1(values hidden)}", _INPUT_VALUE.sub(r"\1(values hidden)\2", text))


def without_query(url: str) -> str:
    """A URL or path without its query string and fragment."""
    return url.split("?", 1)[0].split("#", 1)[0]


def without_query_strings(text: str) -> str:
    """Free text with the query string cut from every path in it."""
    return _QUERY_AFTER_PATH.sub(r"\1", text)


class _AccessLineWithoutQuery(logging.Filter):
    """Write uvicorn's access line with the path only, never its query.

    uvicorn logs `client - "METHOD path?query HTTP/1.1" status`, the query as it
    came. A debt search puts a customer's name or phone there, and the line
    would sit in the server's Docker log for as long as 50 MB of lines last.
    The method, path, status and client stay: they are what an access line is
    read for.

    A filter on the logger runs before any handler, so Sentry, which records
    every log line as a breadcrumb, is handed the line already cut.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.args, tuple):
            # uvicorn's arguments are (client, method, path, http version,
            # status); only the path can hold a "?".
            record.args = tuple(
                without_query(arg) if isinstance(arg, str) else arg for arg in record.args
            )
        if isinstance(record.msg, str):
            record.msg = without_query_strings(record.msg)
        return True


class _RedactingFormatter(logging.Formatter):
    """The stdout format, with PostgreSQL's repeated values and any bot token
    cut.

    An unhandled error is written by uvicorn with its whole traceback, and a
    database error's text carries PostgreSQL's DETAIL; a failed call to
    Telegram may name its address, token and all.
    """

    def format(self, record: logging.LogRecord) -> str:
        return without_bot_token(redact_database_values(super().format(record)))


def _add_correlation_id(
    _logger: Any, _method: str, event_dict: structlog.types.EventDict
) -> structlog.types.EventDict:
    correlation_id = get_correlation_id()
    if correlation_id:
        event_dict["request_id"] = correlation_id
    return event_dict


def _redact_exception(
    _logger: Any, _method: str, event_dict: structlog.types.EventDict
) -> structlog.types.EventDict:
    """The same cut for a traceback that structlog writes itself
    (`logger.exception(...)`), which never passes a stdlib formatter."""
    exception = event_dict.get("exception")
    if isinstance(exception, str):
        event_dict["exception"] = redact_database_values(exception)
    return event_dict


class _WithoutBotToken:
    """structlog's last step: the line as rendered, any bot token in it cut.

    After rendering, so no field escapes it: an `error=` string, a traceback,
    a value nested in a list.
    """

    def __init__(self, render: structlog.types.Processor) -> None:
        self._render = render

    def __call__(self, logger: Any, method: str, event_dict: structlog.types.EventDict) -> Any:
        line = self._render(logger, method, event_dict)
        return without_bot_token(line) if isinstance(line, str) else line


def configure_logging(settings: Settings) -> None:
    """Configure structlog and the stdlib root logger once, at startup."""
    level = getattr(logging, settings.log_level.upper(), logging.INFO)

    stdout = logging.StreamHandler(sys.stdout)
    stdout.setFormatter(_RedactingFormatter("%(message)s"))
    # A no-op when the root logger already has a handler, as before.
    logging.basicConfig(handlers=[stdout], level=level)
    # uvicorn installs its own handlers; let records flow to the root logger
    for noisy in ("uvicorn", "uvicorn.error", "uvicorn.access"):
        named = logging.getLogger(noisy)
        if noisy == "uvicorn.access" and not named.handlers and not named.propagate:
            # `uvicorn --no-access-log` leaves the access logger like this;
            # routing it to the root would switch the access log back on.
            continue
        named.handlers.clear()
        named.propagate = True

    access = logging.getLogger("uvicorn.access")
    if not any(isinstance(existing, _AccessLineWithoutQuery) for existing in access.filters):
        access.addFilter(_AccessLineWithoutQuery())

    processors: list[structlog.types.Processor] = [
        structlog.contextvars.merge_contextvars,
        # Deliberately the plain processors, not the structlog.stdlib ones:
        # this configuration writes directly (PrintLoggerFactory) rather than
        # through a stdlib logger, and add_logger_name needs a stdlib record.
        structlog.processors.add_log_level,
        _add_correlation_id,
        structlog.processors.TimeStamper(fmt="iso", utc=True),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        _redact_exception,
    ]
    processors.append(
        _WithoutBotToken(
            structlog.processors.JSONRenderer()
            if settings.log_json
            else structlog.dev.ConsoleRenderer(colors=False)
        )
    )

    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(level),
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


class _ModuleLogger:
    """A module's logger that takes the configuration in force when it writes.

    Modules make their logger at import (`logger = get_logger(__name__)`),
    before `configure_logging` runs. A logger bound then keeps structlog's
    defaults for good: its lines ignored the level, were not JSON, carried no
    request id, and wrote a traceback with locals and with a refused row's
    values (a customer's name and phone) unredacted. Found on 2026-10-03,
    while making failures visible. So the binding is made for each line.
    """

    __slots__ = ("_name",)

    def __init__(self, name: str) -> None:
        self._name = name

    def __getattr__(self, method: str) -> Any:
        return getattr(structlog.get_logger().bind(logger=self._name), method)


def get_logger(name: str) -> Any:
    """Logger bound to the calling module's name, configured as of each line."""
    return _ModuleLogger(name)


__all__ = [
    "configure_logging",
    "get_logger",
    "redact_database_values",
    "without_bot_token",
    "without_query",
    "without_query_strings",
]

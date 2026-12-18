"""Application settings.

Everything the application needs to run comes from the environment. No secret
has a usable default: `SECURITY: production` settings must be supplied, and the
application refuses to start without them.
"""

from __future__ import annotations

import re
from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

AppEnv = Literal["local", "ci", "staging", "production"]

# RFC 7518 section 3.2 minimum for HS256.
MIN_SESSION_SECRET_BYTES = 32

# Session secrets written in this repository, which is public: CI's, the
# local stack's, the tests', a rehearsal's. A server started with one signs
# tokens anyone could forge, so a deployed environment refuses them
# (security review 2026-12-14). `tests/unit/test_config.py` finds every one
# written in any file the repository tracks (hardening pass 5: it read CI
# and `infra/` alone, and missed the tests' and the documents'), under any
# name with SECRET in it (review of #301, 2026-12-19: a test's `SECRET =`
# and `secret=` were missed).
PUBLIC_SESSION_SECRETS = frozenset(
    {
        "a-different-secret-of-adequate-length",
        "adjustment-secret-32-bytes-long!",
        "another-secret-that-is-at-least-32-bytes",
        "birka-e2e-only-not-a-real-secret-20260924",
        "cash-schema-secret-at-least-32-bytes-long",
        "ci-e2e-session-secret-long-enough-32",
        # CI's edge job's, before it made one with `openssl rand`: still in
        # the repository's history.
        "ci-edge-session-secret-that-is-long-enough-32",
        "ci-perf-session-secret-long-enough-32",
        "ci-perf-session-secret-that-is-long-enough-32",
        "ci-session-secret-that-is-long-enough-32",
        "edge-bodies-secret-at-least-32-bytes",
        "inventory-regression-secret-at-least-32-bytes",
        "local-session-secret-that-is-long-enough-32",
        "privacy-test-session-secret-at-least-32-bytes",
        "private-test-secret-at-least-32-bytes",
        "product-lifecycle-secret-at-least-32-bytes",
        "readiness-secret-at-least-32-bytes",
        "receipt-units-secret-32-bytes!!!",
        "receiving-reads-secret-32-bytes!",
        "retry-contract-secret-32-bytes!!",
        "server-unavailable-secret-at-least-32-bytes",
        "shared-warehouse-secret-at-least-32-bytes",
        "sign-in-outcomes-secret-at-least-32-bytes",
        "snapshot-test-secret-at-least-32-bytes",
        "till-search-secret-32-bytes-long!",
        "transfer-command-secret-at-least-32-bytes",
        "unit-test-session-secret-32-bytes-min",
        "unit-test-session-secret-at-least-32-bytes",
    }
)


class Settings(BaseSettings):
    """Runtime configuration, read from environment variables prefixed ``BIRKA_``."""

    model_config = SettingsConfigDict(
        env_prefix="BIRKA_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: AppEnv = "local"
    # Set by the server's compose file (infra/docker-compose.yml) for the
    # API: there, `local` or `ci` would skip every check below, so the API
    # refuses them (security review 2026-12-14). A measurement that runs the
    # server's image as `ci` says `-e BIRKA_ON_SERVER=false` too.
    on_server: bool = False
    debug: bool = False

    # --- database ----------------------------------------------------------
    # PostgreSQL 15+ is required: the catalog schema uses UNIQUE NULLS NOT
    # DISTINCT (ADR-0002). The deployed version is pinned to 17.
    database_url: str = "postgresql+asyncpg://birka:birka@localhost:5432/birka"
    db_pool_size: int = 5
    db_max_overflow: int = 5
    db_echo: bool = False
    # A statement that runs longer is cancelled, and a transaction left open
    # and idle is ended, so one stuck request cannot hold a connection, or a
    # lock, for good (0 turns either off). Waiting for a free connection gives
    # up before the phone does (20 s, frontend/src/shared/api.ts), so the
    # seller is told the server is busy rather than that it never answered.
    db_statement_timeout_seconds: float = Field(default=30, ge=0)
    db_idle_in_transaction_timeout_seconds: float = Field(default=60, ge=0)
    db_pool_timeout_seconds: float = Field(default=10, gt=0)
    # The password of `birka_app`, the role the API and backup-watch connect
    # as (ADR-0016). Only `scripts.app_role` reads it, run as the owner to
    # give that role its password and rights.
    app_db_password: SecretStr = SecretStr("")

    # --- telegram ----------------------------------------------------------
    telegram_bot_token: SecretStr = SecretStr("")
    # How old Telegram initData may be when it is presented for login.
    telegram_init_data_max_age_seconds: int = 3600

    # --- session -----------------------------------------------------------
    session_secret: SecretStr = SecretStr("")
    # Owner decision, 2026-10-03: a seller stays signed in 12 hours.
    session_ttl_seconds: int = 12 * 3600
    # Sign-ins one address may make (`app.core.rate_limit`): a burst, then so
    # many a minute. Raised only for the end-to-end journeys, which sign in
    # from one address far more often than people do.
    sign_ins_per_minute: int = Field(default=30, gt=0)
    sign_in_burst: int = Field(default=30, gt=0)
    # Signed-in requests one person may make, on all their phones together
    # (`app.core.rate_limit`; owner decision, 2026-10-10): a burst, then so
    # many a minute. Measured: the busiest journey makes 51 requests, and an
    # opened app about 30 at once. The heavy ones, which parse a file or a
    # catalogue line, have a bucket of their own: the busiest journey makes 7.
    # Raised only for the end-to-end journeys and the hot path, which each
    # act as one person far faster than anyone can.
    requests_per_minute_per_person: int = Field(default=300, gt=0)
    request_burst_per_person: int = Field(default=300, gt=0)
    heavy_requests_per_minute_per_person: int = Field(default=20, gt=0)
    heavy_request_burst_per_person: int = Field(default=20, gt=0)

    # --- the site's certificate ---------------------------------------------
    # The domain the Mini App is served on, as Caddy serves it (BIRKA_DOMAIN
    # in compose). The owner decided on 2026-10-03 that the bot tells them a
    # week before its certificate runs out; `scripts.backup_watch` looks.
    # Unset, localhost or a bare address: there is no public certificate, and
    # nothing is looked at.
    public_domain: str | None = None
    # Where the watcher asks for that certificate: Caddy, on the compose
    # network, asked for `public_domain` as a browser would ask for it.
    edge_host: str = "caddy"
    edge_port: int = 443

    # --- watching the server --------------------------------------------------
    # Owner decision, 2026-10-03: trouble on the server is told by the bot to
    # the owner (whoever hears about backups) and to an administrator. The
    # administrator is not an account in the app: their Telegram user id,
    # comma-separated if there are several, after they press «Start» in the
    # bot (BIRKA_ADMIN_TELEGRAM_IDS="123456789").
    admin_telegram_ids: Annotated[list[int], NoDecode] = Field(default_factory=list)
    # Where the watcher checks in every 10 minutes with the outside service
    # that notices a server dead whole (owner decision, 2026-10-03). Unset:
    # nothing is sent anywhere.
    heartbeat_url: str | None = None
    # Where the watcher asks the API about itself, on the compose network.
    api_url: str = "http://api:8000"

    # --- observability -----------------------------------------------------
    log_level: str = "INFO"
    log_json: bool = True
    # Owner decision, 2026-10-03: unset for now, so error details stay in the
    # server's log; setting it turns Sentry on (app/core/sentry.py).
    sentry_dsn: str | None = None
    # The build: its git commit, given when the images are built. It names
    # the version in error reports and on the app's crash screen.
    release: str = Field(default="dev", max_length=40)
    # Notes about a broken screen that one address may send
    # (`POST /api/v1/client-errors`): a burst, then so many a minute.
    client_errors_per_minute: int = Field(default=10, gt=0)
    client_error_burst: int = Field(default=10, gt=0)

    # --- money -------------------------------------------------------------
    # Confirmed business fact F33. Stored explicitly on every monetary row so
    # historical data stays self-describing.
    default_currency_code: str = Field(default="UAH", min_length=3, max_length=3)

    @field_validator("database_url")
    @classmethod
    def _require_async_driver(cls, value: str) -> str:
        if not value.startswith("postgresql+asyncpg://"):
            raise ValueError(
                "database_url must use the postgresql+asyncpg driver; "
                f"got {value.split('://', 1)[0]!r}"
            )
        return value

    @field_validator("heartbeat_url", "sentry_dsn", mode="before")
    @classmethod
    def _empty_is_unset(cls, value: object) -> object:
        # Compose passes an unset variable as an empty string (`${VAR:-}`).
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("admin_telegram_ids", mode="before")
    @classmethod
    def _split_telegram_ids(cls, value: object) -> object:
        # Lenient on purpose: a refused setting stops the watcher, and with
        # it every alert, backups included. A part that is not a number is
        # dropped; the watcher's start line says how many administrators it
        # has (server runbook, step 8a).
        if isinstance(value, str):
            parts = re.split(r"[\s,;]+", value)
            return [part for part in parts if part.isascii() and part.isdigit()]
        if isinstance(value, int):
            return [value]
        return value

    @property
    def is_production(self) -> bool:
        return self.app_env in ("staging", "production")

    def require_runtime_secrets(self) -> None:
        """Fail fast when a deployed environment is missing a secret.

        Called during application startup rather than at import time, so tests
        and tooling can import the module without a full environment.
        """
        if self.on_server and not self.is_production:
            raise RuntimeError(
                f"Refusing to start on a server as {self.app_env}: "
                "BIRKA_APP_ENV must be production (or staging)"
            )
        if not self.is_production:
            return

        problems: list[str] = []
        if not self.telegram_bot_token.get_secret_value():
            problems.append("BIRKA_TELEGRAM_BOT_TOKEN is not set")

        session_secret = self.session_secret.get_secret_value()
        if not session_secret:
            problems.append("BIRKA_SESSION_SECRET is not set")
        elif len(session_secret.encode("utf-8")) < MIN_SESSION_SECRET_BYTES:
            # RFC 7518 §3.2: an HS256 key shorter than the hash output weakens
            # the signature. Session tokens are the only thing standing between
            # a stranger and a seller's account.
            problems.append(
                f"BIRKA_SESSION_SECRET must be at least {MIN_SESSION_SECRET_BYTES} bytes"
            )
        elif session_secret in PUBLIC_SESSION_SECRETS:
            problems.append(
                "BIRKA_SESSION_SECRET is one written in the repository; "
                "make one with `openssl rand -base64 32`"
            )

        if problems:
            raise RuntimeError(f"Refusing to start in {self.app_env}: " + "; ".join(problems))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Process-wide settings singleton."""
    return Settings()

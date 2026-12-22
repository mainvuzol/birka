"""The sorting rules PostgreSQL's image brings, by their version.

The database sorts Ukrainian names, and its text indexes are built, by the
ICU library inside PostgreSQL's image. When the image moves and its ICU with
it, a server's indexes are left built by the old rules: they can miss rows,
and nothing tells anyone. This fails first, where the image is moved, and
points at what the update then needs (server-runbook.md, "When the database's
sorting rules move"). Moving the version here says that was read.
"""

from __future__ import annotations

import os

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine

from tests.conftest import requires_database

pytestmark = [pytest.mark.integration, requires_database()]

#: Both PostgreSQL 17.11's image and 17.12's (2026-12-22).
RULES = "153.136.48"


async def test_the_images_sorting_rules_have_not_moved() -> None:
    engine = create_async_engine(os.environ["BIRKA_TEST_DATABASE_URL"])
    async with engine.connect() as connection:
        server, rules = (
            await connection.execute(
                text(
                    "SELECT version(), pg_database_collation_actual_version(oid) "
                    "FROM pg_database WHERE datname = current_database()"
                )
            )
        ).one()
    await engine.dispose()
    if "musl" not in server:
        pytest.skip("not the server's image (Alpine's): a developer's PostgreSQL has its own ICU")

    assert rules == RULES, (
        "PostgreSQL's image brings other sorting rules: after this release a server's text "
        "indexes must be built again (server-runbook.md, «When the database's sorting rules move»)"
    )

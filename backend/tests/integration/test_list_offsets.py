"""The lists read page by page take an offset up to 100 000, and refuse one
past it, over HTTP against real PostgreSQL.

The credits' two lists stopped at 10 000: five years of paid debts, each
erased one a row of its own, stopped «Сплачені» at its 10 020th row
(«Показати ще» over five years, rehearsed 2026-12-20). They were raised then
(`test_customer_credit.py`); these four kept 10 000 until 2026-12-21. Every
offset stays bounded (security review, 2026-12-14).
"""

from __future__ import annotations

import os
from collections.abc import AsyncIterator

import pytest
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine as new_engine

from app.modules.authz.permissions import DEFAULT_ROLE_PERMISSIONS, RoleCode
from tests.conftest import requires_database
from tests.integration.test_shared_warehouse import api, make_two_shops

pytestmark = [pytest.mark.integration, requires_database()]

OWNER = DEFAULT_ROLE_PERMISSIONS[RoleCode.OWNER]


@pytest.fixture
async def engine() -> AsyncIterator[AsyncEngine]:
    instance = new_engine(os.environ["BIRKA_TEST_DATABASE_URL"])
    yield instance
    await instance.dispose()


@pytest.fixture
def maker(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)


@pytest.mark.parametrize(
    "url",
    [
        "/api/v1/supplier-invoices",
        "/api/v1/supplier-returns",
        "/api/v1/borrowed",
        "/api/v1/snapshots",
    ],
)
async def test_a_list_is_read_past_its_ten_thousandth_row_and_stays_bounded(maker, url: str):
    shops = await make_two_shops(maker)
    store = {"store_id": str(shops.primary_store)}
    async with api(maker, shops.scope(shops.primary_store, OWNER)) as client:
        first = await client.get(url, params=store)
        assert first.status_code == 200, first.text
        for offset in (10_020, 100_000):
            deep = await client.get(url, params=store | {"offset": offset})
            assert deep.status_code == 200, deep.text
            assert deep.json() == {"items": [], "has_more": False}
        for invalid in (100_001, -1):
            refused = await client.get(url, params=store | {"offset": invalid})
            assert refused.status_code == 422, refused.text

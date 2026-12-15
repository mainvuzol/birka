"""Whoever may not act in a store at all is refused before a row of that store
is locked, so a refusal that answers nothing never waits on, or holds, a
colleague's command (security review 2026-12-14): a debt's payment and
write-off, an invoice's commands, and every step of «Брак». A refusal that
answers a resend by whoever made it is made under the row's lock, which a
first sending still running holds: that one still waits, and is conclusive
(ADR-0013, `credit.service._own`). «Брак»'s take and confirm honour a block
that races them, as every other step's ledger command does.

Each refusal is asked while another transaction holds the row `FOR UPDATE`,
as a colleague's command in flight would. Over HTTP against real PostgreSQL;
all data is synthetic.
"""

from __future__ import annotations

import asyncio
import os
import uuid
from collections.abc import AsyncIterator, Awaitable
from contextlib import asynccontextmanager

import httpx
import pytest
from sqlalchemy import text, update
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine as new_engine

from app.modules.authz.permissions import DEFAULT_ROLE_PERMISSIONS, Permission, RoleCode
from app.modules.tenancy.models import Store
from tests.conftest import requires_database
from tests.integration.test_customer_credit import on_credit
from tests.integration.test_damaged_units import damaged_bin, listed, step
from tests.integration.test_shared_warehouse import TwoShops, api, make_two_shops
from tests.integration.test_supplier_invoices import invoice_body, record
from tests.integration.test_supplier_returns import supplier

pytestmark = [pytest.mark.integration, requires_database()]

SELLER = DEFAULT_ROLE_PERMISSIONS[RoleCode.SELLER]
MANAGER = DEFAULT_ROLE_PERMISSIONS[RoleCode.MANAGER]

# Long enough that a request which waits for the lock is never mistaken for
# one that did not; a refusal made before it takes milliseconds.
PATIENCE = 3.0


@pytest.fixture
async def engine() -> AsyncIterator[AsyncEngine]:
    instance = new_engine(os.environ["BIRKA_TEST_DATABASE_URL"])
    yield instance
    await instance.dispose()


@pytest.fixture
def maker(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)


@asynccontextmanager
async def held(maker, table: str, row_id: str) -> AsyncIterator[None]:
    """The row locked `FOR UPDATE` by a transaction left open, as a
    colleague's command still running holds it; let go on leaving."""
    async with maker() as session, session.begin():
        locked = await session.execute(
            text(f"SELECT id FROM {table} WHERE id = :id FOR UPDATE"),  # noqa: S608
            {"id": uuid.UUID(row_id)},
        )
        assert locked.scalar_one() is not None
        yield
        await session.rollback()


async def while_held(
    maker, table: str, row_id: str, request: Awaitable[httpx.Response]
) -> tuple[bool, httpx.Response]:
    """Whether `request` was answered while the row was held, and its answer.
    Never cancelled: one that waits is answered once the row is let go."""
    async with held(maker, table, row_id):
        task = asyncio.ensure_future(request)
        done, _ = await asyncio.wait({task}, timeout=PATIENCE)
    return task in done, await task


async def as_(maker, shops: TwoShops, store: uuid.UUID, permissions, path: str, body: dict):
    async with api(maker, shops.scope(store, permissions)) as client:
        return await client.post(path, json=body)


def command(**body: str) -> dict:
    return {"command_id": str(uuid.uuid4())} | body


async def test_a_debt_is_never_waited_on_by_one_who_may_not_act_in_its_store(maker):
    sale, _, _ = await on_credit(maker, shops := await _shops(maker))
    credit = sale["credit"]["credit_id"]
    path = f"/api/v1/credits/{credit}"
    for permissions, action, body in (
        (SELLER, "payments", command(amount="100.00", payment_method="CASH")),
        (MANAGER, "write-off", command(reason="не віддасть")),
    ):
        answered, answer = await while_held(
            maker,
            "customer_credit",
            credit,
            as_(maker, shops, shops.child_store, permissions, f"{path}/{action}", body),
        )
        assert answer.status_code == 403, answer.text
        assert answer.json()["code"] == "FORBIDDEN_STORE"
        assert answered, f"{action}: the refusal waited for the debt's row"


async def test_a_resend_by_one_whose_right_is_gone_still_waits_and_is_conclusive(maker):
    """The lock is what makes the lookup conclusive: a first sending still
    running is waited for, so its phone is never told that nothing was
    recorded while it is being recorded (ADR-0013)."""
    sale, _, _ = await on_credit(maker, shops := await _shops(maker))
    credit = sale["credit"]["credit_id"]
    without = SELLER - {Permission.SALE_CREDIT}
    answered, answer = await while_held(
        maker,
        "customer_credit",
        credit,
        as_(
            maker,
            shops,
            shops.primary_store,
            without,
            f"/api/v1/credits/{credit}/payments",
            command(amount="100.00", payment_method="CASH"),
        ),
    )
    assert not answered, "a resend's lookup was made without the debt's lock"
    assert answer.status_code == 403, answer.text
    assert answer.json()["code"] == "PERMISSION_DENIED"
    assert answer.json()["details"]["recorded"] is False


async def test_an_invoice_is_never_waited_on_by_one_who_may_not_act_in_its_store(maker):
    shops = await _shops(maker)
    belardi = (await supplier(maker, shops)).json()["id"]
    made = await record(maker, shops, invoice_body(shops.primary_store, belardi, "900.00"))
    assert made.status_code == 201, made.text
    invoice = made.json()["id"]
    path = f"/api/v1/supplier-invoices/{invoice}"
    for action, body in (
        ("payments", command(amount="100.00")),
        ("write-off", command(reason="постачальник пробачив")),
        ("cancel", {"reason": "записали двічі"}),
    ):
        answered, answer = await while_held(
            maker,
            "supplier_invoice",
            invoice,
            as_(maker, shops, shops.child_store, MANAGER, f"{path}/{action}", body),
        )
        assert answer.status_code == 403, answer.text
        assert answer.json()["code"] == "FORBIDDEN_STORE"
        assert answered, f"{action}: the refusal waited for the invoice's row"


async def test_a_damaged_unit_is_never_waited_on_by_one_who_may_not_handle_its_bin(maker):
    shops, _, _, _ = await damaged_bin(maker)
    unit = (await listed(maker, shops))[0]["id"]
    for store, permissions, code in (
        # Another store's seller, and a seller of its own store asked for
        # what only a manager does there.
        (shops.child_store, SELLER, "FORBIDDEN_STORE"),
        (shops.primary_store, SELLER, "PERMISSION_DENIED"),
    ):
        action = "take" if code == "FORBIDDEN_STORE" else "return-to-supplier"
        answered, answer = await while_held(
            maker,
            "damaged_unit",
            unit,
            as_(
                maker,
                shops,
                store,
                permissions,
                f"/api/v1/damaged-units/{unit}/{action}",
                {"supplier_id": str(uuid.uuid4())} if action == "return-to-supplier" else {},
            ),
        )
        assert answer.status_code == 403, answer.text
        assert answer.json()["code"] == code
        assert answered, f"{action}: the refusal waited for the unit's row"


@pytest.mark.parametrize("action", ["take", "confirm"])
async def test_a_block_that_races_a_damaged_step_is_honoured(maker, action):
    """The scope is read before the store is blocked, as a request already
    past its check would be: the step itself must see the block."""
    shops, _, _, _ = await damaged_bin(maker)
    unit = (await listed(maker, shops))[0]["id"]
    if action == "confirm":
        taken = await step(maker, shops, unit, "take")
        assert taken.status_code == 200, taken.text
    async with maker() as session, session.begin():
        await session.execute(
            update(Store).where(Store.id == shops.primary_store).values(state="BLOCKED")
        )
    # `step` builds the scope from the fixture, as the store traded.
    answer = await step(maker, shops, unit, action)
    assert answer.status_code == 403, answer.text
    assert answer.json()["code"] == "STORE_NOT_TRADING"
    async with maker() as session, session.begin():
        await session.execute(
            update(Store).where(Store.id == shops.primary_store).values(state="ACTIVE")
        )
    status = {"take": "AWAITING", "confirm": "INSPECTING"}[action]
    assert (await listed(maker, shops))[0]["status"] == status


async def _shops(maker) -> TwoShops:
    return await make_two_shops(maker)

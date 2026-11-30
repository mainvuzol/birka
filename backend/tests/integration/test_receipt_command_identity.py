"""A goods receipt is a business operation, not just its side effects.

Every other command that writes stock — a sale, a refund, a transfer, an
approved legacy list — carries a permanent `command_id` under
`UNIQUE (organization_id, command_id)`. That is invariant I20: *a critical
command can never create a second business operation, at any distance in
time.* Receiving goods did not, and nothing recorded a decision to exempt it.

Before `0016` the protection was the 7-day response cache and nothing else.
The first test here is the reproduction that was run against the old code:
delete the cache row, replay the identical request, and the delivery is
received twice. The client pattern that reaches past seven days is the
ordinary one — a command written to durable storage before it is sent and
replayed when the app is opened again, which is exactly what the till does
for a sale.
"""

from __future__ import annotations

import asyncio
import os
import uuid
from contextlib import asynccontextmanager
from dataclasses import replace

import httpx
import pytest
from sqlalchemy import delete, func, select, text
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.api.deps import get_current_scope, session_dependency
from app.core.config import Settings
from app.core.idempotency import IdempotencyRecord
from app.main import create_app
from app.modules.authz.permissions import Permission
from app.modules.inventory.models import GoodsReceipt, StockLot
from app.modules.inventory.service import current_quantity
from app.modules.tenancy.models import Store
from tests.conftest import requires_database
from tests.integration.test_sale_command import make_shop

pytestmark = [pytest.mark.integration, requires_database()]

RECEIVER = frozenset({Permission.INVENTORY_RECEIVE, Permission.INVENTORY_VIEW})
# Whoever may no longer receive goods: the right taken away meanwhile.
VIEWER = frozenset({Permission.INVENTORY_VIEW})
RECEIPTS = "/api/v1/inventory/receipts"


@pytest.fixture
async def maker():
    engine = create_async_engine(os.environ["BIRKA_TEST_DATABASE_URL"])
    yield async_sessionmaker(engine, expire_on_commit=False)
    await engine.dispose()


@asynccontextmanager
async def client_for(maker, shop, permissions=RECEIVER, *, user_id=None):
    app = create_app(Settings(app_env="local", session_secret="receipt-secret-32-bytes-long!!!"))

    async def sessions():
        async with maker() as session:
            yield session

    scope = shop.scope(permissions)
    if user_id is not None:
        # Someone else of the same shop.
        scope = replace(scope, user_id=user_id)
    app.dependency_overrides[session_dependency] = sessions
    app.dependency_overrides[get_current_scope] = lambda: scope
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app), base_url="http://warehouse"
    ) as client:
        yield client


def delivery(shop, command_id: uuid.UUID, *, quantity: int = 10) -> dict:
    return {
        "store_id": str(shop.store_id),
        "location_id": str(shop.location_id),
        "command_id": str(command_id),
        "lines": [
            {
                "product_variant_id": str(shop.variant_id),
                "size_id": str(shop.size_id),
                "quantity": quantity,
            }
        ],
    }


async def held(maker, shop) -> tuple[int, int]:
    async with maker() as session:
        quantity = await current_quantity(
            session,
            location_id=shop.location_id,
            product_variant_id=shop.variant_id,
            size_id=shop.size_id,
        )
        lots = await session.scalar(
            select(func.count())
            .select_from(StockLot)
            .where(StockLot.location_id == shop.location_id)
        )
    return quantity or 0, lots or 0


async def forget_the_cache(maker) -> None:
    """What seven days do on their own."""
    async with maker() as session:
        await session.execute(delete(IdempotencyRecord))
        await session.commit()


async def keys_kept(maker, *keys: str) -> int:
    async with maker() as session:
        found = await session.scalar(
            select(func.count())
            .select_from(IdempotencyRecord)
            .where(IdempotencyRecord.key.in_(keys))
        )
    return found or 0


async def test_a_delivery_is_received_once_however_long_the_retry_takes(maker):
    """The reproduction. Before `0016` the last assertion read 20 units, 2 lots."""
    async with maker() as session:
        shop = await make_shop(session)
    command_id = uuid.uuid4()
    key = str(uuid.uuid4())
    async with client_for(maker, shop) as client:
        first = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": key},
            json=delivery(shop, command_id),
        )
        assert first.status_code == 201, first.text
        cached = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": key},
            json=delivery(shop, command_id),
        )
        assert cached.status_code == 201
        assert cached.json() == first.json()
    assert await held(maker, shop) == (10, 1)

    await forget_the_cache(maker)

    async with client_for(maker, shop) as client:
        late = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": key},
            json=delivery(shop, command_id),
        )
    assert late.status_code == 201, late.text
    assert late.json() == first.json(), "the durable replay must return the original receipt"
    assert await held(maker, shop) == (10, 1), "the delivery must not arrive twice"


async def test_a_new_transport_key_is_still_the_same_delivery(maker):
    """The key is transport, the `command_id` is the operation."""
    async with maker() as session:
        shop = await make_shop(session)
    command_id = uuid.uuid4()
    async with client_for(maker, shop) as client:
        first = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json=delivery(shop, command_id),
        )
        again = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json=delivery(shop, command_id),
        )
    assert first.status_code == 201, first.text
    assert again.status_code == 201
    assert again.json()["id"] == first.json()["id"]
    assert await held(maker, shop) == (10, 1)


async def test_the_same_command_for_a_different_delivery_is_refused(maker):
    """One of the two payloads is a client bug; guessing would invent stock."""
    async with maker() as session:
        shop = await make_shop(session)
    command_id = uuid.uuid4()
    async with client_for(maker, shop) as client:
        first = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json=delivery(shop, command_id, quantity=10),
        )
        assert first.status_code == 201, first.text
        await forget_the_cache(maker)
        conflict = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json=delivery(shop, command_id, quantity=99),
        )
    assert conflict.status_code == 409
    assert conflict.json()["code"] == "IDEMPOTENCY_CONFLICT"
    assert conflict.json()["details"]["command_id"] == str(command_id)
    assert await held(maker, shop) == (10, 1)


async def test_the_same_command_towards_another_warehouse_is_refused(maker):
    """Why the warehouse is in the permanent fingerprint.

    Without it, a retry aimed at a different warehouse would be judged a
    retry and answered "received" about goods that never went there.
    """
    from tests.conftest import provision_location

    async with maker() as session:
        shop = await make_shop(session)
        elsewhere = await provision_location(
            session, organization_id=shop.organization_id, store_id=shop.store_id, name="Другий"
        )
        await session.commit()
    command_id = uuid.uuid4()
    async with client_for(maker, shop) as client:
        first = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json=delivery(shop, command_id),
        )
        assert first.status_code == 201, first.text
        await forget_the_cache(maker)
        moved = delivery(shop, command_id)
        moved["location_id"] = str(elsewhere)
        conflict = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json=moved,
        )
    assert conflict.status_code == 409
    assert conflict.json()["code"] == "IDEMPOTENCY_CONFLICT"
    async with maker() as session:
        nothing = await current_quantity(
            session,
            location_id=elsewhere,
            product_variant_id=shop.variant_id,
            size_id=shop.size_id,
        )
    assert not nothing


async def test_every_lot_names_the_delivery_it_came_from(maker):
    async with maker() as session:
        shop = await make_shop(session)
    async with client_for(maker, shop) as client:
        created = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json=delivery(shop, uuid.uuid4()),
        )
    assert created.status_code == 201, created.text
    receipt_id = uuid.UUID(created.json()["id"])
    async with maker() as session:
        receipt = await session.get(GoodsReceipt, receipt_id)
        lot = await session.scalar(select(StockLot).where(StockLot.location_id == shop.location_id))
    assert receipt is not None
    assert receipt.receiving_store_id == shop.store_id
    assert receipt.location_id == shop.location_id
    assert receipt.created_by_user_id == shop.user_id
    assert lot is not None
    assert lot.goods_receipt_id == receipt_id


async def test_a_replay_is_answered_to_whoever_received_it_once_the_right_is_gone(maker):
    """Invariant I13, but for whoever received it (owner decision,
    2026-10-18, as a return's): the phone that kept a delivery while its
    person lost the right to receive learns what it recorded — from the
    cache, and past it from the receipt — and is held no longer. Nothing is
    received again, and the answer claims no key."""
    async with maker() as session:
        shop = await make_shop(session)
    command_id = uuid.uuid4()
    key = str(uuid.uuid4())
    async with client_for(maker, shop) as client:
        first = await client.post(
            RECEIPTS, headers={"Idempotency-Key": key}, json=delivery(shop, command_id)
        )
        assert first.status_code == 201, first.text
    late_key = str(uuid.uuid4())
    async with client_for(maker, shop, VIEWER) as client:
        cached = await client.post(
            RECEIPTS, headers={"Idempotency-Key": key}, json=delivery(shop, command_id)
        )
        await forget_the_cache(maker)
        durable = await client.post(
            RECEIPTS, headers={"Idempotency-Key": late_key}, json=delivery(shop, command_id)
        )
    for answer in (cached, durable):
        assert answer.status_code == 201, answer.text
        assert answer.json() == first.json()
    assert await held(maker, shop) == (10, 1)
    assert await keys_kept(maker, late_key) == 0


async def test_a_replay_is_refused_to_anyone_else_once_the_right_is_gone(maker):
    """Invariant I13 for everyone but whoever received it: neither handed
    its success nor told that nothing was recorded — nor is another request
    under its command. Its key, sent by another person, is another request:
    a conflict, as it is to anyone."""
    async with maker() as session:
        shop = await make_shop(session)
    command_id = uuid.uuid4()
    key = str(uuid.uuid4())
    async with client_for(maker, shop) as client:
        first = await client.post(
            RECEIPTS, headers={"Idempotency-Key": key}, json=delivery(shop, command_id)
        )
        assert first.status_code == 201, first.text
    async with client_for(maker, shop, VIEWER, user_id=uuid.uuid4()) as client:
        cached = await client.post(
            RECEIPTS, headers={"Idempotency-Key": key}, json=delivery(shop, command_id)
        )
        durable = await client.post(
            RECEIPTS,
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json=delivery(shop, command_id),
        )
    async with client_for(maker, shop, VIEWER) as client:
        changed = await client.post(
            RECEIPTS,
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json=delivery(shop, command_id, quantity=3),
        )
    assert cached.status_code == 409, cached.text
    assert cached.json()["code"] == "IDEMPOTENCY_CONFLICT"
    for answer in (durable, changed):
        assert answer.status_code == 403, answer.text
        assert answer.json()["code"] == "PERMISSION_DENIED"
        assert "recorded" not in answer.json()["details"], answer.text
    assert await held(maker, shop) == (10, 1)


async def test_a_delivery_never_received_is_said_so_once_the_right_is_gone(maker):
    """The phone kept a delivery that never reached the server, and its
    person lost the right meanwhile: told that nothing was recorded, each
    time it is sent, so the phone settles it. Nothing is received, and no
    key is claimed."""
    async with maker() as session:
        shop = await make_shop(session)
    command_id = uuid.uuid4()
    key = str(uuid.uuid4())
    async with client_for(maker, shop, VIEWER) as client:
        answers = [
            await client.post(
                RECEIPTS, headers={"Idempotency-Key": key}, json=delivery(shop, command_id)
            )
            for _ in range(2)
        ]
    for answer in answers:
        assert answer.status_code == 403, answer.text
        details = answer.json()["details"]
        assert details["recorded"] is False, answer.text
        assert details["permission"] == Permission.INVENTORY_RECEIVE.value
        assert details["store_id"] == str(shop.store_id)
    assert answers[1].json() == answers[0].json()
    assert await held(maker, shop) == (0, 0)
    assert await keys_kept(maker, key) == 0


@pytest.mark.parametrize("same_key", [True, False], ids=["same key", "its key forgotten"])
async def test_a_delivery_resent_without_the_right_waits_for_its_first_sending(maker, same_key):
    """Whoever lost the right while the first sending still runs is given
    its answer once it lands — never told that nothing was recorded while it
    may still record (as a return's, review 2026-10-18): on its key, and,
    sent under another key, on its command's lock."""
    async with maker() as session:
        shop = await make_shop(session)
    body = delivery(shop, uuid.uuid4())
    keys = iter([str(uuid.uuid4())] * 2 if same_key else [str(uuid.uuid4()), str(uuid.uuid4())])

    async def send(permissions) -> httpx.Response:
        headers = {"Idempotency-Key": next(keys)}
        async with client_for(maker, shop, permissions) as client:
            return await client.post(RECEIPTS, headers=headers, json=body)

    async def waiting(count: int) -> None:
        async with maker() as observer:
            for _ in range(500):
                blocked = await observer.scalar(
                    text(
                        "SELECT count(*) FROM pg_stat_activity WHERE datname = "
                        "current_database() AND cardinality(pg_blocking_pids(pid)) > 0"
                    )
                )
                if (blocked or 0) >= count:
                    return
                # The view is read once per transaction: a new one each time.
                await observer.rollback()
                await asyncio.sleep(0.01)
        pytest.fail(f"{count} requests never waited")

    async with maker() as blocker:
        # The store held, so the first sending stops after claiming its key
        # and taking its command's lock, before it receives anything.
        await blocker.execute(select(Store).where(Store.id == shop.store_id).with_for_update())
        first = asyncio.create_task(send(RECEIVER))
        await waiting(1)
        second = asyncio.create_task(send(VIEWER))
        try:
            await waiting(2)
            assert not second.done()
        finally:
            await blocker.rollback()
        answered = await asyncio.wait_for(first, timeout=15)
        resent = await asyncio.wait_for(second, timeout=15)
    assert answered.status_code == 201, answered.text
    assert resent.status_code == 201, resent.text
    assert resent.json() == answered.json()
    assert await held(maker, shop) == (10, 1)


async def test_the_purchase_cost_comes_back_as_it_was_stored(maker):
    """A seller may enter and see what the shop paid (owner, 2026-09-30).

    The receipt answers with the cost stored on each lot, so the screen shows
    what was recorded rather than what it typed — and a late replay, answered
    from the permanent record, says the same.
    """
    async with maker() as session:
        shop = await make_shop(session)
    command_id = uuid.uuid4()
    body = delivery(shop, command_id, quantity=3)
    body["lines"][0]["unit_cost"] = "1850.50"
    body["lines"].append(
        {"product_variant_id": str(shop.variant_id), "size_id": str(shop.size_id), "quantity": 1}
    )
    async with client_for(maker, shop) as client:
        first = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json=body,
        )
        assert first.status_code == 201, first.text
        await forget_the_cache(maker)
        late = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json=body,
        )
    costed, uncosted = first.json()["lines"]
    assert (costed["unit_cost"], costed["currency_code"]) == ("1850.50", "UAH")
    assert (uncosted["unit_cost"], uncosted["currency_code"]) == (None, None)
    assert late.json() == first.json()


async def test_the_same_command_at_another_price_is_another_delivery(maker):
    """The cost is in the permanent fingerprint: a changed price is refused."""
    async with maker() as session:
        shop = await make_shop(session)
    command_id = uuid.uuid4()
    body = delivery(shop, command_id)
    body["lines"][0]["unit_cost"] = "1000.00"
    async with client_for(maker, shop) as client:
        first = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json=body,
        )
        assert first.status_code == 201, first.text
        await forget_the_cache(maker)
        body["lines"][0]["unit_cost"] = "1100.00"
        repriced = await client.post(
            "/api/v1/inventory/receipts",
            headers={"Idempotency-Key": str(uuid.uuid4())},
            json=body,
        )
    assert repriced.status_code == 409
    assert repriced.json()["code"] == "IDEMPOTENCY_CONFLICT"
    assert await held(maker, shop) == (10, 1)

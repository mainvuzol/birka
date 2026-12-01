"""A kept drawer command, empty shelf, return to a supplier, supplier's
invoice or store's state, resent by whoever made it once they lost the right:
answered what that very request recorded, or refused saying nothing was;
anyone else's, or another request under it, refused as it came (decided
2026-12-01, as the owner's rule of 2026-10-18 for a kept sale or delivery).

A phone keeps a command whose answer it never heard, and holds what it
needs until it learns the outcome (ADR-0013). The catalogue's corrections
are proven beside their own replays (`test_catalog_rename.py`,
`test_catalog_retire.py`, `test_catalog_merge.py`).
"""

from __future__ import annotations

import asyncio
import os
import uuid
from collections.abc import AsyncIterator
from dataclasses import replace
from datetime import UTC, datetime
from decimal import Decimal

import pytest
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker
from sqlalchemy.ext.asyncio import create_async_engine as new_engine

from app.core.errors import PermissionDeniedError
from app.modules.authz.permissions import DEFAULT_ROLE_PERMISSIONS, Permission, RoleCode
from app.modules.authz.scope import RequestScope
from app.modules.authz.service import resolve_scope
from app.modules.cash.models import CashClose, CashMovement, MovementKind, PaymentCorrection
from app.modules.cash.service import Target, close_day, correct, record_movement
from app.modules.identity.models import AppUser
from app.modules.sales.models import ShelfShortage
from app.modules.sales.payment import PaymentMethod
from app.modules.stores.service import change_state
from app.modules.suppliers.models import SupplierInvoiceEntry
from app.modules.tenancy.models import StoreState
from tests.conftest import requires_database
from tests.integration.test_cash_close import Net, network, sold
from tests.integration.test_empty_shelf import coat, empty_shelf, sell, shelf_body
from tests.integration.test_shared_warehouse import api, make_two_shops
from tests.integration.test_supplier_invoices import act, invoice_body, money, record
from tests.integration.test_supplier_returns import cancel, coats, document, send, supplier

pytestmark = [pytest.mark.integration, requires_database()]

SELLER = DEFAULT_ROLE_PERMISSIONS[RoleCode.SELLER]
MANAGER = DEFAULT_ROLE_PERMISSIONS[RoleCode.MANAGER]
OWNER = DEFAULT_ROLE_PERMISSIONS[RoleCode.OWNER]


@pytest.fixture
async def engine() -> AsyncIterator[AsyncEngine]:
    instance = new_engine(os.environ["BIRKA_TEST_DATABASE_URL"])
    yield instance
    await instance.dispose()


@pytest.fixture
def maker(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    return async_sessionmaker(engine, expire_on_commit=False)


async def scope_of(maker, user: uuid.UUID) -> RequestScope:
    async with maker() as session:
        return await resolve_scope(session, user)


def without(scope: RequestScope, store: uuid.UUID, *gone: Permission) -> RequestScope:
    """The same person, these rights taken away in this store."""
    held = dict(scope.store_permissions)
    held[store] = held[store] - set(gone)
    return replace(scope, store_permissions=held)


async def refused(attempt) -> PermissionDeniedError:
    with pytest.raises(PermissionDeniedError) as caught:
        await attempt
    return caught.value


# --- «Каса» ---------------------------------------------------------------------------


async def test_a_drawer_close_resent_by_whoever_lost_the_right_is_answered_with_itself(maker):
    net = await network(maker)
    seller = await scope_of(maker, net.seller)
    command, counted_at = uuid.uuid4(), datetime.now(UTC)

    async def count(scope: RequestScope, command_id: uuid.UUID) -> CashClose:
        async with maker() as session:
            found = await close_day(
                session,
                scope=scope,
                store_id=net.store,
                command_id=command_id,
                counted=Decimal("0.00"),
                counted_at=counted_at,
                after_close_id=None,
            )
            await session.commit()
            return found

    made = await count(seller, command)
    gone = without(seller, net.store, Permission.CASH_CLOSE)
    assert (await count(gone, command)).id == made.id
    colleague = without(await scope_of(maker, net.colleague), net.store, Permission.CASH_CLOSE)
    assert "recorded" not in (await refused(count(colleague, command))).details
    assert (await refused(count(gone, uuid.uuid4()))).details["recorded"] is False
    async with maker() as session:
        assert (
            await session.scalar(
                select(func.count()).select_from(CashClose).where(CashClose.store_id == net.store)
            )
            == 1
        )


async def movement(
    maker, scope: RequestScope, net: Net, command_id: uuid.UUID, amount: str = "150.00"
) -> CashMovement:
    async with maker() as session:
        made = await record_movement(
            session,
            scope=scope,
            store_id=net.store,
            command_id=command_id,
            kind=MovementKind.EXPENSES,
            amount=Decimal(amount),
            note="пакети",
            after_close_id=None,
        )
        await session.commit()
        return made


async def test_a_drawer_movement_resent_by_whoever_lost_the_right_is_answered_with_itself(maker):
    net = await network(maker)
    seller = await scope_of(maker, net.seller)
    command = uuid.uuid4()
    made = await movement(maker, seller, net, command)
    gone = without(seller, net.store, Permission.CASH_EXPENSE, Permission.CASH_TAKE_OUT)
    assert (await movement(maker, gone, net, command)).id == made.id
    # Another request under it: refused as it came, told nothing.
    assert "recorded" not in (await refused(movement(maker, gone, net, command, "151"))).details
    colleague = without(
        await scope_of(maker, net.colleague),
        net.store,
        Permission.CASH_EXPENSE,
        Permission.CASH_TAKE_OUT,
    )
    assert "recorded" not in (await refused(movement(maker, colleague, net, command))).details
    assert (await refused(movement(maker, gone, net, uuid.uuid4()))).details["recorded"] is False


async def test_a_drawer_movement_resent_without_the_right_waits_for_its_first_sending(maker):
    """Never told that nothing was recorded while its first sending may still
    record: the resend waits on the command's lock, as a kept return's."""
    net = await network(maker)
    seller = await scope_of(maker, net.seller)
    gone = without(seller, net.store, Permission.CASH_EXPENSE, Permission.CASH_TAKE_OUT)
    command = uuid.uuid4()
    async with maker() as holder:
        first = await record_movement(
            holder,
            scope=seller,
            store_id=net.store,
            command_id=command,
            kind=MovementKind.EXPENSES,
            amount=Decimal("150.00"),
            note="пакети",
            after_close_id=None,
        )
        holder_pid = await holder.scalar(text("SELECT pg_backend_pid()"))
        resent = asyncio.create_task(movement(maker, gone, net, command))
        try:
            async with maker() as observer:
                for _ in range(1000):
                    blocked = await observer.scalar(
                        text(
                            "SELECT count(*) FROM pg_locks l "
                            "WHERE NOT l.granted AND CAST(:pid AS integer) "
                            "= ANY(pg_blocking_pids(l.pid))"
                        ),
                        {"pid": holder_pid},
                    )
                    await observer.rollback()
                    if blocked:
                        break
                    await asyncio.sleep(0.01)
                else:
                    pytest.fail("the resend never waited")
            assert not resent.done()
        finally:
            await holder.commit()
        assert (await asyncio.wait_for(resent, timeout=15)).id == first.id


async def test_a_way_corrected_resent_by_whoever_lost_the_right_is_answered_with_itself(maker):
    net = await network(maker)
    card = await sold(maker, net, "700.00", "CARD")
    seller = await scope_of(maker, net.seller)

    async def fix(scope: RequestScope, command_id: uuid.UUID, to: PaymentMethod):
        async with maker() as session:
            made = await correct(
                session,
                scope=scope,
                command_id=command_id,
                target=Target.SALE,
                target_id=card,
                from_method=PaymentMethod.CARD,
                to_method=to,
            )
            await session.commit()
            return made

    command = uuid.uuid4()
    made = await fix(seller, command, PaymentMethod.CASH)
    gone = without(seller, net.store, Permission.SALE_CREATE)
    assert (await fix(gone, command, PaymentMethod.CASH)).id == made.id
    another = await refused(fix(gone, command, PaymentMethod.TRANSFER))
    assert "recorded" not in another.details
    # A colleague may sell, but not correct her sale: the right is the
    # manager's, refused as it came.
    colleague = await scope_of(maker, net.colleague)
    assert "recorded" not in (await refused(fix(colleague, command, PaymentMethod.CASH))).details
    never = await refused(fix(gone, uuid.uuid4(), PaymentMethod.TRANSFER))
    assert never.details["recorded"] is False
    # A manager's correction of a seller's sale, resent once they may only
    # sell: a seller corrects only their own, so it is theirs to be told.
    other = await sold(maker, net, "300.00", "CARD")
    manager = await scope_of(maker, net.manager)

    async def mend(scope: RequestScope, command_id: uuid.UUID):
        async with maker() as session:
            made = await correct(
                session,
                scope=scope,
                command_id=command_id,
                target=Target.SALE,
                target_id=other,
                from_method=PaymentMethod.CARD,
                to_method=PaymentMethod.CASH,
            )
            await session.commit()
            return made

    mended = uuid.uuid4()
    first = await mend(manager, mended)
    seller_now = replace(
        without(manager, net.store, Permission.CASH_CORRECT),
        org_permissions=manager.org_permissions - {Permission.CASH_CORRECT},
    )
    assert seller_now.can(Permission.SALE_CREATE, net.store)
    assert not seller_now.can(Permission.CASH_CORRECT, net.store)
    assert (await mend(seller_now, mended)).id == first.id
    async with maker() as session:
        assert (
            await session.scalar(
                select(func.count())
                .select_from(PaymentCorrection)
                .where(PaymentCorrection.sale_id.in_([card, other]))
            )
            == 2
        )


# --- an empty shelf ---------------------------------------------------------------------


async def test_an_empty_shelf_resent_by_whoever_lost_the_right_is_answered_with_itself(maker):
    shops = await make_two_shops(maker)
    variant, size = await coat(maker, shops, qty=1)
    command = uuid.uuid4()
    body = shelf_body(shops, command, (variant, size, 1))
    made = await empty_shelf(maker, shops, body, MANAGER)
    assert made.status_code == 201, made.text
    for gone in (
        MANAGER - {Permission.SALE_CREATE},
        MANAGER - {Permission.INVENTORY_REPORT_MISSING_DURING_SALE},
        # Its answer needs no right to read sales.
        MANAGER - {Permission.SALE_CREATE, Permission.SALE_VIEW},
    ):
        own = await empty_shelf(maker, shops, body, gone)
        assert (own.status_code, own.json()) == (201, made.json()), own.text
    no_right = MANAGER - {Permission.SALE_CREATE}
    # Another basket under the same command: refused as it came.
    other = await empty_shelf(
        maker, shops, shelf_body(shops, command, (variant, size, 2)), no_right
    )
    assert other.status_code == 403 and "recorded" not in other.json()["details"]
    async with api(
        maker, replace(shops.scope(shops.primary_store, no_right), user_id=uuid.uuid4())
    ) as client:
        elses = await client.post("/api/v1/shelf-shortages", json=body)
    assert elses.status_code == 403 and "recorded" not in elses.json()["details"]
    never = await empty_shelf(
        maker, shops, shelf_body(shops, uuid.uuid4(), (variant, size, 1)), no_right
    )
    assert never.status_code == 403 and never.json()["details"]["recorded"] is False
    async with maker() as session:
        assert (
            await session.scalar(
                select(func.count())
                .select_from(ShelfShortage)
                .where(ShelfShortage.store_id == shops.primary_store)
            )
            == 1
        )


async def test_a_basket_sold_under_its_command_is_never_said_unrecorded_as_a_shelf(maker):
    """The basket recorded as a sale: its empty shelf's resend is refused as
    it came, never told nothing was recorded (as a sale's under a shelf)."""
    shops = await make_two_shops(maker)
    variant, size = await coat(maker, shops, qty=2)
    command = uuid.uuid4()
    sold_it = await sell(
        maker,
        shops,
        {
            "store_id": str(shops.primary_store),
            "command_id": str(command),
            "lines": [
                {
                    "product_variant_id": variant,
                    "size_id": size,
                    "source_location_id": str(shops.shared_warehouse),
                    "quantity": 1,
                    "unit_price": "1500.00",
                }
            ],
        },
    )
    assert sold_it.status_code == 201, sold_it.text
    resent = await empty_shelf(
        maker,
        shops,
        shelf_body(shops, command, (variant, size, 1)),
        MANAGER - {Permission.SALE_CREATE},
    )
    assert resent.status_code == 403 and "recorded" not in resent.json()["details"]


# --- suppliers --------------------------------------------------------------------------


async def test_a_return_to_a_supplier_resent_without_the_right_is_answered_as_recorded(maker):
    shops = await make_two_shops(maker)
    variant, size = await coats(maker, shops)
    supplier_id = (await supplier(maker, shops)).json()["id"]
    payload = document(shops, supplier_id, (variant, size, 2))
    made = await send(maker, shops, payload)
    assert made.status_code == 201, made.text
    assert (await cancel(maker, shops, made.json()["id"])).status_code == 200
    # Cancelled since by a manager: answered as it was recorded, the
    # cancellation another's to see.
    own = await send(maker, shops, payload, permissions=SELLER)
    assert (own.status_code, own.json()) == (201, made.json()), own.text
    # Another request under its command: refused as it came.
    other = await send(
        maker,
        shops,
        document(shops, supplier_id, (variant, size, 1), command_id=payload["command_id"]),
        SELLER,
    )
    assert other.status_code == 403 and "recorded" not in other.json()["details"]
    never = await send(maker, shops, document(shops, supplier_id, (variant, size, 1)), SELLER)
    assert never.status_code == 403 and never.json()["details"]["recorded"] is False


async def test_an_invoices_command_resent_without_the_right_shows_its_own_entry_alone(maker):
    shops = await make_two_shops(maker)
    belardi = (await supplier(maker, shops)).json()["id"]
    opened = invoice_body(shops.primary_store, belardi, "1000.00")
    invoice = await record(maker, shops, opened)
    invoice_id = invoice.json()["id"]
    # A colleague's payment, then this person's.
    async with maker() as session:
        person = AppUser(telegram_user_id=uuid.uuid4().int % 2**52, display_name="Колега")
        session.add(person)
        await session.commit()
        colleague = person.id
    theirs = await act(maker, shops, invoice_id, "payments", money("100"), user_id=colleague)
    assert theirs.status_code == 201, theirs.text
    command = str(uuid.uuid4())
    mine = await act(maker, shops, invoice_id, "payments", money("200", command))
    assert [e["amount"] for e in mine.json()["entries"]] == ["100.00", "200.00"]

    own = await act(maker, shops, invoice_id, "payments", money("200", command), SELLER)
    assert own.status_code == 201, own.text
    assert [e["amount"] for e in own.json()["entries"]] == ["200.00"]
    assert (own.json()["owed"], own.json()["paid"]) == ("700.00", "300.00")
    never = await act(maker, shops, invoice_id, "payments", money("50"), SELLER)
    assert never.status_code == 403 and never.json()["details"]["recorded"] is False
    # An invoice's own command, resent as a payment: something was recorded
    # under it, never said otherwise.
    named = await act(
        maker, shops, invoice_id, "payments", money("200", opened["command_id"]), SELLER
    )
    assert named.status_code == 403 and "recorded" not in named.json()["details"]
    # Both payments cancelled since, then the invoice: answered as it was
    # recorded, the reasons another's to read.
    for entry in mine.json()["entries"]:
        path = f"entries/{entry['id']}/cancel"
        assert (await act(maker, shops, invoice_id, path, {"reason": "помилка"})).status_code == 200
    whole = await act(maker, shops, invoice_id, "cancel", {"reason": "не та накладна"})
    assert whole.status_code == 200, whole.text
    late = await act(maker, shops, invoice_id, "payments", money("200", command), SELLER)
    assert late.status_code == 201, late.text
    assert late.json()["cancelled"] is None
    assert [(e["amount"], e["cancelled"]) for e in late.json()["entries"]] == [("200.00", None)]
    invoice_command = invoice_body(shops.primary_store, belardi, "1000.00")
    first = await record(maker, shops, invoice_command | {"paid_now": "100"})
    async with maker() as session:
        first_entry = await session.scalar(
            select(SupplierInvoiceEntry.id).where(
                SupplierInvoiceEntry.command_id == uuid.UUID(invoice_command["command_id"])
            )
        )
    # A colleague's payment on it since: never shown to them.
    since = await act(maker, shops, first.json()["id"], "payments", money("50"), user_id=colleague)
    assert since.status_code == 201, since.text
    resent = await record(maker, shops, invoice_command | {"paid_now": "100"}, SELLER)
    assert (resent.status_code, resent.json()["id"]) == (201, first.json()["id"])
    assert [e["id"] for e in resent.json()["entries"]] == [str(first_entry)]
    never_recorded = await record(
        maker, shops, invoice_body(shops.primary_store, belardi, "5.00"), SELLER
    )
    assert never_recorded.json()["details"]["recorded"] is False


async def test_a_write_off_resent_without_the_right_is_answered_with_it(maker):
    shops = await make_two_shops(maker)
    belardi = (await supplier(maker, shops)).json()["id"]
    invoice_id = (
        await record(maker, shops, invoice_body(shops.primary_store, belardi, "300.00"))
    ).json()["id"]
    forgiven = {"command_id": str(uuid.uuid4()), "reason": "постачальник пробачив"}
    written = await act(maker, shops, invoice_id, "write-off", forgiven, OWNER)
    assert written.status_code == 200, written.text
    own = await act(maker, shops, invoice_id, "write-off", forgiven, MANAGER)
    assert (own.status_code, own.json()["written_off"]) == (200, "300.00"), own.text
    # Its own entry, its own reason.
    assert [e["note"] for e in own.json()["entries"]] == ["постачальник пробачив"]
    elses = await act(
        maker, shops, invoice_id, "write-off", forgiven, MANAGER, user_id=uuid.uuid4()
    )
    assert elses.status_code == 403 and "recorded" not in elses.json()["details"]
    never = await act(
        maker,
        shops,
        invoice_id,
        "write-off",
        {"command_id": str(uuid.uuid4()), "reason": "постачальник пробачив"},
        MANAGER,
    )
    assert never.status_code == 403 and never.json()["details"]["recorded"] is False


# --- a store's state --------------------------------------------------------------------


async def test_a_stores_state_resent_without_the_right_names_its_own_change_alone(maker):
    shops = await make_two_shops(maker)
    owner = RequestScope(
        user_id=shops.user_id, organization_id=shops.organization_id, org_permissions=OWNER
    )
    other_owner = replace(owner, user_id=uuid.uuid4())
    lost = replace(owner, org_permissions=OWNER - {Permission.STORE_MANAGE})

    async def change(scope: RequestScope, command: uuid.UUID, state: StoreState, why: str):
        async with maker() as session:
            made = await change_state(
                session,
                scope=scope,
                store_id=shops.child_store,
                command_id=command,
                state=state,
                reason=why,
            )
            await session.commit()
            return made

    command = uuid.uuid4()
    await change(owner, command, StoreState.BLOCKED, "ревізія")
    await change(owner, uuid.uuid4(), StoreState.ACTIVE, "ревізію закінчено")
    own = await change(lost, command, StoreState.BLOCKED, "ревізія")
    assert own.state is StoreState.ACTIVE
    assert [(c.to_state, c.reason) for c in own.changes] == [(StoreState.BLOCKED, "ревізія")]
    elses = await refused(
        change(
            replace(other_owner, org_permissions=lost.org_permissions),
            command,
            StoreState.BLOCKED,
            "ревізія",
        )
    )
    assert "recorded" not in elses.details
    another = await refused(change(lost, command, StoreState.BLOCKED, "інша причина"))
    assert "recorded" not in another.details
    never = await refused(change(lost, uuid.uuid4(), StoreState.BLOCKED, "ревізія"))
    assert never.details["recorded"] is False


# --- a first sending still running ----------------------------------------------------


async def waits_for(maker, holder: AsyncSession, resent: asyncio.Task) -> None:
    """The resend is held by `holder`'s open transaction, a first sending not
    yet committed: never told meanwhile that nothing was recorded."""
    holder_pid = await holder.scalar(text("SELECT pg_backend_pid()"))
    async with maker() as observer:
        for _ in range(1000):
            blocked = await observer.scalar(
                text(
                    "SELECT count(*) FROM pg_locks l "
                    "WHERE NOT l.granted AND CAST(:pid AS integer) "
                    "= ANY(pg_blocking_pids(l.pid))"
                ),
                {"pid": holder_pid},
            )
            await observer.rollback()
            if blocked:
                break
            await asyncio.sleep(0.01)
        else:
            pytest.fail("the resend never waited")
    assert not resent.done()


async def test_a_close_resent_without_the_right_waits_for_its_first_sending(maker):
    """Whoever may no longer close shares the store's lock, and so still
    waits for the close that holds it (review, 2026-12-01)."""
    net = await network(maker)
    seller = await scope_of(maker, net.seller)
    command, counted_at = uuid.uuid4(), datetime.now(UTC)

    async def count(session: AsyncSession, scope: RequestScope) -> CashClose:
        return await close_day(
            session,
            scope=scope,
            store_id=net.store,
            command_id=command,
            counted=Decimal("0.00"),
            counted_at=counted_at,
            after_close_id=None,
        )

    async def resend() -> CashClose:
        async with maker() as session:
            return await count(session, without(seller, net.store, Permission.CASH_CLOSE))

    async with maker() as holder:
        first = await count(holder, seller)
        resent = asyncio.create_task(resend())
        try:
            await waits_for(maker, holder, resent)
        finally:
            await holder.commit()
    assert (await asyncio.wait_for(resent, timeout=15)).id == first.id


async def test_a_stores_state_resent_without_the_right_waits_for_its_first_sending(maker):
    shops = await make_two_shops(maker)
    owner = RequestScope(
        user_id=shops.user_id, organization_id=shops.organization_id, org_permissions=OWNER
    )
    lost = replace(owner, org_permissions=OWNER - {Permission.STORE_MANAGE})
    command = uuid.uuid4()

    async def change(session: AsyncSession, scope: RequestScope):
        return await change_state(
            session,
            scope=scope,
            store_id=shops.child_store,
            command_id=command,
            state=StoreState.BLOCKED,
            reason="ревізія",
        )

    async def resend():
        async with maker() as session:
            return await change(session, lost)

    async with maker() as holder:
        await change(holder, owner)
        resent = asyncio.create_task(resend())
        try:
            await waits_for(maker, holder, resent)
        finally:
            await holder.commit()
    own = await asyncio.wait_for(resent, timeout=15)
    assert [(c.to_state, c.reason) for c in own.changes] == [(StoreState.BLOCKED, "ревізія")]

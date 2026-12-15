"""The ledger's ceiling, read on one PostgreSQL (2026-12-15).

`inventory.repository.reserved_quantities` and `available_quantities` each
read every key in one statement, a row-value `IN` of one (location, variant,
size) tuple per key. PostgreSQL 16 refused 6 562 tuples as too complex
(`stack depth limit exceeded`) and took 6 523 (2026-10-08). This bisects,
for each read, the largest number of keys taken and the smallest refused,
on the database `BIRKA_DATABASE_URL` names (migrated, empty: the refusal is
the statement's, whatever the rows). The keys are random: none exists.

Asyncpg sends at most 32 767 parameters, three a key: the bisection stays
under 10 922 keys, so any refusal is the server's.

Usage (from backend/): python <this file> <label>  → a line per read.
"""

from __future__ import annotations

import asyncio
import os
import sys
import uuid

sys.path.insert(0, os.getcwd())

from sqlalchemy import text  # noqa: E402
from sqlalchemy.exc import DBAPIError  # noqa: E402
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine  # noqa: E402

from app.modules.inventory import repository  # noqa: E402

LOW, HIGH = 1_000, 10_900


def keys(n: int) -> list[tuple[uuid.UUID, uuid.UUID, uuid.UUID]]:
    return [(uuid.uuid4(), uuid.uuid4(), uuid.uuid4()) for _ in range(n)]


async def refused(maker, read, n: int) -> str | None:
    """None if `n` keys are read; the server's words if refused."""
    async with maker() as session:
        try:
            await read(session, keys=keys(n))
        except DBAPIError as error:
            await session.rollback()
            return str(error.orig).splitlines()[0]
    return None


async def main() -> None:
    label = sys.argv[1]
    engine = create_async_engine(os.environ["BIRKA_DATABASE_URL"])
    maker = async_sessionmaker(engine, expire_on_commit=False)
    async with engine.connect() as connection:
        version = (await connection.execute(text("SHOW server_version"))).scalar()
        depth = (await connection.execute(text("SHOW max_stack_depth"))).scalar()
    print(f"{label}: PostgreSQL {version}, max_stack_depth {depth}")
    for read in (repository.reserved_quantities, repository.available_quantities):
        low, high = LOW, HIGH
        assert await refused(maker, read, low) is None, f"{low} keys refused"
        why = await refused(maker, read, high)
        if why is None:
            print(f"  {read.__name__}: {high} keys taken; no ceiling under {HIGH}")
            continue
        while high - low > 1:
            middle = (low + high) // 2
            said = await refused(maker, read, middle)
            if said is None:
                low = middle
            else:
                high, why = middle, said
        # Read again on each side: the boundary is the statement's, not a run's.
        again = (await refused(maker, read, low), await refused(maker, read, high))
        steady = again[0] is None and again[1] is not None
        print(
            f"  {read.__name__}: takes {low} keys, refuses {high}"
            f" ({'the same read again' if steady else 'NOT STEADY: ' + repr(again)}): {why}"
        )
    await engine.dispose()


asyncio.run(main())

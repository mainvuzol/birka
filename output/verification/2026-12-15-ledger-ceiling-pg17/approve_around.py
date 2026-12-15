"""Approvals just under and just over the ceiling `read_ceiling.py` read
(2026-12-15): the 2026-10-08 method (`scripts/measure_opening_approval.py`),
one run a size, its caps raised to the larger. Each line answered STATED, one
allocation, its own stock key: as many keys as answers, the worst case.
Every reservation and availability read is counted as it goes, with the
server's words where it is refused, so a refusal is known to be that read's.

Usage (from backend/): python <this file> <under> <over>
  with BIRKA_PERF_DATABASE_URL (migrated) and BIRKA_PERF_OUTPUT.
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

sys.path.insert(0, os.getcwd())

from sqlalchemy.exc import DBAPIError  # noqa: E402
from sqlalchemy.ext.asyncio import async_sessionmaker  # noqa: E402

from app.core.config import Settings  # noqa: E402
from app.core.db import create_engine  # noqa: E402
from app.modules.inventory import repository  # noqa: E402
from app.modules.snapshots import service as snapshots  # noqa: E402
from app.modules.snapshots.stock_file import MAX_PART_LINES  # noqa: E402
from scripts import measure_opening_approval as m  # noqa: E402

reads: list[str] = []


def counted(read):
    async def wrapper(session, *, keys):
        try:
            result = await read(session, keys=keys)
        except DBAPIError as error:
            reads.append(f"{read.__name__}({len(keys)} keys): {str(error.orig).splitlines()[0]}")
            raise
        reads.append(f"{read.__name__}({len(keys)} keys): read")
        return result

    return wrapper


async def main() -> None:
    sizes = tuple(int(size) for size in sys.argv[1:3])
    url = os.environ["BIRKA_PERF_DATABASE_URL"]
    engine = create_engine(Settings(app_env="local", database_url=url))
    out = Path(os.environ["BIRKA_PERF_OUTPUT"])
    out.mkdir(parents=True, exist_ok=True)
    log = m.Log(out / "run.txt")
    m.SIZES = sizes
    m.RUNS = 1
    caps = {
        "MAX_LIST_ALLOCATIONS": max(sizes),
        "MAX_LIST_LINES": max(sizes) + MAX_PART_LINES,
        "MAX_LIST_ROWS": max(sizes) + MAX_PART_LINES,
    }
    for key, value in caps.items():
        setattr(snapshots, key, value)
    repository.reserved_quantities = counted(repository.reserved_quantities)
    repository.available_quantities = counted(repository.available_quantities)
    log(f"approvals at {sizes[0]} and {sizes[1]} answers, one run each; caps {caps}")
    for line in await m.describe_postgres(engine):
        log(line)
    clock = m.Clock()
    clock.attach(engine)
    maker = async_sessionmaker(engine, expire_on_commit=False)
    shop = await m.seed(maker)
    for size in sizes:
        reads.clear()
        log(f"{size} answers")
        result = await m.measure_size(maker, clock, shop, size, log)
        log(
            f"  {size}: {'REFUSED' if 'refused' in result else 'approved'}, "
            f"slowest approval {result['slowest_approval_s']:.2f} s"
        )
        for read in reads:
            if int(read.split("(")[1].split(" ")[0]) >= 1_000:
                log(f"    {read}")
    await engine.dispose()


asyncio.run(main())

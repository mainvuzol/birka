"""The hot path's harness (`scripts.measure_hot_path`, unchanged) in an
organization that keeps 1 000 sizes, the most it may since #291
(`catalog.service.SIZE_LIMIT`), 2026-12-15.

The harness stocks six sizes; 994 more are kept and never stocked. The till's
stock read orders rows by every size the organization keeps, in receiving's
order (`catalog.read.real_sizes`): letter sizes first, then the rest, numbers
in their order. `SIZES_PLACE` says where the six stocked sizes read:

- `first`: the harness's own XS…XXL, letters, ahead of the 994 numbers
  1…994, as a catalogue reads;
- `last`: the six are numbers 995…1000, behind 994 numbers 1…994: every
  stocked row is ranked by the array's last places (or the `CASE`'s last
  branches), the most either order can cost.

The harness uses its size codes only when it seeds, so changing them changes
nothing else. Usage (from backend/): SIZES_PLACE=first|last python <this>
"""

from __future__ import annotations

import asyncio
import os
import sys

sys.path.insert(0, os.getcwd())

from sqlalchemy import func, select  # noqa: E402
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine  # noqa: E402

from app.modules.catalog.models import Size, SizeSystem  # noqa: E402
from scripts import measure_hot_path as h  # noqa: E402

KEPT = 1_000
PLACE = os.environ["SIZES_PLACE"]
assert PLACE in ("first", "last"), PLACE
STOCKED = len(h.SIZES)
if PLACE == "last":
    h.SIZES = tuple(str(KEPT - STOCKED + 1 + index) for index in range(STOCKED))
harness_seed = h.seed


async def seed(url: str):  # type: ignore[no-untyped-def]
    world = await harness_seed(url)
    engine = create_async_engine(url)
    maker = async_sessionmaker(engine, expire_on_commit=False)
    async with maker.begin() as session:
        system = (await session.scalars(select(SizeSystem))).one()
        session.add_all(
            Size(size_system_id=system.id, code=str(number))
            for number in range(1, KEPT - STOCKED + 1)
        )
    async with maker() as session:
        kept = await session.scalar(
            select(func.count()).select_from(Size).where(Size.is_unknown.is_(False))
        )
    print(f"sizes kept: {kept}; the {STOCKED} stocked ({', '.join(h.SIZES)}) read {PLACE}", flush=True)
    await engine.dispose()
    return world


h.seed = seed
asyncio.run(h.main())

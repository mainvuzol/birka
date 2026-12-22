"""Where the slow end of a case comes from: each read run twice in a row, its
slowest requests by their place in the pass. What is slow only the first time
a connection meets a query leaves the second pass; what is slow for the
sellers stays. Run by probe.sh.
"""

import asyncio
import os
import statistics
import time

import httpx
from scripts import measure_hot_path as harness


async def passes() -> None:
    url, api = os.environ["BIRKA_PERF_DATABASE_URL"], os.environ["BIRKA_PERF_API_URL"]
    world = await harness.seed(url)
    limits = httpx.Limits(max_connections=100, max_keepalive_connections=20, keepalive_expiry=1.0)
    async with httpx.AsyncClient(base_url=api, timeout=60.0, limits=limits) as client:
        token = await harness.token_for(client, world, os.environ["BIRKA_TELEGRAM_BOT_TOKEN"])
        for name, builder, count, sellers in harness.cases(world, {"Authorization": f"Bearer {token}"}):
            if not name.startswith("GET"):
                continue
            await harness.drive(client, builder, count=20, concurrency=sellers)
            for number in (1, 2):
                took: list[tuple[float, int]] = []
                gate = asyncio.Semaphore(sellers)

                async def once(index: int) -> None:
                    async with gate:
                        started = time.perf_counter()
                        (await builder(client, index)).raise_for_status()
                        took.append(((time.perf_counter() - started) * 1000, index))

                await asyncio.gather(*(once(index) for index in range(count)))
                ordered = sorted(ms for ms, _ in took)
                middle = statistics.median(ordered)
                slow = sorted(index for ms, index in took if ms > 1.7 * middle)
                print(f"{name} | pass {number} | p50 {middle:.1f} | p95 {ordered[int(count * 0.95)]:.1f} | "
                      f"over 1.7 × p50: {len(slow)} of {count}, at {slow[:40]}", flush=True)


asyncio.run(passes())

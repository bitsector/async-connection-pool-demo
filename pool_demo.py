"""Time the same query with a new connection per query, and with an async connection pool.

Needs schema.sql applied, and DB_HOST, DB_USER and DB_PASSWORD in the environment.
"""

import asyncio
import os
import statistics
import time
from collections.abc import Awaitable, Callable

import psycopg
from psycopg.conninfo import make_conninfo
from psycopg_pool import AsyncConnectionPool

ROUNDS = 10
QUERIES_PER_CALL = 3  # one simulated request uses a connection three times
SQL = "select message from pool_demo.greeting where greeting_id = 1"


def conninfo() -> str:
    """Connection string from the environment. Holds the password: never print it."""
    return make_conninfo(
        host=os.environ["DB_HOST"],
        port=os.environ.get("DB_PORT", "6543"),  # Supabase transaction pooler
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        dbname=os.environ.get("DB_NAME", "postgres"),
        sslmode=os.environ.get("DB_SSLMODE", "require"),
        connect_timeout=10,
    )


def create_pool(info: str) -> AsyncConnectionPool:
    """A pool that keeps 1 to 4 connections open. `async with` opens and closes it."""
    return AsyncConnectionPool(
        info,
        min_size=1,
        max_size=4,
        timeout=10,  # seconds to wait for a free connection
        open=False,
        kwargs={"prepare_threshold": None},  # transaction pooler: no prepared statements
    )


async def query_without_pool(info: str) -> None:
    """Open a connection, run one query, close it."""
    async with await psycopg.AsyncConnection.connect(info, prepare_threshold=None) as conn:
        await conn.execute(SQL)


async def query_with_pool(pool: AsyncConnectionPool) -> None:
    """Borrow an open connection, run one query, give it back."""
    async with pool.connection() as conn:
        await conn.execute(SQL)


async def median_call_ms(query: Callable[[], Awaitable[None]]) -> float:
    """Median time of one simulated request, in milliseconds."""
    times = []
    for _ in range(ROUNDS):
        start = time.perf_counter()
        for _ in range(QUERIES_PER_CALL):
            await query()
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times)


async def main() -> None:
    info = conninfo()
    without_pool = await median_call_ms(lambda: query_without_pool(info))

    async with create_pool(info) as pool:
        await pool.wait()  # the first connection is made at server start, not in a request
        with_pool = await median_call_ms(lambda: query_with_pool(pool))

    print(f"{ROUNDS} requests, {QUERIES_PER_CALL} queries each, median time per request")
    print(f"without pool: {without_pool:7.0f} ms")
    print(f"with pool:    {with_pool:7.0f} ms")
    print(f"{without_pool / with_pool:.1f} times faster")


if __name__ == "__main__":
    asyncio.run(main())

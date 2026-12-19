"""
Startup and shutdown of the external services the API depends on.

On startup every service is checked at the same time: PostgreSQL, Redis and
Cloudflare R2. Each check is retried a few times (containers may still be
booting) and its result is logged. If any service fails, startup is aborted,
so the API never runs with a missing dependency.

Use it in apps/main.py with: FastAPI(..., lifespan=lifespan)
"""
import asyncio
import logging
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from functools import partial

import boto3
from botocore.config import Config
from fastapi import FastAPI
from redis.asyncio import Redis
from sqlalchemy import text

from apps.config.settings import get_settings
from apps.db.database import engine

logger = logging.getLogger("pixora.starter")

MAX_ATTEMPTS = 3
RETRY_DELAY_SECONDS = 2
CHECK_TIMEOUT_SECONDS = 10


def configure_logging() -> None:
    """Print the startup logs to the console with a timestamp and level."""
    if logger.handlers:
        return
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter("%(asctime)s | %(levelname)-8s | %(name)s | %(message)s")
    )
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    logger.propagate = False


def create_redis_client() -> Redis:
    """Async Redis client from REDIS_URL."""
    return Redis.from_url(get_settings().REDIS_URL)


def create_r2_client():
    """boto3 S3 client pointed at the Cloudflare R2 account."""
    settings = get_settings()
    return boto3.client(
        "s3",
        endpoint_url=settings.R2_ENDPOINT_URL,
        aws_access_key_id=settings.R2_ACCESS_KEY_ID,
        aws_secret_access_key=settings.R2_SECRET_ACCESS_KEY.get_secret_value(),
        region_name="auto",
        config=Config(connect_timeout=5, read_timeout=5, retries={"max_attempts": 1}),
    )


async def check_postgres() -> None:
    """Open a connection and run a trivial query."""
    async with engine.connect() as connection:
        await connection.execute(text("SELECT 1"))


async def check_redis(redis_client: Redis) -> None:
    """Send PING to Redis."""
    await redis_client.ping()


async def check_r2(r2_client, bucket_name: str) -> None:
    """Check that the bucket exists and the credentials can reach it.
    boto3 is synchronous, so it runs in a thread to keep the event loop free."""
    await asyncio.to_thread(r2_client.head_bucket, Bucket=bucket_name)


async def start_service(service_name: str, check: Callable[[], Awaitable[None]]) -> bool:
    """Run one service check with retries. Returns True if the service started."""
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            await asyncio.wait_for(check(), timeout=CHECK_TIMEOUT_SECONDS)
            logger.info("%s started", service_name)
            return True
        # any failure means the service is not usable
        except Exception as error:  # pylint: disable=broad-exception-caught
            logger.warning(
                "%s not ready (attempt %d/%d): %s: %s",
                service_name, attempt, MAX_ATTEMPTS, type(error).__name__, error,
            )
            if attempt < MAX_ATTEMPTS:
                await asyncio.sleep(RETRY_DELAY_SECONDS)

    logger.error("%s failed to start after %d attempts", service_name, MAX_ATTEMPTS)
    return False


async def stop_services(redis_client: Redis) -> None:
    """Close the connections opened at startup."""
    await redis_client.aclose()
    await engine.dispose()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """FastAPI lifespan: start and check every service, then close them on shutdown."""
    configure_logging()
    logger.info("Starting services...")

    settings = get_settings()
    redis_client = create_redis_client()
    r2_client = create_r2_client()

    service_checks = {
        "PostgreSQL": check_postgres,
        "Redis": partial(check_redis, redis_client),
        "Cloudflare R2": partial(check_r2, r2_client, settings.R2_BUCKET_NAME),
    }
    results = await asyncio.gather(
        *(start_service(service_name, check) for service_name, check in service_checks.items())
    )
    failed_services = [
        service_name for service_name, started in zip(service_checks, results) if not started
    ]

    if failed_services:
        logger.critical("Startup aborted. Failed services: %s", ", ".join(failed_services))
        await stop_services(redis_client)
        raise RuntimeError(f"Services failed to start: {', '.join(failed_services)}")

    logger.info("All services started")

    # Shared clients, available in routes as request.app.state.redis / request.app.state.r2
    app.state.redis = redis_client
    app.state.r2 = r2_client

    try:
        yield
    finally:
        await stop_services(redis_client)
        logger.info("Services stopped")

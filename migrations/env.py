"""Alembic environment: connects migrations to the app's settings and models."""
import asyncio
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

from apps.config.settings import get_settings
# Importing the models registers every table on Base.metadata.
# If you add models in another module, import it here too.
from apps.models.models import Base

# Alembic Config object, gives access to the values in alembic.ini
config = context.config

# Set up Python logging from alembic.ini
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Autogenerate compares this metadata with the database
target_metadata = Base.metadata

# The URL comes from .env through the settings, never from alembic.ini
DATABASE_URL = get_settings().DATABASE_URL

# Options so autogenerate notices as many model changes as possible
COMPARE_OPTIONS = {
    "compare_type": True,            # column type changes, e.g. String(120) -> String(254)
    "compare_server_default": True,  # server_default changes
}


def run_migrations_offline() -> None:
    """Write the migration SQL to the screen instead of running it (alembic upgrade head --sql)."""
    context.configure(
        url=DATABASE_URL.render_as_string(hide_password=False),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        **COMPARE_OPTIONS,
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection: Connection) -> None:
    """Run the migrations on an open connection."""
    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        **COMPARE_OPTIONS,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """Connect with the async engine (asyncpg) and run the migrations."""
    connectable = create_async_engine(DATABASE_URL, poolclass=pool.NullPool)

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


def run_migrations_online() -> None:
    """Run the migrations against the database."""
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

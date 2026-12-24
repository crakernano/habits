import asyncio

from sqlalchemy import pool
from sqlalchemy.engine import Connection
from sqlalchemy.ext.asyncio import create_async_engine

from alembic import context

from app.core.config import settings
from app.core.database import Base

# Importar los modelos para registrar las tablas
# en Base.metadata
from app.features.actions import models  # noqa: F401


# Configuración de Alembic
config = context.config

# Metadatos de los modelos SQLAlchemy
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """
    Ejecuta migraciones sin conexión activa
    a PostgreSQL.
    """

    context.configure(
        url=settings.DATABASE_URL,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={
            "paramstyle": "named"
        },
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(
    connection: Connection,
) -> None:
    """
    Ejecuta las migraciones utilizando
    una conexión SQLAlchemy.
    """

    context.configure(
        connection=connection,
        target_metadata=target_metadata,
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    """
    Crea una conexión asíncrona a PostgreSQL
    y ejecuta las migraciones.
    """

    connectable = create_async_engine(
        settings.DATABASE_URL,
        poolclass=pool.NullPool,
    )

    try:
        async with connectable.connect() as connection:
            await connection.run_sync(
                do_run_migrations
            )
    finally:
        await connectable.dispose()


def run_migrations_online() -> None:
    """
    Ejecuta las migraciones con conexión
    activa a PostgreSQL.
    """

    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
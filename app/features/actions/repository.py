from datetime import date
from uuid import UUID

from sqlalchemy import select, delete
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.actions.models import ActionExecution
from app.features.actions.models import Action

async def create_action(
    db: AsyncSession,
    name: str,
    description: str | None = None,
) -> Action:

    action = Action(
        name=name,
        description=description,
    )

    db.add(action)

    await db.flush()

    return action

async def register_execution(
    db: AsyncSession,
    action_id: UUID,
    execution_date: date,
):
    stmt = (
        insert(ActionExecution)
        .values(
            action_id=action_id,
            execution_date=execution_date,
        )
        .on_conflict_do_nothing(
            index_elements=[
                "action_id",
                "execution_date",
            ]
        )
    )

    await db.execute(stmt)
    await db.commit()

async def list_actions(
    db: AsyncSession,
    active: bool | None = None,
) -> list[Action]:

    stmt = select(Action).order_by(Action.name)

    if active is not None:
        stmt = stmt.where(Action.active == active)

    result = await db.execute(stmt)

    return list(result.scalars().all())

async def get_action(
    db: AsyncSession,
    action_id: UUID,
) -> Action | None:
    """
    Recupera una acción por su identificador.

    Devuelve None si no existe.
    """

    stmt = select(Action).where(
        Action.id == action_id
    )

    result = await db.execute(stmt)

    return result.scalar_one_or_none()

async def register_execution(
    db: AsyncSession,
    action_id: UUID,
    execution_date: date,
) -> None:
    """
    Registra la ejecución de una acción.

    Si ya existe un registro para ese día,
    no realiza ninguna modificación.
    """

    stmt = (
        insert(ActionExecution)
        .values(
            action_id=action_id,
            execution_date=execution_date,
        )
        .on_conflict_do_nothing(
            index_elements=[
                "action_id",
                "execution_date",
            ]
        )
    )

    await db.execute(stmt)

async def update_action(
    db: AsyncSession,
    action_id: UUID,
    changes: dict,
) -> Action | None:
    """
    Actualiza parcialmente una acción.

    Devuelve None si la acción no existe.
    """

    action = await db.get(Action, action_id)

    if action is None:
        return None

    for field, value in changes.items():
        setattr(action, field, value)

    await db.flush()

    return action

async def deactivate_action(
    db: AsyncSession,
    action_id: UUID,
) -> bool:
    """
    Desactiva una acción sin eliminarla físicamente.

    Devuelve:
        True: la acción existe.
        False: la acción no existe.
    """

    action = await db.get(Action, action_id)

    if action is None:
        return False

    action.active = False

    await db.flush()

    return True

async def delete_execution(
    db: AsyncSession,
    action_id: UUID,
    execution_date: date,
) -> None:
    """
    Elimina la ejecución de una acción
    correspondiente a una fecha concreta.

    Si no existe, no realiza ninguna modificación.
    """

    stmt = (
        delete(ActionExecution)
        .where(
            ActionExecution.action_id == action_id,
            ActionExecution.execution_date == execution_date,
        )
    )

    await db.execute(stmt)
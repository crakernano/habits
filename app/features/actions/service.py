from datetime import date, timedelta
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.features.actions.models import Action, ActionExecution
from app.features.actions import repository
from app.features.actions.schemas import ActionCreate, ActionUpdate

async def get_weekly_actions(
    db: AsyncSession,
    reference_date: date,
):
    # Calcular lunes y domingo
    monday = reference_date - timedelta(
        days=reference_date.weekday()
    )

    sunday = monday + timedelta(days=6)

    # Recuperar acciones activas
    result = await db.execute(
        select(Action)
        .where(Action.active.is_(True))
        .order_by(Action.name)
    )

    actions = result.scalars().all()

    # Recuperar ejecuciones de la semana
    result = await db.execute(
        select(ActionExecution)
        .where(
            ActionExecution.execution_date.between(
                monday, sunday
            )
        )
    )

    executions = result.scalars().all()

    # Índice para búsquedas rápidas
    executed = {
        (execution.action_id, execution.execution_date)
        for execution in executions
    }

    labels = ["L", "M", "X", "J", "V", "S", "D"]

    days = [
        monday + timedelta(days=i)
        for i in range(7)
    ]

    return {
        "week": {
            "start": monday,
            "end": sunday,
        },
        "days": [
            {
                "date": day,
                "label": labels[i],
            }
            for i, day in enumerate(days)
        ],
        "actions": [
            {
                "id": action.id,
                "title": action.name,
                "days": [
                    (action.id, day) in executed
                    for day in days
                ],
            }
            for action in actions
        ],
    }

async def create_action(
    db: AsyncSession,
    payload: ActionCreate,
):

    action = await repository.create_action(
        db=db,
        name=payload.name,
        description=payload.description,
    )

    await db.commit()

    await db.refresh(action)

    return action

async def list_actions(
    db: AsyncSession,
    active: bool | None = None,
):

    return await repository.list_actions(
        db=db,
        active=active,
    )

async def get_action(
    db: AsyncSession,
    action_id: UUID,
) -> Action | None:
    """
    Recupera una acción por su identificador.
    """

    return await repository.get_action(
        db=db,
        action_id=action_id,
    )

async def mark_execution(
    db: AsyncSession,
    action_id: UUID,
    execution_date: date,
) -> bool:
    """
    Marca una acción como ejecutada en una fecha.

    Devuelve:
        True: la acción existe.
        False: la acción no existe.
    """

    # Comprobar que la acción existe
    action = await repository.get_action(
        db=db,
        action_id=action_id,
    )

    if action is None:
        return False

    # Registrar la ejecución
    await repository.register_execution(
        db=db,
        action_id=action_id,
        execution_date=execution_date,
    )

    # Confirmar la transacción
    await db.commit()

    return True

async def update_action(
    db: AsyncSession,
    action_id: UUID,
    payload: ActionUpdate,
):
    """
    Actualiza parcialmente una acción.
    """

    changes = payload.model_dump(
        exclude_unset=True
    )

    action = await repository.update_action(
        db=db,
        action_id=action_id,
        changes=changes,
    )

    if action is None:
        return None

    await db.commit()

    await db.refresh(action)

    return action

async def deactivate_action(
    db: AsyncSession,
    action_id: UUID,
) -> bool:
    """
    Desactiva una acción conservando
    su histórico de ejecuciones.
    """

    found = await repository.deactivate_action(
        db=db,
        action_id=action_id,
    )

    if not found:
        return False

    await db.commit()

    return True

async def unmark_execution(
    db: AsyncSession,
    action_id: UUID,
    execution_date: date,
) -> bool:
    """
    Desmarca una ejecución.

    Devuelve:
        True: la acción existe.
        False: la acción no existe.
    """

    # Comprobar que la acción existe
    action = await repository.get_action(
        db=db,
        action_id=action_id,
    )

    if action is None:
        return False

    # Eliminar la ejecución de ese día
    await repository.delete_execution(
        db=db,
        action_id=action_id,
        execution_date=execution_date,
    )

    # Confirmar la transacción
    await db.commit()

    return True
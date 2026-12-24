from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.features.actions import service
from app.features.actions.schemas import (
    ActionCreate,
    ActionUpdate,
    ActionResponse,
    WeeklyResponse,
)

router = APIRouter(
    prefix="/api/v1/actions",
    tags=["Actions"],
)


@router.get(
    "",
    response_model=list[ActionResponse],
)
async def list_actions(
    active: bool | None = None,
    db: AsyncSession = Depends(get_db),
):
    return await service.list_actions(db, active)


@router.post(
    "",
    response_model=ActionResponse,
    status_code=201,
)
async def create_action(
    payload: ActionCreate,
    db: AsyncSession = Depends(get_db),
):
    return await service.create_action(db, payload)


@router.get(
    "/weekly",
    response_model=WeeklyResponse,
)
async def get_weekly_actions(
    date: date = Query(default_factory=date.today),
    db: AsyncSession = Depends(get_db),
):
    return await service.get_weekly_actions(db, date)


@router.get(
    "/{action_id}",
    response_model=ActionResponse,
)
async def get_action(
    action_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    action = await service.get_action(db, action_id)

    if action is None:
        raise HTTPException(404, "Action not found")

    return action


@router.patch(
    "/{action_id}",
    response_model=ActionResponse,
)
async def update_action(
    action_id: UUID,
    payload: ActionUpdate,
    db: AsyncSession = Depends(get_db),
):
    action = await service.update_action(
        db, action_id, payload
    )

    if action is None:
        raise HTTPException(404, "Action not found")

    return action


@router.delete(
    "/{action_id}",
    status_code=204,
)
async def delete_action(
    action_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    deleted = await service.deactivate_action(db, action_id)

    if not deleted:
        raise HTTPException(404, "Action not found")

    return Response(status_code=204)


@router.put(
    "/{action_id}/executions/{execution_date}",
    status_code=204,
)
async def mark_execution(
    action_id: UUID,
    execution_date: date,
    db: AsyncSession = Depends(get_db),
):
    found = await service.mark_execution(
        db, action_id, execution_date
    )

    if not found:
        raise HTTPException(404, "Action not found")

    return Response(status_code=204)


@router.delete(
    "/{action_id}/executions/{execution_date}",
    status_code=204,
)
async def unmark_execution(
    action_id: UUID,
    execution_date: date,
    db: AsyncSession = Depends(get_db),
):
    found = await service.unmark_execution(
        db, action_id, execution_date
    )

    if not found:
        raise HTTPException(404, "Action not found")

    return Response(status_code=204)
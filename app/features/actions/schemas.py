from datetime import date, datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ActionCreate(BaseModel):
    name: str = Field(min_length=1, max_length=150)
    description: str | None = None


class ActionUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=150)
    description: str | None = None
    active: bool | None = None


class ActionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: str
    description: str | None
    active: bool
    created_at: datetime


class WeekInfo(BaseModel):
    start: date
    end: date


class WeekDay(BaseModel):
    date: date
    label: str


class WeeklyAction(BaseModel):
    id: UUID
    title: str
    days: list[bool] = Field(min_length=7, max_length=7)


class WeeklyResponse(BaseModel):
    week: WeekInfo
    days: list[WeekDay]
    actions: list[WeeklyAction]
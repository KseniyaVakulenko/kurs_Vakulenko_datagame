from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, Field, ConfigDict


class AssetCreate(BaseModel):
    type_id: int
    name: str = Field(min_length=1, max_length=150)
    description: Optional[str] = None
    owner_id: int


class AssetRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    type_id: int
    name: str
    description: Optional[str]
    status: str
    created_at: datetime
    owner_id: int


class VersionCreate(BaseModel):
    version_number: int = Field(gt=0)
    file_uri: str = Field(max_length=500)
    change_note: Optional[str] = None


class VersionRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    asset_id: int
    version_number: int
    file_uri: str
    change_note: Optional[str]
    created_at: datetime
    approved: bool


class TaskCreate(BaseModel):
    asset_id: int
    title: str = Field(max_length=200)
    description: Optional[str] = None
    assignee_id: int
    priority: str = Field(pattern="^(низкий|средний|высокий)$")
    due_date: Optional[date] = None


class ReviewCreate(BaseModel):
    version_id: int
    reviewer_id: int
    decision: str = Field(pattern="^(принять|доработать)$")
    comment: Optional[str] = None


class DependencyCreate(BaseModel):
    asset_id: int
    depends_on_id: int


class ReadinessReport(BaseModel):
    total: int
    ready: int
    readiness_percent: float
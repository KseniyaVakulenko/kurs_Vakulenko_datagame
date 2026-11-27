from datetime import date, datetime, UTC
from typing import Optional

from pydantic import NaiveDatetime
from sqlmodel import Field, SQLModel, UniqueConstraint, CheckConstraint


def utcnow_naive():
    return datetime.now(UTC).replace(tzinfo=None)


class User(SQLModel, table=True):
    __tablename__ = "user"
    id: Optional[int] = Field(default=None, primary_key=True)
    display_name: str = Field(max_length=100)
    email: str = Field(max_length=150, unique=True)
    role: str = Field(max_length=30)
    active: bool = Field(default=True)


class AssetType(SQLModel, table=True):
    __tablename__ = "asset_type"
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str = Field(max_length=80, unique=True)
    description: Optional[str] = Field(default=None, max_length=255)


class Asset(SQLModel, table=True):
    __tablename__ = "asset"
    __table_args__ = (
        CheckConstraint("status IN ('новый','в работе','на проверке','на доработке','готов','архив')",
                        name="ck_asset_status"),
    )
    id: Optional[int] = Field(default=None, primary_key=True)
    type_id: int = Field(foreign_key="asset_type.id")
    name: str = Field(max_length=150)
    description: Optional[str] = Field(default=None, max_length=500)
    status: str = Field(default="новый", max_length=30)
    created_at: NaiveDatetime = Field(default_factory=utcnow_naive)
    owner_id: int = Field(foreign_key="user.id")


class AssetVersion(SQLModel, table=True):
    __tablename__ = "asset_version"
    __table_args__ = (
        UniqueConstraint("asset_id", "version_number", name="uq_version"),
        CheckConstraint("version_number > 0", name="ck_version_positive"),
    )
    id: Optional[int] = Field(default=None, primary_key=True)
    asset_id: int = Field(foreign_key="asset.id")
    version_number: int
    file_uri: str = Field(max_length=500)
    change_note: Optional[str] = Field(default=None, max_length=500)
    created_at: NaiveDatetime = Field(default_factory=utcnow_naive)
    approved: bool = Field(default=False)


class Task(SQLModel, table=True):
    __tablename__ = "task"
    __table_args__ = (
        CheckConstraint("status IN ('открыта','в работе','на проверке','закрыта')",
                        name="ck_task_status"),
        CheckConstraint("priority IN ('низкий','средний','высокий')",
                        name="ck_task_priority"),
    )
    id: Optional[int] = Field(default=None, primary_key=True)
    asset_id: int = Field(foreign_key="asset.id")
    title: str = Field(max_length=200)
    description: Optional[str] = Field(default=None, max_length=500)
    assignee_id: int = Field(foreign_key="user.id")
    priority: str = Field(default="средний", max_length=10)
    status: str = Field(default="открыта", max_length=20)
    due_date: Optional[date] = None


class Review(SQLModel, table=True):
    __tablename__ = "review"
    __table_args__ = (
        CheckConstraint("decision IN ('принять','доработать')", name="ck_review_decision"),
    )
    id: Optional[int] = Field(default=None, primary_key=True)
    version_id: int = Field(foreign_key="asset_version.id")
    reviewer_id: int = Field(foreign_key="user.id")
    decision: str = Field(max_length=20)
    comment: Optional[str] = Field(default=None, max_length=500)
    reviewed_at: NaiveDatetime = Field(default_factory=utcnow_naive)


class AssetDependency(SQLModel, table=True):
    __tablename__ = "asset_dependency"
    __table_args__ = (
        CheckConstraint("asset_id <> depends_on_id", name="ck_no_self_dependency"),
    )
    asset_id: int = Field(foreign_key="asset.id", primary_key=True)
    depends_on_id: int = Field(foreign_key="asset.id", primary_key=True)
from contextlib import asynccontextmanager
from typing import List, Optional

from fastapi import FastAPI, Depends, HTTPException
from sqlmodel import Session, select

from app.database import create_db_and_tables, get_session
from app.models import Asset, AssetVersion, Task
from app.schemas import (
    AssetCreate, AssetRead, VersionCreate, VersionRead,
    TaskCreate, ReviewCreate, DependencyCreate, ReadinessReport,
)
from app import services


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


app = FastAPI(
    title="ИС управления игровыми ресурсами",
    description="Курсовая работа. FastAPI + SQLModel.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/", tags=["Служебные"])
def root():
    return {"message": "API работает. Документация: /docs"}


@app.get("/assets", response_model=List[AssetRead], tags=["Ресурсы"])
def list_assets(status: Optional[str] = None, session: Session = Depends(get_session)):
    stmt = select(Asset)
    if status:
        stmt = stmt.where(Asset.status == status)
    return session.exec(stmt).all()


@app.post("/assets", response_model=AssetRead, status_code=201, tags=["Ресурсы"])
def create_asset(data: AssetCreate, session: Session = Depends(get_session)):
    asset = Asset(**data.model_dump())
    session.add(asset)
    session.commit()
    session.refresh(asset)
    return asset


@app.get("/assets/{asset_id}", response_model=AssetRead, tags=["Ресурсы"])
def get_asset(asset_id: int, session: Session = Depends(get_session)):
    asset = session.get(Asset, asset_id)
    if not asset:
        raise HTTPException(404, "Ресурс не найден")
    return asset


@app.post("/assets/{asset_id}/versions", response_model=VersionRead, status_code=201, tags=["Версии"])
def add_version(asset_id: int, data: VersionCreate,
                session: Session = Depends(get_session)):
    if not session.get(Asset, asset_id):
        raise HTTPException(404, "Ресурс не найден")
    version = AssetVersion(asset_id=asset_id, **data.model_dump())
    session.add(version)
    session.commit()
    session.refresh(version)
    return version


@app.post("/assets/{asset_id}/submit", response_model=AssetRead, tags=["Ресурсы"])
def submit(asset_id: int, session: Session = Depends(get_session)):
    try:
        return services.submit_for_review(session, asset_id)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/tasks", status_code=201, tags=["Задачи"])
def create_task(data: TaskCreate, session: Session = Depends(get_session)):
    task = Task(**data.model_dump())
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@app.post("/reviews", tags=["Ревью"])
def create_review(data: ReviewCreate, session: Session = Depends(get_session)):
    try:
        return services.register_review(session, data.version_id,
                                        data.reviewer_id,
                                        data.decision, data.comment)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.post("/dependencies", tags=["Зависимости"])
def add_dependency(data: DependencyCreate, session: Session = Depends(get_session)):
    try:
        return services.add_dependency(session, data.asset_id, data.depends_on_id)
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/reports/readiness", response_model=ReadinessReport, tags=["Отчёты"])
def readiness(session: Session = Depends(get_session)):
    return services.calculate_readiness(session)


@app.get("/reports/overdue", tags=["Отчёты"])
def overdue(session: Session = Depends(get_session)):
    return services.get_overdue_tasks(session)
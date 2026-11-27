from datetime import date
from sqlmodel import Session, select
from app.models import Asset, AssetVersion, Review, Task, AssetDependency


def submit_for_review(session: Session, asset_id: int) -> Asset:
    """Переводит ресурс в статус 'на проверке'. Проверяет наличие версии."""
    asset = session.get(Asset, asset_id)
    if not asset:
        raise ValueError("Ресурс не найден")
    version = session.exec(
        select(AssetVersion).where(AssetVersion.asset_id == asset_id)
    ).first()
    if not version:
        raise ValueError("Нельзя отправить на проверку ресурс без версии")
    asset.status = "на проверке"
    session.add(asset)
    session.commit()
    session.refresh(asset)
    return asset


def register_review(session: Session, version_id: int, reviewer_id: int,
                    decision: str, comment: str | None) -> Review:
    """Сохраняет решение ревью и обновляет статус ресурса и версии."""
    version = session.get(AssetVersion, version_id)
    if not version:
        raise ValueError("Версия не найдена")
    review = Review(version_id=version_id, reviewer_id=reviewer_id,
                    decision=decision, comment=comment)
    session.add(review)
    asset = session.get(Asset, version.asset_id)
    if decision == "принять":
        version.approved = True
        asset.status = "готов"
    else:
        asset.status = "на доработке"
    session.add(version)
    session.add(asset)
    session.commit()
    session.refresh(review)
    return review


def add_dependency(session: Session, asset_id: int, depends_on_id: int) -> AssetDependency:
    """Добавляет зависимость с запретом самоссылки."""
    if asset_id == depends_on_id:
        raise ValueError("Ресурс не может зависеть от самого себя")
    if not session.get(Asset, asset_id) or not session.get(Asset, depends_on_id):
        raise ValueError("Один из ресурсов не найден")
    dep = AssetDependency(asset_id=asset_id, depends_on_id=depends_on_id)
    session.add(dep)
    session.commit()
    return dep


def calculate_readiness(session: Session) -> dict:
    """Считает долю ресурсов со статусом 'готов'."""
    assets = session.exec(select(Asset)).all()
    total = len(assets)
    if total == 0:
        return {"total": 0, "ready": 0, "readiness_percent": 0.0}
    ready = sum(1 for a in assets if a.status == "готов")
    return {"total": total, "ready": ready,
            "readiness_percent": round(ready / total * 100, 2)}


def get_overdue_tasks(session: Session, today: date | None = None) -> list[Task]:
    """Возвращает задачи с истёкшим сроком и незавершённым статусом."""
    today = today or date.today()
    tasks = session.exec(select(Task)).all()
    return [t for t in tasks if t.due_date and t.due_date < today
            and t.status not in ("закрыта",)]
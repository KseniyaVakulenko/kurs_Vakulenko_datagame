"""Заполняет БД демонстрационными данными."""
from datetime import date, datetime, timedelta
from app.database import create_db_and_tables, engine
from app.models import User, AssetType, Asset, AssetVersion, Task, Review, AssetDependency
from sqlmodel import Session


def seed():
    create_db_and_tables()
    with Session(engine) as session:
        # Пользователи
        users = [
            User(display_name="Анна Менеджер", email="anna@studio.ru", role="менеджер"),
            User(display_name="Иван Художник", email="ivan@studio.ru", role="исполнитель"),
            User(display_name="Пётр Ревьюер", email="petr@studio.ru", role="ревьюер"),
            User(display_name="Админ", email="admin@studio.ru", role="админ"),
        ]
        session.add_all(users)

        # Типы ресурсов
        types = [
            AssetType(name="Модель"),
            AssetType(name="Текстура"),
            AssetType(name="Анимация"),
            AssetType(name="Звук"),
            AssetType(name="Сцена"),
        ]
        session.add_all(types)
        session.commit()

        # Ресурсы
        assets = [
            Asset(type_id=1, name="Модель главного героя", owner_id=2, status="готов"),
            Asset(type_id=1, name="Модель врага", owner_id=2, status="в работе"),
            Asset(type_id=2, name="Текстура брони", owner_id=2, status="на проверке"),
            Asset(type_id=3, name="Анимация бега", owner_id=2, status="новый"),
            Asset(type_id=4, name="Звук выстрела", owner_id=2, status="готов"),
            Asset(type_id=5, name="Сцена леса", owner_id=2, status="на доработке"),
            Asset(type_id=1, name="Модель дерева", owner_id=2, status="готов"),
            Asset(type_id=2, name="Текстура земли", owner_id=2, status="готов"),
        ]
        session.add_all(assets)
        session.commit()

        # Версии
        versions = [
            AssetVersion(asset_id=1, version_number=1, file_uri="files/hero_v1.fbx", approved=True),
            AssetVersion(asset_id=1, version_number=2, file_uri="files/hero_v2.fbx", approved=True),
            AssetVersion(asset_id=2, version_number=1, file_uri="files/enemy_v1.fbx"),
            AssetVersion(asset_id=3, version_number=1, file_uri="files/armor_v1.png"),
            AssetVersion(asset_id=6, version_number=1, file_uri="files/forest_v1.unity"),
        ]
        session.add_all(versions)
        session.commit()

        # Задачи
        today = date.today()
        tasks = [
            Task(asset_id=2, title="Доделать модель врага", assignee_id=2,
                 due_date=today - timedelta(days=5), status="в работе", priority="высокий"),
            Task(asset_id=3, title="Проверить текстуру брони", assignee_id=3,
                 due_date=today + timedelta(days=3), status="на проверке", priority="средний"),
            Task(asset_id=4, title="Сделать анимацию бега", assignee_id=2,
                 due_date=today - timedelta(days=2), status="открыта", priority="высокий"),
        ]
        session.add_all(tasks)

        # Ревью
        reviews = [
            Review(version_id=1, reviewer_id=3, decision="принять", comment="Ок"),
            Review(version_id=4, reviewer_id=3, decision="доработать",
                   comment="Поправить разрешение текстуры"),
        ]
        session.add_all(reviews)

        # Зависимости
        deps = [
            AssetDependency(asset_id=4, depends_on_id=1),
            AssetDependency(asset_id=6, depends_on_id=8),
        ]
        session.add_all(deps)

        session.commit()
    print("База заполнена демо-данными")


if __name__ == "__main__":
    seed()
from pathlib import Path
from sqlmodel import SQLModel, Session, create_engine

DB_PATH = Path(__file__).parent.parent / "game_assets.db"
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)


def create_db_and_tables():
    import app.models  # noqa: F401
    SQLModel.metadata.create_all(engine)


def get_session():
    with Session(engine) as session:
        yield session
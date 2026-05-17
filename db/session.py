from sqlmodel import Session, create_engine
from core.config import settings

engine = create_engine(
    settings.DATABASE_URL,
    connect_args={"check_same_thread": False},  # SQLite only
    echo=False,
)


def get_session():
    with Session(engine) as session:
        yield session

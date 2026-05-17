from sqlmodel import SQLModel
from db.session import engine

# Import all models so SQLModel registers them
from models.user import User  # noqa
from models.api_key import APIKey  # noqa
from models.rag_pack import RagPack  # noqa
from models.document import Document  # noqa


def init_db():
    SQLModel.metadata.create_all(engine)

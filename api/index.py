from sqlalchemy import (
    create_engine,
    String,
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import (
    Session,
    sessionmaker,
    Mapped,
    mapped_column,
)
from pydantic import BaseModel, ConfigDict
from fastapi import (
    FastAPI,
    Depends,
)
from sqlalchemy.pool import NullPool

from dotenv import load_dotenv
import os

load_dotenv()

SQLALCHEMY_DATABASE_URL = os.getenv("DB_URI")

engine = create_engine(SQLALCHEMY_DATABASE_URL, poolclass=NullPool)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    firstname: Mapped[str] = mapped_column(String(255))
    lastname: Mapped[str] = mapped_column(String(255))
    email: Mapped[str] = mapped_column(String(255))
    profession: Mapped[str] = mapped_column(String(255))


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    firstname: str
    lastname: str
    email: str
    profession: str


app = FastAPI(docs_url="/docs" if os.getenv("DEBUG") == "True" else None)


@app.get("/users", response_model=list[UserOut])
def users(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    users = db.query(User).offset(skip).limit(limit)
    return users.all()


app_handler = app

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,declarative_base

from app.core.config import setting

DB_URL = setting.DATABASE_URL

Base = declarative_base()

engine = create_engine(DB_URL)

LocalSession = sessionmaker(
    autoflush=False,
    bind=engine,
    expire_on_commit=False
)

def get_db():
    db = LocalSession()

    try:
        yield db
    finally:
        db.close()
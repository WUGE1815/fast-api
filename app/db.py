from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

from .database import get_database_url

engine = create_engine(get_database_url(), pool_pre_ping=True, pool_recycle=3600)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


# ---- 依赖：每次请求获取独立 session ----

def get_db():
    """FastAPI 依赖注入：数据库 session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

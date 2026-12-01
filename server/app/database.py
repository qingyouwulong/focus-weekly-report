"""数据库连接与会话。用 SQLite 是为了"一条命令就能起"，表结构在 models.py 里集中维护。"""
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from .config import DATABASE_URL

# SQLite 需要先保证数据目录存在，否则容器第一次启动会报 "unable to open database file"
if DATABASE_URL.startswith("sqlite"):
    _db_path = DATABASE_URL.replace("sqlite:///", "").replace("sqlite://", "")
    Path(_db_path).parent.mkdir(parents=True, exist_ok=True)
    # check_same_thread=False：FastAPI 的请求可能在不同线程里处理同一个连接对象
    _connect_args = {"check_same_thread": False}
else:
    _connect_args = {}

engine = create_engine(DATABASE_URL, connect_args=_connect_args, future=True)

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    """所有表模型继承这个基类，create_all 时才知道要建哪些表。"""


def get_db():
    """FastAPI 依赖注入：每个请求一个会话，请求结束自动关闭。"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

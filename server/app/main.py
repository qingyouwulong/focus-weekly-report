"""应用入口。当前只有一个健康检查接口，用来验证"小程序 → 后端 → 数据库"这条链路。"""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text

from . import models  # noqa: F401  导入后才能被 create_all 发现
from .config import APP_VERSION
from .database import Base, engine
from .routers import auth, goals, records, reports, stats


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动时建表（表已存在则跳过），不需要额外的迁移工具。"""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="专注周报 API", version=APP_VERSION, lifespan=lifespan)

# 小程序请求不走浏览器同源策略，但开发者工具里调试时加上 CORS 更省心
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(records.router)
app.include_router(goals.router)
app.include_router(stats.router)
app.include_router(reports.router)


@app.get("/")
def root():
    return {"service": "focus-weekly-report", "docs": "/docs", "health": "/api/health"}


@app.get("/api/health")
def health():
    """健康检查：同时探测数据库是否真的连得上，而不是只回一个固定 ok。"""
    db_ok = True
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
    except Exception:
        db_ok = False
    return {
        "status": "ok" if db_ok else "degraded",
        "db": db_ok,
        "version": APP_VERSION,
    }

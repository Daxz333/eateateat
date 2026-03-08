"""食物识别与营养追踪云端服务入口。"""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.routers import infer, user, diet, intake, suggest


@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时建表，关闭时清理。"""
    await init_db()
    yield
    # 可在此做清理


app = FastAPI(
    title="Food Tracker API",
    description="拍照识别食物、营养计算、饮食计划与超标提醒",
    version="0.1.0",
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(infer.router, prefix="/api/infer", tags=["inference"])
app.include_router(user.router, prefix="/api/user", tags=["user"])
app.include_router(diet.router, prefix="/api/diet", tags=["diet"])
app.include_router(intake.router, prefix="/api/intake", tags=["intake"])
app.include_router(suggest.router, prefix="/api/suggest", tags=["suggest"])


@app.get("/")
async def root():
    return {"service": "Food Tracker API", "docs": "/docs"}

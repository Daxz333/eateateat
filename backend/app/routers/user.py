"""用户校验、创建、体脂录入（含 ASR 录入后的落库）。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.user import UserCreate, UserOut, UserBodyFatCreate, UserBodyFatOut, UserCheckResponse
from app.services import user_service
from app.models.db import User

router = APIRouter()


@router.get("/check", response_model=UserCheckResponse | dict)
async def check_user(
    device_id: str = Query(..., description="ESP32 设备 ID"),
    db: AsyncSession = Depends(get_db),
):
    """
    校验该用户是否已存在、是否已有体脂数据。
    若 exists 为 False 需先调 POST /api/user 创建用户；
    若 has_body_fat 为 False 且 need_asr_input 为 True，则走 ASR 语音录入后调 POST /api/user/body-fat。
    """
    r = await user_service.check_user(db, device_id)
    if r is None:
        return {"exists": False, "has_body_fat": False, "need_asr_input": True, "message": "请先创建用户：POST /api/user"}
    return r


@router.post("/", response_model=UserOut)
async def create_user(
    body: UserCreate,
    db: AsyncSession = Depends(get_db),
):
    """根据 device_id 创建或返回已有用户。"""
    user = await user_service.get_or_create_user(db, body.device_id)
    await db.refresh(user)
    has_bf = user.body_fat is not None
    bf_out = UserBodyFatOut.model_validate(user.body_fat) if user.body_fat else None
    return UserOut(
        id=user.id,
        device_id=user.device_id,
        has_body_fat=has_bf,
        body_fat=bf_out,
        created_at=user.created_at,
    )


@router.post("/body-fat")
async def save_body_fat(
    body: UserBodyFatCreate,
    user_id: int = Query(..., description="用户 ID，来自 /api/user 或 /api/user/check"),
    db: AsyncSession = Depends(get_db),
):
    """
    ASR 语音识别得到体脂率等数据后，调用此接口落库。
    """
    bf = await user_service.save_body_fat(db, user_id, body)
    await db.refresh(bf)
    return UserBodyFatOut.model_validate(bf)

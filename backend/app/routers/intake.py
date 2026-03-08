"""摄入记录查询、当日统计。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.db import IntakeRecord
from app.schemas.intake import IntakeRecordOut
from app.services import user_service, overdose
from app.schemas.intake import OverdoseCheckResult

router = APIRouter()


@router.get("/today")
async def get_today_intake(
    device_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """当日已摄入总热量及记录条数。"""
    from datetime import datetime
    user = await user_service.get_or_create_user(db, device_id)
    today = datetime.utcnow().strftime("%Y-%m-%d")
    consumed = await overdose.get_daily_consumed(db, user.id, today)
    result = await db.execute(
        select(IntakeRecord).where(
            IntakeRecord.user_id == user.id,
            IntakeRecord.date == today,
        ).order_by(IntakeRecord.created_at.desc())
    )
    records = result.scalars().all()
    return {
        "date": today,
        "daily_consumed_kcal": consumed,
        "records": [IntakeRecordOut.model_validate(r) for r in records],
    }


@router.get("/check-overdose", response_model=OverdoseCheckResult)
async def check_overdose(
    device_id: str = Query(...),
    this_meal_kcal: float = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """
    仅做超标检查（不写记录）。用于前端或 ESP32 在已有本餐热量时预检。
    """
    from datetime import datetime
    user = await user_service.get_or_create_user(db, device_id)
    today = datetime.utcnow().strftime("%Y-%m-%d")
    plan = await overdose.get_diet_plan(db, user.id)
    daily_limit = plan.daily_calorie_kcal if plan else 2000.0
    single_limit = plan.single_meal_calorie_limit if plan else None
    consumed = await overdose.get_daily_consumed(db, user.id, today)
    return overdose.check_overdose(this_meal_kcal, consumed, daily_limit, single_limit)

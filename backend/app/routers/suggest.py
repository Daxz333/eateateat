"""下一餐食材建议（大模型）。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.suggest import NextMealSuggestRequest, NextMealSuggestResponse
from app.services import user_service, overdose, llm_suggest
from datetime import datetime

router = APIRouter()


@router.post("/next-meal", response_model=NextMealSuggestResponse)
async def suggest_next_meal(
    device_id: str = Query(...),
    current_meal_calorie_kcal: float = Query(...),
    food_names_eaten: str = Query("", description="本餐食物名称，逗号分隔"),
    preferences: str | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """
    本餐热量超标或当日超标时，根据当前摄入与计划生成下一餐食材建议。
    """
    user = await user_service.get_or_create_user(db, device_id)
    today = datetime.utcnow().strftime("%Y-%m-%d")
    plan = await overdose.get_diet_plan(db, user.id)
    daily_limit = plan.daily_calorie_kcal if plan else 2000.0
    daily_consumed = await overdose.get_daily_consumed(db, user.id, today)
    names = [x.strip() for x in food_names_eaten.split(",") if x.strip()]
    req = NextMealSuggestRequest(
        user_id=user.id,
        current_meal_calorie_kcal=current_meal_calorie_kcal,
        daily_consumed_kcal=daily_consumed,
        daily_limit_kcal=daily_limit,
        food_names_eaten=names,
        preferences=preferences,
    )
    return await llm_suggest.get_next_meal_suggestion(req)

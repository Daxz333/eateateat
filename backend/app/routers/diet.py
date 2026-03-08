"""饮食计划：创建/更新、查询。"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.db import User, DietPlan
from app.schemas.diet import DietPlanCreate, DietPlanOut
from app.services import user_service

router = APIRouter()


@router.put("/", response_model=DietPlanOut)
async def upsert_diet_plan(
    device_id: str = Query(...),
    body: DietPlanCreate = ...,
    db: AsyncSession = Depends(get_db),
):
    """按 device_id 创建或更新该用户的饮食计划。"""
    user = await user_service.get_or_create_user(db, device_id)
    result = await db.execute(select(DietPlan).where(DietPlan.user_id == user.id))
    plan = result.scalar_one_or_none()
    if plan is None:
        plan = DietPlan(
            user_id=user.id,
            daily_calorie_kcal=body.daily_calorie_kcal,
            protein_ratio=body.protein_ratio,
            carb_ratio=body.carb_ratio,
            fat_ratio=body.fat_ratio,
            single_meal_calorie_limit=body.single_meal_calorie_limit,
        )
        db.add(plan)
    else:
        plan.daily_calorie_kcal = body.daily_calorie_kcal
        plan.protein_ratio = body.protein_ratio
        plan.carb_ratio = body.carb_ratio
        plan.fat_ratio = body.fat_ratio
        plan.single_meal_calorie_limit = body.single_meal_calorie_limit
    await db.flush()
    await db.refresh(plan)
    return DietPlanOut.model_validate(plan)


@router.get("/", response_model=DietPlanOut | dict)
async def get_diet_plan(
    device_id: str = Query(...),
    db: AsyncSession = Depends(get_db),
):
    """查询当前用户的饮食计划。"""
    user = await user_service.get_or_create_user(db, device_id)
    result = await db.execute(select(DietPlan).where(DietPlan.user_id == user.id))
    plan = result.scalar_one_or_none()
    if plan is None:
        return {"message": "未设置饮食计划", "daily_calorie_kcal": 2000}
    return DietPlanOut.model_validate(plan)

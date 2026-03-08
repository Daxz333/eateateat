"""超标判断：单次摄入、当日累计 vs 饮食计划。"""
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db import DietPlan, IntakeRecord
from app.schemas.intake import OverdoseCheckResult


async def get_diet_plan(session: AsyncSession, user_id: int) -> DietPlan | None:
    result = await session.execute(select(DietPlan).where(DietPlan.user_id == user_id))
    return result.scalar_one_or_none()


async def get_daily_consumed(session: AsyncSession, user_id: int, date: str) -> float:
    """当日已摄入总热量。"""
    result = await session.execute(
        select(func.coalesce(func.sum(IntakeRecord.calorie_kcal), 0)).where(
            IntakeRecord.user_id == user_id,
            IntakeRecord.date == date,
        )
    )
    return float(result.scalar() or 0)


def check_overdose(
    this_meal_kcal: float,
    daily_consumed_kcal: float,
    daily_limit_kcal: float,
    single_meal_limit_kcal: float | None,
) -> OverdoseCheckResult:
    """
    判断是否单餐超标、是否当日超标，以及是否应触发蜂鸣器。
    单餐上限未设置时用 daily_limit / 3 估算。
    """
    single_limit = single_meal_limit_kcal if single_meal_limit_kcal is not None else (daily_limit_kcal / 3.0)
    over_single = this_meal_kcal > single_limit
    new_daily = daily_consumed_kcal + this_meal_kcal
    over_daily = new_daily > daily_limit_kcal
    should_buzz = over_single or over_daily
    message = ""
    if over_single and over_daily:
        message = "单餐与当日热量均超标，建议下一餐减量"
    elif over_single:
        message = "本餐热量超标，建议下一餐减量"
    elif over_daily:
        message = "当日热量已超标，注意后续控制"
    return OverdoseCheckResult(
        over_single_meal=over_single,
        over_daily=over_daily,
        single_limit_kcal=single_limit,
        daily_limit_kcal=daily_limit_kcal,
        daily_consumed_kcal=daily_consumed_kcal,
        this_meal_kcal=this_meal_kcal,
        should_buzz=should_buzz,
        message=message,
    )

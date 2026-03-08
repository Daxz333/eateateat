"""摄入记录 schema。"""
from pydantic import BaseModel
from datetime import datetime


class IntakeRecordOut(BaseModel):
    id: int
    user_id: int
    date: str
    calorie_kcal: float
    protein_g: float
    carb_g: float
    fat_g: float
    food_names: str
    created_at: datetime

    class Config:
        from_attributes = True


class OverdoseCheckResult(BaseModel):
    """单次/当日超标检查结果。"""
    over_single_meal: bool
    over_daily: bool
    single_limit_kcal: float
    daily_limit_kcal: float
    daily_consumed_kcal: float
    this_meal_kcal: float
    should_buzz: bool
    message: str = ""

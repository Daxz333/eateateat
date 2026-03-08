"""饮食计划 schema。"""
from pydantic import BaseModel
from datetime import datetime


class DietPlanCreate(BaseModel):
    daily_calorie_kcal: float
    protein_ratio: float = 0.25
    carb_ratio: float = 0.50
    fat_ratio: float = 0.25
    single_meal_calorie_limit: float | None = None


class DietPlanOut(BaseModel):
    id: int
    user_id: int
    daily_calorie_kcal: float
    protein_ratio: float
    carb_ratio: float
    fat_ratio: float
    single_meal_calorie_limit: float | None
    updated_at: datetime

    class Config:
        from_attributes = True

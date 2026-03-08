"""下一餐建议 schema。"""
from pydantic import BaseModel


class NextMealSuggestRequest(BaseModel):
    user_id: int
    current_meal_calorie_kcal: float
    daily_consumed_kcal: float
    daily_limit_kcal: float
    food_names_eaten: list[str]
    preferences: str | None = None  # 用户偏好或禁忌


class NextMealSuggestResponse(BaseModel):
    ingredients: list[str]
    suggestion_text: str
    suggested_calorie_range: tuple[float, float] | None = None

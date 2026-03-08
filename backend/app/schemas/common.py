"""通用请求/响应结构。"""
from pydantic import BaseModel


class InferFoodItem(BaseModel):
    """单条识别出的食物。"""
    name: str
    calorie_kcal: float = 0
    protein_g: float = 0
    carb_g: float = 0
    fat_g: float = 0


class InferResponse(BaseModel):
    """推理接口返回：食物列表 + 汇总营养。"""
    foods: list[InferFoodItem]
    total_calorie_kcal: float
    total_protein_g: float
    total_carb_g: float
    total_fat_g: float
    over_single_limit: bool = False
    over_daily_limit: bool = False
    should_buzz: bool = False

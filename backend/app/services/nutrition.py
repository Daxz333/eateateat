"""营养成分 API 对接：将食物名称转化为热量、蛋白质、碳水、脂肪。"""
import httpx
from app.config import get_settings
from app.schemas.common import InferFoodItem


async def fetch_nutrition(food_name: str) -> dict:
    """
    根据食物名称查询营养数据。当前为占位，返回默认值。
    实际可对接：USDA API、国内营养数据库 API 等。
    """
    settings = get_settings()
    if not settings.nutrition_api_url:
        return {
            "calorie_kcal": 100.0,
            "protein_g": 5.0,
            "carb_g": 12.0,
            "fat_g": 3.0,
        }
    async with httpx.AsyncClient() as client:
        resp = await client.get(
            settings.nutrition_api_url,
            params={"q": food_name, "key": settings.nutrition_api_key},
            timeout=10.0,
        )
        resp.raise_for_status()
        data = resp.json()
        # 按实际 API 结构解析，此处为示例
        return {
            "calorie_kcal": float(data.get("calories", 100)),
            "protein_g": float(data.get("protein_g", 5)),
            "carb_g": float(data.get("carb_g", 12)),
            "fat_g": float(data.get("fat_g", 3)),
        }


async def fill_nutrition_for_foods(foods: list[InferFoodItem]) -> list[InferFoodItem]:
    """为每条食物填充/覆盖营养数据。"""
    result = []
    for f in foods:
        if f.calorie_kcal > 0 and f.protein_g >= 0:
            result.append(f)
            continue
        nut = await fetch_nutrition(f.name)
        result.append(
            InferFoodItem(
                name=f.name,
                calorie_kcal=nut["calorie_kcal"],
                protein_g=nut["protein_g"],
                carb_g=nut["carb_g"],
                fat_g=nut["fat_g"],
            )
        )
    return result

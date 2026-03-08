"""上传图片、推理、营养填充、写摄入记录、超标判断、返回是否蜂鸣。"""
from datetime import datetime
from fastapi import APIRouter, Depends, File, UploadFile, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.common import InferResponse, InferFoodItem
from app.services import inference, nutrition, user_service, overdose
from app.models.db import IntakeRecord

router = APIRouter()


@router.post("/upload", response_model=InferResponse)
async def upload_and_infer(
    image: UploadFile = File(...),
    device_id: str = Query(..., description="ESP32 设备 ID"),
    db: AsyncSession = Depends(get_db),
):
    """
    上传一张食物图片，云端推理 + 营养 API 填充 → 写入摄入记录 → 与饮食计划比对，
    返回识别结果、总营养、是否单餐/当日超标、是否应蜂鸣。
    """
    raw = await image.read()
    # 1. 推理
    raw_foods = await inference.run_inference(raw)
    food_items = inference.parse_infer_result(raw_foods)
    if not food_items:
        food_items = [InferFoodItem(name="未识别到食物", calorie_kcal=0, protein_g=0, carb_g=0, fat_g=0)]
    # 2. 营养填充
    food_items = await nutrition.fill_nutrition_for_foods(food_items)
    total_cal = sum(f.calorie_kcal for f in food_items)
    total_protein = sum(f.protein_g for f in food_items)
    total_carb = sum(f.carb_g for f in food_items)
    total_fat = sum(f.fat_g for f in food_items)
    # 3. 用户
    user = await user_service.get_or_create_user(db, device_id)
    today = datetime.utcnow().strftime("%Y-%m-%d")
    # 4. 饮食计划与超标
    plan = await overdose.get_diet_plan(db, user.id)
    daily_consumed = await overdose.get_daily_consumed(db, user.id, today)
    single_limit = plan.single_meal_calorie_limit if plan else None
    daily_limit = plan.daily_calorie_kcal if plan else 2000.0
    result = overdose.check_overdose(total_cal, daily_consumed, daily_limit, single_limit)
    # 5. 写摄入记录
    import json
    record = IntakeRecord(
        user_id=user.id,
        date=today,
        calorie_kcal=total_cal,
        protein_g=total_protein,
        carb_g=total_carb,
        fat_g=total_fat,
        food_names=json.dumps([f.name for f in food_items], ensure_ascii=False),
        raw_infer_result=json.dumps([f.model_dump() for f in food_items], ensure_ascii=False),
    )
    db.add(record)
    await db.flush()
    return InferResponse(
        foods=food_items,
        total_calorie_kcal=total_cal,
        total_protein_g=total_protein,
        total_carb_g=total_carb,
        total_fat_g=total_fat,
        over_single_limit=result.over_single_meal,
        over_daily_limit=result.over_daily,
        should_buzz=result.should_buzz,
    )

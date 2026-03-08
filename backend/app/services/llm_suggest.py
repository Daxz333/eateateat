"""大模型生成下一餐食材建议。"""
import json
import httpx
from app.config import get_settings
from app.schemas.suggest import NextMealSuggestRequest, NextMealSuggestResponse


def _build_prompt(req: NextMealSuggestRequest) -> str:
    remaining = max(0, req.daily_limit_kcal - req.daily_consumed_kcal)
    return f"""你是一位营养师。根据以下信息，给出下一餐的食材建议（仅列出食材名称，不要做法）。

- 今日已摄入热量：{req.daily_consumed_kcal:.0f} kcal
- 今日目标热量：{req.daily_limit_kcal:.0f} kcal
- 本餐已摄入：{req.current_meal_calorie_kcal:.0f} kcal，剩余可分配约：{remaining:.0f} kcal
- 本餐已吃食物：{", ".join(req.food_names_eaten) or "无"}
- 用户偏好或禁忌：{req.preferences or "无"}

请用 JSON 格式回复，且只返回一个 JSON 对象，不要其他文字。格式如下：
{{"ingredients": ["食材1", "食材2", ...], "suggestion_text": "简短一句建议", "suggested_calorie_range": [下限kcal, 上限kcal]}}
"""


async def get_next_meal_suggestion(req: NextMealSuggestRequest) -> NextMealSuggestResponse:
    """
    调用大模型 API 生成下一餐建议。未配置 API 时返回占位建议。
    """
    settings = get_settings()
    if not settings.llm_api_url or not settings.llm_api_key:
        remaining = max(0, req.daily_limit_kcal - req.daily_consumed_kcal)
        return NextMealSuggestResponse(
            ingredients=["鸡胸肉", "西兰花", "糙米饭", "番茄"],
            suggestion_text="未配置大模型 API，此为示例建议。建议下一餐控制约 {:.0f} kcal 内。".format(remaining),
            suggested_calorie_range=(remaining * 0.8, remaining),
        )
    prompt = _build_prompt(req)
    async with httpx.AsyncClient() as client:
        # 按阿里云灵积等 API 格式调整
        resp = await client.post(
            settings.llm_api_url,
            headers={"Authorization": f"Bearer {settings.llm_api_key}"},
            json={"model": "qwen-turbo", "messages": [{"role": "user", "content": prompt}]},
            timeout=30.0,
        )
        resp.raise_for_status()
        data = resp.json()
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "{}")
    try:
        # 尝试从回复中提取 JSON
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        obj = json.loads(content)
        return NextMealSuggestResponse(
            ingredients=obj.get("ingredients", []),
            suggestion_text=obj.get("suggestion_text", ""),
            suggested_calorie_range=tuple(obj["suggested_calorie_range"]) if obj.get("suggested_calorie_range") else None,
        )
    except (json.JSONDecodeError, KeyError):
        return NextMealSuggestResponse(
            ingredients=[],
            suggestion_text=content[:200] if content else "解析失败",
            suggested_calorie_range=None,
        )

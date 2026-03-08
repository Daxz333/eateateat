"""食物识别推理服务。可替换为真实模型或调用阿里云等推理 API。"""
import json
from app.schemas.common import InferFoodItem


async def run_inference(image_bytes: bytes) -> list[dict]:
    """
    根据图片字节运行推理，返回识别出的食物列表（原始结构）。
    当前为占位实现：返回空列表。实际可对接：
    - 本地加载的 ONNX/Torch 模型
    - 阿里云视觉/自定义模型 API
    """
    # 占位：真实实现示例
    # from your_model import load_model, predict
    # model = load_model(settings.inference_model_path)
    # names = predict(model, image_bytes)
    # return [{"name": n} for n in names]
    return []


def parse_infer_result(raw_list: list[dict]) -> list[InferFoodItem]:
    """将推理原始结果转为 InferFoodItem 列表（营养字段由 nutrition 服务后续填充）。"""
    return [
        InferFoodItem(
            name=item.get("name", "未知"),
            calorie_kcal=float(item.get("calorie_kcal", 0)),
            protein_g=float(item.get("protein_g", 0)),
            carb_g=float(item.get("carb_g", 0)),
            fat_g=float(item.get("fat_g", 0)),
        )
        for item in raw_list
    ]

"""应用配置，从环境变量读取。"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """全局配置。"""
    # 服务
    host: str = "0.0.0.0"
    port: int = 8000

    # 数据库（默认 SQLite，便于本地开发）
    database_url: str = "sqlite+aiosqlite:///./data/food_tracker.db"

    # 推理（后续可改为模型路径或推理服务 URL）
    inference_model_path: str = ""
    inference_service_url: str = ""

    # 营养成分 API（如 USDA 或国内 API，按需填写）
    nutrition_api_url: str = ""
    nutrition_api_key: str = ""

    # 大模型 API（阿里云灵积 / OpenAI 等）
    llm_api_url: str = ""
    llm_api_key: str = ""

    # ASR（阿里云语音识别等）
    asr_api_url: str = ""
    asr_api_key: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


@lru_cache
def get_settings() -> Settings:
    return Settings()

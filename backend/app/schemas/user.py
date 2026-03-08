"""用户与体脂相关 schema。"""
from pydantic import BaseModel
from datetime import datetime


class UserCreate(BaseModel):
    device_id: str


class UserBodyFatCreate(BaseModel):
    body_fat_rate: float
    weight_kg: float | None = None
    height_cm: float | None = None
    source: str = "asr"


class UserBodyFatOut(BaseModel):
    body_fat_rate: float
    weight_kg: float | None
    height_cm: float | None
    source: str
    updated_at: datetime

    class Config:
        from_attributes = True


class UserOut(BaseModel):
    id: int
    device_id: str
    has_body_fat: bool = False
    body_fat: UserBodyFatOut | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserCheckResponse(BaseModel):
    """校验用户是否存在且是否有体脂数据。"""
    user_id: int
    exists: bool
    has_body_fat: bool
    need_asr_input: bool  # True 表示需要语音录入体脂

"""数据库表模型。"""
from datetime import datetime
from sqlalchemy import String, Float, Integer, DateTime, Text, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    device_id: Mapped[str] = mapped_column(String(64), unique=True, index=True, comment="ESP32 设备标识")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    body_fat: Mapped["UserBodyFat"] = relationship("UserBodyFat", back_populates="user", uselist=False)
    diet_plan: Mapped["DietPlan"] = relationship("DietPlan", back_populates="user", uselist=False)
    intakes: Mapped[list["IntakeRecord"]] = relationship("IntakeRecord", back_populates="user")


class UserBodyFat(Base):
    """用户体脂等身体数据（若不存在则走 ASR 录入）。"""
    __tablename__ = "user_body_fat"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), unique=True)
    body_fat_rate: Mapped[float] = mapped_column(Float, comment="体脂率 %")
    weight_kg: Mapped[float] = mapped_column(Float, nullable=True)
    height_cm: Mapped[float] = mapped_column(Float, nullable=True)
    source: Mapped[str] = mapped_column(String(32), default="asr", comment="asr | manual")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user: Mapped["User"] = relationship("User", back_populates="body_fat")


class DietPlan(Base):
    """用户当前饮食计划（每日目标）。"""
    __tablename__ = "diet_plans"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), unique=True)
    daily_calorie_kcal: Mapped[float] = mapped_column(Float, comment="每日目标热量 kcal")
    protein_ratio: Mapped[float] = mapped_column(Float, default=0.25, comment="蛋白质占比 0~1")
    carb_ratio: Mapped[float] = mapped_column(Float, default=0.50, comment="碳水占比 0~1")
    fat_ratio: Mapped[float] = mapped_column(Float, default=0.25, comment="脂肪占比 0~1")
    single_meal_calorie_limit: Mapped[float] = mapped_column(Float, nullable=True, comment="单餐热量上限 kcal，为空则用 daily/3")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user: Mapped["User"] = relationship("User", back_populates="diet_plan")


class IntakeRecord(Base):
    """单次摄入记录（一次拍照识别结果）。"""
    __tablename__ = "intake_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), index=True)
    date: Mapped[str] = mapped_column(String(10), index=True, comment="YYYY-MM-DD")
    calorie_kcal: Mapped[float] = mapped_column(Float)
    protein_g: Mapped[float] = mapped_column(Float, default=0)
    carb_g: Mapped[float] = mapped_column(Float, default=0)
    fat_g: Mapped[float] = mapped_column(Float, default=0)
    food_names: Mapped[str] = mapped_column(Text, comment="识别出的食物名称，JSON 或逗号分隔")
    raw_infer_result: Mapped[str] = mapped_column(Text, nullable=True, comment="原始推理结果 JSON")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    user: Mapped["User"] = relationship("User", back_populates="intakes")

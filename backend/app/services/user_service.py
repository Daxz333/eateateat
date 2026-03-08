"""用户与体脂：校验、创建、体脂录入。"""
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.db import User, UserBodyFat
from app.schemas.user import UserCreate, UserBodyFatCreate, UserCheckResponse


async def get_or_create_user(session: AsyncSession, device_id: str) -> User:
    result = await session.execute(select(User).where(User.device_id == device_id))
    user = result.scalar_one_or_none()
    if user is None:
        user = User(device_id=device_id)
        session.add(user)
        await session.flush()
    return user


async def check_user(session: AsyncSession, device_id: str) -> UserCheckResponse | None:
    """校验用户是否存在、是否有体脂数据。返回 None 表示用户不存在（需先创建）。"""
    result = await session.execute(select(User).where(User.device_id == device_id))
    user = result.scalar_one_or_none()
    if user is None:
        return None
    has_bf = user.body_fat is not None
    return UserCheckResponse(
        user_id=user.id,
        exists=True,
        has_body_fat=has_bf,
        need_asr_input=not has_bf,
    )


async def save_body_fat(
    session: AsyncSession,
    user_id: int,
    data: UserBodyFatCreate,
) -> UserBodyFat:
    result = await session.execute(select(UserBodyFat).where(UserBodyFat.user_id == user_id))
    bf = result.scalar_one_or_none()
    if bf is None:
        bf = UserBodyFat(
            user_id=user_id,
            body_fat_rate=data.body_fat_rate,
            weight_kg=data.weight_kg,
            height_cm=data.height_cm,
            source=data.source,
        )
        session.add(bf)
    else:
        bf.body_fat_rate = data.body_fat_rate
        bf.weight_kg = data.weight_kg
        bf.height_cm = data.height_cm
        bf.source = data.source
    await session.flush()
    return bf

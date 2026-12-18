from datetime import datetime, timedelta, timezone
import jwt
from passlib.context import CryptContext
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.config import settings
from .repository import UserRepository
from .schemas import UserCreate, UserLogin, UserRead, Token

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserService:
    def __init__(self, db: AsyncSession):
        self.repo = UserRepository(db)

    async def register_user(self, data: UserCreate) -> UserRead:
        existing = await self.repo.get_by_email(data.email)
        if existing:
            raise HTTPException(status_code=400, detail="Email уже зарегистрирован")
        hashed = pwd_context.hash(data.password)
        user = await self.repo.create(data.email, hashed, data.full_name, data.role)
        return UserRead.model_validate(user)

    async def authenticate_user(self, data: UserLogin) -> Token:
        user = await self.repo.get_by_email(data.email)
        if not user or not pwd_context.verify(data.password, user.hashed_password):
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Неверный email или пароль")
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        payload = {"sub": str(user.id), "role": user.role, "exp": expire}
        token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
        return Token(access_token=token)

    async def get_user_by_id(self, user_id: int) -> UserRead | None:
        user = await self.repo.get_by_id(user_id)
        return UserRead.model_validate(user) if user else None

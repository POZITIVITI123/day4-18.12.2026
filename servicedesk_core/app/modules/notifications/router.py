from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.modules.users.router import require_role
from .schemas import NotificationRead
from .service import NotificationService

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])


@router.get("", response_model=list[NotificationRead])
async def get_notification_logs(
    db: AsyncSession = Depends(get_db),
    _=Depends(require_role("admin", "agent"))
):
    return await NotificationService(db).list_logs()

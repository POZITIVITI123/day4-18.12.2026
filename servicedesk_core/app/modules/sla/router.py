from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.modules.users.router import require_role
from .schemas import SLARead
from .service import SLAService

router = APIRouter(prefix="/api/sla", tags=["SLA"])


@router.get("/tickets/{ticket_id}", response_model=SLARead)
async def get_sla(ticket_id: int, db: AsyncSession = Depends(get_db)):
    sla = await SLAService(db).get_ticket_sla(ticket_id)
    if not sla:
        raise HTTPException(status_code=404, detail="Запись SLA не найдена")
    return sla


@router.post("/check-overdue")
async def trigger_overdue_check(
    db: AsyncSession = Depends(get_db),
    _=Depends(require_role("admin", "agent"))
):
    count = await SLAService(db).check_overdue_slas()
    return {"breached_count": count}

from datetime import datetime, timedelta, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.core.events import event_bus, TicketCreatedEvent, SLABreachedEvent
from .repository import SLARepository
from .schemas import SLARead

PRIORITY_HOURS = {"high": 2, "medium": 8, "low": 24}


class SLAService:
    def __init__(self, db: AsyncSession):
        self.repo = SLARepository(db)

    async def create_sla_for_ticket(self, ticket_id: int, priority: str, created_at: datetime) -> SLARead:
        hours = PRIORITY_HOURS.get(priority, 8)
        deadline = created_at + timedelta(hours=hours)
        record = await self.repo.create(ticket_id, deadline)
        return SLARead.model_validate(record)

    async def get_ticket_sla(self, ticket_id: int) -> SLARead | None:
        record = await self.repo.get_by_ticket_id(ticket_id)
        return SLARead.model_validate(record) if record else None

    async def check_overdue_slas(self) -> int:
        now = datetime.now(timezone.utc)
        overdue = await self.repo.get_overdue_unbreached(now)
        for record in overdue:
            record.is_breached = True
            await self.repo.save(record)
            await event_bus.publish(SLABreachedEvent(
                ticket_id=record.ticket_id,
                deadline_at=record.deadline_at
            ))
        return len(overdue)


async def handle_ticket_created(event: TicketCreatedEvent):
    async with AsyncSessionLocal() as db:
        await SLAService(db).create_sla_for_ticket(event.ticket_id, event.priority, event.created_at)


event_bus.subscribe(TicketCreatedEvent, handle_ticket_created)

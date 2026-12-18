import logging
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import AsyncSessionLocal
from app.core.events import event_bus, TicketStatusChangedEvent, SLABreachedEvent
from .repository import NotificationRepository
from .schemas import NotificationRead

logger = logging.getLogger("servicedesk.notifications")


class NotificationService:
    def __init__(self, db: AsyncSession):
        self.repo = NotificationRepository(db)

    async def send_notification(
        self, recipient_id: int, message: str, channel: str = "console"
    ) -> NotificationRead:
        log = await self.repo.create(recipient_id, message, channel)
        logger.info(f"[УВЕДОМЛЕНИЕ -> User #{recipient_id} ({channel})]: {message}")
        return NotificationRead.model_validate(log)

    async def list_logs(self) -> list[NotificationRead]:
        logs = await self.repo.get_all()
        return [NotificationRead.model_validate(l) for l in logs]


async def handle_status_changed(event: TicketStatusChangedEvent):
    async with AsyncSessionLocal() as db:
        msg = f"Статус заявки #{event.ticket_id} изменён с '{event.old_status}' на '{event.new_status}'."
        await NotificationService(db).send_notification(event.author_id, msg)


async def handle_sla_breached(event: SLABreachedEvent):
    async with AsyncSessionLocal() as db:
        msg = f"ВНИМАНИЕ! Просрочен дедлайн SLA по заявке #{event.ticket_id} (дедлайн: {event.deadline_at})."
        await NotificationService(db).send_notification(recipient_id=0, message=msg)


event_bus.subscribe(TicketStatusChangedEvent, handle_status_changed)
event_bus.subscribe(SLABreachedEvent, handle_sla_breached)

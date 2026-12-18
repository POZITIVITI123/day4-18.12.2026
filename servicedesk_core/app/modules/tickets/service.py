from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.events import event_bus, TicketCreatedEvent, TicketStatusChangedEvent
from app.modules.users.service import UserService
from .repository import TicketRepository
from .schemas import TicketCreate, TicketRead, CommentCreate, CommentRead


class TicketService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = TicketRepository(db)

    async def create_ticket(self, data: TicketCreate, author_id: int) -> TicketRead:
        ticket = await self.repo.create(data.title, data.description, data.priority, author_id)
        await event_bus.publish(TicketCreatedEvent(
            ticket_id=ticket.id,
            author_id=ticket.author_id,
            priority=ticket.priority,
            created_at=ticket.created_at
        ))
        return TicketRead.model_validate(ticket)

    async def get_tickets(
        self, status: str | None = None, priority: str | None = None, skip: int = 0, limit: int = 20
    ) -> list[TicketRead]:
        tickets = await self.repo.list_tickets(status, priority, skip, limit)
        return [TicketRead.model_validate(t) for t in tickets]

    async def assign_agent(self, ticket_id: int, assignee_id: int) -> TicketRead:
        ticket = await self.repo.get_by_id(ticket_id)
        if not ticket:
            raise HTTPException(status_code=404, detail="Заявка не найдена")

        agent = await UserService(self.db).get_user_by_id(assignee_id)
        if not agent or agent.role not in ("agent", "admin"):
            raise HTTPException(status_code=400, detail="Указанный исполнитель не является агентом")

        ticket.assignee_id = assignee_id
        updated = await self.repo.update(ticket)
        return TicketRead.model_validate(updated)

    async def change_status(self, ticket_id: int, new_status: str) -> TicketRead:
        ticket = await self.repo.get_by_id(ticket_id)
        if not ticket:
            raise HTTPException(status_code=404, detail="Заявка не найдена")

        old_status = ticket.status
        ticket.status = new_status
        updated = await self.repo.update(ticket)

        await event_bus.publish(TicketStatusChangedEvent(
            ticket_id=updated.id,
            author_id=updated.author_id,
            assignee_id=updated.assignee_id,
            old_status=old_status,
            new_status=new_status
        ))
        return TicketRead.model_validate(updated)

    async def create_comment(self, ticket_id: int, author_id: int, data: CommentCreate) -> CommentRead:
        ticket = await self.repo.get_by_id(ticket_id)
        if not ticket:
            raise HTTPException(status_code=404, detail="Заявка не найдена")
        comment = await self.repo.add_comment(ticket_id, author_id, data.text)
        return CommentRead.model_validate(comment)

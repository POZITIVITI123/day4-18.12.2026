from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from .models import Ticket, TicketComment


class TicketRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, title: str, description: str, priority: str, author_id: int) -> Ticket:
        ticket = Ticket(title=title, description=description, priority=priority, author_id=author_id)
        self.db.add(ticket)
        await self.db.commit()
        await self.db.refresh(ticket)
        return ticket

    async def get_by_id(self, ticket_id: int) -> Ticket | None:
        return await self.db.get(Ticket, ticket_id)

    async def list_tickets(
        self, status: str | None, priority: str | None, skip: int, limit: int
    ) -> list[Ticket]:
        stmt = select(Ticket).order_by(Ticket.id.desc()).offset(skip).limit(limit)
        if status:
            stmt = stmt.where(Ticket.status == status)
        if priority:
            stmt = stmt.where(Ticket.priority == priority)
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def update(self, ticket: Ticket) -> Ticket:
        await self.db.commit()
        await self.db.refresh(ticket)
        return ticket

    async def add_comment(self, ticket_id: int, author_id: int, text: str) -> TicketComment:
        comment = TicketComment(ticket_id=ticket_id, author_id=author_id, text=text)
        self.db.add(comment)
        await self.db.commit()
        await self.db.refresh(comment)
        return comment

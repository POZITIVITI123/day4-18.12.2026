from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.modules.users.router import get_current_user, require_role
from app.modules.users.schemas import UserRead
from .schemas import (
    TicketCreate, TicketAssign, TicketStatusUpdate, TicketRead, CommentCreate, CommentRead
)
from .service import TicketService

router = APIRouter(prefix="/api/tickets", tags=["Tickets"])


@router.post("", response_model=TicketRead, status_code=201)
async def create_ticket(
    data: TicketCreate,
    current_user: UserRead = Depends(require_role("client")),
    db: AsyncSession = Depends(get_db)
):
    return await TicketService(db).create_ticket(data, current_user.id)


@router.get("", response_model=list[TicketRead])
async def list_tickets(
    status: str | None = None,
    priority: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: UserRead = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await TicketService(db).get_tickets(status, priority, skip, limit)


@router.patch("/{ticket_id}/assign", response_model=TicketRead)
async def assign_ticket(
    ticket_id: int,
    data: TicketAssign,
    current_user: UserRead = Depends(require_role("agent", "admin")),
    db: AsyncSession = Depends(get_db)
):
    return await TicketService(db).assign_agent(ticket_id, data.assignee_id)


@router.patch("/{ticket_id}/status", response_model=TicketRead)
async def update_ticket_status(
    ticket_id: int,
    data: TicketStatusUpdate,
    current_user: UserRead = Depends(require_role("agent", "admin")),
    db: AsyncSession = Depends(get_db)
):
    return await TicketService(db).change_status(ticket_id, data.status)


@router.post("/{ticket_id}/comments", response_model=CommentRead, status_code=201)
async def add_comment(
    ticket_id: int,
    data: CommentCreate,
    current_user: UserRead = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    return await TicketService(db).create_comment(ticket_id, current_user.id, data)

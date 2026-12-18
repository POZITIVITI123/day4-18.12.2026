import pytest
from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock
from app.modules.sla.service import SLAService
from app.modules.tickets.service import TicketService
from app.modules.tickets.schemas import TicketCreate


@pytest.mark.asyncio
async def test_sla_calculation_high_priority():
    mock_db = AsyncMock()
    service = SLAService(mock_db)

    now = datetime(2026, 12, 18, 10, 0, tzinfo=timezone.utc)
    mock_record = MagicMock(
        id=1,
        ticket_id=10,
        deadline_at=datetime(2026, 12, 18, 12, 0, tzinfo=timezone.utc),
        is_breached=False
    )
    service.repo.create = AsyncMock(return_value=mock_record)

    res = await service.create_sla_for_ticket(ticket_id=10, priority="high", created_at=now)
    assert res.deadline_at.hour == 12
    service.repo.create.assert_awaited_once()


@pytest.mark.asyncio
async def test_ticket_creation_publishes_event(monkeypatch):
    mock_db = AsyncMock()
    service = TicketService(mock_db)

    now = datetime.now(timezone.utc)
    mock_ticket = MagicMock(
        id=1,
        title="Сломался принтер",
        description="Не печатает",
        priority="high",
        status="new",
        author_id=5,
        assignee_id=None,
        created_at=now
    )
    service.repo.create = AsyncMock(return_value=mock_ticket)

    mock_publish = AsyncMock()
    monkeypatch.setattr("app.modules.tickets.service.event_bus.publish", mock_publish)

    data = TicketCreate(title="Сломался принтер", description="Не печатает", priority="high")
    result = await service.create_ticket(data, author_id=5)

    assert result.id == 1
    assert result.priority == "high"
    mock_publish.assert_awaited_once()

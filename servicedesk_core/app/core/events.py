from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Awaitable, Any


@dataclass
class TicketCreatedEvent:
    ticket_id: int
    author_id: int
    priority: str
    created_at: datetime


@dataclass
class TicketStatusChangedEvent:
    ticket_id: int
    author_id: int
    assignee_id: int | None
    old_status: str
    new_status: str


@dataclass
class SLABreachedEvent:
    ticket_id: int
    deadline_at: datetime


class EventBus:
    def __init__(self):
        self._subscribers: dict[type, list[Callable[[Any], Awaitable[None]]]] = {}

    def subscribe(self, event_type: type, handler: Callable[[Any], Awaitable[None]]):
        self._subscribers.setdefault(event_type, []).append(handler)

    async def publish(self, event: Any):
        handlers = self._subscribers.get(type(event), [])
        for handler in handlers:
            await handler(event)


event_bus = EventBus()

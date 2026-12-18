import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.database import engine, Base
from app.core.exceptions import http_exception_handler, validation_exception_handler

from app.modules.users import models as user_models, router as user_router
from app.modules.tickets import models as ticket_models, router as ticket_router
from app.modules.sla import models as sla_models, service as sla_service, router as sla_router
from app.modules.notifications import models as notif_models, service as notif_service, router as notif_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(
    title="ServiceDesk Core API",
    description="Модульная система управления заявками ИТ-поддержки",
    version="1.0.0",
    lifespan=lifespan
)

app.add_exception_handler(StarletteHTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)

app.include_router(user_router.router)
app.include_router(ticket_router.router)
app.include_router(sla_router.router)
app.include_router(notif_router.router)

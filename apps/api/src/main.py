from contextlib import asynccontextmanager
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .core import configure_logging, get_logger, init_db
from .core.config import settings
from .api.v1.routes import health, notices, documents, knowledge


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    configure_logging()
    logger = get_logger(__name__)
    logger.info("Starting Tax Notice Agent API", version=settings.app.version)
    
    await init_db()
    logger.info("Database initialized")
    
    yield
    
    logger.info("Shutting down Tax Notice Agent API")


app = FastAPI(
    title=settings.app.title,
    description=settings.app.description,
    version=settings.app.version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger = get_logger(__name__)
    logger.error("Unhandled exception", error=str(exc), path=request.url.path)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )


app.include_router(health.router, prefix="/api/v1", tags=["health"])
app.include_router(notices.router, prefix="/api/v1/notices", tags=["notices"])
app.include_router(documents.router, prefix="/api/v1/documents", tags=["documents"])
app.include_router(knowledge.router, prefix="/api/v1/knowledge", tags=["knowledge"])
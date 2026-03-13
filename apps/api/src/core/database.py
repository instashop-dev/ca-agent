from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy import create_engine

from .config import settings


class Base(DeclarativeBase):
    pass


engine = create_async_engine(
    settings.database.url,
    echo=settings.logging.level == "DEBUG",
    pool_pre_ping=True,
    pool_size=10,
    max_overflow=20,
)

engine_sync = create_engine(
    settings.database.url_sync,
    echo=settings.logging.level == "DEBUG",
    pool_pre_ping=True,
    pool_size=5,
)

async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

session_maker = sessionmaker(
    engine_sync,
    class_=AsyncSession,
    expire_on_commit=False,
)


async def get_db() -> AsyncSession:
    async with async_session_maker() as session:
        yield session


async def init_db() -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
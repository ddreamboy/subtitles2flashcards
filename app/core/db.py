import asyncio

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_scoped_session,
    async_sessionmaker,
    create_async_engine,
)

from app.config import settings

async_engine = create_async_engine(
    url=settings.database_url,
    echo=False,
    pool_size=10,
    max_overflow=40,
    pool_pre_ping=True,
)

async_session_factory = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

AsyncScopedSession = async_scoped_session(
    session_factory=async_session_factory,
    scopefunc=lambda: id(asyncio.current_task()),
)

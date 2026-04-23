from typing import AsyncGenerator

from loguru import logger
from sqlalchemy.ext.asyncio import (
    AsyncSession,
)

from app.core.db import AsyncScopedSession


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncScopedSession() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"Database session error: {e}")
            await session.rollback()
            raise
        finally:
            await session.close()

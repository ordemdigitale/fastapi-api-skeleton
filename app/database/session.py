"""
app/database/session.py
-----------------------
Database session management module.
"""
import logging
from collections.abc import AsyncGenerator
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession

from app.core.config import settings

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create an asynchronous engine for the database connection
try:
    async_engine = create_async_engine(
        settings.ASYNC_DATABASE_URL,
        echo=settings.DEBUG, # Log SQL statements if DEBUG is True
        future=True,
        pool_pre_ping=True, # Enable pool pre-ping to check connections before using them
        pool_size=10, # Set the connection pool size
        max_overflow=40, # Set the maximum number of connections that can be created beyond the pool size
    )
except Exception as e:
    logger.error(f"[ERROR]: Failed to create database engine: {e}")
    raise

# Create an asynchronous session maker
try:
    async_session = async_sessionmaker(
        bind=async_engine,
        expire_on_commit=False, # Prevent automatic expiration of objects after commit
        class_=AsyncSession, # Use AsyncSession for asynch operations
        autoflush=False
    )
except Exception as e:
    logger.error(f"[ERROR]: Failed to create async sessionmaker: {e}")
    raise

# Dependency function to get an asynchronous database session
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Dependency function to provide an asynchronous database session.

    Yields:
        AsyncSession: An asynchronous database session.
    """
    async with async_session() as session:
        try:
            yield session
        except Exception as e:
            if isinstance(e, SQLAlchemyError):
                logger.error(f"[ERROR]: Database session error: {e}")
            await session.rollback()  # Rollback the transaction on error
            raise
        # No explicit session.close() here - `async with async_session()`
        # already closes the session on exit (success or error).
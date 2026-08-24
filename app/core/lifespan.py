"""
app/core.lifespan.py
--------------------
Application startup and shutdown logic.

Tables are created via SQLModel.metadata.create_all on every startup.
This is safe because create_all is a no-op for tables that already exist.

IMPORTANT: All model modules must be imported before create_all runs
so their tables are registered with SQLModel.metadata. Add new models
to the imports block below as you create them.
"""
import logging
from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator
from fastapi import FastAPI
from sqlmodel import SQLModel

from app.database.session import async_engine
from app.database.test_connection import test_database_connection

# ── Model imports — required for SQLModel.metadata.create_all ─────────────
# app/models/__init__.py re-exports every model, so importing the package
# is enough to register all tables with SQLModel.metadata.
import app.models

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@asynccontextmanager
async def app_lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    # Startup
    await _startup()
    yield  # The application serves requests while frozen here
    # Shutdown
    await _shutdown()

async def _startup() -> None:
    """Runs once before the app begins accepting requests."""
    logger.info("[STARTUP] Starting FastAPI application...")
    
    # Test database connection before attempting table creation.
    """ logger.info("[DB] Testing database connection...")
    connected = await test_database_connection()
    if not connected:
        logger.error("[ERROR] Database connection failed!")
        raise RuntimeError("Failed to connect to database") """
    
    # Create all tables that are not yet in the database.
    # create_all will not overwrite existing tables.
    # safe to run on every startup without wiping data.
    try:
        logger.info("[DB] Creating database tables...")
        async with async_engine.begin() as conn:
            await conn.run_sync(SQLModel.metadata.create_all)
        logger.info("[OK] Database tables created successfully!")
    except Exception as e:
        logger.error(f"[ERROR] Failed to create tables: {e}")
        raise

    # Create default superuser
    #try:
        #logger.info("👤 Initializing default superuser...")
        #async for db in get_db():
            #await create_default_superuser(db)
            #break
    #except Exception as e:
        #logger.error(f"❌ Failed to initialize default superuser: {e}")
        # Don't raise - app can still run without default user

    logger.info("[OK] Startup complete!")

async def _shutdown() -> None:
    """Runs once when the app is stopping."""
    logger.info("[SHUTDOWN] Shutting down FastAPI application...")
    
    # Dispose of database connections
    logger.info("[DB] Disposing database engine...")
    await async_engine.dispose()
    
    logger.info("[OK] Shutdown complete!")
import asyncpg
from typing import Optional
from utils_module.config import settings
from utils_module.logger import logger
from utils_module.errors import DatabaseConnectionError

class Database:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None

    async def connect(self):
        """Initializes the connection pool"""
        try:
            logger.info("Connecting to PostgreSQL...")
            # Using asyncpg connection pool
            self.pool = await asyncpg.create_pool(
                dsn=settings.db_url.replace("postgresql+asyncpg", "postgresql"),
                min_size=1,
                max_size=10,
                command_timeout=60,
            )
            logger.info("Connected to PostgreSQL successfully.")
        except Exception as e:
            logger.error(f"Failed to connect to PostgreSQL: {str(e)}")
            raise DatabaseConnectionError(f"Connection failed: {str(e)}")

    async def disconnect(self):
        """Closes the connection pool"""
        if self.pool:
            logger.info("Closing PostgreSQL connection pool...")
            await self.pool.close()
            logger.info("PostgreSQL connection pool closed.")

db = Database()

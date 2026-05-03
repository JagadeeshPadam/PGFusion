import asyncpg
import asyncio
from typing import Any, Callable, TypeVar, Coroutine
from db_module.connection import db
from utils_module.logger import logger
from utils_module.errors import DatabaseConnectionError

T = TypeVar('T')

class BaseRepository:
    """
    Base Repository handling common database operations,
    including transaction management and retry logic.
    """
    def __init__(self):
        self.max_retries = 3
        self.retry_delay = 1.0 # seconds

    async def _execute_with_retry(
        self, operation: Callable[..., Coroutine[Any, Any, T]], *args, **kwargs
    ) -> T:
        """Executes a database operation with exponential backoff retry logic."""
        attempt = 0
        while attempt < self.max_retries:
            try:
                return await operation(*args, **kwargs)
            except (asyncpg.exceptions.ConnectionDoesNotExistError, 
                    asyncpg.exceptions.CannotConnectNowError) as e:
                attempt += 1
                logger.warning(f"DB connection issue, retrying {attempt}/{self.max_retries} in {self.retry_delay}s... Error: {e}")
                if attempt >= self.max_retries:
                    logger.error("Max retries reached. Database operation failed.")
                    raise DatabaseConnectionError("Max retries exceeded")
                await asyncio.sleep(self.retry_delay * attempt)
            except Exception as e:
                # Other exceptions (like syntax errors, unique violations) shouldn't be retried
                logger.error(f"Database operation failed: {e}")
                raise

    async def fetch(self, query: str, *args) -> list[asyncpg.Record]:
        """Fetch multiple rows."""
        if not db.pool:
            raise DatabaseConnectionError("Database pool not initialized")
        return await self._execute_with_retry(db.pool.fetch, query, *args)

    async def fetchrow(self, query: str, *args) -> asyncpg.Record | None:
        """Fetch a single row."""
        if not db.pool:
            raise DatabaseConnectionError("Database pool not initialized")
        return await self._execute_with_retry(db.pool.fetchrow, query, *args)

    async def execute(self, query: str, *args) -> str:
        """Execute a query without returning rows (e.g., INSERT, UPDATE, DELETE)."""
        if not db.pool:
            raise DatabaseConnectionError("Database pool not initialized")
        return await self._execute_with_retry(db.pool.execute, query, *args)

    async def execute_in_transaction(self, query: str, *args) -> str:
        """Execute a query inside a dedicated transaction block."""
        if not db.pool:
            raise DatabaseConnectionError("Database pool not initialized")
        
        async def _transaction_op():
            async with db.pool.acquire() as connection:
                async with connection.transaction():
                    return await connection.execute(query, *args)
        
        return await self._execute_with_retry(_transaction_op)

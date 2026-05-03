import json
from datetime import datetime, timedelta, timezone
from db_module.repository import BaseRepository

class Cache(BaseRepository):
    """
    Handles key-value storage with TTL, replacing Redis.
    """

    async def set(self, key: str, value: dict, ttl: int = None) -> None:
        """
        Set a key-value pair in the cache. 
        ttl is in seconds.
        """
        value_json = json.dumps(value)
        
        if ttl:
            expires_at = datetime.now(timezone.utc) + timedelta(seconds=ttl)
            query = """
                INSERT INTO cache (key, value, expires_at)
                VALUES ($1, $2, $3)
                ON CONFLICT (key) DO UPDATE 
                SET value = EXCLUDED.value, expires_at = EXCLUDED.expires_at;
            """
            await self.execute(query, key, value_json, expires_at)
        else:
            query = """
                INSERT INTO cache (key, value)
                VALUES ($1, $2)
                ON CONFLICT (key) DO UPDATE 
                SET value = EXCLUDED.value, expires_at = NULL;
            """
            await self.execute(query, key, value_json)

    async def get(self, key: str) -> dict | None:
        """
        Get a value from the cache. 
        Only returns if not expired.
        """
        query = """
            SELECT value 
            FROM cache 
            WHERE key = $1 AND (expires_at IS NULL OR expires_at > NOW());
        """
        result = await self.fetchrow(query, key)
        return json.loads(result['value']) if result else None

    async def delete(self, key: str) -> None:
        """Delete a key from the cache."""
        query = "DELETE FROM cache WHERE key = $1;"
        await self.execute(query, key)

    async def cleanup_expired(self) -> int:
        """
        Cleanup background task method. 
        Deletes all expired keys.
        """
        query = "DELETE FROM cache WHERE expires_at <= NOW() RETURNING key;"
        results = await self.fetch(query)
        return len(results)

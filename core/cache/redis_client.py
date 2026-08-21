"""Alpha Trading 305 - Cache and In-Memory Fallback Client."""

import json
from typing import Any, Optional
from core.config.settings import get_settings


class CacheClient:
    """Unified cache interface with fallback in-memory store."""

    def __init__(self):
        self._memory_store: dict[str, str] = {}
        self._redis = None
        self._redis_available = False

    async def connect(self) -> None:
        """Attempt Redis connection, fallback gracefully to in-memory dictionary."""
        settings = get_settings()
        try:
            import redis.asyncio as aioredis
            self._redis = aioredis.from_url(
                settings.REDIS_URL,
                decode_responses=True,
                socket_connect_timeout=1.0,
            )
            await self._redis.ping()
            self._redis_available = True
        except Exception:
            self._redis_available = False

    async def get(self, key: str) -> Optional[str]:
        """Get string value by key."""
        if self._redis_available and self._redis:
            try:
                return await self._redis.get(key)
            except Exception:
                pass
        return self._memory_store.get(key)

    async def set(self, key: str, value: str, expire: Optional[int] = None) -> None:
        """Set key-value pair with optional TTL in seconds."""
        if self._redis_available and self._redis:
            try:
                await self._redis.set(key, value, ex=expire)
                return
            except Exception:
                pass
        self._memory_store[key] = value

    async def get_json(self, key: str) -> Optional[Any]:
        """Get and deserialize JSON value."""
        val = await self.get(key)
        if val:
            try:
                return json.loads(val)
            except Exception:
                return None
        return None

    async def set_json(self, key: str, value: Any, expire: Optional[int] = None) -> None:
        """Serialize and set JSON value."""
        await self.set(key, json.dumps(value), expire=expire)

    async def delete(self, key: str) -> None:
        """Delete key."""
        if self._redis_available and self._redis:
            try:
                await self._redis.delete(key)
            except Exception:
                pass
        self._memory_store.pop(key, None)

    @property
    def is_redis_online(self) -> bool:
        """Return True if connected to active Redis server."""
        return self._redis_available


_cache_instance: Optional[CacheClient] = None


def get_cache() -> CacheClient:
    """Singleton accessor for CacheClient."""
    global _cache_instance
    if _cache_instance is None:
        _cache_instance = CacheClient()
    return _cache_instance

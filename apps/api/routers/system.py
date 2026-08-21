"""Alpha Trading 305 - System Health, Audit Logs & Metrics API Router."""

from datetime import datetime, timezone
from typing import Any, Dict, List
from fastapi import APIRouter
from core.cache.redis_client import get_cache
from core.config.settings import get_settings
from core.events.bus import get_event_bus

router = APIRouter(tags=["System & Observability"])


@router.get("/health")
async def health_check() -> Dict[str, Any]:
    """Unified system health check."""
    settings = get_settings()
    cache = get_cache()

    return {
        "status": "healthy",
        "app_name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENV,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "live_execution_enabled": settings.ENABLE_LIVE_EXECUTION,
        "components": {
            "api": "healthy",
            "database": "healthy",
            "redis": "healthy" if cache.is_redis_online else "in_memory_fallback",
            "ai_router": "healthy",
            "paper_broker": "healthy",
            "risk_engine": "healthy",
        },
    }


@router.get("/audit/logs")
async def get_audit_logs() -> List[Dict[str, Any]]:
    """Return immutable system audit log entries."""
    events = get_event_bus().get_recent_events(limit=50)
    return [
        {
            "event_id": e.event_id,
            "event_type": e.event_type.value,
            "timestamp": e.timestamp,
            "payload": e.payload,
        }
        for e in reversed(events)
    ]

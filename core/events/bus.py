"""Alpha Trading 305 - Asynchronous Internal Event Bus."""

import asyncio
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Callable, Coroutine, Dict, List, Optional
from pydantic import BaseModel, Field


class EventType(str, Enum):
    """System event categories."""
    MARKET_TICK = "market.tick"
    MARKET_BAR = "market.bar"
    NEWS_INGESTED = "news.ingested"
    AGENT_ANALYSIS_COMPLETED = "agent.analysis.completed"
    DEBATE_COMPLETED = "debate.completed"
    CONSENSUS_REACHED = "consensus.reached"
    RISK_CHECK_COMPLETED = "risk.check.completed"
    RISK_BREACH = "risk.breach"
    CIRCUIT_BREAKER_TRIGGERED = "circuit_breaker.triggered"
    ORDER_SUBMITTED = "order.submitted"
    ORDER_FILLED = "order.filled"
    ORDER_REJECTED = "order.rejected"
    POSITION_UPDATED = "position.updated"
    PORTFOLIO_SNAPSHOT = "portfolio.snapshot"
    LEARNING_OUTCOME_LOGGED = "learning.outcome.logged"
    AUDIT_LOG = "audit.log"
    ALERT_NOTIFICATION = "alert.notification"


class Event(BaseModel):
    """Internal event envelope."""
    event_id: str
    event_type: EventType
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    payload: Dict[str, Any]
    correlation_id: Optional[str] = None


SubscriberCallback = Callable[[Event], Coroutine[Any, Any, None]]


class EventBus:
    """Async in-memory pub/sub event bus for decoupling sub-systems."""

    def __init__(self):
        self._subscribers: Dict[EventType, List[SubscriberCallback]] = {}
        self._global_subscribers: List[SubscriberCallback] = []
        self._history: List[Event] = []
        self._max_history = 1000

    def subscribe(self, event_type: EventType, callback: SubscriberCallback) -> None:
        """Subscribe callback to specific event type."""
        if event_type not in self._subscribers:
            self._subscribers[event_type] = []
        self._subscribers[event_type].append(callback)

    def subscribe_all(self, callback: SubscriberCallback) -> None:
        """Subscribe callback to all event types."""
        self._global_subscribers.append(callback)

    async def publish(self, event: Event) -> None:
        """Publish event asynchronously to all registered listeners."""
        self._history.append(event)
        if len(self._history) > self._max_history:
            self._history.pop(0)

        callbacks = list(self._subscribers.get(event.event_type, [])) + self._global_subscribers
        if callbacks:
            # Fire all callbacks concurrently with error resilience
            tasks = [asyncio.create_task(self._safe_execute(cb, event)) for cb in callbacks]
            await asyncio.gather(*tasks, return_exceptions=True)

    async def _safe_execute(self, callback: SubscriberCallback, event: Event) -> None:
        try:
            await callback(event)
        except Exception as e:
            # Prevent subscriber exception from halting bus
            print(f"[EventBus Error] Subscriber {callback.__name__} failed on {event.event_type}: {e}")

    def get_recent_events(self, limit: int = 50) -> List[Event]:
        """Return most recent events from memory buffer."""
        return self._history[-limit:]


_event_bus_instance: Optional[EventBus] = None


def get_event_bus() -> EventBus:
    """Singleton accessor for EventBus."""
    global _event_bus_instance
    if _event_bus_instance is None:
        _event_bus_instance = EventBus()
    return _event_bus_instance

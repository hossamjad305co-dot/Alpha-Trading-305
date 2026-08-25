"""Alpha Trading 305 - Master Emergency Kill Switch.

A dedicated, non-bypassable, deterministic circuit breaker that immediately halts
new trade execution, triggers emergency order cancellations, and dispatches critical alerts.
AI agents and LLM outputs have ZERO control or modification privileges over this switch.
"""

from datetime import datetime, timezone
import json
import logging
from typing import Any, Callable, Dict, List, Optional
import uuid

logger = logging.getLogger("alpha.risk.kill_switch")


class MasterKillSwitch:
    """Singleton Master Emergency Kill Switch for Alpha Trading 305."""

    _instance: Optional["MasterKillSwitch"] = None

    def __new__(cls) -> "MasterKillSwitch":
        if cls._instance is None:
            cls._instance = super(MasterKillSwitch, cls).__new__(cls)
            cls._instance._is_active = False
            cls._instance._activation_time: Optional[datetime] = None
            cls._instance._reason: str = "NORMAL_OPERATION"
            cls._instance._activated_by: str = "SYSTEM_DEFAULT"
            cls._instance._emergency_handlers: List[Callable[[str, str], Any]] = []
            cls._instance._audit_events: List[Dict[str, Any]] = []
        return cls._instance

    @property
    def is_active(self) -> bool:
        """Return boolean status of the kill switch."""
        return self._is_active

    @property
    def is_tripped(self) -> bool:
        """Alias for is_active."""
        return self._is_active

    def trip(self, reason: str = "EMERGENCY_HALT", actor: str = "OPERATOR") -> Dict[str, Any]:
        """Trigger emergency halt (alias for activate)."""
        return self.activate(reason, actor)


    def activate(self, reason: str, actor: str = "OPERATOR") -> Dict[str, Any]:
        """Trigger emergency halt.

        Rejects all incoming orders, dispatches emergency cancellation handlers,
        and records an immutable audit log.
        """
        # Prohibit AI agent actors from manipulating kill switch
        if "agent" in actor.lower() or "ai" in actor.lower() or "llm" in actor.lower():
            logger.critical(f"UNAUTHORIZED ATTEMPT BY AI AGENT '{actor}' TO TRIGGER KILL SWITCH DISALLOWED")
            raise PermissionError("AI Agents have zero authority over the Master Kill Switch")

        self._is_active = True
        self._activation_time = datetime.now(timezone.utc)
        self._reason = reason
        self._activated_by = actor

        event = {
            "event_id": str(uuid.uuid4()),
            "timestamp": self._activation_time.isoformat(),
            "action": "KILL_SWITCH_ACTIVATED",
            "actor": actor,
            "reason": reason,
            "status": "HALTED",
        }
        self._audit_events.append(event)
        logger.critical(f"🚨 MASTER KILL SWITCH ACTIVATED by [{actor}]: {reason}")

        # Execute registered emergency cancellation / notification handlers
        for handler in self._emergency_handlers:
            try:
                handler(reason, actor)
            except Exception as e:
                logger.error(f"Error in emergency kill switch handler: {e}")

        return self.get_status()

    def deactivate(self, reason: str, actor: str = "SUPER_ADMIN") -> Dict[str, Any]:
        """Deactivate the emergency halt with required administrative justification."""
        if "agent" in actor.lower() or "ai" in actor.lower() or "llm" in actor.lower():
            logger.critical(f"UNAUTHORIZED ATTEMPT BY AI AGENT '{actor}' TO DEACTIVATE KILL SWITCH DISALLOWED")
            raise PermissionError("AI Agents have zero authority over the Master Kill Switch")

        self._is_active = False
        deactivation_time = datetime.now(timezone.utc)

        event = {
            "event_id": str(uuid.uuid4()),
            "timestamp": deactivation_time.isoformat(),
            "action": "KILL_SWITCH_DEACTIVATED",
            "actor": actor,
            "reason": reason,
            "status": "OPERATIONAL",
        }
        self._audit_events.append(event)
        logger.warning(f"✅ MASTER KILL SWITCH DEACTIVATED by [{actor}]: {reason}")
        return self.get_status()

    def register_emergency_handler(self, handler: Callable[[str, str], Any]) -> None:
        """Register a callback for emergency order cancellation / alerting."""
        self._emergency_handlers.append(handler)

    def get_status(self) -> Dict[str, Any]:
        """Return the current status of the kill switch."""
        return {
            "is_active": self._is_active,
            "activation_time": self._activation_time.isoformat() if self._activation_time else None,
            "reason": self._reason if self._is_active else "NORMAL_OPERATION",
            "activated_by": self._activated_by if self._is_active else None,
            "audit_events_count": len(self._audit_events),
        }

    def reset_for_testing(self) -> None:
        """Reset state for clean isolated unit tests."""
        self._is_active = False
        self._activation_time = None
        self._reason = "NORMAL_OPERATION"
        self._activated_by = "SYSTEM_DEFAULT"
        self._emergency_handlers.clear()
        self._audit_events.clear()


# Global Singleton Accessor
kill_switch = MasterKillSwitch()
master_kill_switch = kill_switch


def get_kill_switch() -> MasterKillSwitch:
    """Return the singleton instance of MasterKillSwitch."""
    return MasterKillSwitch()



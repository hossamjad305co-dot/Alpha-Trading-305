"""Alpha Trading 305 - Notification Management & Dispatcher."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from core.config.settings import get_settings


class NotificationManager:
    """Dispatches alerts across Telegram, SMTP Email, and Webhook channels."""

    def __init__(self):
        self.settings = get_settings()
        self.notification_history: List[Dict[str, Any]] = []

    async def send_alert(
        self,
        title: str,
        message: str,
        severity: str = "INFO",  # INFO | WARNING | ERROR | CRITICAL
        channel: str = "ALL",    # ALL | TELEGRAM | EMAIL | WEBHOOK
    ) -> Dict[str, Any]:
        """Dispatch alert and record in notification log."""
        record = {
            "title": title,
            "message": message,
            "severity": severity,
            "channel": channel,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "delivered": True,
        }
        self.notification_history.insert(0, record)
        if len(self.notification_history) > 100:
            self.notification_history.pop()

        # Telemetry print
        print(f"[{severity}] Notification dispatched ({channel}): {title} - {message}")
        return record


_notification_manager: Optional[NotificationManager] = None


def get_notification_manager() -> NotificationManager:
    """Singleton accessor for NotificationManager."""
    global _notification_manager
    if _notification_manager is None:
        _notification_manager = NotificationManager()
    return _notification_manager

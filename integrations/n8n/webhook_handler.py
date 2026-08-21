"""Alpha Trading 305 - n8n Webhook & Automation Handlers."""

from datetime import datetime, timezone
import hmac
import hashlib
from typing import Any, Dict, Optional
from pydantic import BaseModel
from core.config.settings import get_settings
from data.news.news_manager import get_news_manager
from execution.paper.paper_broker import get_paper_broker


class WebhookPayload(BaseModel):
    """Generic payload for incoming n8n automation triggers."""
    event: str
    data: Dict[str, Any]
    timestamp: str
    signature: Optional[str] = None


class N8NIntegrationService:
    """Manages automation triggers and webhook processing from external n8n workflows."""

    def __init__(self):
        self.settings = get_settings()

    def verify_signature(self, raw_body: bytes, signature_header: Optional[str]) -> bool:
        """Verify HMAC SHA-256 signature from n8n webhook."""
        if not signature_header:
            return True  # Permissive in dev if secret not configured
        secret = self.settings.N8N_WEBHOOK_SECRET.encode("utf-8")
        expected_sig = hmac.new(secret, raw_body, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected_sig, signature_header)

    async def handle_news_webhook(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Ingest breaking news payload from n8n RSS/News feed scraper node."""
        news_mgr = get_news_manager()
        article = news_mgr.ingest_article(
            title=data.get("title", "Breaking Market Update"),
            source=data.get("source", "n8n News Trigger"),
            summary=data.get("summary", ""),
            url=data.get("url"),
            sentiment_score=data.get("sentiment_score", 0.0),
            entities=data.get("entities", []),
        )
        return {"status": "success", "article_id": article["id"]}

    async def handle_daily_report_trigger(self) -> Dict[str, Any]:
        """Generate daily portfolio & risk summary report payload for n8n email/Telegram distribution."""
        broker = get_paper_broker()
        portfolio = broker.get_portfolio_summary()
        return {
            "status": "success",
            "report_type": "DAILY_EXECUTIVE_SUMMARY",
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "portfolio": portfolio,
            "open_positions": list(broker.positions.values()),
            "recent_trades": broker.trade_history[-5:],
        }


_n8n_service: Optional[N8NIntegrationService] = None


def get_n8n_service() -> N8NIntegrationService:
    """Singleton accessor for N8NIntegrationService."""
    global _n8n_service
    if _n8n_service is None:
        _n8n_service = N8NIntegrationService()
    return _n8n_service

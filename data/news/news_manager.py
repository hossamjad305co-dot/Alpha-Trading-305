"""Alpha Trading 305 - News Ingestion, NLP Sentiment & Deduplication."""

from datetime import datetime, timezone
import hashlib
from typing import Any, Dict, List, Optional


class NewsManager:
    """Manages news headline ingestion, deduplication, and catalyst impact tagging."""

    def __init__(self):
        self._articles: List[Dict[str, Any]] = [
            {
                "id": "news-1",
                "fingerprint": "hash-fed-rates-aug2026",
                "title": "Federal Reserve Signals Data-Dependent Neutral Rate Horizon as Core Inflation Moderates",
                "source": "Bloomberg Markets",
                "url": "https://bloomberg.com/news/fed-rates-2026",
                "published_at": "2026-08-21T18:30:00Z",
                "summary": "FOMC officials signaled confidence in price stability, opening path for stable liquidity conditions.",
                "sentiment_score": 0.65,
                "entities": ["FED", "USD", "SPY", "QQQ"],
                "reliability_score": 0.95,
            },
            {
                "id": "news-2",
                "fingerprint": "hash-nvda-datacenter-aug2026",
                "title": "NVIDIA Unveils Next-Generation AI Accelerator Architecture with 40% Energy Efficiency Gain",
                "source": "Reuters Technology",
                "url": "https://reuters.com/tech/nvidia-ai-chip-2026",
                "published_at": "2026-08-21T17:15:00Z",
                "summary": "Enterprise cloud providers expand multi-year Capex commitments for new AI cluster deployments.",
                "sentiment_score": 0.88,
                "entities": ["NVDA", "MSFT", "AAPL"],
                "reliability_score": 0.92,
            },
            {
                "id": "news-3",
                "fingerprint": "hash-btc-etf-flows-aug2026",
                "title": "Global Institutional ETF Net Inflows Exceed $1.2B in Weekly Allocations",
                "source": "CoinDesk Institutional",
                "url": "https://coindesk.com/institutional/etf-flows",
                "published_at": "2026-08-21T16:00:00Z",
                "summary": "Sovereign wealth funds and pension managers increase digital asset spot exposure limits.",
                "sentiment_score": 0.72,
                "entities": ["BTC/USDT", "ETH/USDT"],
                "reliability_score": 0.88,
            },
            {
                "id": "news-4",
                "fingerprint": "hash-aapl-services-aug2026",
                "title": "Apple Services Revenue Accelerates with High-Margin Cloud and Payment Subscriptions",
                "source": "Wall Street Journal",
                "url": "https://wsj.com/tech/apple-services-2026",
                "published_at": "2026-08-21T14:45:00Z",
                "summary": "Recurring services revenue grew 14% YoY, bolstering quarterly gross margin guidance.",
                "sentiment_score": 0.78,
                "entities": ["AAPL"],
                "reliability_score": 0.94,
            },
        ]

    def get_recent_news(self, symbol: Optional[str] = None, limit: int = 20) -> List[Dict[str, Any]]:
        """Return recent ingested news articles, optionally filtered by symbol entity."""
        if not symbol:
            return self._articles[:limit]

        filtered = [
            a for a in self._articles
            if symbol.upper() in [e.upper() for e in a.get("entities", [])] or symbol.upper() in a.get("title", "").upper()
        ]
        return filtered[:limit] if filtered else self._articles[:5]

    def ingest_article(
        self,
        title: str,
        source: str,
        summary: str,
        url: Optional[str] = None,
        sentiment_score: float = 0.0,
        entities: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Ingest new article with SHA-256 deduplication."""
        content_hash = hashlib.sha256(f"{title}-{source}".encode("utf-8")).hexdigest()

        # Deduplication check
        existing = next((a for a in self._articles if a.get("fingerprint") == content_hash), None)
        if existing:
            return existing

        article = {
            "id": f"news-{len(self._articles) + 1}",
            "fingerprint": content_hash,
            "title": title,
            "source": source,
            "url": url,
            "published_at": datetime.now(timezone.utc).isoformat(),
            "summary": summary,
            "sentiment_score": sentiment_score,
            "entities": entities or [],
            "reliability_score": 0.90,
        }
        self._articles.insert(0, article)
        return article


_news_manager_instance: Optional[NewsManager] = None


def get_news_manager() -> NewsManager:
    """Singleton accessor for NewsManager."""
    global _news_manager_instance
    if _news_manager_instance is None:
        _news_manager_instance = NewsManager()
    return _news_manager_instance

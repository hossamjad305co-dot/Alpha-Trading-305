"""Alpha Trading 305 - Deterministic Mock AI Provider."""

import json
import time
from typing import Any, Dict, Optional
from ai.providers.base import BaseAIProvider, ProviderResponse


class MockAIProvider(BaseAIProvider):
    """Deterministic Mock AI provider allowing full system operation without external API keys."""

    def __init__(self, provider_name: str = "mock-engine", model_name: str = "mock-alpha-v1"):
        self.provider_name = provider_name
        self.model_name = model_name

    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 2000,
    ) -> ProviderResponse:
        start_time = time.time()
        content = f"[MOCK ANALYSIS for '{prompt[:40]}...'] Key market signals indicate neutral-to-bullish momentum with robust volume support."
        latency = (time.time() - start_time) * 1000.0
        return ProviderResponse(
            provider=self.provider_name,
            model=self.model_name,
            content=content,
            prompt_tokens=len(prompt) // 4,
            completion_tokens=len(content) // 4,
            latency_ms=latency,
            is_mock=True,
        )

    async def complete_structured(
        self,
        prompt: str,
        schema: Dict[str, Any],
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
    ) -> ProviderResponse:
        start_time = time.time()

        # Extract symbol from prompt if present
        symbol = "AAPL"
        for candidate in ["AAPL", "NVDA", "MSFT", "TSLA", "BTC/USDT", "ETH/USDT", "EUR/USD", "SPY", "QQQ"]:
            if candidate in prompt:
                symbol = candidate
                break

        agent_name = "Analyst"
        if system_prompt:
            for candidate_agent in [
                "Macro Analyst", "Fundamental Analyst", "Technical Analyst",
                "News Analyst", "Sentiment Analyst", "Quant Analyst", "Risk Analyst",
                "Research Manager", "Trader Decision Agent", "Portfolio Manager"
            ]:
                if candidate_agent in system_prompt:
                    agent_name = candidate_agent
                    break

        structured_data = {
            "agent": agent_name,
            "asset": symbol,
            "timestamp": "2026-08-21T20:00:00Z",
            "thesis": f"Systematic quantitative assessment of {symbol} reveals constructive momentum and healthy risk-adjusted metrics.",
            "bull_case": f"Rising moving average alignment (SMA20 > SMA50) and expanding volume profiles support upward continuation in {symbol}.",
            "bear_case": f"Potential macroeconomic tightening or localized resistance levels may trigger short-term consolidation in {symbol}.",
            "evidence": [
                f"20-day Realized Volatility for {symbol} is in the 38th percentile",
                "MACD histogram demonstrates positive upward divergence",
                "Order book imbalance shows 1.25x buy-side depth",
                "Earnings yield spread remains above historical 5-year average",
            ],
            "score": 76.5,
            "confidence": 0.84,
            "risk_flags": [
                "Elevated broader market beta",
                "Approaching 52-week resistance threshold",
            ],
            "invalidation_conditions": [
                f"Close below 20-day Exponential Moving Average for {symbol}",
                "Aggregate market regime shift to RISK_OFF with VIX > 25.0",
            ],
        }

        latency = (time.time() - start_time) * 1000.0
        return ProviderResponse(
            provider=self.provider_name,
            model=self.model_name,
            content=json.dumps(structured_data),
            structured_json=structured_data,
            prompt_tokens=150,
            completion_tokens=220,
            latency_ms=latency,
            is_mock=True,
        )

    async def health_check(self) -> Dict[str, Any]:
        return {
            "status": "healthy",
            "provider": self.provider_name,
            "model": self.model_name,
            "mode": "mock",
            "latency_ms": 1.5,
        }

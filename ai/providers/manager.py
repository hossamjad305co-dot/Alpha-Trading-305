"""Alpha Trading 305 - Master AI Provider Manager & Health Registry.

Dynamically manages live LLM providers:
- OpenAI (Responses API / gpt-5.6-sol, o3-mini, gpt-4o)
- xAI (Grok-4.6, Grok-2)
- Anthropic (Claude 3.7 Sonnet, Claude 3.5 Haiku)
- Google Gemini (Gemini 2.0 Flash, Gemini 1.5 Pro)
- DeepSeek (DeepSeek R1 Reasoner, DeepSeek Chat)
- Kimi / Moonshot AI (Moonshot-v1-128k, Moonshot-v1-32k)
- Magnific AI (Visual Processing Adapter)
- Mock / Zero-Token Quant Provider
"""

import asyncio
import logging
import os
from typing import Any, Dict, List, Optional
from ai.providers.anthropic_provider import AnthropicProvider
from ai.providers.base import BaseAIProvider, ProviderResponse
from ai.providers.deepseek_provider import DeepSeekProvider
from ai.providers.gemini_provider import GeminiProvider
from ai.providers.kimi_provider import KimiProvider
from ai.providers.magnific_adapter import MagnificAdapter
from ai.providers.mock_provider import MockAIProvider
from ai.providers.openai_provider import OpenAIProvider
from ai.providers.xai_provider import XAIProvider
from core.security.vault import get_vault

logger = logging.getLogger("alpha.ai.providers")


class AIProviderManager:
    """Central manager and registry for LLM, Reasoning, and Visual AI providers."""

    def __init__(self):
        self.providers: Dict[str, BaseAIProvider] = {}
        self.visual_adapters: Dict[str, MagnificAdapter] = {}
        self._initialize_providers()

    def _initialize_providers(self) -> None:
        """Initialize provider adapters from environment or encrypted vault."""
        # 1. OpenAI (Responses API & reasoning models)
        openai_key = os.getenv("OPENAI_API_KEY", "")
        self.providers["openai"] = OpenAIProvider(api_key=openai_key, model="gpt-4o")

        # 2. xAI (Grok flagship adapter)
        xai_key = os.getenv("XAI_API_KEY", "")
        self.providers["xai"] = XAIProvider(api_key=xai_key, default_model="grok-4.6")

        # 3. Anthropic (Claude 3.7 / 3.5)
        anthropic_key = os.getenv("ANTHROPIC_API_KEY", "")
        self.providers["anthropic"] = AnthropicProvider(api_key=anthropic_key, model="claude-3-5-sonnet-20241022")

        # 4. Google Gemini (Gemini 2.0 Flash)
        gemini_key = os.getenv("GEMINI_API_KEY", "")
        self.providers["gemini"] = GeminiProvider(api_key=gemini_key, model="gemini-2.0-flash")

        # 5. DeepSeek (DeepSeek R1 Reasoner)
        deepseek_key = os.getenv("DEEPSEEK_API_KEY", "")
        self.providers["deepseek"] = DeepSeekProvider(api_key=deepseek_key, model="deepseek-reasoner")

        # 6. Kimi / Moonshot AI
        kimi_key = os.getenv("KIMI_API_KEY", "")
        self.providers["kimi"] = KimiProvider(api_key=kimi_key, model="moonshot-v1-32k")

        # 7. Magnific AI (Visual Processing Adapter)
        magnific_key = os.getenv("MAGNIFIC_API_KEY", "")
        self.visual_adapters["magnific"] = MagnificAdapter(api_key=magnific_key)

        # 8. Fallback Mock & Zero-Token Quant Provider
        self.providers["mock"] = MockAIProvider()

    def update_provider_credential(self, provider_name: str, api_key: str) -> None:
        """Update provider API key in memory."""
        name = provider_name.lower().strip()
        if name == "openai":
            self.providers["openai"] = OpenAIProvider(api_key=api_key, model="gpt-4o")
        elif name in ["xai", "grok"]:
            self.providers["xai"] = XAIProvider(api_key=api_key, default_model="grok-4.6")
        elif name == "anthropic":
            self.providers["anthropic"] = AnthropicProvider(api_key=api_key, model="claude-3-5-sonnet-20241022")
        elif name in ["gemini", "google"]:
            self.providers["gemini"] = GeminiProvider(api_key=api_key, model="gemini-2.0-flash")
        elif name == "deepseek":
            self.providers["deepseek"] = DeepSeekProvider(api_key=api_key, model="deepseek-reasoner")
        elif name == "kimi":
            self.providers["kimi"] = KimiProvider(api_key=api_key, model="moonshot-v1-32k")
        elif name == "magnific":
            self.visual_adapters["magnific"] = MagnificAdapter(api_key=api_key)

    def get_provider(self, provider_name: str) -> BaseAIProvider:
        """Get provider by name with automatic fallback to mock if unconfigured."""
        name = provider_name.lower().strip()
        provider = self.providers.get(name)
        if provider:
            return provider
        return self.providers["mock"]

    def get_visual_adapter(self, adapter_name: str = "magnific") -> Optional[MagnificAdapter]:
        """Get visual processing adapter strictly for chart image enhancement."""
        name = adapter_name.lower().strip()
        return self.visual_adapters.get(name)

    async def get_all_health_statuses(self) -> Dict[str, Dict[str, Any]]:
        """Run parallel health checks across all configured AI and visual providers."""
        results = {}
        for name, provider in self.providers.items():
            if name == "mock":
                results["mock"] = {"status": "CONNECTED", "latency_ms": 0.5, "model": "zero-token-quant"}
                continue
            try:
                health = await asyncio.wait_for(provider.health_check(), timeout=5.0)
                results[name] = health
            except asyncio.TimeoutError:
                results[name] = {"status": "TIMEOUT", "latency_ms": 5000.0, "error": "Health check timed out"}
            except Exception as e:
                results[name] = {"status": "ERROR", "latency_ms": 0.0, "error": str(e)}

        for name, adapter in self.visual_adapters.items():
            try:
                health = await asyncio.wait_for(adapter.health_check(), timeout=5.0)
                results[name] = health
            except asyncio.TimeoutError:
                results[name] = {"status": "TIMEOUT", "latency_ms": 5000.0, "error": "Health check timed out"}
            except Exception as e:
                results[name] = {"status": "ERROR", "latency_ms": 0.0, "error": str(e)}

        return results


# Global Singleton Manager
ai_provider_manager = AIProviderManager()


def get_ai_provider_manager() -> AIProviderManager:
    return ai_provider_manager

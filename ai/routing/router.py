"""Alpha Trading 305 - Intelligent AI Provider Router & Cascade."""

from typing import Any, Dict, List, Optional
from ai.providers.base import BaseAIProvider, ProviderResponse
from ai.providers.mock_provider import MockAIProvider
from ai.providers.openai_provider import OpenAIProvider
from ai.providers.anthropic_provider import AnthropicProvider
from core.config.settings import get_settings


class AIRouter:
    """Routes LLM completions across primary, secondary, and fallback mock providers."""

    def __init__(self):
        self.providers: Dict[str, BaseAIProvider] = {}
        self._init_providers()

    def _init_providers(self) -> None:
        settings = get_settings()
        # Always register deterministic Mock provider as infallible safety baseline
        self.providers["mock"] = MockAIProvider(provider_name="mock-safety-engine")

        if settings.OPENAI_API_KEY:
            self.providers["openai"] = OpenAIProvider(api_key=settings.OPENAI_API_KEY)

        if settings.ANTHROPIC_API_KEY:
            self.providers["anthropic"] = AnthropicProvider(api_key=settings.ANTHROPIC_API_KEY)

        if settings.CUSTOM_LLM_BASE_URL:
            self.providers["custom"] = OpenAIProvider(
                api_key=settings.CUSTOM_LLM_API_KEY or "custom-key",
                base_url=settings.CUSTOM_LLM_BASE_URL,
                model="custom-model",
            )

    def register_provider(self, name: str, provider: BaseAIProvider) -> None:
        """Dynamically add or replace a provider (e.g. when user connects key in UI)."""
        self.providers[name] = provider

    async def get_active_provider(self, preferred: Optional[str] = None) -> BaseAIProvider:
        """Return requested provider if configured, otherwise best available fallback."""
        if preferred and preferred in self.providers:
            return self.providers[preferred]
        if "openai" in self.providers:
            return self.providers["openai"]
        if "anthropic" in self.providers:
            return self.providers["anthropic"]
        if "custom" in self.providers:
            return self.providers["custom"]
        return self.providers["mock"]

    async def complete_structured(
        self,
        prompt: str,
        schema: Dict[str, Any],
        system_prompt: Optional[str] = None,
        preferred_provider: Optional[str] = None,
    ) -> ProviderResponse:
        """Attempt completion with provider cascade and error fallback."""
        # Provider fallback order
        candidates = []
        if preferred_provider and preferred_provider in self.providers:
            candidates.append(self.providers[preferred_provider])
        for p_name in ["openai", "anthropic", "custom"]:
            if p_name in self.providers and self.providers[p_name] not in candidates:
                candidates.append(self.providers[p_name])
        candidates.append(self.providers["mock"])

        last_error = None
        for provider in candidates:
            try:
                response = await provider.complete_structured(
                    prompt=prompt,
                    schema=schema,
                    system_prompt=system_prompt,
                )
                if response.structured_json:
                    return response
            except Exception as e:
                last_error = e
                continue

        # Infallible fallback to mock
        return await self.providers["mock"].complete_structured(
            prompt=prompt,
            schema=schema,
            system_prompt=system_prompt,
        )

    async def get_all_provider_health(self) -> List[Dict[str, Any]]:
        """Return health telemetry for all configured providers."""
        results = []
        for name, provider in self.providers.items():
            try:
                status = await provider.health_check()
                results.append({"name": name, **status})
            except Exception as e:
                results.append({"name": name, "status": "error", "error": str(e)})
        return results


_router_instance: Optional[AIRouter] = None


def get_ai_router() -> AIRouter:
    """Singleton accessor for AIRouter."""
    global _router_instance
    if _router_instance is None:
        _router_instance = AIRouter()
    return _router_instance

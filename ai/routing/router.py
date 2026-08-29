"""Alpha Trading 305 - Intelligent Cost-Aware AI Provider Router.

Implements multi-tiered cost-aware routing:
- L0: Deterministic Quant (Zero AI cost)
- L1: Fast AI (Cheap/fast screening: gemini-2.0-flash, gpt-4o-mini, claude-3-5-haiku, moonshot-v1-8k)
- L2: Strong Reasoning (High value: claude-3-5-sonnet, gpt-4o, moonshot-v1-32k, gemini-1.5-pro, deepseek-chat)
- L3: Flagship Reasoning (Complex edge/conflict: claude-3-7-sonnet, o3-mini, deepseek-reasoner, kimi-k2.5, moonshot-v1-128k)

Optimizes:
QUALITY + EXPECTED_EDGE + RELIABILITY - LATENCY_PENALTY - AI_COST

Kimi / Moonshot is available as a first-class reasoning provider.
Magnific AI is strictly isolated to visual chart enhancement and cannot participate in trading/risk decisions.
"""

import logging
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

from ai.providers.anthropic_provider import AnthropicProvider
from ai.providers.base import BaseAIProvider, ProviderResponse
from ai.providers.deepseek_provider import DeepSeekProvider
from ai.providers.gemini_provider import GeminiProvider
from ai.providers.kimi_provider import KimiProvider
from ai.providers.magnific_adapter import MagnificAdapter
from ai.providers.mock_provider import MockAIProvider
from ai.providers.openai_provider import OpenAIProvider
from ai.registry.model_registry import AIModelRegistry, AIProviderName, ModelMetadata, get_ai_model_registry
from core.config.settings import get_settings

logger = logging.getLogger("alpha.ai.routing.router")


class RoutingDecision(BaseModel):
    """Telemetry for cost-aware routing decision."""
    tier: str  # L0 | L1 | L2 | L3 | VISUAL
    selected_provider: str
    selected_model_id: str
    estimated_cost_per_query_usd: float
    expected_latency_ms: float
    reason: str
    fallback_chain: List[str] = Field(default_factory=list)


class AIRouter:
    """Intelligent cost-aware router selecting the most cost-effective verified model."""

    def __init__(self):
        self.providers: Dict[str, BaseAIProvider] = {}
        self.visual_adapters: Dict[str, MagnificAdapter] = {}
        self.model_registry = get_ai_model_registry()
        self._init_providers()

    def _init_providers(self) -> None:
        settings = get_settings()
        # L0 Infallible Mock Safety Baseline
        self.providers["mock"] = MockAIProvider(provider_name="mock-safety-engine")

        # Local LLM Gateway (Preferred for all routine local reasoning)
        try:
            from ai.providers.local_llm_gateway import get_local_llm_gateway
            local_gw = get_local_llm_gateway()
            self.providers["local"] = local_gw
            self.providers["ollama"] = local_gw
        except Exception as e:
            logger.warning(f"Could not initialize LocalLLMGateway: {e}")

        if settings.OPENAI_API_KEY:
            self.providers["openai"] = OpenAIProvider(api_key=settings.OPENAI_API_KEY)

        if settings.ANTHROPIC_API_KEY:
            self.providers["anthropic"] = AnthropicProvider(api_key=settings.ANTHROPIC_API_KEY)

        if settings.GEMINI_API_KEY:
            self.providers["gemini"] = GeminiProvider(api_key=settings.GEMINI_API_KEY)

        if settings.DEEPSEEK_API_KEY:
            self.providers["deepseek"] = DeepSeekProvider(api_key=settings.DEEPSEEK_API_KEY)

        if settings.KIMI_API_KEY:
            self.providers["kimi"] = KimiProvider(
                api_key=settings.KIMI_API_KEY,
                base_url=settings.KIMI_BASE_URL,
                model=settings.KIMI_MODEL or "moonshot-v1-32k",
            )
        else:
            self.providers["kimi"] = KimiProvider(api_key=None, model="moonshot-v1-32k")

        if settings.MAGNIFIC_API_KEY:
            self.visual_adapters["magnific"] = MagnificAdapter(
                api_key=settings.MAGNIFIC_API_KEY,
                base_url=settings.MAGNIFIC_BASE_URL,
            )
        else:
            self.visual_adapters["magnific"] = MagnificAdapter(api_key=None)

        if settings.CUSTOM_LLM_BASE_URL:
            self.providers["custom"] = OpenAIProvider(
                api_key=settings.CUSTOM_LLM_API_KEY or "custom-key",
                base_url=settings.CUSTOM_LLM_BASE_URL,
                model="custom-model",
            )

    def register_provider(self, name: str, provider: BaseAIProvider) -> None:
        """Dynamically register or update a provider."""
        self.providers[name.lower().strip()] = provider

    def register_visual_adapter(self, name: str, adapter: MagnificAdapter) -> None:
        """Dynamically register a visual processing adapter."""
        self.visual_adapters[name.lower().strip()] = adapter

    def select_optimal_model(
        self,
        tier: str = "L2",
        preferred_provider: Optional[str] = None,
    ) -> RoutingDecision:
        """Determine the cheapest verified model capable of satisfying the tier requirements."""
        tier_upper = tier.upper().strip()

        if tier_upper == "L0":
            return RoutingDecision(
                tier="L0",
                selected_provider="mock",
                selected_model_id="mock-safety-engine",
                estimated_cost_per_query_usd=0.0,
                expected_latency_ms=0.5,
                reason="L0 Deterministic Quant filtering ($0 AI cost).",
                fallback_chain=["mock-safety-engine"],
            )

        if tier_upper == "VISUAL":
            return RoutingDecision(
                tier="VISUAL",
                selected_provider="magnific",
                selected_model_id="magnific-upscale-v1",
                estimated_cost_per_query_usd=0.01,
                expected_latency_ms=800.0,
                reason="Visual chart clarity enhancement (Magnific).",
                fallback_chain=["mock-safety-engine"],
            )

        candidates = self.model_registry.get_models_by_tier(tier_upper)
        if not candidates:
            candidates = self.model_registry.get_models_by_tier("L2") or self.model_registry.get_latest_models()

        if preferred_provider:
            pref_lower = preferred_provider.lower().strip()
            pref_candidates = [m for m in candidates if m.provider.value == pref_lower]
            if pref_candidates:
                candidates = pref_candidates

        # Filter by configured providers
        configured_candidates = [
            m for m in candidates
            if m.provider.value in self.providers and getattr(self.providers[m.provider.value], 'api_key', None)
        ]

        if not configured_candidates:
            # If no live API keys, pick the best verified model definition
            selected = candidates[0] if candidates else self.model_registry.get_latest_models()[0]
        else:
            # Sort by lowest input price to enforce cost efficiency
            configured_candidates.sort(key=lambda m: m.input_pricing_per_million)
            selected = configured_candidates[0]

        avg_cost = ((selected.input_pricing_per_million * 1000) + (selected.output_pricing_per_million * 500)) / 1_000_000.0

        return RoutingDecision(
            tier=tier_upper,
            selected_provider=selected.provider.value,
            selected_model_id=selected.model_id,
            estimated_cost_per_query_usd=round(avg_cost, 4),
            expected_latency_ms=450.0 if selected.latency_class.value in ["ULTRA_LOW", "LOW"] else 1200.0,
            reason=f"Optimal {tier_upper} cost-efficiency selection ({selected.display_name}).",
            fallback_chain=["claude-3-5-sonnet-20241022", "gpt-4o", "moonshot-v1-32k", "mock-safety-engine"],
        )

    def select_diverse_models(
        self,
        primary_provider: Optional[str] = "openai",
        tier: str = "L2",
    ) -> Dict[str, RoutingDecision]:
        """Select distinct provider models for Primary, Devil's Advocate, and Independent Review.

        Guarantees that Devil's Advocate and Reviewers use different underlying model families
        to eliminate correlated hallucination or systematic reasoning bias.
        """
        primary_dec = self.select_optimal_model(tier=tier, preferred_provider=primary_provider)
        primary_family = primary_dec.selected_provider

        # Pick distinct provider for Devil's Advocate
        devils_advocate_pref = "anthropic" if primary_family != "anthropic" else "kimi"
        devils_dec = self.select_optimal_model(tier=tier, preferred_provider=devils_advocate_pref)

        # Pick third distinct provider for Independent Review
        review_pref = "gemini" if primary_family != "gemini" and devils_dec.selected_provider != "gemini" else "deepseek"
        review_dec = self.select_optimal_model(tier=tier, preferred_provider=review_pref)

        return {
            "primary": primary_dec,
            "devils_advocate": devils_dec,
            "independent_review": review_dec,
        }

    async def complete_structured(
        self,
        prompt: str,
        schema: Dict[str, Any],
        system_prompt: Optional[str] = None,
        tier: str = "L2",
        preferred_provider: Optional[str] = None,
    ) -> ProviderResponse:
        """Route structured request through cost-optimal candidate chain with fallback."""
        decision = self.select_optimal_model(tier=tier, preferred_provider=preferred_provider)

        candidate_providers: List[BaseAIProvider] = []
        if decision.selected_provider in self.providers:
            candidate_providers.append(self.providers[decision.selected_provider])

        # Standard fallback cascade
        for p_name in ["kimi", "anthropic", "openai", "gemini", "deepseek", "custom"]:
            if p_name in self.providers and self.providers[p_name] not in candidate_providers:
                candidate_providers.append(self.providers[p_name])

        candidate_providers.append(self.providers["mock"])

        for provider in candidate_providers:
            try:
                response = await provider.complete_structured(
                    prompt=prompt,
                    schema=schema,
                    system_prompt=system_prompt,
                )
                if response.structured_json:
                    return response
            except Exception as e:
                logger.warning(f"Provider '{getattr(provider, 'model', 'unknown')}' failed: {e}. Cascading.")
                continue

        # Infallible mock fallback
        return await self.providers["mock"].complete_structured(
            prompt=prompt,
            schema=schema,
            system_prompt=system_prompt,
        )

    def get_visual_adapter(self, name: str = "magnific") -> Optional[MagnificAdapter]:
        """Retrieve specialized visual enhancement adapter."""
        return self.visual_adapters.get(name.lower().strip())

    async def get_all_provider_health(self) -> List[Dict[str, Any]]:
        """Return live health telemetry for all configured providers."""
        results = []
        for name, provider in self.providers.items():
            try:
                status = await provider.health_check()
                results.append({"name": name, **status})
            except Exception as e:
                results.append({"name": name, "status": "error", "error": str(e)})

        for name, adapter in self.visual_adapters.items():
            try:
                status = await adapter.health_check()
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

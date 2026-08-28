"""Alpha Trading 305 - Master AI Model & Provider Registry Engine.

Coordinates all provider adapters, executes live account-level model discovery,
manages model lifecycle state transitions, runs preflight health checks before
trading-analysis cycles, and handles automatic daily synchronization.
"""

from datetime import datetime, timezone
import json
import logging
import time
from typing import Any, Dict, List, Optional, Tuple

from core.ai.base_adapter import (
    BaseProviderAdapter,
    ModelAvailabilityStatus,
    ModelCapability,
    ModelLifecycleStatus,
    ModelMetadata,
    ModelRequest,
    ModelResponse,
)
from core.ai.openai_adapter import OpenAIAdapter
from core.ai.anthropic_adapter import AnthropicAdapter
from core.ai.gemini_adapter import GeminiAdapter
from core.ai.xai_adapter import XAIAdapter
from core.ai.deepseek_adapter import DeepSeekAdapter
from core.ai.kimi_adapter import KimiAdapter
from core.ai.ollama_adapter import OllamaAdapter
from core.ai.nvidia_adapter import NVIDIAAdapter

logger = logging.getLogger("alpha.ai.registry")


class AIModelRegistry:
    """Singleton master registry for all AI providers and model catalogs."""

    _instance: Optional["AIModelRegistry"] = None

    def __init__(self):
        self.adapters: Dict[str, BaseProviderAdapter] = {
            "openai": OpenAIAdapter(),
            "anthropic": AnthropicAdapter(),
            "gemini": GeminiAdapter(),
            "xai": XAIAdapter(),
            "deepseek": DeepSeekAdapter(),
            "kimi": KimiAdapter(),
            "nvidia": NVIDIAAdapter(),
            "ollama_local": OllamaAdapter(),
        }
        self.cached_models: Dict[str, ModelMetadata] = {}
        self.last_full_sync: Optional[datetime] = None

    @classmethod
    def get_instance(cls) -> "AIModelRegistry":
        if cls._instance is None:
            cls._instance = AIModelRegistry()
        return cls._instance

    def get_adapter(self, provider_id: str) -> Optional[BaseProviderAdapter]:
        """Retrieve adapter for provider identifier."""
        clean = provider_id.lower().strip()
        return self.adapters.get(clean)

    async def refresh_provider(
        self,
        provider_id: str,
        credentials: Dict[str, Any],
        base_url: Optional[str] = None,
        project_id: Optional[str] = None,
    ) -> List[ModelMetadata]:
        """Perform live model discovery for a single provider."""
        adapter = self.get_adapter(provider_id)
        if not adapter:
            raise ValueError(f"Unsupported provider '{provider_id}'")

        models = await adapter.discover_models(credentials, base_url, project_id)
        for m in models:
            self.cached_models[m.model_id] = m
        return models

    async def refresh_all(
        self,
        providers_config: List[Dict[str, Any]],
    ) -> Dict[str, List[ModelMetadata]]:
        """Synchronize models across all configured providers."""
        results: Dict[str, List[ModelMetadata]] = {}
        for p in providers_config:
            p_id = p.get("provider_id")
            creds = p.get("credentials", {})
            b_url = p.get("api_base_url")
            proj = p.get("project_id")
            try:
                m_list = await self.refresh_provider(p_id, creds, b_url, proj)
                results[p_id] = m_list
            except Exception as e:
                logger.error(f"Error refreshing provider {p_id}: {e}")
                results[p_id] = []
        self.last_full_sync = datetime.now(timezone.utc)
        return results

    async def preflight_health_check(
        self,
        primary_model_id: str,
        fallback_model_id: str,
        credentials_map: Dict[str, Dict[str, Any]],
    ) -> Tuple[str, bool, Optional[str]]:
        """Run preflight health check before analysis cycle.

        Returns (selected_model_id, is_primary, failover_reason).
        """
        # Verify primary model exists in registry
        primary_meta = self.cached_models.get(primary_model_id)
        if not primary_meta:
            failover_reason = f"Primary model '{primary_model_id}' not found in registry. Failover to '{fallback_model_id}'."
            logger.warning(failover_reason)
            return fallback_model_id, False, failover_reason

        if primary_meta.availability_status == ModelAvailabilityStatus.ACTIVE:
            return primary_model_id, True, None

        # Execute live ping test for primary provider
        p_provider = primary_meta.provider_id
        adapter = self.get_adapter(p_provider)
        if adapter:
            creds = credentials_map.get(p_provider, {})
            test_res = await adapter.test_connection(creds)
            if test_res.get("success"):
                primary_meta.availability_status = ModelAvailabilityStatus.ACTIVE
                return primary_model_id, True, None

        # Failover to configured verified fallback
        failover_reason = f"Primary model '{primary_model_id}' failed preflight check. Failover to '{fallback_model_id}'."
        logger.warning(failover_reason)
        return fallback_model_id, False, failover_reason


    def get_all_documented_models(self) -> List[Dict[str, Any]]:
        """Return the complete normalized lineup across all modern providers."""
        all_models = []
        for p_id, adapter in self.adapters.items():
            doc_dict = getattr(adapter, "DOCUMENTED_MODELS", {})
            for m_id, info in doc_dict.items():
                all_models.append({
                    "model_id": m_id,
                    "provider_id": p_id,
                    "display_name": info.get("display_name", m_id),
                    "context_window": info.get("context_window", 128000),
                    "max_output_tokens": info.get("max_output_tokens", 4096),
                    "input_cost_per_1k": info.get("input_cost_per_1k", 0.005),
                    "output_cost_per_1k": info.get("output_cost_per_1k", 0.015),
                    "cached_input_cost_per_1k": info.get("cached_input_cost_per_1k", 0.0),
                    "reasoning_token_cost_per_1k": info.get("reasoning_token_cost_per_1k", 0.0),
                    "supports_reasoning": info.get("supports_reasoning", False),
                    "lifecycle_status": info.get("lifecycle", ModelLifecycleStatus.STABLE).value if isinstance(info.get("lifecycle"), ModelLifecycleStatus) else "STABLE",
                    "capabilities": [c.value if isinstance(c, ModelCapability) else str(c) for c in info.get("capabilities", [])],
                })
        return all_models

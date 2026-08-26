"""Alpha Trading 305 - Core AI Provider Protocol & Base Adapter Engine.

Provides unified abstractions, schemas, token metrics, capabilities, and lifecycle states
for all AI provider adapters (OpenAI GPT-5.6, Claude 5, Gemini 3.x, Grok 4.6, DeepSeek V4, Kimi K3, Ollama).
"""

from abc import ABC, abstractmethod
from datetime import datetime, timezone
from enum import Enum
import json
import logging
import time
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field

logger = logging.getLogger("alpha.ai.adapters")


class ModelCapability(str, Enum):
    TEXT_GENERATION = "TEXT_GENERATION"
    REASONING = "REASONING"
    STRUCTURED_OUTPUT = "STRUCTURED_OUTPUT"
    TOOL_CALLING = "TOOL_CALLING"
    MULTIMODAL = "MULTIMODAL"
    REALTIME_SEARCH = "REALTIME_SEARCH"
    LONG_CONTEXT = "LONG_CONTEXT"
    CODE_GENERATION = "CODE_GENERATION"
    LOCAL_INFERENCE = "LOCAL_INFERENCE"


class ModelAvailabilityStatus(str, Enum):
    DISCOVERED = "DISCOVERED"
    VERIFIED = "VERIFIED"
    ACTIVE = "ACTIVE"
    DISABLED = "DISABLED"
    PREVIEW = "PREVIEW"
    EXPERIMENTAL = "EXPERIMENTAL"
    DEPRECATED = "DEPRECATED"
    RETIRED = "RETIRED"
    INACCESSIBLE = "INACCESSIBLE"
    DOCUMENTED_NOT_AVAILABLE_TO_ACCOUNT = "DOCUMENTED_NOT_AVAILABLE_TO_ACCOUNT"
    FAILED_HEALTH_CHECK = "FAILED_HEALTH_CHECK"


class ModelLifecycleStatus(str, Enum):
    STABLE = "STABLE"
    PREVIEW = "PREVIEW"
    EXPERIMENTAL = "EXPERIMENTAL"
    DEPRECATED = "DEPRECATED"
    SUNSET = "SUNSET"


class TokenUsage(BaseModel):
    """Granular token metrics including reasoning and cached token accounting."""
    prompt_tokens: int = 0
    completion_tokens: int = 0
    reasoning_tokens: int = 0
    cached_prompt_tokens: int = 0
    total_tokens: int = 0
    estimated_cost_usd: float = 0.0
    search_queries_count: int = 0
    search_cost_usd: float = 0.0


class ModelMetadata(BaseModel):
    """Normalized specification schema for any discovered or configured AI model."""
    model_id: str
    exact_provider_model_id: str
    provider_id: str
    display_name: str
    model_alias: Optional[str] = None
    model_snapshot: Optional[str] = None
    description: Optional[str] = None
    protocol_version: str = "RESPONSES_V1"
    availability_status: ModelAvailabilityStatus = ModelAvailabilityStatus.DISCOVERED
    lifecycle_status: ModelLifecycleStatus = ModelLifecycleStatus.STABLE
    capabilities: List[ModelCapability] = Field(default_factory=lambda: [ModelCapability.TEXT_GENERATION])
    supported_modalities: List[str] = Field(default_factory=lambda: ["TEXT"])
    context_window: int = 128000
    max_output_tokens: int = 4096
    input_cost_per_1k: float = 0.005
    output_cost_per_1k: float = 0.015
    cached_input_cost_per_1k: float = 0.0
    reasoning_token_cost_per_1k: float = 0.0
    supports_reasoning: bool = False
    supports_tools: bool = True
    supports_structured_output: bool = True
    supports_streaming: bool = True
    supports_search: bool = False
    supports_caching: bool = False
    reasoning_level: str = "HIGH"
    timeout_sec: float = 30.0
    is_enabled: bool = True
    is_primary: bool = False
    custom_params: Dict[str, Any] = Field(default_factory=dict)
    discovered_at: Optional[str] = None
    verified_at: Optional[str] = None
    last_error: Optional[str] = None
    deprecation_date: Optional[str] = None
    recommended_replacement_id: Optional[str] = None
    migration_source_model_id: Optional[str] = None
    rollback_model_id: Optional[str] = None
    evaluation_score: float = 0.0


class ModelRequest(BaseModel):
    """Standardized multi-turn request structure."""
    model_id: str
    messages: List[Dict[str, Any]]
    system_prompt: Optional[str] = None
    temperature: float = 0.2
    max_tokens: Optional[int] = None
    reasoning_effort: Optional[str] = None  # "low", "medium", "high"
    structured_schema: Optional[Dict[str, Any]] = None
    tools: Optional[List[Dict[str, Any]]] = None
    search_enabled: bool = False
    stream: bool = False
    safety_user_id: Optional[str] = "aifos_operator_305"
    previous_response_id: Optional[str] = None


class ModelResponse(BaseModel):
    """Standardized multi-turn response structure."""
    text: str
    reasoning_content: Optional[str] = None
    structured_json: Optional[Dict[str, Any]] = None
    tool_calls: Optional[List[Dict[str, Any]]] = None
    usage: TokenUsage = Field(default_factory=TokenUsage)
    latency_ms: float = 0.0
    model_used: str = ""
    provider_id: str = ""
    finish_reason: str = "stop"
    response_id: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class BaseProviderAdapter(ABC):
    """Abstract base class for provider adapters."""

    def __init__(self, provider_id: str, default_base_url: str):
        self.provider_id = provider_id
        self.default_base_url = default_base_url

    @abstractmethod
    async def discover_models(
        self,
        credentials: Dict[str, Any],
        base_url: Optional[str] = None,
        project_id: Optional[str] = None,
    ) -> List[ModelMetadata]:
        """Query provider's live Models API to retrieve accessible models for the configured account."""
        pass

    @abstractmethod
    async def generate(
        self,
        request: ModelRequest,
        credentials: Dict[str, Any],
        base_url: Optional[str] = None,
    ) -> ModelResponse:
        """Execute inference against target model with protocol-specific parameterization."""
        pass

    @abstractmethod
    async def test_connection(
        self,
        credentials: Dict[str, Any],
        base_url: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Test API connectivity and authentication status."""
        pass

    def prune_unsupported_params(self, model_id: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Strip parameters not supported by the specific model to prevent 400 Bad Request errors."""
        return params

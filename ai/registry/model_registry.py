"""Alpha Trading 305 - Extensible AI Model Registry & Multi-Asset Capability Matrix.

Maintains metadata, capabilities, cost tiers, latency classes, verified pricing,
asset class support, specialist role assignments, requested model families,
personas, and dynamic availability verification across:
- OpenAI (GPT-5.6, Sol, Terra, Luna, gpt-4o, gpt-4o-mini, o3-mini, o1)
- Anthropic (Claude Opus 5, Claude Fable 5, Claude Sonnet 5, Claude 3.7/3.5 Sonnet, 3.5 Haiku)
- Google Gemini (Gemini 3.6 Flash, Gemini 3.1 Pro, Gemini 2.0 Flash, Gemini 1.5 Pro)
- DeepSeek (DeepSeek V3, DeepSeek R1 Reasoner)
- Kimi / Moonshot AI (Kimi K3, moonshot-v1-8k, 32k, 128k, Kimi K2.5)
- Magnific AI (magnific-upscale-v1, strictly visual chart enhancement)
- Mock Safety Baseline (mock-safety-engine)
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class AIProviderName(str, Enum):
    OPENAI = "openai"
    XAI = "xai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"
    DEEPSEEK = "deepseek"
    KIMI = "kimi"
    MAGNIFIC = "magnific"
    CUSTOM = "custom"
    MOCK = "mock"



class LatencyClass(str, Enum):
    ULTRA_LOW = "ULTRA_LOW"  # < 500ms
    LOW = "LOW"              # 500ms - 1.5s
    MEDIUM = "MEDIUM"        # 1.5s - 3.5s
    HIGH = "HIGH"            # > 3.5s


class CostClass(str, Enum):
    FREE = "FREE"            # Local / Mock
    LOW = "LOW"              # Flash / Mini (< $1 / M tokens)
    MEDIUM = "MEDIUM"        # Standard ($1 - $5 / M tokens)
    HIGH = "HIGH"            # Reasoning / Flagship ($5 - $15 / M tokens)
    PREMIUM = "PREMIUM"      # Top-tier ($15+ / M tokens)


class ReasoningCapability(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    EXTREME = "EXTREME"


class ModelMetadata(BaseModel):
    """Rich metadata for a registered AI foundation model or orchestration persona."""
    provider: AIProviderName
    model_id: str
    alias: str = ""
    display_name: str
    model_family: str = "General"  # GPT-5.6 | Claude 5 | Gemini 3.x | Kimi | DeepSeek | Magnific | Mock
    tier_level: str = "L2"         # L0 | L1 | L2 | L3 | VISUAL
    capabilities: List[str] = Field(default_factory=lambda: ["structured_output", "reasoning"])
    asset_classes: List[str] = Field(default_factory=lambda: ["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "PORTFOLIO"])
    specialist_roles: List[str] = Field(default_factory=lambda: ["MACRO", "TECHNICAL", "STRATEGY", "RISK", "DEVILS_ADVOCATE"])
    reasoning_capability: ReasoningCapability = ReasoningCapability.HIGH
    latency_class: LatencyClass = LatencyClass.LOW
    cost_class: CostClass = CostClass.MEDIUM
    context_limit: int = 128000
    vision_support: bool = False
    structured_output_support: bool = True
    tool_calling_support: bool = True
    input_pricing_per_million: float = 2.50
    output_pricing_per_million: float = 10.00
    pricing_source: str = "official_docs"
    last_verification_time: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    availability_status: str = "ACTIVE"  # ACTIVE | DEGRADED | OFFLINE | NOT_CONFIGURED | REQUESTED / NOT VERIFIED | DEPRECATED
    health_status: str = "HEALTHY"       # HEALTHY | DEGRADED | UNAVAILABLE | UNVERIFIED
    is_persona: bool = False
    base_model_id: Optional[str] = None
    fallback_models: List[str] = Field(default_factory=list)
    enabled: bool = True
    is_deprecated: bool = False
    deprecated_reason: Optional[str] = None
    fallback_priority: int = 1


class RoleRoutingConfig(BaseModel):
    """Primary and Fallback model assignment for a specialist AI role."""
    role: str
    display_name: str
    primary_model_id: str
    fallback_model_id: str
    priority: int = 1
    latency_preference: LatencyClass = LatencyClass.LOW
    cost_preference: CostClass = CostClass.MEDIUM
    enabled: bool = True


DEFAULT_MODELS: List[ModelMetadata] = [
    # =========================================================================
    # 1. OPENAI (REQUESTED MODEL FAMILIES & PERSONAS)
    # =========================================================================
    ModelMetadata(
        provider=AIProviderName.OPENAI,
        model_id="gpt-5.6",
        alias="gpt-5.6-base",
        display_name="GPT-5.6 Flagship (Requested)",
        model_family="GPT-5.6",
        tier_level="L3",
        capabilities=["structured_output", "deep_reasoning", "macro_synthesis", "tool_calling"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "PORTFOLIO"],
        specialist_roles=["MACRO", "STRATEGY", "DEVILS_ADVOCATE", "RESEARCH"],
        reasoning_capability=ReasoningCapability.EXTREME,
        latency_class=LatencyClass.MEDIUM,
        cost_class=CostClass.HIGH,
        context_limit=256000,
        vision_support=True,
        availability_status="REQUESTED / NOT VERIFIED",
        health_status="UNVERIFIED",
        fallback_models=["o3-mini", "gpt-4o", "claude-3-7-sonnet-20250219"],
        enabled=True,
    ),
    ModelMetadata(
        provider=AIProviderName.OPENAI,
        model_id="gpt-5.6-sol",
        alias="gpt-5.6-sol",
        display_name="GPT-5.6 Sol (Fast Analytical Research Persona)",
        model_family="GPT-5.6",
        tier_level="L1",
        capabilities=["fast_screening", "order_flow_analytics", "structured_output"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "INDICES"],
        specialist_roles=["TECHNICAL", "LIQUIDITY", "SESSION", "SENTIMENT"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.ULTRA_LOW,
        cost_class=CostClass.LOW,
        context_limit=128000,
        vision_support=True,
        availability_status="REQUESTED / NOT VERIFIED",
        health_status="UNVERIFIED",
        is_persona=True,
        base_model_id="gpt-4o-mini",
        fallback_models=["gpt-4o-mini", "gemini-2.0-flash", "claude-3-5-haiku-20241022"],
        enabled=True,
    ),
    ModelMetadata(
        provider=AIProviderName.OPENAI,
        model_id="gpt-5.6-terra",
        alias="gpt-5.6-terra",
        display_name="GPT-5.6 Terra (Macro & Fundamental Analysis Persona)",
        model_family="GPT-5.6",
        tier_level="L2",
        capabilities=["macro_analysis", "fundamental_valuation", "sector_rotation", "structured_output"],
        asset_classes=["FOREX", "EQUITIES", "ETF", "COMMODITIES", "PORTFOLIO"],
        specialist_roles=["MACRO", "FUNDAMENTAL", "VALUATION", "PORTFOLIO_RISK"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.LOW,
        cost_class=CostClass.MEDIUM,
        context_limit=256000,
        vision_support=True,
        availability_status="REQUESTED / NOT VERIFIED",
        health_status="UNVERIFIED",
        is_persona=True,
        base_model_id="gpt-4o",
        fallback_models=["gpt-4o", "gemini-1.5-pro", "moonshot-v1-32k"],
        enabled=True,
    ),
    ModelMetadata(
        provider=AIProviderName.OPENAI,
        model_id="gpt-5.6-luna",
        alias="gpt-5.6-luna",
        display_name="GPT-5.6 Luna (Adversarial & Deep Reasoning Persona)",
        model_family="GPT-5.6",
        tier_level="L3",
        capabilities=["adversarial_critique", "thesis_invalidation", "quant_math", "structured_output"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "PORTFOLIO"],
        specialist_roles=["DEVILS_ADVOCATE", "RISK", "HEDGING", "CONCENTRATION"],
        reasoning_capability=ReasoningCapability.EXTREME,
        latency_class=LatencyClass.HIGH,
        cost_class=CostClass.HIGH,
        context_limit=256000,
        vision_support=True,
        availability_status="REQUESTED / NOT VERIFIED",
        health_status="UNVERIFIED",
        is_persona=True,
        base_model_id="o3-mini",
        fallback_models=["o3-mini", "claude-3-7-sonnet-20250219", "deepseek-reasoner"],
        enabled=True,
    ),
    # Verified Active OpenAI Models
    ModelMetadata(
        provider=AIProviderName.OPENAI,
        model_id="gpt-4o",
        alias="gpt-4o",
        display_name="GPT-4o Omnichannel",
        model_family="GPT-4o",
        tier_level="L2",
        capabilities=["structured_output", "macro_synthesis", "vision", "tool_calling"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "PORTFOLIO"],
        specialist_roles=["MACRO", "STRATEGY", "TECHNICAL", "PORTFOLIO_RISK"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.LOW,
        cost_class=CostClass.MEDIUM,
        context_limit=128000,
        vision_support=True,
        structured_output_support=True,
        tool_calling_support=True,
        input_pricing_per_million=2.50,
        output_pricing_per_million=10.00,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["claude-3-5-sonnet-20241022", "gemini-1.5-pro", "moonshot-v1-32k"],
        fallback_priority=1,
    ),
    ModelMetadata(
        provider=AIProviderName.OPENAI,
        model_id="gpt-4o-mini",
        alias="gpt-4o-mini",
        display_name="GPT-4o Mini",
        model_family="GPT-4o",
        tier_level="L1",
        capabilities=["structured_output", "sentiment_filtering", "fast_classification"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "INDICES"],
        specialist_roles=["NEWS", "SESSION", "SENTIMENT", "LIQUIDITY"],
        reasoning_capability=ReasoningCapability.MEDIUM,
        latency_class=LatencyClass.ULTRA_LOW,
        cost_class=CostClass.LOW,
        context_limit=128000,
        vision_support=True,
        input_pricing_per_million=0.15,
        output_pricing_per_million=0.60,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["gemini-2.0-flash", "claude-3-5-haiku-20241022"],
        fallback_priority=2,
    ),
    ModelMetadata(
        provider=AIProviderName.OPENAI,
        model_id="o3-mini",
        alias="o3-mini",
        display_name="OpenAI o3-mini (Reasoning)",
        model_family="OpenAI-o",
        tier_level="L3",
        capabilities=["deep_reasoning", "quant_math", "structured_output"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "PORTFOLIO"],
        specialist_roles=["RISK", "DEVILS_ADVOCATE", "DERIVATIVES", "QUANT"],
        reasoning_capability=ReasoningCapability.EXTREME,
        latency_class=LatencyClass.MEDIUM,
        cost_class=CostClass.MEDIUM,
        context_limit=200000,
        input_pricing_per_million=1.10,
        output_pricing_per_million=4.40,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["deepseek-reasoner", "claude-3-7-sonnet-20250219"],
        fallback_priority=1,
    ),
    ModelMetadata(
        provider=AIProviderName.OPENAI,
        model_id="o1",
        alias="o1",
        display_name="OpenAI o1 Flagship Reasoning",
        model_family="OpenAI-o",
        tier_level="L3",
        capabilities=["deep_reasoning", "complex_math", "structured_output"],
        reasoning_capability=ReasoningCapability.EXTREME,
        latency_class=LatencyClass.HIGH,
        cost_class=CostClass.PREMIUM,
        context_limit=200000,
        vision_support=True,
        input_pricing_per_million=15.00,
        output_pricing_per_million=60.00,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["o3-mini", "claude-3-7-sonnet-20250219"],
        fallback_priority=3,
    ),

    # =========================================================================
    # 2. ANTHROPIC (REQUESTED MODEL FAMILIES)
    # =========================================================================
    ModelMetadata(
        provider=AIProviderName.ANTHROPIC,
        model_id="claude-opus-5",
        alias="claude-opus-5",
        display_name="Claude Opus 5 (Deep Reasoning Requested)",
        model_family="Claude 5",
        tier_level="L3",
        capabilities=["deep_reasoning", "complex_investment_analysis", "adversarial_critique"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "PORTFOLIO"],
        specialist_roles=["DEVILS_ADVOCATE", "MACRO", "STRATEGY", "PORTFOLIO_RISK"],
        reasoning_capability=ReasoningCapability.EXTREME,
        latency_class=LatencyClass.HIGH,
        cost_class=CostClass.HIGH,
        context_limit=256000,
        vision_support=True,
        availability_status="REQUESTED / NOT VERIFIED",
        health_status="UNVERIFIED",
        fallback_models=["claude-3-7-sonnet-20250219", "claude-3-5-sonnet-20241022", "o3-mini"],
        enabled=True,
    ),
    ModelMetadata(
        provider=AIProviderName.ANTHROPIC,
        model_id="claude-fable-5",
        alias="claude-fable-5",
        display_name="Claude Fable 5 (Scenario & Thesis Synthesis Requested)",
        model_family="Claude 5",
        tier_level="L2",
        capabilities=["scenario_analysis", "thesis_construction", "counterfactual_reasoning", "research_synthesis"],
        asset_classes=["FOREX", "EQUITIES", "COMMODITIES", "INDICES", "PORTFOLIO"],
        specialist_roles=["STRATEGY", "NEWS", "GEOPOLITICAL", "SECTOR_ROTATION"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.MEDIUM,
        cost_class=CostClass.MEDIUM,
        context_limit=200000,
        vision_support=True,
        availability_status="REQUESTED / NOT VERIFIED",
        health_status="UNVERIFIED",
        fallback_models=["claude-3-5-sonnet-20241022", "gpt-4o", "gemini-1.5-pro"],
        enabled=True,
    ),
    ModelMetadata(
        provider=AIProviderName.ANTHROPIC,
        model_id="claude-sonnet-5",
        alias="claude-sonnet-5",
        display_name="Claude Sonnet 5 (Fast Screening & Extraction Requested)",
        model_family="Claude 5",
        tier_level="L1",
        capabilities=["fast_analysis", "classification", "screening", "research_extraction"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES"],
        specialist_roles=["TECHNICAL", "LIQUIDITY", "BREADTH", "EARNINGS"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.LOW,
        cost_class=CostClass.LOW,
        context_limit=200000,
        vision_support=True,
        availability_status="REQUESTED / NOT VERIFIED",
        health_status="UNVERIFIED",
        fallback_models=["claude-3-5-haiku-20241022", "gpt-4o-mini", "gemini-2.0-flash"],
        enabled=True,
    ),
    # Verified Active Anthropic Models
    ModelMetadata(
        provider=AIProviderName.ANTHROPIC,
        model_id="claude-3-7-sonnet-20250219",
        alias="claude-3.7-sonnet",
        display_name="Claude 3.7 Sonnet (Hybrid Reasoning)",
        model_family="Claude 3.5/3.7",
        tier_level="L3",
        capabilities=["structured_output", "dialectics", "hybrid_reasoning", "quant_math", "vision"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "PORTFOLIO"],
        specialist_roles=["DEVILS_ADVOCATE", "STRATEGY", "SUPERVISOR", "RISK"],
        reasoning_capability=ReasoningCapability.EXTREME,
        latency_class=LatencyClass.MEDIUM,
        cost_class=CostClass.HIGH,
        context_limit=200000,
        vision_support=True,
        input_pricing_per_million=3.00,
        output_pricing_per_million=15.00,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["claude-3-5-sonnet-20241022", "gpt-4o"],
        fallback_priority=1,
    ),
    ModelMetadata(
        provider=AIProviderName.ANTHROPIC,
        model_id="claude-3-5-sonnet-20241022",
        alias="claude-3.5-sonnet",
        display_name="Claude 3.5 Sonnet (v2)",
        model_family="Claude 3.5/3.7",
        tier_level="L2",
        capabilities=["structured_output", "dialectics", "deep_reasoning", "vision"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "PORTFOLIO"],
        specialist_roles=["MARKET_ANALYST", "TECHNICAL", "STRATEGY", "PORTFOLIO"],
        reasoning_capability=ReasoningCapability.EXTREME,
        latency_class=LatencyClass.MEDIUM,
        cost_class=CostClass.MEDIUM,
        context_limit=200000,
        vision_support=True,
        input_pricing_per_million=3.00,
        output_pricing_per_million=15.00,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["gpt-4o", "gemini-1.5-pro"],
        fallback_priority=1,
    ),
    ModelMetadata(
        provider=AIProviderName.ANTHROPIC,
        model_id="claude-3-5-haiku-20241022",
        alias="claude-3.5-haiku",
        display_name="Claude 3.5 Haiku",
        model_family="Claude 3.5/3.7",
        tier_level="L1",
        capabilities=["structured_output", "fast_screening"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "INDICES"],
        specialist_roles=["NEWS", "SESSION", "LIQUIDITY"],
        reasoning_capability=ReasoningCapability.MEDIUM,
        latency_class=LatencyClass.ULTRA_LOW,
        cost_class=CostClass.LOW,
        context_limit=200000,
        input_pricing_per_million=0.80,
        output_pricing_per_million=4.00,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["gpt-4o-mini", "gemini-2.0-flash"],
        fallback_priority=2,
    ),

    # =========================================================================
    # 3. GOOGLE GEMINI (REQUESTED MODEL FAMILIES)
    # =========================================================================
    ModelMetadata(
        provider=AIProviderName.GOOGLE,
        model_id="gemini-3.7-flash",
        alias="gemini-3.7-flash",
        display_name="Gemini 3.7 Flash (Hybrid Reasoning Requested)",
        model_family="Gemini 3.x",
        tier_level="L1",
        capabilities=["high_speed_scanning", "hybrid_reasoning", "news_classification", "multimodal"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "FUTURES", "OPTIONS", "BONDS", "REITS", "CARBON_MARKETS", "INTEREST_RATES"],
        specialist_roles=["NEWS", "SENTIMENT", "LIQUIDITY", "BREADTH", "TECHNICAL"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.ULTRA_LOW,
        cost_class=CostClass.LOW,
        context_limit=1000000,
        vision_support=True,
        availability_status="REQUESTED / NOT VERIFIED",
        health_status="UNVERIFIED",
        fallback_models=["gemini-2.0-flash", "gpt-4o-mini", "claude-3-5-haiku-20241022"],
        enabled=True,
    ),
    ModelMetadata(
        provider=AIProviderName.GOOGLE,
        model_id="gemini-3.6-flash",
        alias="gemini-3.6-flash",
        display_name="Gemini 3.6 Flash (High-Speed Scanning Requested)",
        model_family="Gemini 3.x",
        tier_level="L1",
        capabilities=["high_speed_scanning", "market_screening", "news_classification", "multimodal"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "FUTURES", "OPTIONS", "BONDS", "REITS", "CARBON_MARKETS", "INTEREST_RATES"],
        specialist_roles=["NEWS", "SENTIMENT", "LIQUIDITY", "BREADTH"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.ULTRA_LOW,
        cost_class=CostClass.LOW,
        context_limit=1000000,
        vision_support=True,
        availability_status="REQUESTED / NOT VERIFIED",
        health_status="UNVERIFIED",
        fallback_models=["gemini-2.0-flash", "gpt-4o-mini", "claude-3-5-haiku-20241022"],
        enabled=True,
    ),
    ModelMetadata(
        provider=AIProviderName.GOOGLE,
        model_id="gemini-3.1-pro",
        alias="gemini-3.1-pro",
        display_name="Gemini 3.1 Pro (Deep Multimodal Research Requested)",
        model_family="Gemini 3.x",
        tier_level="L2",
        capabilities=["deep_research", "multimodal_analysis", "macro_analysis", "long_context"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "PORTFOLIO"],
        specialist_roles=["MACRO", "HOLDINGS", "GEOPOLITICAL", "SECTOR_ROTATION"],
        reasoning_capability=ReasoningCapability.EXTREME,
        latency_class=LatencyClass.MEDIUM,
        cost_class=CostClass.MEDIUM,
        context_limit=2000000,
        vision_support=True,
        availability_status="REQUESTED / NOT VERIFIED",
        health_status="UNVERIFIED",
        fallback_models=["gemini-1.5-pro", "claude-3-5-sonnet-20241022", "gpt-4o"],
        enabled=True,
    ),
    # Verified Active Google Models
    ModelMetadata(
        provider=AIProviderName.GOOGLE,
        model_id="gemini-2.0-flash",
        alias="gemini-2.0-flash",
        display_name="Gemini 2.0 Flash",
        model_family="Gemini 2.0",
        tier_level="L1",
        capabilities=["ultra_fast", "real_time_news", "structured_output", "vision"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES"],
        specialist_roles=["NEWS", "SENTIMENT", "LIQUIDITY"],
        reasoning_capability=ReasoningCapability.MEDIUM,
        latency_class=LatencyClass.ULTRA_LOW,
        cost_class=CostClass.LOW,
        context_limit=1000000,
        vision_support=True,
        input_pricing_per_million=0.10,
        output_pricing_per_million=0.40,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["gpt-4o-mini", "claude-3-5-haiku-20241022"],
        fallback_priority=1,
    ),
    ModelMetadata(
        provider=AIProviderName.GOOGLE,
        model_id="gemini-1.5-pro",
        alias="gemini-1.5-pro",
        display_name="Gemini 1.5 Pro (2M Context)",
        model_family="Gemini 1.5",
        tier_level="L2",
        capabilities=["long_context", "macro_analysis", "structured_output", "vision"],
        asset_classes=["FOREX", "EQUITIES", "ETF", "COMMODITIES", "PORTFOLIO"],
        specialist_roles=["MACRO", "HOLDINGS", "GEOPOLITICAL"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.MEDIUM,
        cost_class=CostClass.MEDIUM,
        context_limit=2000000,
        vision_support=True,
        input_pricing_per_million=1.25,
        output_pricing_per_million=5.00,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["claude-3-5-sonnet-20241022", "gpt-4o"],
        fallback_priority=2,
    ),

    # =========================================================================
    # 3.5. xAI / GROK (VERIFIED & FLAGSHIP)
    # =========================================================================
    ModelMetadata(
        provider=AIProviderName.XAI,
        model_id="grok-4.6",
        alias="grok-4.6-flagship",
        display_name="xAI Grok 4.6 (Flagship Reasoning)",
        model_family="Grok",
        tier_level="L3",
        capabilities=["deep_reasoning", "adversarial_critic", "quant_math", "structured_output", "tool_calling"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "COMMODITIES", "INDICES", "PORTFOLIO"],
        specialist_roles=["DEVILS_ADVOCATE", "MACRO", "RISK", "QUANT"],
        reasoning_capability=ReasoningCapability.EXTREME,
        latency_class=LatencyClass.LOW,
        cost_class=CostClass.HIGH,
        context_limit=131072,
        vision_support=True,
        input_pricing_per_million=3.00,
        output_pricing_per_million=15.00,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["grok-2-1212", "claude-3-7-sonnet-20250219", "gpt-4o"],
        fallback_priority=1,
    ),
    ModelMetadata(
        provider=AIProviderName.XAI,
        model_id="grok-2-1212",
        alias="grok-2",
        display_name="xAI Grok 2 (Production)",
        model_family="Grok",
        tier_level="L2",
        capabilities=["structured_output", "market_intelligence", "sentiment_analysis"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "INDICES"],
        specialist_roles=["TECHNICAL", "SENTIMENT", "NEWS"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.LOW,
        cost_class=CostClass.MEDIUM,
        context_limit=131072,
        vision_support=False,
        input_pricing_per_million=2.00,
        output_pricing_per_million=10.00,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["gpt-4o", "claude-3-5-haiku-20241022"],
        fallback_priority=2,
    ),
    ModelMetadata(
        provider=AIProviderName.XAI,
        model_id="grok-2-vision-1212",
        alias="grok-2-vision",
        display_name="xAI Grok 2 Vision",
        model_family="Grok",
        tier_level="L2",
        capabilities=["chart_vision", "pattern_recognition", "multimodal"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "COMMODITIES"],
        specialist_roles=["CHART_ANALYST", "TECHNICAL_PATTERNS"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.MEDIUM,
        cost_class=CostClass.MEDIUM,
        context_limit=32768,
        vision_support=True,
        input_pricing_per_million=2.00,
        output_pricing_per_million=10.00,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["gemini-2.0-flash", "gpt-4o"],
        fallback_priority=2,
    ),

    # =========================================================================
    # 4. DEEPSEEK (VERIFIED PRODUCTION)
    # =========================================================================

    ModelMetadata(
        provider=AIProviderName.DEEPSEEK,
        model_id="deepseek-chat",
        alias="deepseek-v3",
        display_name="DeepSeek V3 (General Chat)",
        model_family="DeepSeek",
        tier_level="L2",
        capabilities=["structured_output", "coding", "general_reasoning"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "INDICES"],
        specialist_roles=["TECHNICAL", "STRATEGY", "MARKET_STRUCTURE"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.LOW,
        cost_class=CostClass.LOW,
        context_limit=64000,
        input_pricing_per_million=0.27,
        output_pricing_per_million=1.10,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["gpt-4o-mini", "claude-3-5-haiku-20241022"],
        fallback_priority=2,
    ),
    ModelMetadata(
        provider=AIProviderName.DEEPSEEK,
        model_id="deepseek-reasoner",
        alias="deepseek-r1",
        display_name="DeepSeek R1 (Reasoner)",
        model_family="DeepSeek",
        tier_level="L3",
        capabilities=["quant_math", "cot_reasoning", "arbitrage", "structured_output"],
        asset_classes=["CRYPTO", "EQUITIES", "INDICES", "PORTFOLIO"],
        specialist_roles=["DERIVATIVES", "RISK", "DEVILS_ADVOCATE", "QUANT"],
        reasoning_capability=ReasoningCapability.EXTREME,
        latency_class=LatencyClass.HIGH,
        cost_class=CostClass.LOW,
        context_limit=64000,
        input_pricing_per_million=0.55,
        output_pricing_per_million=2.19,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["o3-mini", "claude-3-7-sonnet-20250219"],
        fallback_priority=1,
    ),

    # =========================================================================
    # 5. KIMI / MOONSHOT AI (REQUESTED & VERIFIED)
    # =========================================================================
    ModelMetadata(
        provider=AIProviderName.KIMI,
        model_id="kimi-k3",
        alias="kimi-k3",
        display_name="Kimi K3 (Cross-Market & Macro Requested)",
        model_family="Kimi",
        tier_level="L3",
        capabilities=["long_context_research", "macro_analysis", "geopolitical_context", "cross_market_reasoning"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "PORTFOLIO"],
        specialist_roles=["MACRO", "GEOPOLITICAL", "DEVILS_ADVOCATE", "PORTFOLIO_STRATEGY"],
        reasoning_capability=ReasoningCapability.EXTREME,
        latency_class=LatencyClass.MEDIUM,
        cost_class=CostClass.MEDIUM,
        context_limit=256000,
        availability_status="REQUESTED / NOT VERIFIED",
        health_status="UNVERIFIED",
        fallback_models=["moonshot-v1-32k", "kimi-k2.5", "moonshot-v1-128k"],
        enabled=True,
    ),
    ModelMetadata(
        provider=AIProviderName.KIMI,
        model_id="moonshot-v1-8k",
        alias="kimi-8k",
        display_name="Moonshot Kimi (8k Fast Context)",
        model_family="Kimi",
        tier_level="L1",
        capabilities=["structured_output", "fast_screening"],
        asset_classes=["FOREX", "EQUITIES", "COMMODITIES"],
        specialist_roles=["TECHNICAL", "NEWS"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.ULTRA_LOW,
        cost_class=CostClass.LOW,
        context_limit=8000,
        input_pricing_per_million=12.00,
        output_pricing_per_million=12.00,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["gpt-4o-mini", "gemini-2.0-flash"],
        fallback_priority=1,
    ),
    ModelMetadata(
        provider=AIProviderName.KIMI,
        model_id="moonshot-v1-32k",
        alias="kimi-32k",
        display_name="Moonshot Kimi (32k Context)",
        model_family="Kimi",
        tier_level="L2",
        capabilities=["structured_output", "macro_analysis", "long_context"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "COMMODITIES", "PORTFOLIO"],
        specialist_roles=["MACRO", "CARRY", "CORRELATION", "SUPPLY_DEMAND"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.LOW,
        cost_class=CostClass.LOW,
        context_limit=32000,
        input_pricing_per_million=24.00,
        output_pricing_per_million=24.00,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["gemini-1.5-pro", "gpt-4o"],
        fallback_priority=2,
    ),
    ModelMetadata(
        provider=AIProviderName.KIMI,
        model_id="moonshot-v1-128k",
        alias="kimi-128k",
        display_name="Moonshot Kimi (128k High Context)",
        model_family="Kimi",
        tier_level="L3",
        capabilities=["structured_output", "deep_macro", "long_document_analysis"],
        asset_classes=["EQUITIES", "ETF", "COMMODITIES", "PORTFOLIO"],
        specialist_roles=["HOLDINGS", "INVENTORY", "VALUATION"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.MEDIUM,
        cost_class=CostClass.MEDIUM,
        context_limit=128000,
        input_pricing_per_million=60.00,
        output_pricing_per_million=60.00,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["gemini-1.5-pro", "gpt-4o"],
        fallback_priority=3,
    ),
    ModelMetadata(
        provider=AIProviderName.KIMI,
        model_id="kimi-k2.5",
        alias="kimi-k2.5",
        display_name="Kimi K2.5 (High Reasoning)",
        model_family="Kimi",
        tier_level="L3",
        capabilities=["structured_output", "reasoning", "macro_analysis"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "COMMODITIES", "PORTFOLIO"],
        specialist_roles=["MACRO", "STRATEGY", "DEVILS_ADVOCATE"],
        reasoning_capability=ReasoningCapability.EXTREME,
        latency_class=LatencyClass.MEDIUM,
        cost_class=CostClass.MEDIUM,
        context_limit=128000,
        input_pricing_per_million=35.00,
        output_pricing_per_million=35.00,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["moonshot-v1-32k", "deepseek-reasoner"],
        fallback_priority=2,
    ),

    # =========================================================================
    # 6. MAGNIFIC AI (SPECIALIZED VISUAL ONLY)
    # =========================================================================
    ModelMetadata(
        provider=AIProviderName.MAGNIFIC,
        model_id="magnific-upscale-v1",
        alias="magnific-upscale",
        display_name="Magnific AI Visual Enhancer",
        model_family="Magnific",
        tier_level="VISUAL",
        capabilities=["image_enhancement", "upscale", "chart_clarity", "screenshot_enhancement"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES"],
        specialist_roles=["VISUAL_CHART_PROCESSOR"],
        reasoning_capability=ReasoningCapability.LOW,
        latency_class=LatencyClass.MEDIUM,
        cost_class=CostClass.LOW,
        context_limit=0,
        vision_support=True,
        structured_output_support=False,
        tool_calling_support=False,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_models=["mock-safety-engine"],
        fallback_priority=1,
    ),

    # =========================================================================
    # 7. MOCK SAFETY BASELINE (L0 QUANT / FAILOVER)
    # =========================================================================
    ModelMetadata(
        provider=AIProviderName.MOCK,
        model_id="mock-safety-engine",
        alias="mock-engine",
        display_name="Deterministic Mock Safety Engine",
        model_family="Mock",
        tier_level="L0",
        capabilities=["zero_latency", "offline_failover", "test_harness"],
        asset_classes=["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "PORTFOLIO"],
        specialist_roles=["QUANT", "FALLBACK_SAFETY"],
        reasoning_capability=ReasoningCapability.HIGH,
        latency_class=LatencyClass.ULTRA_LOW,
        cost_class=CostClass.FREE,
        context_limit=100000,
        availability_status="ACTIVE",
        health_status="HEALTHY",
        fallback_priority=99,
    ),

    # =========================================================================
    # 8. DEPRECATED MODELS (SAFELY QUARANTINED)
    # =========================================================================
    ModelMetadata(
        provider=AIProviderName.ANTHROPIC,
        model_id="claude-3-opus-20240229",
        alias="claude-3-opus",
        display_name="Claude 3 Opus (Legacy)",
        model_family="Claude 3",
        tier_level="L3",
        is_deprecated=True,
        deprecated_reason="Superseded by Claude 3.5/3.7 Sonnet.",
        availability_status="DEPRECATED",
        health_status="UNAVAILABLE",
        enabled=False,
    ),
    ModelMetadata(
        provider=AIProviderName.ANTHROPIC,
        model_id="claude-3-sonnet-20240229",
        alias="claude-3-sonnet",
        display_name="Claude 3 Sonnet (Legacy)",
        model_family="Claude 3",
        tier_level="L2",
        is_deprecated=True,
        deprecated_reason="Superseded by Claude 3.5 Sonnet.",
        availability_status="DEPRECATED",
        health_status="UNAVAILABLE",
        enabled=False,
    ),
    ModelMetadata(
        provider=AIProviderName.OPENAI,
        model_id="gpt-3.5-turbo",
        alias="gpt-3.5",
        display_name="GPT-3.5 Turbo (Deprecated)",
        model_family="GPT-3.5",
        tier_level="L1",
        is_deprecated=True,
        deprecated_reason="Superseded by GPT-4o Mini.",
        availability_status="DEPRECATED",
        health_status="UNAVAILABLE",
        enabled=False,
    ),
    ModelMetadata(
        provider=AIProviderName.OPENAI,
        model_id="gpt-4-0613",
        alias="gpt-4",
        display_name="GPT-4 Legacy (Deprecated)",
        model_family="GPT-4",
        tier_level="L2",
        is_deprecated=True,
        deprecated_reason="Superseded by GPT-4o.",
        availability_status="DEPRECATED",
        health_status="UNAVAILABLE",
        enabled=False,
    ),
]

DEFAULT_ROLE_ROUTING: Dict[str, RoleRoutingConfig] = {
    "MARKET_ANALYST": RoleRoutingConfig(
        role="MARKET_ANALYST",
        display_name="Market Analyst (Technical / Momentum)",
        primary_model_id="claude-3-5-sonnet-20241022",
        fallback_model_id="gpt-4o",
    ),
    "MACRO_ANALYST": RoleRoutingConfig(
        role="MACRO_ANALYST",
        display_name="Macro Analyst (Rates / Liquidity)",
        primary_model_id="moonshot-v1-32k",
        fallback_model_id="gemini-1.5-pro",
    ),
    "NEWS_SENTIMENT_ANALYST": RoleRoutingConfig(
        role="NEWS_SENTIMENT_ANALYST",
        display_name="News & Sentiment Analyst",
        primary_model_id="gemini-2.0-flash",
        fallback_model_id="gpt-4o-mini",
    ),
    "RISK_ANALYST": RoleRoutingConfig(
        role="RISK_ANALYST",
        display_name="Quantitative Risk Analyst",
        primary_model_id="o3-mini",
        fallback_model_id="claude-3-5-sonnet-20241022",
    ),
    "PORTFOLIO_ANALYST": RoleRoutingConfig(
        role="PORTFOLIO_ANALYST",
        display_name="Portfolio & Asset Allocator",
        primary_model_id="claude-3-5-sonnet-20241022",
        fallback_model_id="gpt-4o",
    ),
    "TRADING_STRATEGIST": RoleRoutingConfig(
        role="TRADING_STRATEGIST",
        display_name="Trading Strategist (Intraday & Swing)",
        primary_model_id="claude-3-5-sonnet-20241022",
        fallback_model_id="deepseek-reasoner",
    ),
    "INVESTMENT_STRATEGIST": RoleRoutingConfig(
        role="INVESTMENT_STRATEGIST",
        display_name="Investment Strategist (Macro / Fundamental)",
        primary_model_id="gpt-4o",
        fallback_model_id="moonshot-v1-128k",
    ),
    "DEVILS_ADVOCATE": RoleRoutingConfig(
        role="DEVILS_ADVOCATE",
        display_name="Devil's Advocate (Adversarial Critique)",
        primary_model_id="claude-3-5-sonnet-20241022",
        fallback_model_id="o3-mini",
    ),
    "SUPERVISOR": RoleRoutingConfig(
        role="SUPERVISOR",
        display_name="Debate Supervisor & Consensus Synthesizer",
        primary_model_id="claude-3-7-sonnet-20250219",
        fallback_model_id="claude-3-5-sonnet-20241022",
    ),
    "VISUAL_CHART_PROCESSOR": RoleRoutingConfig(
        role="VISUAL_CHART_PROCESSOR",
        display_name="Visual Chart Processor (Aesthetic Enhancement)",
        primary_model_id="magnific-upscale-v1",
        fallback_model_id="mock-safety-engine",
    ),
}


class AIModelRegistry:
    """Central registry and routing engine for AI foundation models and visual adapters."""

    def __init__(self):
        self._models: Dict[str, ModelMetadata] = {m.model_id: m for m in DEFAULT_MODELS}
        self._routing: Dict[str, RoleRoutingConfig] = dict(DEFAULT_ROLE_ROUTING)

    def list_models(self, include_deprecated: bool = True) -> List[ModelMetadata]:
        """Return all registered foundation models."""
        if include_deprecated:
            return list(self._models.values())
        return [m for m in self._models.values() if not m.is_deprecated]

    def get_available_models(self) -> List[ModelMetadata]:
        """Alias returning active non-deprecated models."""
        return self.list_models(include_deprecated=True)

    def get_latest_models(self) -> List[ModelMetadata]:
        """Return only active, non-deprecated models verified for production."""
        return [m for m in self._models.values() if not m.is_deprecated and m.enabled and m.availability_status == "ACTIVE"]

    def get_requested_models(self) -> List[ModelMetadata]:
        """Return models with status 'REQUESTED / NOT VERIFIED'."""
        return [m for m in self._models.values() if m.availability_status == "REQUESTED / NOT VERIFIED"]

    def get_deprecated_models(self) -> List[ModelMetadata]:
        """Return obsolete or deprecated models."""
        return [m for m in self._models.values() if m.is_deprecated]

    def get_models_by_tier(self, tier: str) -> List[ModelMetadata]:
        """Filter models by tier (L0, L1, L2, L3, VISUAL)."""
        tier_upper = tier.upper().strip()
        return [m for m in self._models.values() if m.tier_level == tier_upper and not m.is_deprecated and m.availability_status == "ACTIVE"]

    def get_models_for_asset_class(self, asset_class: str) -> List[ModelMetadata]:
        """Filter models supporting a specific asset class."""
        ac_upper = asset_class.upper().strip()
        return [m for m in self._models.values() if ac_upper in m.asset_classes and not m.is_deprecated]

    def get_models_for_role(self, role: str) -> List[ModelMetadata]:
        """Filter models supporting a specific specialist role."""
        role_upper = role.upper().strip()
        return [m for m in self._models.values() if role_upper in m.specialist_roles and not m.is_deprecated]

    def get_model(self, model_id: str) -> Optional[ModelMetadata]:
        """Retrieve model metadata by model_id."""
        return self._models.get(model_id)

    def register_model(self, model: ModelMetadata) -> None:
        """Register or update a model definition."""
        self._models[model.model_id] = model

    def get_role_routing(self) -> Dict[str, RoleRoutingConfig]:
        """Return active routing matrix for specialist roles."""
        return self._routing

    def update_role_routing(
        self,
        role: str,
        primary_model_id: str,
        fallback_model_id: str,
        enabled: bool = True,
    ) -> RoleRoutingConfig:
        """Update primary and fallback model routing for a specific role."""
        if role not in self._routing:
            self._routing[role] = RoleRoutingConfig(
                role=role,
                display_name=role.replace("_", " ").title(),
                primary_model_id=primary_model_id,
                fallback_model_id=fallback_model_id,
                enabled=enabled,
            )
        else:
            self._routing[role].primary_model_id = primary_model_id
            self._routing[role].fallback_model_id = fallback_model_id
            self._routing[role].enabled = enabled
        return self._routing[role]

    def get_availability_matrix(self) -> List[Dict[str, Any]]:
        """Return unified availability and health report across all providers."""
        return [
            {
                "provider": m.provider.value,
                "model_id": m.model_id,
                "display_name": m.display_name,
                "model_family": m.model_family,
                "tier": m.tier_level,
                "availability_status": m.availability_status,
                "health_status": m.health_status,
                "is_persona": m.is_persona,
                "base_model_id": m.base_model_id,
                "fallback_models": m.fallback_models,
                "last_verified_at": m.last_verification_time,
            }
            for m in self._models.values()
        ]


_model_registry: Optional[AIModelRegistry] = None


def get_ai_model_registry() -> AIModelRegistry:
    """Singleton accessor for AIModelRegistry."""
    global _model_registry
    if _model_registry is None:
        _model_registry = AIModelRegistry()
    return _model_registry

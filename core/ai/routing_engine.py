"""Alpha Trading 305 - Cost-Aware AI Multi-Model Role Routing Engine.

Defines 3 operational routing profiles:
1. ECONOMY: Low-cost models (GPT-5.6 Luna, Gemini Flash-Lite, DeepSeek V4 Flash), zero-token quant fallback.
2. BALANCED: Multi-provider specialists (Gemini 3.7 Flash, Claude Sonnet 5, DeepSeek Pro, Grok 4.6), premium judge for tiebreakers.
3. MAXIMUM_ANALYSIS: Flagship models (GPT-5.6 Sol, Claude Opus 5, Claude Fable 5, Grok 4.6), multi-round adversarial critique.
"""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class RoutingTier(str, Enum):
    ECONOMY = "ECONOMY"
    BALANCED = "BALANCED"
    MAXIMUM_ANALYSIS = "MAXIMUM_ANALYSIS"


class RoleRoutingAssignment(BaseModel):
    role_name: str
    primary_model_id: str
    backup_model_id: str
    provider_id: str
    reasoning_effort: str = "medium"
    max_cost_ceiling_usd: float = 0.01
    weight: float = 1.0


class RoutingProfile(BaseModel):
    tier: RoutingTier
    name: str
    description: str
    max_cost_per_analysis_usd: float
    max_daily_budget_usd: float
    zero_token_fallback: bool
    debate_rounds: int
    assignments: Dict[str, RoleRoutingAssignment]


class CostAwareRoutingEngine:
    """Manages role-to-model assignments with strict budget caps and failovers."""

    def __init__(self):
        self.profiles: Dict[RoutingTier, RoutingProfile] = self._build_default_profiles()

    def _build_default_profiles(self) -> Dict[RoutingTier, RoutingProfile]:
        # 1. ECONOMY PROFILE
        economy = RoutingProfile(
            tier=RoutingTier.ECONOMY,
            name="Economy Profile (Zero-Cost & High-Speed Focus)",
            description="Prioritizes ultra-low-cost and fast models with zero-token quant fallback.",
            max_cost_per_analysis_usd=0.005,
            max_daily_budget_usd=10.0,
            zero_token_fallback=True,
            debate_rounds=1,
            assignments={
                "TASK_ROUTER": RoleRoutingAssignment(role_name="TASK_ROUTER", primary_model_id="gpt-5.6-luna", backup_model_id="gemini-3.5-flash-lite", provider_id="openai", reasoning_effort="low", max_cost_ceiling_usd=0.0005, weight=0.8),
                "MARKET_DATA_ANALYST": RoleRoutingAssignment(role_name="MARKET_DATA_ANALYST", primary_model_id="deepseek-v4-flash", backup_model_id="gemini-3.5-flash-lite", provider_id="deepseek", reasoning_effort="low", max_cost_ceiling_usd=0.0005, weight=1.0),
                "QUANTITATIVE_ANALYST": RoleRoutingAssignment(role_name="QUANTITATIVE_ANALYST", primary_model_id="deepseek-v4-flash", backup_model_id="gpt-5.6-luna", provider_id="deepseek", reasoning_effort="low", max_cost_ceiling_usd=0.0008, weight=1.2),
                "MACRO_ANALYST": RoleRoutingAssignment(role_name="MACRO_ANALYST", primary_model_id="gemini-3.5-flash-lite", backup_model_id="gpt-5.6-luna", provider_id="gemini", reasoning_effort="low", max_cost_ceiling_usd=0.0005, weight=0.9),
                "NEWS_SENTIMENT_ANALYST": RoleRoutingAssignment(role_name="NEWS_SENTIMENT_ANALYST", primary_model_id="gemini-3.5-flash-lite", backup_model_id="deepseek-v4-flash", provider_id="gemini", reasoning_effort="low", max_cost_ceiling_usd=0.0005, weight=0.9),
                "RISK_ANALYST": RoleRoutingAssignment(role_name="RISK_ANALYST", primary_model_id="deepseek-v4-pro", backup_model_id="gpt-5.6-luna", provider_id="deepseek", reasoning_effort="medium", max_cost_ceiling_usd=0.0015, weight=1.5),
                "ADVERSARIAL_CRITIC": RoleRoutingAssignment(role_name="ADVERSARIAL_CRITIC", primary_model_id="deepseek-v4-pro", backup_model_id="grok-4.6", provider_id="deepseek", reasoning_effort="medium", max_cost_ceiling_usd=0.0015, weight=1.3),
                "FINAL_JUDGE": RoleRoutingAssignment(role_name="FINAL_JUDGE", primary_model_id="gpt-5.6-terra", backup_model_id="deepseek-v4-pro", provider_id="openai", reasoning_effort="medium", max_cost_ceiling_usd=0.0020, weight=2.0),
            }
        )

        # 2. BALANCED PROFILE (Standard Production Default)
        balanced = RoutingProfile(
            tier=RoutingTier.BALANCED,
            name="Balanced Institutional Profile (Multi-Model Consensus)",
            description="Optimal balance of reasoning depth, provider diversity, and cost controls.",
            max_cost_per_analysis_usd=0.025,
            max_daily_budget_usd=35.0,
            zero_token_fallback=True,
            debate_rounds=2,
            assignments={
                "TASK_ROUTER": RoleRoutingAssignment(role_name="TASK_ROUTER", primary_model_id="claude-haiku-4-5-20251001", backup_model_id="gpt-5.6-luna", provider_id="anthropic", reasoning_effort="low", max_cost_ceiling_usd=0.001, weight=1.0),
                "MARKET_DATA_ANALYST": RoleRoutingAssignment(role_name="MARKET_DATA_ANALYST", primary_model_id="gemini-3.7-flash", backup_model_id="deepseek-v4-flash", provider_id="gemini", reasoning_effort="medium", max_cost_ceiling_usd=0.002, weight=1.2),
                "QUANTITATIVE_ANALYST": RoleRoutingAssignment(role_name="QUANTITATIVE_ANALYST", primary_model_id="deepseek-v4-pro", backup_model_id="gpt-5.6-terra", provider_id="deepseek", reasoning_effort="high", max_cost_ceiling_usd=0.004, weight=1.5),
                "MACRO_ANALYST": RoleRoutingAssignment(role_name="MACRO_ANALYST", primary_model_id="claude-sonnet-5", backup_model_id="gpt-5.6-terra", provider_id="anthropic", reasoning_effort="medium", max_cost_ceiling_usd=0.005, weight=1.4),
                "NEWS_SENTIMENT_ANALYST": RoleRoutingAssignment(role_name="NEWS_SENTIMENT_ANALYST", primary_model_id="gemini-3.7-flash", backup_model_id="grok-4.6", provider_id="gemini", reasoning_effort="low", max_cost_ceiling_usd=0.002, weight=1.1),
                "RISK_ANALYST": RoleRoutingAssignment(role_name="RISK_ANALYST", primary_model_id="claude-opus-5", backup_model_id="gpt-5.6-sol", provider_id="anthropic", reasoning_effort="high", max_cost_ceiling_usd=0.008, weight=1.8),
                "ADVERSARIAL_CRITIC": RoleRoutingAssignment(role_name="ADVERSARIAL_CRITIC", primary_model_id="grok-4.6", backup_model_id="deepseek-v4-pro", provider_id="xai", reasoning_effort="high", max_cost_ceiling_usd=0.006, weight=1.6),
                "FINAL_JUDGE": RoleRoutingAssignment(role_name="FINAL_JUDGE", primary_model_id="gpt-5.6-sol", backup_model_id="claude-opus-5", provider_id="openai", reasoning_effort="high", max_cost_ceiling_usd=0.012, weight=2.5),
            }
        )

        # 3. MAXIMUM ANALYSIS PROFILE (Flagship Council)
        maximum = RoutingProfile(
            tier=RoutingTier.MAXIMUM_ANALYSIS,
            name="Maximum Analysis Council (High-Conviction & Flagship)",
            description="Deploys the highest capability reasoning models for exceptional market events.",
            max_cost_per_analysis_usd=0.080,
            max_daily_budget_usd=100.0,
            zero_token_fallback=False,
            debate_rounds=3,
            assignments={
                "TASK_ROUTER": RoleRoutingAssignment(role_name="TASK_ROUTER", primary_model_id="gpt-5.6-terra", backup_model_id="claude-sonnet-5", provider_id="openai", reasoning_effort="medium", max_cost_ceiling_usd=0.004, weight=1.0),
                "MARKET_DATA_ANALYST": RoleRoutingAssignment(role_name="MARKET_DATA_ANALYST", primary_model_id="gemini-3.7-flash", backup_model_id="deepseek-v4-pro", provider_id="gemini", reasoning_effort="high", max_cost_ceiling_usd=0.005, weight=1.3),
                "QUANTITATIVE_ANALYST": RoleRoutingAssignment(role_name="QUANTITATIVE_ANALYST", primary_model_id="deepseek-v4-pro", backup_model_id="gpt-5.6-sol", provider_id="deepseek", reasoning_effort="high", max_cost_ceiling_usd=0.008, weight=1.6),
                "MACRO_ANALYST": RoleRoutingAssignment(role_name="MACRO_ANALYST", primary_model_id="claude-opus-5", backup_model_id="gpt-5.6-sol", provider_id="anthropic", reasoning_effort="high", max_cost_ceiling_usd=0.015, weight=1.7),
                "NEWS_SENTIMENT_ANALYST": RoleRoutingAssignment(role_name="NEWS_SENTIMENT_ANALYST", primary_model_id="grok-4.6", backup_model_id="gemini-3.7-flash", provider_id="xai", reasoning_effort="high", max_cost_ceiling_usd=0.008, weight=1.4),
                "RISK_ANALYST": RoleRoutingAssignment(role_name="RISK_ANALYST", primary_model_id="claude-fable-5", backup_model_id="gpt-5.6-sol", provider_id="anthropic", reasoning_effort="high", max_cost_ceiling_usd=0.020, weight=2.0),
                "ADVERSARIAL_CRITIC": RoleRoutingAssignment(role_name="ADVERSARIAL_CRITIC", primary_model_id="grok-4.6", backup_model_id="claude-opus-5", provider_id="xai", reasoning_effort="high", max_cost_ceiling_usd=0.010, weight=1.8),
                "FINAL_JUDGE": RoleRoutingAssignment(role_name="FINAL_JUDGE", primary_model_id="gpt-5.6-sol", backup_model_id="claude-fable-5", provider_id="openai", reasoning_effort="high", max_cost_ceiling_usd=0.025, weight=3.0),
            }
        )

        return {
            RoutingTier.ECONOMY: economy,
            RoutingTier.BALANCED: balanced,
            RoutingTier.MAXIMUM_ANALYSIS: maximum,
        }

    def get_profile(self, tier: RoutingTier) -> RoutingProfile:
        return self.profiles.get(tier, self.profiles[RoutingTier.BALANCED])

    def get_assignment_for_role(self, role: str, tier: RoutingTier = RoutingTier.BALANCED) -> RoleRoutingAssignment:
        profile = self.get_profile(tier)
        return profile.assignments.get(role, profile.assignments.get("FINAL_JUDGE"))

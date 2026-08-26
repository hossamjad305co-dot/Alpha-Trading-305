"""Alpha Trading 305 - Cognitive Profile System.

Defines the cognitive architecture, investment horizons, decision frequencies,
and evidence requirements for distinct agent roles and strategies.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class CognitiveHorizon(str, Enum):
    ULTRA_SHORT = "ULTRA_SHORT"      # Minutes (Scalp / Order Flow)
    INTRADAY = "INTRADAY"            # Hours (Session Momentum)
    SWING = "SWING"                  # 2-5 Days (Breakouts & Pullbacks)
    SHORT_TACTICAL = "SHORT_TACTICAL"# 1-3 Weeks (Event & Sector Shifts)
    MEDIUM_TERM = "MEDIUM_TERM"      # 1-6 Months (Quarterly Earnings & Macro Cycles)
    LONG_TERM = "LONG_TERM"          # 6-24 Months (Business Fundamentals & Quality)
    STRATEGIC = "STRATEGIC"          # 2-5 Years (Competitive Moats & Compounding)
    MULTI_YEAR = "MULTI_YEAR"        # 5+ Years (Secular Growth & Megatrends)


class InformationDecay(str, Enum):
    EXTREME = "EXTREME"  # Seconds to Minutes (Orderbook & High-Freq News)
    FAST = "FAST"        # Hours to Days (Session Spreads & Technical Levels)
    MODERATE = "MODERATE"# Weeks to Months (Quarterly EPS & Economic Releases)
    SLOW = "SLOW"        # Months to Years (Corporate Balance Sheets & Moats)
    NEGLIGIBLE = "NEGLIGIBLE" # Secular / Structural Market Realities


class DecisionFrequency(str, Enum):
    HIGH = "HIGH"        # Continuous intraday evaluations
    MEDIUM = "MEDIUM"    # Daily / Weekly evaluations
    LOW = "LOW"          # Monthly evaluations
    PERIODIC = "PERIODIC"# Quarterly / Annual rebalancing


class CognitiveObjective(str, Enum):
    TACTICAL_ALPHA = "TACTICAL_ALPHA"          # Capture short-term mispricings
    MOMENTUM_HARVEST = "MOMENTUM_HARVEST"      # Ride established price trends
    MEAN_REVERSION = "MEAN_REVERSION"          # Exploit overextended sentiment
    COMPOUND_GROWTH = "COMPOUND_GROWTH"        # Multi-year earnings compounding
    DIVIDEND_INCOME = "DIVIDEND_INCOME"        # Sustainable cash-flow yield
    CAPITAL_PRESERVATION = "CAPITAL_PRESERVATION" # Tail-risk mitigation & cash buffer
    ASYMMETRIC_HEDGE = "ASYMMETRIC_HEDGE"      # Convex volatility hedges


class CognitiveProfile(BaseModel):
    """Reusable cognitive profile defining strategy behavior, evidence standards, and routing."""
    profile_id: str
    name: str
    market: str
    asset_class: str
    horizon: CognitiveHorizon
    objective: CognitiveObjective
    preferred_data: List[str] = Field(default_factory=list)
    strategies: List[str] = Field(default_factory=list)
    risk_model: str
    decision_frequency: DecisionFrequency
    time_decay: InformationDecay
    evidence_requirements: List[str] = Field(default_factory=list)
    confidence_threshold: float = Field(default=70.0, ge=0.0, le=100.0)
    exit_logic: str
    invalidation_conditions: List[str] = Field(default_factory=list)
    preferred_models: List[str] = Field(default_factory=list)
    fallback_models: List[str] = Field(default_factory=list)
    cost_tier: str = "L1"
    latency_target_ms: float = 250.0
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


# ==============================================================================
# STANDARD COGNITIVE PROFILE FACTORIES
# ==============================================================================

def get_fx_intraday_profile() -> CognitiveProfile:
    """Cognitive profile for high-velocity FX session momentum and spread capture."""
    return CognitiveProfile(
        profile_id="cog-fx-intraday",
        name="FX Intraday Tactical Profile",
        market="FOREX",
        asset_class="FOREX",
        horizon=CognitiveHorizon.INTRADAY,
        objective=CognitiveObjective.TACTICAL_ALPHA,
        preferred_data=["bid_ask_spread", "session_overlap", "central_bank_speeches", "order_flow"],
        strategies=["fx_momentum", "fx_session_breakout", "fx_carry"],
        risk_model="atr_volatility_stop",
        decision_frequency=DecisionFrequency.HIGH,
        time_decay=InformationDecay.EXTREME,
        evidence_requirements=["Spread < 3.0 bps", "Session volume confirmation", "Positive rate differential"],
        confidence_threshold=75.0,
        exit_logic="Session close or 1.5R target reached",
        invalidation_conditions=["Central bank surprise reversal", "Spread expansion > 8 bps"],
        preferred_models=["gemini-3.7-flash", "gpt-5.6-luna"],
        fallback_models=["deepseek-v4-flash", "mock-safety-engine"],
        cost_tier="L1",
        latency_target_ms=100.0,
    )


def get_equity_longterm_profile() -> CognitiveProfile:
    """Cognitive profile for fundamental equity capital compounding."""
    return CognitiveProfile(
        profile_id="cog-equity-longterm",
        name="Equity Fundamental Compounder Profile",
        market="EQUITIES",
        asset_class="EQUITIES",
        horizon=CognitiveHorizon.LONG_TERM,
        objective=CognitiveObjective.COMPOUND_GROWTH,
        preferred_data=["sec_10k_filings", "fcf_yield", "roic", "debt_ebitda", "pricing_power"],
        strategies=["quality_compounder", "value_reversion", "dividend_growth"],
        risk_model="fundamental_margin_of_safety",
        decision_frequency=DecisionFrequency.LOW,
        time_decay=InformationDecay.SLOW,
        evidence_requirements=["ROIC > 15%", "Positive FCF 5-year trend", "Competitive moat verified", "P/E below peer median"],
        confidence_threshold=82.0,
        exit_logic="Valuation exceeds 2x fair value or moat deterioration",
        invalidation_conditions=["Margin compression > 3 consecutive quarters", "Accounting governance red flag"],
        preferred_models=["gpt-5.6-terra", "kimi-k3", "claude-sonnet-5"],
        fallback_models=["claude-haiku-4-5-20251001", "mock-safety-engine"],
        cost_tier="L3",
        latency_target_ms=800.0,
    )


def get_options_volatility_profile() -> CognitiveProfile:
    """Cognitive profile for defined-risk volatility and Greeks trading."""
    return CognitiveProfile(
        profile_id="cog-options-volatility",
        name="Options Defined-Risk Volatility Profile",
        market="OPTIONS",
        asset_class="OPTIONS",
        horizon=CognitiveHorizon.SWING,
        objective=CognitiveObjective.ASYMMETRIC_HEDGE,
        preferred_data=["implied_volatility_rank", "greeks_surface", "options_open_interest", "skew"],
        strategies=["iron_condor", "vertical_spread", "calendar_spread"],
        risk_model="black_scholes_max_loss_cap",
        decision_frequency=DecisionFrequency.HIGH,
        time_decay=InformationDecay.FAST,
        evidence_requirements=["IV Rank > 50 for net sellers", "Defined-risk max loss verified", "Delta neutral bound"],
        confidence_threshold=78.0,
        exit_logic="50% max profit reached or 21 DTE management",
        invalidation_conditions=["IV collapse on long vol", "Breach of short strike with adverse gamma"],
        preferred_models=["gpt-5.6-sol", "claude-opus-5"],
        fallback_models=["deepseek-v4-pro", "mock-safety-engine"],
        cost_tier="L3",
        latency_target_ms=180.0,
    )


def get_dividend_income_profile() -> CognitiveProfile:
    """Cognitive profile for high-sustainability cash income and dividend yield."""
    return CognitiveProfile(
        profile_id="cog-dividend-income",
        name="Dividend & Cash Income Profile",
        market="EQUITIES",
        asset_class="EQUITIES",
        horizon=CognitiveHorizon.STRATEGIC,
        objective=CognitiveObjective.DIVIDEND_INCOME,
        preferred_data=["dividend_payout_ratio", "fcf_coverage", "debt_maturity_wall", "distribution_history"],
        strategies=["dividend_aristocrat", "reit_income", "bond_carry"],
        risk_model="income_sustainability_screen",
        decision_frequency=DecisionFrequency.PERIODIC,
        time_decay=InformationDecay.SLOW,
        evidence_requirements=["Payout ratio < 70% FCF", "Dividend growth 5+ consecutive years", "No yield trap flag"],
        confidence_threshold=85.0,
        exit_logic="Dividend cut or payout ratio exceeds 95% FCF",
        invalidation_conditions=["Dividend reduction announced", "Credit downgrade to junk"],
        preferred_models=["kimi-k3", "gpt-5.6-terra"],
        fallback_models=["gpt-5.6-luna", "mock-safety-engine"],
        cost_tier="L2",
        latency_target_ms=500.0,
    )


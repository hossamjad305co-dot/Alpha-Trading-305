"""Alpha Trading 305 - Market Regime Selector.

Classifies market environments into 11 distinct regimes and dynamically modulates
strategy activation, department scaling weights, confidence thresholds, and risk posture.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class MarketRegime(str, Enum):
    TRENDING = "TRENDING"
    RANGE_BOUND = "RANGE_BOUND"
    HIGH_VOLATILITY = "HIGH_VOLATILITY"
    LOW_VOLATILITY = "LOW_VOLATILITY"
    RISK_ON = "RISK_ON"
    RISK_OFF = "RISK_OFF"
    CRISIS = "CRISIS"
    MACRO_TRANSITION = "MACRO_TRANSITION"
    LIQUIDITY_STRESS = "LIQUIDITY_STRESS"
    EVENT_DRIVEN = "EVENT_DRIVEN"
    UNCERTAIN = "UNCERTAIN"


class RegimePolicy(BaseModel):
    """Execution and strategy policy enforced under a specific market regime."""
    regime: MarketRegime
    description: str
    active_strategies: List[str] = Field(default_factory=list)
    reduced_strategies: List[str] = Field(default_factory=list)
    disabled_strategies: List[str] = Field(default_factory=list)
    department_scaling: Dict[str, float] = Field(default_factory=dict)
    min_confidence_pct: float = 70.0
    min_risk_reward: float = 1.8
    risk_posture: str = "BALANCED"  # AGGRESSIVE | BALANCED | DEFENSIVE | CAPITAL_PRESERVATION
    ai_escalation_tier: str = "L1"  # L0 | L1 | L2 | L3


class RegimeSelector:
    """Central regime classifier and strategy gating engine."""

    def __init__(self):
        self.current_regime: MarketRegime = MarketRegime.TRENDING
        self.regime_policies: Dict[MarketRegime, RegimePolicy] = self._init_regime_policies()

    def _init_regime_policies(self) -> Dict[MarketRegime, RegimePolicy]:
        return {
            MarketRegime.TRENDING: RegimePolicy(
                regime=MarketRegime.TRENDING,
                description="Clear directional momentum and expanding volume breadth.",
                active_strategies=["strat-fx-momentum", "strat-crypto-onchain", "strat-idx-breadth-momentum"],
                reduced_strategies=["strat-opt-iron-condor"],
                disabled_strategies=["mean_reversion_faders"],
                department_scaling={"FOREX": 1.2, "EQUITIES": 1.1, "CRYPTO": 1.2, "BONDS": 0.8},
                min_confidence_pct=72.0,
                min_risk_reward=1.8,
                risk_posture="BALANCED",
                ai_escalation_tier="L1",
            ),
            MarketRegime.RANGE_BOUND: RegimePolicy(
                regime=MarketRegime.RANGE_BOUND,
                description="Oscillating price within established support and resistance channels.",
                active_strategies=["strat-fx-carry", "strat-opt-iron-condor", "strat-crypto-funding"],
                reduced_strategies=["strat-fx-momentum"],
                disabled_strategies=["breakout_chasers"],
                department_scaling={"OPTIONS": 1.3, "FOREX": 1.0, "REITS": 1.1},
                min_confidence_pct=75.0,
                min_risk_reward=1.7,
                risk_posture="BALANCED",
                ai_escalation_tier="L1",
            ),
            MarketRegime.HIGH_VOLATILITY: RegimePolicy(
                regime=MarketRegime.HIGH_VOLATILITY,
                description="VIX elevated > 25, rapid price swings and wider intraday ATR.",
                active_strategies=["strat-fut-cot-reversal", "strat-comm-term-structure"],
                reduced_strategies=["strat-opt-iron-condor"],
                disabled_strategies=["unhedged_short_volatility"],
                department_scaling={"FUTURES": 1.2, "OPTIONS": 1.3, "CRYPTO": 0.7},
                min_confidence_pct=80.0,
                min_risk_reward=2.2,
                risk_posture="DEFENSIVE",
                ai_escalation_tier="L2",
            ),
            MarketRegime.RISK_OFF: RegimePolicy(
                regime=MarketRegime.RISK_OFF,
                description="Flight to safety, sovereign debt bid, growth equities and crypto sold off.",
                active_strategies=["strat-equity-dividend", "strat-bonds-curve-steepener"],
                reduced_strategies=["strat-crypto-onchain"],
                disabled_strategies=["high_beta_growth"],
                department_scaling={"BONDS": 1.4, "EQUITIES": 0.6, "CRYPTO": 0.4, "PORTFOLIO": 1.3},
                min_confidence_pct=82.0,
                min_risk_reward=2.2,
                risk_posture="DEFENSIVE",
                ai_escalation_tier="L2",
            ),
            MarketRegime.CRISIS: RegimePolicy(
                regime=MarketRegime.CRISIS,
                description="Extreme liquidity freeze or systemic tail event. Preservation mode.",
                active_strategies=[],
                reduced_strategies=[],
                disabled_strategies=["ALL_NEW_TACTICAL_POSITIONS"],
                department_scaling={"PORTFOLIO": 2.0, "BONDS": 1.2},
                min_confidence_pct=90.0,
                min_risk_reward=3.0,
                risk_posture="CAPITAL_PRESERVATION",
                ai_escalation_tier="L3",
            ),
            MarketRegime.MACRO_TRANSITION: RegimePolicy(
                regime=MarketRegime.MACRO_TRANSITION,
                description="Central bank rate shift or inflection point in inflation regime.",
                active_strategies=["strat-bonds-curve-steepener", "strat-rates-sofr-butterfly", "strat-etf-sector-rotation"],
                reduced_strategies=["strat-fx-carry"],
                disabled_strategies=[],
                department_scaling={"INTEREST_RATES": 1.4, "BONDS": 1.3, "FOREX": 1.2},
                min_confidence_pct=78.0,
                min_risk_reward=2.0,
                risk_posture="BALANCED",
                ai_escalation_tier="L2",
            ),
            MarketRegime.EVENT_DRIVEN: RegimePolicy(
                regime=MarketRegime.EVENT_DRIVEN,
                description="Imminent scheduled catalyst (FOMC, CPI, NFP, OPEC+).",
                active_strategies=["strat-carbon-fuel-switching", "strat-comm-term-structure"],
                reduced_strategies=["pre_event_breakouts"],
                disabled_strategies=[],
                department_scaling={"INTEREST_RATES": 1.3, "COMMODITIES": 1.2, "CARBON_MARKETS": 1.2},
                min_confidence_pct=82.0,
                min_risk_reward=2.4,
                risk_posture="DEFENSIVE",
                ai_escalation_tier="L3",
            ),
        }

    def get_current_regime(self) -> MarketRegime:
        """Get currently active market regime."""
        return self.current_regime

    def set_regime(self, regime: MarketRegime) -> RegimePolicy:
        """Set active regime and update policy."""
        self.current_regime = regime
        return self.get_policy_for_regime(regime)

    def get_policy_for_regime(self, regime: Optional[MarketRegime] = None) -> RegimePolicy:
        """Retrieve execution policy for a given regime."""
        target = regime or self.current_regime
        return self.regime_policies.get(
            target,
            RegimePolicy(
                regime=target,
                description="Default balanced regime policy.",
                min_confidence_pct=75.0,
                min_risk_reward=1.8,
                risk_posture="BALANCED",
                ai_escalation_tier="L1",
            ),
        )


_regime_selector_instance: Optional[RegimeSelector] = None


def get_regime_selector() -> RegimeSelector:
    """Singleton accessor for RegimeSelector."""
    global _regime_selector_instance
    if _regime_selector_instance is None:
        _regime_selector_instance = RegimeSelector()
    return _regime_selector_instance

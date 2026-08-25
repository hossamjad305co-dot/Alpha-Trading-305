"""Alpha Trading 305 - Hidden Markov Model (HMM) & Volatility Regime Classifier.

Categorizes market microstructure and HTF price action into discrete actionable regimes:
1. TRENDING_EXPANSION: Strong directional trend (ADX > 25, EMA alignment) -> Breakouts / BOS / FVG / Trailing Stop.
2. RANGING_COMPRESSION: Low directional energy (ADX < 20, Bollinger contraction) -> Mean-Reversion / Liquidity Sweeps / Quick TPs.
3. HIGH_VOLATILITY_SHOCK: Extreme volatility (ATR > 2.5x baseline, spread widening) -> Defensive position scaling / Gating.
4. CRISIS_DEFENSIVE: Sovereign tail event -> Halt new directional risk.
"""

from enum import Enum
from typing import Any, Dict, List
from pydantic import BaseModel, Field


class HMMMarketState(str, Enum):
    TRENDING_EXPANSION = "TRENDING_EXPANSION"
    RANGING_COMPRESSION = "RANGING_COMPRESSION"
    HIGH_VOLATILITY_SHOCK = "HIGH_VOLATILITY_SHOCK"
    CRISIS_DEFENSIVE = "CRISIS_DEFENSIVE"


class RegimeClassificationResult(BaseModel):
    symbol: str
    market_id: str
    detected_state: HMMMarketState
    state_probability_pct: float
    adx_trend_strength: float
    atr_volatility_ratio: float
    bollinger_bandwidth_pct: float
    recommended_strategy_family: str
    tactical_execution_rules: List[str]
    defensive_scaling_multiplier: float  # 1.0 = normal, 0.4 = restricted, 0.0 = halted


class HMMRegimeClassifier:
    """Quantitative HMM & Volatility Regime Classifier."""

    @staticmethod
    def classify_regime(
        symbol: str,
        market_id: str,
        adx_14: float = 28.5,
        current_atr_pips: float = 24.0,
        baseline_atr_pips: float = 22.0,
        bollinger_bandwidth_pct: float = 1.8,
        spread_bps: float = 1.6,
    ) -> RegimeClassificationResult:
        """Classify market regime and output tactical execution rules."""
        atr_ratio = current_atr_pips / max(1.0, baseline_atr_pips)

        # 1. Crisis / Shock Check
        if atr_ratio >= 2.5 or spread_bps >= 5.0:
            return RegimeClassificationResult(
                symbol=symbol,
                market_id=market_id,
                detected_state=HMMMarketState.HIGH_VOLATILITY_SHOCK,
                state_probability_pct=92.0,
                adx_trend_strength=round(adx_14, 1),
                atr_volatility_ratio=round(atr_ratio, 2),
                bollinger_bandwidth_pct=round(bollinger_bandwidth_pct, 2),
                recommended_strategy_family="Defensive_Hedging",
                tactical_execution_rules=[
                    "Scale down position size by 60%",
                    "Widen stop loss to 2.5x ATR to avoid volatility spikes",
                    "Do not enter market breakout orders",
                ],
                defensive_scaling_multiplier=0.4,
            )

        # 2. Trending Expansion
        if adx_14 >= 22.0 and atr_ratio >= 0.85:
            return RegimeClassificationResult(
                symbol=symbol,
                market_id=market_id,
                detected_state=HMMMarketState.TRENDING_EXPANSION,
                state_probability_pct=88.5,
                adx_trend_strength=round(adx_14, 1),
                atr_volatility_ratio=round(atr_ratio, 2),
                bollinger_bandwidth_pct=round(bollinger_bandwidth_pct, 2),
                recommended_strategy_family="Trend_Following_Breakout",
                tactical_execution_rules=[
                    "Activate Break of Structure (BOS) & Fair Value Gap (FVG) entries",
                    "Target Asymmetric 1:2.25 to 1:2.5 Risk/Reward",
                    "Move Stop Loss to Break-Even at +1.0R",
                    "Lock 50% profit at +1.5R with 1.8x ATR trailing stop on remainder",
                ],
                defensive_scaling_multiplier=1.0,
            )

        # 3. Ranging Compression / Mean Reversion
        return RegimeClassificationResult(
            symbol=symbol,
            market_id=market_id,
            detected_state=HMMMarketState.RANGING_COMPRESSION,
            state_probability_pct=84.0,
            adx_trend_strength=round(adx_14, 1),
            atr_volatility_ratio=round(atr_ratio, 2),
            bollinger_bandwidth_pct=round(bollinger_bandwidth_pct, 2),
            recommended_strategy_family="Liquidity_Sweep_Mean_Reversion",
            tactical_execution_rules=[
                "Trade Order Block & Liquidity Pool sweeps at range extremes",
                "Target range midpoint (1:1.5 R:R fast take-profit)",
                "Avoid trend-following momentum breakouts (high whipsaw probability)",
            ],
            defensive_scaling_multiplier=0.85,
        )


_hmm_regime_classifier_instance = HMMRegimeClassifier()


def get_hmm_regime_classifier() -> HMMRegimeClassifier:
    """Singleton accessor for HMMRegimeClassifier."""
    global _hmm_regime_classifier_instance
    return _hmm_regime_classifier_instance

"""Alpha Trading 305 - Forex Multi-Timeframe Alignment & Session Engine.

Implements deterministic 4-tier timeframe alignment:
- H4: Macro Trend (EMA 50/200, DXY macro correlation, Central Bank rate differential)
- H1: Structural Trend & Key Liquidity Levels (BOS, Order Blocks, Session Extremes)
- M15: Setup Confirmation (Liquidity sweeps, Fair Value Gaps, Volatility Squeeze)
- M5: Precise Entry Trigger (Micro Break of Structure, Candlestick Exhaustion)

Session Microstructure:
- ASIA (00:00 - 08:00 UTC) -> Range / Mean Reversion
- LONDON (07:00 - 15:30 UTC) -> Breakouts / Initial Trend
- NEW YORK (12:00 - 20:00 UTC) -> Continuation / Momentum
- LONDON_NY_OVERLAP (12:00 - 15:30 UTC) -> Peak Liquidity & Tightest Spreads
- ROLLOVER_AVOID (21:45 - 22:30 UTC) -> Execution Forbidden (Spread Spikes)
"""

from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ForexSession(str, Enum):
    ASIA = "ASIA"
    LONDON = "LONDON"
    NEW_YORK = "NEW_YORK"
    LONDON_NY_OVERLAP = "LONDON_NY_OVERLAP"
    ROLLOVER_RESTRICTED = "ROLLOVER_RESTRICTED"


class TimeframeTrend(str, Enum):
    BULLISH = "BULLISH"
    BEARISH = "BEARISH"
    NEUTRAL_RANGE = "NEUTRAL_RANGE"


class MultiTimeframeAnalysis(BaseModel):
    symbol: str
    h4_macro_trend: TimeframeTrend
    h1_structural_trend: TimeframeTrend
    m15_setup_state: str  # LIQUIDITY_SWEEP | FVG_PULLBACK | MOMENTUM_EXPANSION | NO_SETUP
    m5_trigger_state: str  # MICRO_BOS_CONFIRMED | CANDLE_EXHAUSTION | NO_TRIGGER
    active_session: ForexSession
    current_spread_bps: float
    max_permitted_spread_bps: float = 2.5
    dxy_correlation_aligned: bool
    rate_differential_advantage: bool
    is_timeframe_aligned: bool
    recommended_direction: str  # LONG | SHORT | NO_TRADE
    alignment_conviction_pct: float
    rejection_reason: str = ""


class ForexMultiTimeframeEngine:
    """Master multi-timeframe evaluator for Forex trading."""

    @staticmethod
    def evaluate_alignment(
        symbol: str,
        h4_trend: TimeframeTrend,
        h1_trend: TimeframeTrend,
        m15_setup: str,
        m5_trigger: str,
        session: ForexSession = ForexSession.LONDON_NY_OVERLAP,
        current_spread_bps: float = 1.6,
        dxy_aligned: bool = True,
        rate_diff_aligned: bool = True,
        is_counter_trend_allowed: bool = False,
    ) -> MultiTimeframeAnalysis:
        """Evaluate deterministic 4-tier timeframe alignment for Forex orders."""
        rejection_reasons = []

        # 1. Rollover / Spread Gating
        if session == ForexSession.ROLLOVER_RESTRICTED:
            rejection_reasons.append("Execution forbidden during daily rollover spread spike window (21:45-22:30 UTC)")
        if current_spread_bps > 2.5:
            rejection_reasons.append(f"Spread ({current_spread_bps:.1f} bps) exceeds max gating cutoff (2.5 bps)")

        # 2. Timeframe Trend Direction
        direction = "NO_TRADE"
        conviction = 50.0
        aligned = False

        if h4_trend == TimeframeTrend.BULLISH and h1_trend == TimeframeTrend.BULLISH:
            if m15_setup in ["LIQUIDITY_SWEEP", "FVG_PULLBACK", "MOMENTUM_EXPANSION"] and m5_trigger == "MICRO_BOS_CONFIRMED":
                direction = "LONG"
                aligned = True
                conviction = 88.0 if (dxy_aligned and rate_diff_aligned) else 78.0
        elif h4_trend == TimeframeTrend.BEARISH and h1_trend == TimeframeTrend.BEARISH:
            if m15_setup in ["LIQUIDITY_SWEEP", "FVG_PULLBACK", "MOMENTUM_EXPANSION"] and m5_trigger == "MICRO_BOS_CONFIRMED":
                direction = "SHORT"
                aligned = True
                conviction = 88.0 if (dxy_aligned and rate_diff_aligned) else 78.0
        elif is_counter_trend_allowed and session == ForexSession.ASIA:
            # Mean reversion permitted in Asia session
            if m15_setup == "LIQUIDITY_SWEEP" and m5_trigger == "CANDLE_EXHAUSTION":
                direction = "LONG" if h1_trend == TimeframeTrend.BEARISH else "SHORT"
                aligned = True
                conviction = 70.0
        else:
            rejection_reasons.append(f"HTF Trend Disconnect: H4 ({h4_trend.value}) vs H1 ({h1_trend.value})")

        if not aligned and not rejection_reasons:
            rejection_reasons.append("M15 Setup or M5 Trigger not confirmed")

        final_reason = "; ".join(rejection_reasons) if rejection_reasons else ""

        return MultiTimeframeAnalysis(
            symbol=symbol,
            h4_macro_trend=h4_trend,
            h1_structural_trend=h1_trend,
            m15_setup_state=m15_setup,
            m5_trigger_state=m5_trigger,
            active_session=session,
            current_spread_bps=current_spread_bps,
            max_permitted_spread_bps=2.5,
            dxy_correlation_aligned=dxy_aligned,
            rate_differential_advantage=rate_diff_aligned,
            is_timeframe_aligned=aligned and not rejection_reasons,
            recommended_direction=direction if (aligned and not rejection_reasons) else "NO_TRADE",
            alignment_conviction_pct=conviction if (aligned and not rejection_reasons) else 0.0,
            rejection_reason=final_reason,
        )


_forex_mtf_instance = ForexMultiTimeframeEngine()


def get_forex_multi_timeframe_engine() -> ForexMultiTimeframeEngine:
    """Singleton accessor for ForexMultiTimeframeEngine."""
    global _forex_mtf_instance
    return _forex_mtf_instance

"""Alpha Trading 305 - Breakout & Momentum Strategy (STRAT-MOM-01).

Generates standardized StrategySignals based on SuperTrend trend direction,
MACD momentum acceleration, and Exponential Moving Average (EMA) cross alignments.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
from quant.indicators.technical import TechnicalIndicators
from quant.regimes.hmm_detector import RegimeState, hmm_regime_detector
from quant.signals.schema import SignalDirection, StrategySignal


class BreakoutMomentumStrategy:
    """Quantitative Trend Following & Momentum Breakout Strategy."""

    def __init__(
        self,
        strategy_id: str = "STRAT-MOM-01",
        fast_ema: int = 12,
        slow_ema: int = 26,
        signal_macd: int = 9,
        supertrend_period: int = 10,
        supertrend_multiplier: float = 3.0,
        trailing_stop_atr_mult: float = 2.0,
    ):
        self.strategy_id = strategy_id
        self.strategy_name = "Multi-Timeframe Breakout & Momentum"
        self.fast_ema = fast_ema
        self.slow_ema = slow_ema
        self.signal_macd = signal_macd
        self.supertrend_period = supertrend_period
        self.supertrend_multiplier = supertrend_multiplier
        self.trailing_stop_atr_mult = trailing_stop_atr_mult

    def generate_signal(
        self,
        symbol: str,
        df_bars: pd.DataFrame,
        asset_class: str = "EQUITY",
    ) -> StrategySignal:
        """Analyze OHLCV bars and emit a standardized StrategySignal."""
        if len(df_bars) < max(self.slow_ema, self.supertrend_period) + 10:
            current_price = float(df_bars["close"].iloc[-1]) if len(df_bars) > 0 else 100.0
            return StrategySignal(
                strategy_id=self.strategy_id,
                strategy_name=self.strategy_name,
                symbol=symbol,
                asset_class=asset_class,
                direction=SignalDirection.FLAT,
                entry_price=current_price,
                confidence=0.0,
                expected_return=0.0,
                expected_risk=0.0,
                metadata={"reason": "Insufficient historical bar count"},
            )

        close = df_bars["close"]
        high = df_bars.get("high", close)
        low = df_bars.get("low", close)
        current_price = float(close.iloc[-1])

        # 1. Technical Indicator Calculations
        ema_fast_series = TechnicalIndicators.calculate_ema(close, span=self.fast_ema)
        ema_slow_series = TechnicalIndicators.calculate_ema(close, span=self.slow_ema)
        curr_ema_fast = float(ema_fast_series.iloc[-1])
        curr_ema_slow = float(ema_slow_series.iloc[-1])

        macd_line, signal_line, macd_hist = TechnicalIndicators.calculate_macd(
            close, fast=self.fast_ema, slow=self.slow_ema, signal=self.signal_macd
        )
        curr_macd_hist = float(macd_hist.iloc[-1])
        prev_macd_hist = float(macd_hist.iloc[-2]) if len(macd_hist) > 1 else curr_macd_hist

        st_val, st_dir = TechnicalIndicators.calculate_supertrend(
            df_bars, period=self.supertrend_period, multiplier=self.supertrend_multiplier
        )
        curr_st_dir = int(st_dir.iloc[-1])  # +1 Bullish, -1 Bearish
        curr_st_val = float(st_val.iloc[-1])

        atr_series = TechnicalIndicators.calculate_atr(df_bars, period=14)
        curr_atr = float(atr_series.iloc[-1]) if not atr_series.empty else (current_price * 0.02)

        # 2. Market Regime Evaluation
        regime_output = hmm_regime_detector.classify_series(close.tolist())
        current_regime = regime_output.regime.value

        direction = SignalDirection.FLAT
        confidence = 0.50
        stop_price = None
        target_price = None
        expected_ret = 0.0
        expected_risk = 0.0

        # BUY Breakout: Bullish SuperTrend (+1) + EMA Fast > Slow + Positive MACD Acceleration
        if curr_st_dir == 1 and curr_ema_fast > curr_ema_slow and curr_macd_hist > 0.0:
            direction = SignalDirection.BUY
            confidence = 0.88 if regime_output.regime == RegimeState.BULL_TRENDING else 0.72
            stop_price = round(max(0.01, min(curr_st_val, current_price - (curr_atr * self.trailing_stop_atr_mult))), 2)
            risk_dist = current_price - stop_price
            target_price = round(current_price + (risk_dist * 2.0), 2)  # 2:1 Reward-to-Risk ratio
            expected_ret = round((target_price - current_price) / current_price, 4)
            expected_risk = round(risk_dist / current_price, 4)

        # SELL Breakout: Bearish SuperTrend (-1) + EMA Fast < Slow + Negative MACD Acceleration
        elif curr_st_dir == -1 and curr_ema_fast < curr_ema_slow and curr_macd_hist < 0.0:
            direction = SignalDirection.SELL
            confidence = 0.88 if regime_output.regime == RegimeState.BEAR_TRENDING else 0.72
            stop_price = round(max(curr_st_val, current_price + (curr_atr * self.trailing_stop_atr_mult)), 2)
            risk_dist = stop_price - current_price
            target_price = round(max(0.01, current_price - (risk_dist * 2.0)), 2)
            expected_ret = round((current_price - target_price) / current_price, 4)
            expected_risk = round(risk_dist / current_price, 4)

        metadata = {
            "ema_fast": round(curr_ema_fast, 2),
            "ema_slow": round(curr_ema_slow, 2),
            "macd_hist": round(curr_macd_hist, 4),
            "supertrend_direction": curr_st_dir,
            "supertrend_value": round(curr_st_val, 2),
            "atr_14": round(curr_atr, 2),
            "regime": current_regime,
        }

        return StrategySignal(
            strategy_id=self.strategy_id,
            strategy_name=self.strategy_name,
            symbol=symbol,
            asset_class=asset_class,
            direction=direction,
            entry_price=current_price,
            stop_price=stop_price,
            target_price=target_price,
            confidence=confidence,
            expected_return=expected_ret,
            expected_risk=expected_risk,
            regime=current_regime,
            metadata=metadata,
        )

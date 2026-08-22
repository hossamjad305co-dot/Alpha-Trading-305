"""Alpha Trading 305 - Statistical Mean Reversion Strategy (STRAT-MEANREV-01).

Generates standardized StrategySignals based on Bollinger Band %B violations,
RSI extreme oversold/overbought conditions, and market regime filtering.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
from quant.indicators.technical import TechnicalIndicators
from quant.regimes.hmm_detector import RegimeState, hmm_regime_detector
from quant.signals.schema import SignalDirection, StrategySignal


class MeanReversionStrategy:
    """Quantitative Mean Reversion Strategy using Bollinger Bands and RSI."""

    def __init__(
        self,
        strategy_id: str = "STRAT-MEANREV-01",
        bb_window: int = 20,
        bb_std: float = 2.0,
        rsi_window: int = 14,
        rsi_oversold: float = 30.0,
        rsi_overbought: float = 70.0,
        stop_loss_pct: float = 0.025,  # 2.5% stop loss
        profit_target_pct: float = 0.04,  # 4.0% take profit
    ):
        self.strategy_id = strategy_id
        self.strategy_name = "Statistical Mean Reversion"
        self.bb_window = bb_window
        self.bb_std = bb_std
        self.rsi_window = rsi_window
        self.rsi_oversold = rsi_oversold
        self.rsi_overbought = rsi_overbought
        self.stop_loss_pct = stop_loss_pct
        self.profit_target_pct = profit_target_pct

    def generate_signal(
        self,
        symbol: str,
        df_bars: pd.DataFrame,
        asset_class: str = "EQUITY",
    ) -> StrategySignal:
        """Analyze OHLCV bars and emit a standardized StrategySignal."""
        if len(df_bars) < max(self.bb_window, self.rsi_window) + 5:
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
        current_price = float(close.iloc[-1])

        # 1. Calculate Technical Indicators
        rsi_series = TechnicalIndicators.calculate_rsi(close, window=self.rsi_window)
        current_rsi = float(rsi_series.iloc[-1])

        upper_bb, middle_bb, lower_bb = TechnicalIndicators.calculate_bollinger_bands(
            close, window=self.bb_window, num_std=self.bb_std
        )
        curr_upper = float(upper_bb.iloc[-1])
        curr_lower = float(lower_bb.iloc[-1])
        curr_mid = float(middle_bb.iloc[-1])

        # 2. Classify Market Regime via HMM
        regime_output = hmm_regime_detector.classify_series(close.tolist())
        current_regime = regime_output.regime.value

        # 3. Mean Reversion Signal Decision Logic
        # In strong trending markets, mean-reversion counter-trend entries are penalized or suppressed
        direction = SignalDirection.FLAT
        confidence = 0.50
        stop_price = None
        target_price = None
        expected_ret = 0.0
        expected_risk = 0.0

        # BUY Condition: Price pierced Lower BB AND RSI oversold (< 30)
        if current_price <= curr_lower and current_rsi <= self.rsi_oversold:
            direction = SignalDirection.BUY
            confidence = 0.85 if regime_output.regime == RegimeState.SIDEWAYS_LOW_VOL else 0.70
            stop_price = round(current_price * (1.0 - self.stop_loss_pct), 2)
            target_price = round(max(curr_mid, current_price * (1.0 + self.profit_target_pct)), 2)
            expected_ret = round((target_price - current_price) / current_price, 4)
            expected_risk = round((current_price - stop_price) / current_price, 4)

        # SELL Condition: Price pierced Upper BB AND RSI overbought (> 70)
        elif current_price >= curr_upper and current_rsi >= self.rsi_overbought:
            direction = SignalDirection.SELL
            confidence = 0.85 if regime_output.regime == RegimeState.SIDEWAYS_LOW_VOL else 0.70
            stop_price = round(current_price * (1.0 + self.stop_loss_pct), 2)
            target_price = round(min(curr_mid, current_price * (1.0 - self.profit_target_pct)), 2)
            expected_ret = round((current_price - target_price) / current_price, 4)
            expected_risk = round((stop_price - current_price) / current_price, 4)

        metadata = {
            "rsi": round(current_rsi, 2),
            "upper_bb": round(curr_upper, 2),
            "lower_bb": round(curr_lower, 2),
            "middle_bb": round(curr_mid, 2),
            "regime": current_regime,
            "regime_probability": regime_output.regime_probability,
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

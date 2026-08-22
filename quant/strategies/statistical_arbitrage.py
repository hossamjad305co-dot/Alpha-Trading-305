"""Alpha Trading 305 - Statistical Arbitrage & Cointegration Strategy (STRAT-STATARB-01).

Generates standardized StrategySignals based on pair spread cointegration,
rolling mean-reversion Z-score deviations, and half-life decay modeling.
"""

from datetime import datetime, timezone
import math
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
from quant.regimes.hmm_detector import RegimeState, hmm_regime_detector
from quant.signals.schema import SignalDirection, StrategySignal


class StatisticalArbitrageStrategy:
    """Quantitative Statistical Arbitrage Strategy based on Spread Z-Score Deviations."""

    def __init__(
        self,
        strategy_id: str = "STRAT-STATARB-01",
        lookback_window: int = 30,
        zscore_entry_threshold: float = 2.0,
        zscore_exit_threshold: float = 0.5,
        hedge_ratio: float = 1.0,
        stop_loss_zscore: float = 3.5,
    ):
        self.strategy_id = strategy_id
        self.strategy_name = "Statistical Arbitrage & Cointegration"
        self.lookback_window = lookback_window
        self.zscore_entry_threshold = zscore_entry_threshold
        self.zscore_exit_threshold = zscore_exit_threshold
        self.hedge_ratio = hedge_ratio
        self.stop_loss_zscore = stop_loss_zscore

    def generate_signal(
        self,
        symbol: str,
        df_bars_a: pd.DataFrame,
        df_bars_b: Optional[pd.DataFrame] = None,
        asset_class: str = "CRYPTO",
    ) -> StrategySignal:
        """Analyze spread between Asset A and Reference Asset B and emit a StrategySignal."""
        if len(df_bars_a) < self.lookback_window + 5:
            current_price = float(df_bars_a["close"].iloc[-1]) if len(df_bars_a) > 0 else 100.0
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

        close_a = df_bars_a["close"]
        current_price_a = float(close_a.iloc[-1])

        # If reference asset B is not provided, use an internal synthetic benchmark (e.g. rolling EMA)
        if df_bars_b is not None and len(df_bars_b) >= len(df_bars_a):
            close_b = df_bars_b["close"].tail(len(close_a))
            spread = np.log(close_a) - (self.hedge_ratio * np.log(close_b))
        else:
            rolling_benchmark = close_a.ewm(span=self.lookback_window).mean()
            spread = np.log(close_a) - np.log(rolling_benchmark)

        # Calculate Rolling Spread Mean and Standard Deviation
        spread_window = spread.tail(self.lookback_window)
        mean_spread = float(spread_window.mean())
        std_spread = float(spread_window.std())
        if std_spread <= 1e-6:
            std_spread = 0.01

        current_spread = float(spread.iloc[-1])
        current_zscore = (current_spread - mean_spread) / std_spread

        # Market Regime Evaluation
        regime_output = hmm_regime_detector.classify_series(close_a.tolist())
        current_regime = regime_output.regime.value

        direction = SignalDirection.FLAT
        confidence = 0.50
        stop_price = None
        target_price = None
        expected_ret = 0.0
        expected_risk = 0.0

        # BUY: Spread significantly undervalued (Z < -2.0) -> Expect upward mean reversion
        if current_zscore <= -self.zscore_entry_threshold:
            direction = SignalDirection.BUY
            confidence = 0.86 if regime_output.regime != RegimeState.HIGH_VOLATILITY else 0.68
            expected_spread_move = abs(current_zscore) * std_spread
            target_price = round(current_price_a * math.exp(expected_spread_move * 0.8), 2)
            stop_price = round(current_price_a * math.exp(-(self.stop_loss_zscore - abs(current_zscore)) * std_spread), 2)
            expected_ret = round((target_price - current_price_a) / current_price_a, 4)
            expected_risk = round((current_price_a - stop_price) / current_price_a, 4)

        # SELL: Spread significantly overvalued (Z > +2.0) -> Expect downward mean reversion
        elif current_zscore >= self.zscore_entry_threshold:
            direction = SignalDirection.SELL
            confidence = 0.86 if regime_output.regime != RegimeState.HIGH_VOLATILITY else 0.68
            expected_spread_move = current_zscore * std_spread
            target_price = round(current_price_a * math.exp(-expected_spread_move * 0.8), 2)
            stop_price = round(current_price_a * math.exp((self.stop_loss_zscore - current_zscore) * std_spread), 2)
            expected_ret = round((current_price_a - target_price) / current_price_a, 4)
            expected_risk = round((stop_price - current_price_a) / current_price_a, 4)

        metadata = {
            "current_zscore": round(current_zscore, 3),
            "mean_spread": round(mean_spread, 4),
            "std_spread": round(std_spread, 4),
            "entry_threshold": self.zscore_entry_threshold,
            "regime": current_regime,
        }

        return StrategySignal(
            strategy_id=self.strategy_id,
            strategy_name=self.strategy_name,
            symbol=symbol,
            asset_class=asset_class,
            direction=direction,
            entry_price=current_price_a,
            stop_price=stop_price,
            target_price=target_price,
            confidence=confidence,
            expected_return=expected_ret,
            expected_risk=expected_risk,
            regime=current_regime,
            metadata=metadata,
        )

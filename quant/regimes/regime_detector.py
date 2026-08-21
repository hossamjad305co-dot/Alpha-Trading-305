"""Alpha Trading 305 - Quantitative Market Regime Detection Engine."""

from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from core.domain.entities import MarketRegime


class MarketRegimeDetector:
    """Detects market regimes based on trend strength, realized volatility, and moving average dispersion."""

    @staticmethod
    def detect_regime(
        df_bars: pd.DataFrame,
        lookback: int = 50,
        vol_threshold: float = 0.25,
    ) -> MarketRegime:
        """Classify current market regime from OHLCV bars."""
        if len(df_bars) < 20:
            return MarketRegime.SIDEWAYS_LOW_VOL

        close = df_bars["close"].tail(lookback)
        returns = close.pct_change().dropna()
        if len(returns) < 5:
            return MarketRegime.SIDEWAYS_LOW_VOL

        # 1. Annualized Realized Volatility
        realized_vol = float(returns.std() * np.sqrt(252))

        # 2. Moving Average Alignment
        sma20 = float(close.rolling(20).mean().iloc[-1])
        sma50 = float(close.rolling(min(50, len(close))).mean().iloc[-1])
        current_price = float(close.iloc[-1])

        # 3. Rate of Change / Trend Slope
        roc = float((current_price - close.iloc[0]) / close.iloc[0])

        # Regime Decision Tree
        if realized_vol > vol_threshold:
            return MarketRegime.HIGH_VOLATILITY

        if current_price > sma20 > sma50 and roc > 0.03:
            return MarketRegime.BULL_TRENDING

        if current_price < sma20 < sma50 and roc < -0.03:
            return MarketRegime.BEAR_TRENDING

        if abs(roc) <= 0.03 and realized_vol <= vol_threshold:
            return MarketRegime.SIDEWAYS_LOW_VOL

        if roc > 0:
            return MarketRegime.RISK_ON

        return MarketRegime.RISK_OFF

    @staticmethod
    def get_regime_weights(regime: MarketRegime) -> Dict[str, float]:
        """Return agent consensus weighting multipliers adjusted for current market regime."""
        if regime == MarketRegime.BULL_TRENDING:
            return {
                "Macro Analyst": 1.0,
                "Fundamental Analyst": 1.2,
                "Technical Analyst": 1.3,
                "News Analyst": 1.1,
                "Sentiment Analyst": 1.0,
                "Quant Analyst": 1.2,
                "Risk Analyst": 0.9,
            }
        elif regime == MarketRegime.BEAR_TRENDING:
            return {
                "Macro Analyst": 1.3,
                "Fundamental Analyst": 1.1,
                "Technical Analyst": 1.3,
                "News Analyst": 1.2,
                "Sentiment Analyst": 1.2,
                "Quant Analyst": 1.0,
                "Risk Analyst": 1.5,
            }
        elif regime == MarketRegime.HIGH_VOLATILITY:
            return {
                "Macro Analyst": 1.1,
                "Fundamental Analyst": 0.8,
                "Technical Analyst": 1.4,
                "News Analyst": 1.4,
                "Sentiment Analyst": 1.3,
                "Quant Analyst": 1.3,
                "Risk Analyst": 1.8,  # Heavily weight risk in high volatility
            }
        else:  # SIDEWAYS_LOW_VOL / RISK_ON / RISK_OFF
            return {
                "Macro Analyst": 1.0,
                "Fundamental Analyst": 1.0,
                "Technical Analyst": 1.0,
                "News Analyst": 1.0,
                "Sentiment Analyst": 1.0,
                "Quant Analyst": 1.1,
                "Risk Analyst": 1.0,
            }

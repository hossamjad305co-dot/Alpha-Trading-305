"""Unit tests for the Gaussian Hidden Markov Model (HMM) Regime Detection Engine."""

import pytest
from quant.regimes.hmm_detector import (
    GaussianHMMRegimeDetector,
    RegimeOutput,
    RegimeState,
    hmm_regime_detector,
)


@pytest.fixture
def detector():
    return GaussianHMMRegimeDetector()


def test_hmm_insufficient_data_returns_safe_defaults(detector):
    """Verify safe fallback for short time series (< 10 bars)."""
    res = detector.classify_series([100.0, 101.0, 100.5])
    assert res.regime == RegimeState.SIDEWAYS_LOW_VOL
    assert res.confidence >= 0.40
    assert "T" in res.timestamp


def test_hmm_classifies_strong_bull_trend(detector):
    """Verify classification of upward price sequence as BULL_TRENDING."""
    # Steady 10% upward trend over 30 bars
    prices = [100.0 * (1.0 + (0.004 * i)) for i in range(40)]
    res = detector.classify_series(prices)
    assert res.regime in [RegimeState.BULL_TRENDING, RegimeState.RISK_ON]
    assert res.trend_state in ["UP", "STRONG_UP"]
    assert res.regime_probability > 0.50
    assert len(res.probabilities) == 4


def test_hmm_classifies_strong_bear_trend(detector):
    """Verify classification of downward price sequence as BEAR_TRENDING."""
    # Steady 10% downward trend over 40 bars
    prices = [100.0 * (1.0 - (0.004 * i)) for i in range(40)]
    res = detector.classify_series(prices)
    assert res.regime in [RegimeState.BEAR_TRENDING, RegimeState.RISK_OFF]
    assert res.trend_state in ["DOWN", "STRONG_DOWN"]


def test_hmm_classifies_high_volatility(detector):
    """Verify classification of high volatility choppy sequence."""
    import random
    random.seed(42)
    prices = [100.0]
    for _ in range(50):
        # 8% random swings
        step = random.choice([1.08, 0.92, 1.07, 0.93])
        prices.append(prices[-1] * step)

    res = detector.classify_series(prices)
    assert res.regime == RegimeState.HIGH_VOLATILITY or res.volatility_state in ["ELEVATED", "EXTREME"]
    assert res.realized_vol_annualized > 0.25

"""Unit tests for Quantitative Strategies and Standardized Signal Integration."""

import numpy as np
import pandas as pd
import pytest
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from core.schemas.risk import PortfolioState, RiskConfiguration, RiskDecision
from execution.mock.mock_broker import MockBroker
from execution.order_manager import OrderManager
from quant.signals.schema import SignalDirection, StrategySignal
from quant.strategies.breakout_momentum import BreakoutMomentumStrategy
from quant.strategies.mean_reversion import MeanReversionStrategy
from quant.strategies.statistical_arbitrage import StatisticalArbitrageStrategy


@pytest.fixture
def sample_ohlcv():
    """Generate 60 bars of synthetic OHLCV data."""
    dates = pd.date_range("2026-08-01", periods=60, freq="1h")
    # Base sinusoidal wave
    t = np.linspace(0, 4 * np.pi, 60)
    close = 150.0 + 10.0 * np.sin(t)
    high = close + 1.5
    low = close - 1.5
    open_p = close - 0.2
    volume = np.random.uniform(1000, 5000, 60)

    df = pd.DataFrame({
        "timestamp": dates.astype(str),
        "open": open_p,
        "high": high,
        "low": low,
        "close": close,
        "volume": volume,
    })
    return df


def test_mean_reversion_strategy_generation(sample_ohlcv):
    """Verify MeanReversionStrategy emits valid StrategySignal schema."""
    strat = MeanReversionStrategy(strategy_id="STRAT-MEANREV-01")
    sig = strat.generate_signal("AAPL", sample_ohlcv, asset_class="EQUITY")

    assert sig.strategy_id == "STRAT-MEANREV-01"
    assert sig.symbol == "AAPL"
    assert sig.direction in [SignalDirection.BUY, SignalDirection.SELL, SignalDirection.FLAT]
    assert sig.entry_price > 0.0
    assert sig.confidence >= 0.0
    assert "rsi" in sig.metadata
    assert "upper_bb" in sig.metadata


def test_breakout_momentum_strategy_generation(sample_ohlcv):
    """Verify BreakoutMomentumStrategy emits valid StrategySignal with stop & target."""
    strat = BreakoutMomentumStrategy(strategy_id="STRAT-MOM-01")
    sig = strat.generate_signal("NVDA", sample_ohlcv, asset_class="EQUITY")

    assert sig.strategy_id == "STRAT-MOM-01"
    assert sig.symbol == "NVDA"
    assert sig.direction in [SignalDirection.BUY, SignalDirection.SELL, SignalDirection.FLAT]
    assert "supertrend_direction" in sig.metadata
    assert "macd_hist" in sig.metadata


def test_statistical_arbitrage_strategy_generation(sample_ohlcv):
    """Verify StatisticalArbitrageStrategy tracks Z-score and emits signal."""
    strat = StatisticalArbitrageStrategy(strategy_id="STRAT-STATARB-01")
    sig = strat.generate_signal("BTC/USDT", sample_ohlcv, asset_class="CRYPTO")

    assert sig.strategy_id == "STRAT-STATARB-01"
    assert sig.symbol == "BTC/USDT"
    assert "current_zscore" in sig.metadata
    assert "mean_spread" in sig.metadata


def test_strategy_signal_to_proposal_conversion_and_risk_evaluation(sample_ohlcv):
    """Verify end-to-end flow: Strategy -> Signal -> TradeProposal -> Risk Engine -> Order Manager."""
    strat = BreakoutMomentumStrategy()
    sig = strat.generate_signal("AAPL", sample_ohlcv)

    # Force signal to BUY for pipeline test
    sig.direction = SignalDirection.BUY
    sig.entry_price = 150.0
    sig.stop_price = 145.0
    sig.target_price = 160.0
    sig.confidence = 0.85

    proposal = sig.to_trade_proposal(account_id="acc-test-01", quantity=10.0)
    assert proposal is not None
    assert isinstance(proposal, TradeProposal)
    assert proposal.symbol == "AAPL"
    assert proposal.side == ProposalSide.BUY
    assert proposal.quantity == 10.0
    assert proposal.limit_price == 150.0

    # Evaluate through Risk Engine and execute via Order Manager
    from core.execution.execution_policy import ExecutionPolicyEngine, TradingVelocityConfig
    risk = DeterministicRiskEngine(RiskConfiguration(max_single_position_pct=0.10))
    broker = MockBroker()
    ep = ExecutionPolicyEngine(TradingVelocityConfig(min_entry_interval_sec=0))
    om = OrderManager(risk_engine_instance=risk, broker_instance=broker, execution_policy_instance=ep)
    portfolio = PortfolioState(total_equity=100000.0, cash_balance=100000.0, margin_available=100000.0)

    exec_res = om.submit_proposal(proposal, portfolio, market_price=150.0)
    assert exec_res["success"] is True
    assert exec_res["order"]["risk_decision"] == RiskDecision.APPROVE.value
    assert broker.received_order_count == 1
    assert "AAPL" in portfolio.positions

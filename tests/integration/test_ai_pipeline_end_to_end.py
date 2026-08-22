"""Integration tests for Master AI Quantitative End-to-End Pipeline."""

import pytest
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.risk.kill_switch import MasterKillSwitch, master_kill_switch
from core.schemas.risk import PortfolioState, RiskConfiguration, RiskDecision
from execution.mock.mock_broker import MockBroker
from execution.pipeline.ai_trading_pipeline import AITradingPipeline


@pytest.fixture(autouse=True)
def reset_kill_switch():
    master_kill_switch.reset_for_testing()
    yield
    master_kill_switch.reset_for_testing()


@pytest.fixture
def sample_market_data():
    return {
        "price": 180.0,
        "macro": {"cpi_yoy": 2.4, "fed_funds_rate": 4.75, "net_liquidity_trend": "EXPANDING"},
        "indicators": {"rsi_14": 58.0, "supertrend_direction": "BULLISH", "ema_20": 174.0},
        "fundamentals": {"revenue_growth_yoy": 25.0, "operating_margin": 32.0, "pe_ratio": 24.0},
        "sentiment": {"news_sentiment_score": 0.75, "put_call_ratio": 0.65},
    }


def test_full_ai_trading_pipeline_execution(sample_market_data):
    """Verify complete end-to-end flow from market data to autopsy and vector memory."""
    broker = MockBroker()
    risk = DeterministicRiskEngine(RiskConfiguration())
    pipeline = AITradingPipeline(risk_engine=risk, broker=broker)

    portfolio = PortfolioState(total_equity=100000.0, cash_balance=100000.0, margin_available=100000.0)
    price_history = [150.0 + (i * 0.8) for i in range(40)]

    result = pipeline.execute_cycle("AAPL", price_history, sample_market_data, portfolio)

    assert result["symbol"] == "AAPL"
    assert result["regime"] == "BULL_TRENDING"
    assert result["status"] == "EXECUTED"
    assert result["execution"]["success"] is True
    assert result["autopsy"] is not None
    assert result["vector_memory_count"] >= 1
    assert broker.received_order_count == 1


def test_risk_engine_strictly_vetoes_ai_proposal_when_kill_switch_active(sample_market_data):
    """Verify that when Kill Switch is active, AI proposal is strictly blocked without broker routing."""
    master_kill_switch.activate(reason="Test Circuit Breaker", actor="OPERATOR_HUMAN")

    broker = MockBroker()
    risk = DeterministicRiskEngine(RiskConfiguration())
    pipeline = AITradingPipeline(risk_engine=risk, broker=broker)

    portfolio = PortfolioState(total_equity=100000.0, cash_balance=100000.0, margin_available=100000.0)
    price_history = [150.0 + (i * 0.8) for i in range(40)]

    result = pipeline.execute_cycle("AAPL", price_history, sample_market_data, portfolio)

    assert result["status"] == "RISK_REJECTED"
    assert result["execution"]["success"] is False
    assert result["execution"]["order"]["risk_decision"] == RiskDecision.REJECT.value
    # Broker must receive ZERO orders
    assert broker.received_order_count == 0

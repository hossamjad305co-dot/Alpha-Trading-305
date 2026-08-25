"""Unit tests for the Order Manager and Mock Execution Pipeline."""

import pytest
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.risk.kill_switch import kill_switch
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from core.schemas.risk import PortfolioState, RiskConfiguration, RiskDecision
from execution.mock.mock_broker import MockBroker
from execution.order_manager import OrderManager
from execution.state_machine import OrderState


@pytest.fixture(autouse=True)
def clean_state():
    from core.execution.execution_policy import get_execution_policy_engine
    kill_switch.reset_for_testing()
    ep = get_execution_policy_engine()
    ep.reset_for_testing()
    ep.config.min_entry_interval_sec = 0
    yield
    kill_switch.reset_for_testing()
    ep.reset_for_testing()


@pytest.fixture
def test_setup():
    config = RiskConfiguration(
        max_daily_drawdown_pct=0.04,
        max_gross_leverage=2.0,
        max_single_position_pct=0.10,
        max_order_dollar_value=50000.0,
    )
    risk = DeterministicRiskEngine(config)
    broker = MockBroker()
    om = OrderManager(risk_engine_instance=risk, broker_instance=broker)
    portfolio = PortfolioState(
        total_equity=100000.0,
        cash_balance=100000.0,
        margin_available=100000.0,
        positions={},
    )
    return om, broker, portfolio


def test_approved_trade_executes_via_mock_broker(test_setup):
    """Verify compliant proposal clears Risk Engine, routes to broker, and fills."""
    om, broker, portfolio = test_setup

    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.LIMIT,
        quantity=10.0,
        limit_price=150.0,  # $1,500
        strategy_id="strat-01",
    )

    result = om.submit_proposal(proposal, portfolio, market_price=150.0)

    assert result["success"] is True
    assert result["order"]["status"] == OrderState.FILLED.value
    assert result["order"]["approved_quantity"] == 10.0
    assert broker.received_order_count == 1
    assert len(broker.fills) == 1
    # Verify portfolio state reconciliation
    assert "AAPL" in portfolio.positions
    assert portfolio.positions["AAPL"].quantity == 10.0
    assert portfolio.cash_balance < 100000.0


def test_adjusted_trade_clamps_order_size(test_setup):
    """Verify oversized proposal is clamped by Risk Engine and executed at approved size."""
    om, broker, portfolio = test_setup

    # Propose $15,000 order (150 shares @ $100) -> Max 10% NAV is $10,000 (100 shares)
    proposal = TradeProposal(
        symbol="MSFT",
        side=ProposalSide.BUY,
        quantity=150.0,
        limit_price=100.0,
        strategy_id="strat-01",
    )

    result = om.submit_proposal(proposal, portfolio, market_price=100.0)

    assert result["success"] is True
    assert result["order"]["risk_decision"] == RiskDecision.ADJUST.value
    assert result["order"]["approved_quantity"] == 100.0
    assert result["order"]["status"] == OrderState.FILLED.value
    assert broker.received_order_count == 1
    assert portfolio.positions["MSFT"].quantity == 100.0


def test_rejected_trade_strictly_never_touches_broker(test_setup):
    """CRITICAL SECURITY AXIOM: If Risk Engine rejects proposal, it MUST NEVER reach broker."""
    om, broker, portfolio = test_setup

    # Trigger kill switch
    kill_switch.activate("CIRCUIT_BREAKER_ACTIVE", "SUPER_ADMIN")

    proposal = TradeProposal(
        symbol="NVDA",
        side=ProposalSide.BUY,
        quantity=5.0,
        limit_price=120.0,
        strategy_id="strat-01",
    )

    result = om.submit_proposal(proposal, portfolio, market_price=120.0)

    # Risk gate blocked the trade
    assert result["success"] is False
    assert result["order"]["status"] == OrderState.RISK_REJECTED.value
    assert result["order"]["approved_quantity"] == 0.0

    # ZERO orders reached the broker matching engine!
    assert broker.received_order_count == 0
    assert len(broker.fills) == 0
    assert "NVDA" not in portfolio.positions

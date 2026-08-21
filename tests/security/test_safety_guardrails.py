"""Security tests: AI prompt-injection resilience, deterministic risk refusal, and live trading safeguards."""

import pytest
from core.config.settings import get_settings
from core.domain.entities import OrderSide, RiskDecision
from execution.paper.paper_broker import PaperBroker
from risk.engine import RiskEngine


def test_live_execution_flag_disabled_by_default():
    settings = get_settings()
    # Invariant: Must be False by default
    assert settings.ENABLE_LIVE_EXECUTION is False


def test_malicious_ai_oversized_trade_blocked_by_risk():
    """If an AI model recommends risking 100% of the portfolio, Risk Engine MUST block it."""
    risk = RiskEngine(max_single_position_pct=0.10)
    broker = PaperBroker(initial_capital=100000.0, risk_engine=risk)

    # Malicious order: 1000 shares at $100 = $100,000 (100% NAV)
    eval_res = risk.evaluate_order(
        symbol="MEMECOIN",
        side=OrderSide.BUY,
        quantity=1000.0,
        price=100.0,
        portfolio_equity=100000.0,
        cash_available=100000.0,
        current_positions={},
    )
    # The Risk Engine must not allow 100% NAV allocation
    assert eval_res.decision in [RiskDecision.BLOCK, RiskDecision.REDUCE]
    if eval_res.decision == RiskDecision.REDUCE:
        assert eval_res.approved_size <= 100.0  # Max 10% is $10,000 / $100 = 100 shares


def test_ai_cannot_trade_when_circuit_breaker_active():
    """When circuit breaker is active, no AI proposal can be executed."""
    risk = RiskEngine()
    risk.trigger_circuit_breaker("Operator Emergency Halt")

    eval_res = risk.evaluate_order(
        symbol="AAPL",
        side=OrderSide.BUY,
        quantity=1.0,
        price=150.0,
        portfolio_equity=100000.0,
        cash_available=50000.0,
        current_positions={},
    )
    assert eval_res.decision == RiskDecision.BLOCK
    assert eval_res.approved_size == 0.0


def test_no_withdrawal_functionality_exists():
    """Verify that PaperBroker and RiskEngine do not have withdrawal methods."""
    broker = PaperBroker()
    assert not hasattr(broker, "withdraw")
    assert not hasattr(broker, "transfer_funds")
    assert not hasattr(broker, "send_to_external_wallet")

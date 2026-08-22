import pytest
from core.domain.entities import OrderSide, RiskDecision
from core.risk.kill_switch import kill_switch
from risk.engine import RiskEngine


@pytest.fixture(autouse=True)
def clean_kill_switch():
    kill_switch.reset_for_testing()
    yield
    kill_switch.reset_for_testing()


def test_risk_approve_normal_order():
    risk = RiskEngine(max_single_position_pct=0.10)
    eval_res = risk.evaluate_order(
        symbol="AAPL",
        side=OrderSide.BUY,
        quantity=10.0,
        price=150.0,  # $1,500
        portfolio_equity=100000.0,  # Max 10% is $10,000
        cash_available=50000.0,
        current_positions={},
    )
    assert eval_res.decision == RiskDecision.APPROVE
    assert eval_res.approved_size == 10.0


def test_risk_block_excessive_single_position():
    risk = RiskEngine(max_single_position_pct=0.10)
    eval_res = risk.evaluate_order(
        symbol="AAPL",
        side=OrderSide.BUY,
        quantity=200.0,
        price=100.0,  # $20,000 order (20% of NAV)
        portfolio_equity=100000.0,
        cash_available=100000.0,
        current_positions={"AAPL": {"quantity": 100.0, "entry_price": 100.0}}, # already holding 10%
    )
    assert eval_res.decision == RiskDecision.BLOCK
    assert eval_res.approved_size == 0.0
    assert "MAX_SINGLE_ASSET_EXPOSURE" in eval_res.violated_limits


def test_risk_clamp_size_to_limit():
    risk = RiskEngine(max_single_position_pct=0.10)
    eval_res = risk.evaluate_order(
        symbol="AAPL",
        side=OrderSide.BUY,
        quantity=150.0,
        price=100.0,  # $15,000 order
        portfolio_equity=100000.0, # Max $10,000
        cash_available=100000.0,
        current_positions={},
    )
    assert eval_res.decision == RiskDecision.REDUCE
    assert eval_res.approved_size == 100.0  # Clamped to exactly $10,000 / $100


def test_risk_block_crypto_allocation():
    risk = RiskEngine(max_single_position_pct=0.50, max_crypto_exposure_pct=0.25)
    eval_res = risk.evaluate_order(
        symbol="BTC/USDT",
        side=OrderSide.BUY,
        quantity=0.5,
        price=60000.0,  # $30,000 order (30% of NAV)
        portfolio_equity=100000.0,
        cash_available=100000.0,
        current_positions={},
        asset_class="CRYPTO",
    )
    assert eval_res.decision == RiskDecision.BLOCK
    assert "MAX_CRYPTO_EXPOSURE" in eval_res.violated_limits


def test_risk_emergency_circuit_breaker():
    risk = RiskEngine()
    risk.trigger_circuit_breaker("Emergency stop active")

    eval_res = risk.evaluate_order(
        symbol="SPY",
        side=OrderSide.BUY,
        quantity=1.0,
        price=500.0,
        portfolio_equity=100000.0,
        cash_available=100000.0,
        current_positions={},
    )
    assert eval_res.decision == RiskDecision.BLOCK
    assert "CIRCUIT_BREAKER" in eval_res.violated_limits


def test_risk_daily_drawdown_breaker():
    risk = RiskEngine(max_daily_drawdown_pct=0.04) # 4%
    eval_res = risk.evaluate_order(
        symbol="NVDA",
        side=OrderSide.BUY,
        quantity=1.0,
        price=100.0,
        portfolio_equity=100000.0,
        cash_available=50000.0,
        current_positions={},
        daily_pnl_pct=-0.045, # -4.5% drawdown
    )
    assert eval_res.decision == RiskDecision.BLOCK
    assert "MAX_DAILY_DRAWDOWN" in eval_res.violated_limits
    assert risk.circuit_breaker_active

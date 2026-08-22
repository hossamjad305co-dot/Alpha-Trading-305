"""Unit tests for the Deterministic Pre-Trade Risk Engine (10 Invariant Checks)."""

import pytest
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.risk.kill_switch import kill_switch
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from core.schemas.risk import (
    PortfolioState,
    PositionState,
    RiskCheckName,
    RiskConfiguration,
    RiskDecision,
)


@pytest.fixture(autouse=True)
def clean_kill_switch():
    """Ensure clean kill switch state for every test."""
    kill_switch.reset_for_testing()
    yield
    kill_switch.reset_for_testing()


@pytest.fixture
def default_config():
    return RiskConfiguration(
        max_daily_drawdown_pct=0.04,
        max_total_drawdown_pct=0.12,
        max_gross_leverage=2.0,
        max_single_position_pct=0.10,
        max_crypto_exposure_pct=0.25,
        max_sector_exposure_pct=0.35,
        max_order_adv_pct=0.02,
        max_order_dollar_value=50000.0,
        require_stop_loss=False,
        authorized_strategies=["*"],
    )


@pytest.fixture
def clean_portfolio():
    return PortfolioState(
        account_id="acc-test-01",
        account_status="ACTIVE",
        total_equity=100000.0,
        cash_balance=100000.0,
        margin_available=100000.0,
        margin_used=0.0,
        gross_leverage=0.0,
        daily_pnl_pct=0.0,
        peak_to_trough_drawdown_pct=0.0,
        positions={},
    )


def test_check_1_kill_switch_blocks_trade(default_config, clean_portfolio):
    """Check 1: If master kill switch is active, immediately reject trade."""
    engine = DeterministicRiskEngine(default_config)
    kill_switch.activate("CIRCUIT_BREAKER_TEST", "RISK_ADMIN")

    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=10.0,
        limit_price=150.0,
        strategy_id="strat-01",
    )

    result = engine.evaluate(proposal, clean_portfolio)
    assert result.decision == RiskDecision.REJECT
    assert result.approved_quantity == 0.0
    assert RiskCheckName.MASTER_KILL_SWITCH.value in result.failed_checks
    assert any("Master Kill Switch is ACTIVE" in r for r in result.reasons)


def test_check_2_daily_and_total_drawdown(default_config, clean_portfolio):
    """Check 2: Reject trade if daily or total drawdown limit is breached."""
    engine = DeterministicRiskEngine(default_config)

    # Daily drawdown breached (-5% vs max -4%)
    clean_portfolio.daily_pnl_pct = -0.05
    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=10.0,
        limit_price=150.0,
        strategy_id="strat-01",
    )
    result = engine.evaluate(proposal, clean_portfolio)
    assert result.decision == RiskDecision.REJECT
    assert RiskCheckName.DAILY_DRAWDOWN_LIMIT.value in result.failed_checks

    # Reset daily, breach total drawdown (-15% vs max -12%)
    clean_portfolio.daily_pnl_pct = 0.0
    clean_portfolio.peak_to_trough_drawdown_pct = -0.15
    result2 = engine.evaluate(proposal, clean_portfolio)
    assert result2.decision == RiskDecision.REJECT
    assert RiskCheckName.DAILY_DRAWDOWN_LIMIT.value in result2.failed_checks


def test_check_3_gross_leverage_cap(default_config, clean_portfolio):
    """Check 3: Reject or adjust if trade exceeds max gross leverage."""
    engine = DeterministicRiskEngine(default_config)

    # Max leverage is 2.0x on $100k equity = $200k max notional
    # Add existing position of $190k
    clean_portfolio.positions["SPY"] = PositionState(
        symbol="SPY",
        quantity=380.0,
        entry_price=500.0,
        current_price=500.0,
        market_value=190000.0,
    )

    # Proposing $30k new notional (300 * $100 = $30,000) -> total $220k (2.2x > 2.0x)
    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=300.0,
        limit_price=100.0,
        strategy_id="strat-01",
    )
    result = engine.evaluate(proposal, clean_portfolio)
    # Remaining budget is $10k -> max 100 shares
    assert result.decision == RiskDecision.ADJUST
    assert result.approved_quantity == 100.0
    assert RiskCheckName.GROSS_LEVERAGE_CAP.value in result.adjusted_checks


def test_check_4_single_position_concentration_limit(default_config, clean_portfolio):
    """Check 4: Position cannot exceed single position % NAV (10% on $100k = $10,000)."""
    engine = DeterministicRiskEngine(default_config)

    # Propose $20,000 order (200 shares @ $100)
    proposal = TradeProposal(
        symbol="MSFT",
        side=ProposalSide.BUY,
        quantity=200.0,
        limit_price=100.0,
        strategy_id="strat-01",
    )
    result = engine.evaluate(proposal, clean_portfolio)
    # Clamped to 100 shares ($10,000)
    assert result.decision == RiskDecision.ADJUST
    assert result.approved_quantity == 100.0
    assert RiskCheckName.POSITION_CONCENTRATION_LIMIT.value in result.adjusted_checks


def test_check_5_crypto_exposure_limit(default_config, clean_portfolio):
    """Check 5: Aggregate crypto allocation cannot exceed max crypto limit (25% on $100k = $25,000)."""
    engine = DeterministicRiskEngine(default_config)

    # Existing crypto holding: $20,000 BTC
    clean_portfolio.positions["BTC/USDT"] = PositionState(
        symbol="BTC/USDT",
        asset_class="CRYPTO",
        quantity=1.0 / 3.0,
        entry_price=60000.0,
        current_price=60000.0,
        market_value=20000.0,
    )

    # Proposing $10,000 ETH (5 ETH @ $2,000) -> total $30,000 (30% > 25%)
    proposal = TradeProposal(
        symbol="ETH/USDT",
        asset_class="CRYPTO",
        side=ProposalSide.BUY,
        quantity=5.0,
        limit_price=2000.0,
        strategy_id="strat-01",
    )
    result = engine.evaluate(proposal, clean_portfolio)
    # Remaining budget is $5,000 -> 2.5 ETH
    assert result.decision == RiskDecision.ADJUST
    assert result.approved_quantity == 2.5
    assert RiskCheckName.EXPOSURE_LIMITS.value in result.adjusted_checks


def test_check_6_order_size_and_adv_limits(default_config, clean_portfolio):
    """Check 6: Respect absolute dollar cap ($50k) and 20d ADV limit (2%)."""
    engine = DeterministicRiskEngine(default_config)

    # 20d ADV is 10,000 shares -> 2% ADV cap = 200 shares
    proposal = TradeProposal(
        symbol="XYZ",
        side=ProposalSide.BUY,
        quantity=500.0,
        limit_price=10.0,
        strategy_id="strat-01",
        metadata={"adv_20d_shares": 10000.0},
    )
    result = engine.evaluate(proposal, clean_portfolio)
    assert result.decision == RiskDecision.ADJUST
    assert result.approved_quantity == 200.0
    assert RiskCheckName.POSITION_SIZE_ADV_LIMIT.value in result.adjusted_checks


def test_check_7_order_sanity_validation(default_config, clean_portfolio):
    """Check 7: Reject invalid quantities, prices, or missing mandatory stop loss."""
    config_with_sl = RiskConfiguration(require_stop_loss=True)
    engine = DeterministicRiskEngine(config_with_sl)

    # Missing stop loss
    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=10.0,
        limit_price=150.0,
        stop_loss_price=None,
        strategy_id="strat-01",
    )
    result = engine.evaluate(proposal, clean_portfolio)
    assert result.decision == RiskDecision.REJECT
    assert RiskCheckName.ORDER_VALIDATION.value in result.failed_checks

    # With valid stop loss
    proposal.stop_loss_price = 140.0
    result2 = engine.evaluate(proposal, clean_portfolio)
    assert result2.decision == RiskDecision.APPROVE
    assert RiskCheckName.ORDER_VALIDATION.value in result2.passed_checks


def test_check_8_strategy_authorization(clean_portfolio):
    """Check 8: Reject trade from unauthorized strategy."""
    restricted_config = RiskConfiguration(authorized_strategies=["strat-authorized-01"])
    engine = DeterministicRiskEngine(restricted_config)

    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=10.0,
        limit_price=150.0,
        strategy_id="strat-unauthorized-99",
    )
    result = engine.evaluate(proposal, clean_portfolio)
    assert result.decision == RiskDecision.REJECT
    assert RiskCheckName.STRATEGY_AUTHORIZATION.value in result.failed_checks


def test_check_9_account_solvency_and_status(default_config, clean_portfolio):
    """Check 9: Reject trade if account is FROZEN or margin insufficient."""
    engine = DeterministicRiskEngine(default_config)

    # Account is FROZEN
    clean_portfolio.account_status = "FROZEN"
    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=10.0,
        limit_price=150.0,
        strategy_id="strat-01",
    )
    result = engine.evaluate(proposal, clean_portfolio)
    assert result.decision == RiskDecision.REJECT
    assert RiskCheckName.ACCOUNT_SOLVENCY_STATUS.value in result.failed_checks

    # Account is ACTIVE but has zero margin available
    clean_portfolio.account_status = "ACTIVE"
    clean_portfolio.margin_available = 0.0
    result2 = engine.evaluate(proposal, clean_portfolio)
    assert result2.decision == RiskDecision.REJECT
    assert RiskCheckName.ACCOUNT_SOLVENCY_STATUS.value in result2.failed_checks


def test_check_10_trading_session_restriction(default_config, clean_portfolio):
    """Check 10: Reject trade if trading session is closed."""
    engine = DeterministicRiskEngine(default_config)

    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        quantity=10.0,
        limit_price=150.0,
        strategy_id="strat-01",
        metadata={"session_open": False},
    )
    result = engine.evaluate(proposal, clean_portfolio)
    assert result.decision == RiskDecision.REJECT
    assert RiskCheckName.TRADING_SESSION_RESTRICTION.value in result.failed_checks


def test_approve_valid_trade_all_checks_passed(default_config, clean_portfolio):
    """Verify that a compliant trade cleanly passes all 10 checks with APPROVE."""
    engine = DeterministicRiskEngine(default_config)

    proposal = TradeProposal(
        symbol="NVDA",
        side=ProposalSide.BUY,
        quantity=10.0,
        limit_price=120.0,
        stop_loss_price=110.0,
        take_profit_price=140.0,
        strategy_id="strat-momentum-01",
    )

    result = engine.evaluate(proposal, clean_portfolio)
    assert result.decision == RiskDecision.APPROVE
    assert result.approved_quantity == 10.0
    assert len(result.failed_checks) == 0
    assert len(result.adjusted_checks) == 0
    assert len(result.passed_checks) == 10

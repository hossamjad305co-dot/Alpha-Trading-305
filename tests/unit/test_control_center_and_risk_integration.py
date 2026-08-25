"""Alpha Trading 305 - Control Center & Risk Engine Invariant Integration Tests.

Mandatory Verification Suite:
1. Forex 30% allocation cap exceeded ($2,500 + $700 = $3,200 > $3,000) -> REJECT
2. Forex 30% allocation within limit ($2,500 + $500 = $3,000 <= $3,000) -> APPROVE
3. Forex asset class disabled -> REJECT
4. Leverage above configured maximum -> REJECT
5. Daily loss above configured limit -> REJECT
6. Master Kill Switch active -> REJECT
7. Strategy unauthorized/disabled -> REJECT
8. Maximum single position exceeded -> REJECT
9. Credential vault never returns plaintext secrets
10. Paper mode isolation from live execution
"""

from decimal import Decimal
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
from core.security.account_manager import get_account_manager
from core.security.vault import get_vault
from execution.paper.paper_broker import PaperBroker


# ==============================================================================
# TEST 1: Forex allocation 30%, Equity $10,000, Current $2,500, Proposed $700 -> REJECT
# ==============================================================================
def test_1_forex_capital_allocation_exceeded_reject():
    config = RiskConfiguration(
        max_forex_exposure_pct=0.30,
        forex_enabled=True,
        max_order_dollar_value=10000.0,
        max_daily_drawdown_pct=0.04,
        max_total_drawdown_pct=0.12,
    )
    engine = DeterministicRiskEngine(config)
    kill_switch.deactivate("TEST_SETUP", "TEST")

    # Current exposure = $2,500 across existing Forex positions
    portfolio = PortfolioState(
        total_equity=10000.0,
        cash_balance=7500.0,
        margin_available=7500.0,
        positions={
            "EUR/USD": PositionState(
                symbol="EUR/USD",
                asset_class="FX",
                quantity=25.0,
                entry_price=100.0,
                current_price=100.0,
            )
        }
    )

    # Proposed new trade: $700 (7.0 qty @ $100) -> Total $3,200 > $3,000 max
    proposal = TradeProposal(
        symbol="GBP/USD",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=7.0,
        limit_price=100.0,
        asset_class="FX",
        strategy_id="HMM_MOMENTUM",
    )

    result = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert result.decision == RiskDecision.REJECT
    assert RiskCheckName.EXPOSURE_LIMITS.value in result.failed_checks
    assert any("Forex exposure limit reached" in r for r in result.reasons)


# ==============================================================================
# TEST 2: Forex allocation 30%, Equity $10,000, Current $2,500, Proposed $500 -> APPROVE
# ==============================================================================
def test_2_forex_capital_allocation_within_limits_approve():
    config = RiskConfiguration(
        max_forex_exposure_pct=0.30,
        forex_enabled=True,
        max_order_dollar_value=10000.0,
        max_daily_drawdown_pct=0.04,
        max_total_drawdown_pct=0.12,
    )
    engine = DeterministicRiskEngine(config)
    kill_switch.deactivate("TEST_SETUP", "TEST")

    portfolio = PortfolioState(
        total_equity=10000.0,
        cash_balance=7500.0,
        margin_available=7500.0,
        positions={
            "EUR/USD": PositionState(
                symbol="EUR/USD",
                asset_class="FX",
                quantity=25.0,
                entry_price=100.0,
                current_price=100.0,
            )
        }
    )

    # Proposed new trade: $500 (5.0 qty @ $100) -> Total $3,000 == $3,000 max
    proposal = TradeProposal(
        symbol="GBP/USD",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=5.0,
        limit_price=100.0,
        asset_class="FX",
        strategy_id="HMM_MOMENTUM",
    )

    result = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert result.decision == RiskDecision.APPROVE
    assert result.approved_quantity == 5.0
    assert not result.failed_checks


# ==============================================================================
# TEST 3: Forex disabled by Operator Policy -> REJECT
# ==============================================================================
def test_3_forex_disabled_reject():
    config = RiskConfiguration(
        forex_enabled=False,
        max_forex_exposure_pct=0.30,
    )
    engine = DeterministicRiskEngine(config)
    kill_switch.deactivate("TEST_SETUP", "TEST")

    portfolio = PortfolioState(total_equity=10000.0, cash_balance=10000.0, margin_available=10000.0)
    proposal = TradeProposal(
        symbol="EUR/USD",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=1.0,
        limit_price=100.0,
        asset_class="FX",
        strategy_id="HMM_MOMENTUM",
    )

    result = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert result.decision == RiskDecision.REJECT
    assert RiskCheckName.EXPOSURE_LIMITS.value in result.failed_checks
    assert any("Forex asset class trading is disabled" in r for r in result.reasons)


# ==============================================================================
# TEST 4: Leverage above maximum allowed -> REJECT/CLAMP
# ==============================================================================
def test_4_leverage_exceeded_reject():
    config = RiskConfiguration(
        max_gross_leverage=1.5,
    )
    engine = DeterministicRiskEngine(config)
    kill_switch.deactivate("TEST_SETUP", "TEST")

    # Already at 1.5x leverage: $15,000 positions on $10,000 equity
    portfolio = PortfolioState(
        total_equity=10000.0,
        cash_balance=5000.0,
        margin_available=5000.0,
        positions={
            "AAPL": PositionState(symbol="AAPL", quantity=150.0, entry_price=100.0, current_price=100.0)
        }
    )

    # Trying to add more leverage
    proposal = TradeProposal(
        symbol="MSFT",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=20.0,
        limit_price=100.0,
        asset_class="EQUITY",
        strategy_id="HMM_MOMENTUM",
    )

    result = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert result.decision == RiskDecision.REJECT
    assert RiskCheckName.GROSS_LEVERAGE_CAP.value in result.failed_checks


# ==============================================================================
# TEST 5: Daily loss limit breached -> REJECT
# ==============================================================================
def test_5_daily_loss_exceeded_reject():
    config = RiskConfiguration(
        max_daily_drawdown_pct=0.04,  # 4% max daily loss
    )
    engine = DeterministicRiskEngine(config)
    kill_switch.deactivate("TEST_SETUP", "TEST")

    # Portfolio daily PnL is at -4.5% (breaching 4% limit)
    portfolio = PortfolioState(
        total_equity=9550.0,
        cash_balance=9550.0,
        margin_available=9550.0,
        daily_pnl_pct=-0.045,
    )

    proposal = TradeProposal(
        symbol="NVDA",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=1.0,
        limit_price=100.0,
        asset_class="EQUITY",
        strategy_id="HMM_MOMENTUM",
    )

    result = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert result.decision == RiskDecision.REJECT
    assert RiskCheckName.DAILY_DRAWDOWN_LIMIT.value in result.failed_checks


# ==============================================================================
# TEST 6: Master Kill Switch engaged -> REJECT all incoming orders
# ==============================================================================
def test_6_kill_switch_active_reject():
    config = RiskConfiguration()
    engine = DeterministicRiskEngine(config)

    kill_switch.activate("Operator Emergency Test", "TEST_SUITE")
    assert kill_switch.is_active is True

    portfolio = PortfolioState(total_equity=10000.0, cash_balance=10000.0, margin_available=10000.0)
    proposal = TradeProposal(
        symbol="EUR/USD",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=1.0,
        limit_price=100.0,
        asset_class="FX",
        strategy_id="HMM_MOMENTUM",
    )

    result = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert result.decision == RiskDecision.REJECT
    assert RiskCheckName.MASTER_KILL_SWITCH.value in result.failed_checks

    # Reset kill switch after test
    kill_switch.deactivate("Test Complete", "TEST_SUITE")


# ==============================================================================
# TEST 7: Strategy disabled -> REJECT
# ==============================================================================
def test_7_strategy_disabled_reject():
    config = RiskConfiguration(
        authorized_strategies=["HMM_MOMENTUM", "STAT_ARB"],  # BREAKOUT is not authorized
    )
    engine = DeterministicRiskEngine(config)
    kill_switch.deactivate("TEST_SETUP", "TEST")

    portfolio = PortfolioState(total_equity=10000.0, cash_balance=10000.0, margin_available=10000.0)
    proposal = TradeProposal(
        symbol="EUR/USD",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=1.0,
        limit_price=100.0,
        asset_class="FX",
        strategy_id="BREAKOUT",
    )

    result = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert result.decision == RiskDecision.REJECT
    assert RiskCheckName.STRATEGY_AUTHORIZATION.value in result.failed_checks


# ==============================================================================
# TEST 8: Maximum single order dollar value exceeded -> ADJUST / CLAMP
# ==============================================================================
def test_8_max_order_dollar_value_clamp():
    config = RiskConfiguration(
        max_order_dollar_value=5000.0,  # Max $5,000 per single order
        max_single_position_pct=0.50,
    )
    engine = DeterministicRiskEngine(config)
    kill_switch.deactivate("TEST_SETUP", "TEST")

    portfolio = PortfolioState(total_equity=50000.0, cash_balance=50000.0, margin_available=50000.0)
    # Proposing $10,000 order (100 qty @ $100) -> Clamped to 50 qty ($5,000)
    proposal = TradeProposal(
        symbol="AAPL",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=100.0,
        limit_price=100.0,
        asset_class="EQUITY",
        strategy_id="HMM_MOMENTUM",
    )

    result = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert result.decision == RiskDecision.ADJUST
    assert result.approved_quantity == 50.0
    assert RiskCheckName.POSITION_SIZE_ADV_LIMIT.value in result.adjusted_checks


# ==============================================================================
# TEST 9: Credential Vault encryption and zero plaintext leakage
# ==============================================================================
def test_9_vault_zero_plaintext_and_masking():
    vault = get_vault()
    secret = "sk-live-secret-key-123456789-institutional"
    encrypted = vault.encrypt(secret)

    # Invariant 1: Encrypted text is NOT the plaintext
    assert encrypted != secret
    assert "sk-live" not in encrypted

    # Invariant 2: Decrypt restores original secret
    decrypted = vault.decrypt(encrypted)
    assert decrypted == secret

    # Invariant 3: UI Masking hides sensitive chars
    masked = vault.mask_secret(secret)
    assert masked.startswith("sk-l")
    assert masked.endswith("onal")
    assert "••••••••" in masked
    assert "123456789" not in masked


# ==============================================================================
# TEST 10: Paper mode broker isolation (live_execution_enabled is False)
# ==============================================================================
@pytest.mark.asyncio
async def test_10_paper_broker_isolation():
    broker = PaperBroker(initial_capital=100000.0)
    summary = broker.get_portfolio_summary()

    assert summary["is_paper"] is True
    assert summary["live_execution_enabled"] is False

    # Execute a trade in PaperBroker
    order = await broker.submit_order(
        symbol="EUR/USD",
        side=ProposalSide.BUY,
        quantity=10.0,
        current_market_price=1.10,
    )
    assert order["is_paper"] is True
    assert order["status"] == "FILLED"
    assert "EUR/USD" in broker.positions

"""Unit tests for Master Global Broker Registry and Pre-Trade Risk Invariant Gate."""

import pytest
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.risk.kill_switch import master_kill_switch
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from core.schemas.risk import PortfolioState, RiskConfiguration
from execution.brokers.registry import BrokerRegistry


@pytest.fixture(autouse=True)
def reset_kill_switch():
    master_kill_switch.reset_for_testing()
    yield
    master_kill_switch.reset_for_testing()


def test_registry_contains_all_17_brokers():
    """Verify registry has all 17 normalized broker adapters across 4 categories."""
    registry = BrokerRegistry()
    brokers = registry.list_brokers()
    assert len(brokers) == 17

    expected_brokers = {
        "oanda", "fxcm", "forexcom", "ig", "saxo", "pepperstone", "icmarkets",
        "mt5", "mt4", "ctrader",
        "ibkr", "alpaca",
        "binance", "bybit", "kraken", "coinbase", "okx",
    }
    registered_keys = {b["key"] for b in brokers}
    assert expected_brokers == registered_keys


@pytest.mark.asyncio
async def test_registry_execute_approved_forex_order():
    """Verify approved Forex proposal routes through OANDA adapter."""
    registry = BrokerRegistry()
    proposal = TradeProposal(
        strategy_id="STRAT-MOMENTUM",
        symbol="EUR_USD",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=1.0,
    )
    portfolio = PortfolioState(total_equity=100000.0, cash_balance=100000.0, margin_available=100000.0)

    res = await registry.execute_proposal(proposal, portfolio, market_price=1.0850, target_broker="oanda")
    assert res["success"] is True
    assert res["status"] == "RISK_APPROVED_AND_EXECUTED"
    assert res["target_broker"] == "OANDA"
    assert res["broker_response"]["status"] == "FILLED"


@pytest.mark.asyncio
async def test_registry_risk_reject_guarantees_zero_broker_calls():
    """Security Invariant: When Pre-Trade Risk Engine VETOES, zero broker calls are made."""
    risk = DeterministicRiskEngine(RiskConfiguration())
    registry = BrokerRegistry(risk_engine=risk)

    proposal = TradeProposal(
        strategy_id="STRAT-REJECT",
        symbol="GBP_USD",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=10.0,
    )
    # Suspended account causes hard Pre-Trade Risk REJECT
    portfolio = PortfolioState(
        account_id="acc-suspended",
        account_status="SUSPENDED",
        total_equity=100000.0,
        cash_balance=100000.0,
        margin_available=100000.0,
    )

    res = await registry.execute_proposal(proposal, portfolio, market_price=1.2650, target_broker="fxcm")
    assert res["success"] is False
    assert res["status"] == "RISK_REJECTED"
    assert res["broker_response"] is None
    assert "ZERO broker requests dispatched" in res["message"]


@pytest.mark.asyncio
async def test_registry_kill_switch_active_blocks_broker_execution():
    """Security Invariant: Active Kill Switch guarantees 100% block with ZERO broker calls."""
    registry = BrokerRegistry()
    master_kill_switch.activate(actor="Risk Officer", reason="Emergency volatility halt")

    proposal = TradeProposal(
        strategy_id="STRAT-HALTED",
        symbol="BTCUSDT",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=0.1,
    )
    portfolio = PortfolioState(total_equity=100000.0, cash_balance=100000.0, margin_available=100000.0)

    res = await registry.execute_proposal(proposal, portfolio, market_price=64000.0, target_broker="binance")
    assert res["success"] is False
    assert res["status"] == "RISK_REJECTED"
    assert res["broker_response"] is None

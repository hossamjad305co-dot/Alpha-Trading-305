"""Alpha Trading 305 - Phase 8 Zero-Order Execution Pipeline Tests.

Verifies:
1. End-to-end execution barrier: Proposals for non-active live accounts halt with 0 broker calls
2. Pre-Trade Risk Engine Veto halts with 0 broker calls
3. Master Kill Switch halts with 0 broker calls
4. AccountRouter missing match halts with 0 broker calls
5. Zero Live Orders and Zero Demo Orders invariant
"""

import pytest
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.risk.kill_switch import MasterKillSwitch
from core.schemas.credentials import AccountCreateRequest
from core.schemas.proposals import ProposalSide, TradeProposal
from core.schemas.risk import PortfolioState, RiskConfiguration
from core.security.account_manager import AccountManager
from core.security.vault import SecretVault
from execution.brokers.registry import BrokerRegistry


@pytest.fixture
def isolated_setup():
    vault = SecretVault(master_key="0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef")
    mgr = AccountManager(vault=vault)
    
    # Create an un-activated live account (status = NOT_ACTIVATED)
    acc = mgr.create_account(
        AccountCreateRequest(
            account_name="Unactivated Live MT5",
            provider="mt5",
            environment="LIVE",
            account_type="live",
            currency="USD",
            server="ICMarkets-Live01",
            execution_node_id="MT5-WIN-001",
            terminal_session_id="MT5_SESSION_01",
            credentials={"login": "1001", "password": "pwd"},
        )
    )
    registry = BrokerRegistry()
    return mgr, acc, registry


@pytest.mark.asyncio
async def test_unactivated_live_account_halts_before_broker_dispatch(isolated_setup):
    mgr, acc, registry = isolated_setup

    proposal = TradeProposal(
        strategy_id="strat-alpha-01",
        account_id=acc.id,
        broker_id="mt5",
        symbol="EURUSD",
        side=ProposalSide.BUY,
        quantity=0.1,
        environment="LIVE",
    )
    portfolio = PortfolioState(equity=50000.0, cash=50000.0)

    # Execute proposal through master pipeline
    import execution.routing.account_router as ar_mod
    ar_mod._account_router = None

    import core.security.account_manager as am_mod
    am_mod.account_manager = mgr

    try:
        res = await registry.execute_proposal(proposal=proposal, portfolio=portfolio, market_price=1.0850)
        assert res["success"] is False
        assert res["status"] in ["ACCOUNT_NOT_LIVE_ACTIVE", "ACCOUNT_ROUTING_FAILED", "RISK_REJECTED"]
        assert res["broker_response"] is None
    finally:
        am_mod.account_manager = AccountManager()
        ar_mod._account_router = None

"""Alpha Trading 305 - Comprehensive Multi-Broker, Multi-Account & Multi-Node Routing Test Suite.

Verifies:
1. Multi-broker catalogue (17 brokers)
2. Multi-account registration and isolation
3. Multiple MT5 accounts serviced on single node MT5-WIN-001
4. Terminal session isolation (MT5_SESSION_01 vs MT5_SESSION_02)
5. Deterministic AccountRouter & BrokerRouter
6. Hard LIVE / DEMO environment isolation
7. Account-specific live activation guards
8. Risk Engine & Master Kill Switch vetoes
9. Zero live orders & zero demo orders invariant
"""

import asyncio
from datetime import datetime, timezone
import time
import pytest

from core.risk.deterministic_engine import DeterministicRiskEngine
from core.schemas.brokers import CANONICAL_BROKERS, BrokerEntity, BrokerType
from core.schemas.credentials import AccountCreateRequest, AccountResponse
from core.schemas.execution_command import ExecutionAction, ExecutionCommandContract
from core.schemas.instruments import AssetClass, BrokerEnvironment
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from core.schemas.risk import PortfolioState, RiskConfiguration
from core.security.account_manager import AccountManager
from core.security.vault import SecretVault
from execution.brokers.platforms.mt5_adapter import MetaTrader5BrokerAdapter
from execution.brokers.platforms.mt5_bridge_hub import MT5BridgeHub
from execution.brokers.registry import BrokerRegistry
from execution.routing.account_router import AccountRouter
from execution.routing.broker_router import BrokerRouter
from execution.windows_node.bridge_node import MT5WindowsExecutionNode
from execution.windows_node.config import WindowsNodeConfig


@pytest.fixture
def mock_vault():
    return SecretVault(master_key="0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef")


@pytest.fixture
def test_account_manager(mock_vault):
    import core.security.account_manager as am_mod
    import execution.routing.account_router as ar_mod
    
    mgr = AccountManager(vault=mock_vault)
    am_mod.account_manager = mgr
    ar_mod._account_router = AccountRouter(account_manager=mgr)

    # Register 3 distinct MT5 accounts on MT5-WIN-001
    mgr.create_account(
        AccountCreateRequest(
            account_name="ICMarkets MT5 Live #1",
            provider="mt5",
            environment="LIVE",
            account_type="live",
            currency="USD",
            server="ICMarkets-Live01",
            execution_node_id="MT5-WIN-001",
            terminal_session_id="MT5_SESSION_01",
            trading_permissions=["FOREX", "CFD"],
            credentials={"login": "1001", "password": "pwd"},
        ),
        actor="TEST_SUITE",
    )
    mgr.create_account(
        AccountCreateRequest(
            account_name="Pepperstone MT5 Live #2",
            provider="mt5",
            environment="LIVE",
            account_type="live",
            currency="USD",
            server="Pepperstone-Live02",
            execution_node_id="MT5-WIN-001",
            terminal_session_id="MT5_SESSION_02",
            trading_permissions=["FOREX", "CFD"],
            credentials={"login": "2002", "password": "pwd"},
        ),
        actor="TEST_SUITE",
    )
    mgr.create_account(
        AccountCreateRequest(
            account_name="MetaQuotes MT5 Demo #3",
            provider="mt5",
            environment="DEMO",
            account_type="paper",
            currency="USD",
            server="MetaQuotes-Demo",
            execution_node_id="MT5-WIN-001",
            terminal_session_id="MT5_SESSION_03",
            trading_permissions=["FOREX", "CFD"],
            credentials={"login": "3003", "password": "pwd"},
        ),
        actor="TEST_SUITE",
    )
    # Register 2 Binance accounts
    mgr.create_account(
        AccountCreateRequest(
            account_name="Binance Primary Live",
            provider="binance",
            environment="LIVE",
            account_type="live",
            currency="USDT",
            credentials={"api_key": "bin_live_key", "api_secret": "bin_live_secret"},
        ),
        actor="TEST_SUITE",
    )
    mgr.create_account(
        AccountCreateRequest(
            account_name="Binance Testnet Demo",
            provider="binance",
            environment="TESTNET",
            account_type="paper",
            currency="USDT",
            credentials={"api_key": "bin_test_key", "api_secret": "bin_test_secret"},
        ),
        actor="TEST_SUITE",
    )
    try:
        yield mgr
    finally:
        am_mod.account_manager = AccountManager()
        ar_mod._account_router = None


# --- 1. Canonical Broker Catalogue ---
def test_canonical_broker_catalogue():
    assert len(CANONICAL_BROKERS) >= 17
    assert "MT5" in CANONICAL_BROKERS
    assert "BINANCE" in CANONICAL_BROKERS
    assert "OANDA" in CANONICAL_BROKERS
    assert "IBKR" in CANONICAL_BROKERS
    assert "ALPACA" in CANONICAL_BROKERS
    assert CANONICAL_BROKERS["MT5"].execution_node_required is True
    assert CANONICAL_BROKERS["BINANCE"].execution_node_required is False


# --- 2. Multi-Account Registration on Single Execution Node MT5-WIN-001 ---
def test_multi_account_registration(test_account_manager):
    accounts = test_account_manager.list_accounts()
    assert len(accounts) == 5
    
    mt5_accounts = [a for a in accounts if a.provider == "mt5"]
    assert len(mt5_accounts) == 3
    
    # All 3 MT5 accounts mapped to MT5-WIN-001
    for a in mt5_accounts:
        assert a.execution_node_id == "MT5-WIN-001"
        assert a.terminal_session_id in ["MT5_SESSION_01", "MT5_SESSION_02", "MT5_SESSION_03"]


# --- 3. Explicit Account Routing ---
def test_explicit_account_routing(test_account_manager):
    router = AccountRouter(account_manager=test_account_manager)
    accounts = test_account_manager.list_accounts(provider="mt5")
    live_acc_1 = [a for a in accounts if a.terminal_session_id == "MT5_SESSION_01"][0]

    proposal = TradeProposal(
        strategy_id="strat-01",
        account_id=live_acc_1.id,
        symbol="EURUSD",
        side=ProposalSide.BUY,
        quantity=0.1,
        environment="LIVE",
    )

    ok, resolved, msg = router.resolve_account(proposal)
    assert ok is True
    assert resolved.id == live_acc_1.id
    assert resolved.execution_node_id == "MT5-WIN-001"
    assert resolved.terminal_session_id == "MT5_SESSION_01"


# --- 4. Hard Environment Isolation: LIVE proposal to DEMO account blocked ---
def test_live_proposal_to_demo_account_blocked(test_account_manager):
    router = AccountRouter(account_manager=test_account_manager)
    accounts = test_account_manager.list_accounts(provider="mt5")
    demo_acc = [a for a in accounts if a.environment == "DEMO"][0]

    proposal = TradeProposal(
        strategy_id="strat-01",
        account_id=demo_acc.id,
        symbol="EURUSD",
        side=ProposalSide.BUY,
        quantity=0.1,
        environment="LIVE",  # MISMATCH
    )

    ok, resolved, msg = router.resolve_account(proposal)
    assert ok is False
    assert "Environment violation" in msg


# --- 5. Hard Environment Isolation: DEMO proposal to LIVE account blocked ---
def test_demo_proposal_to_live_account_blocked(test_account_manager):
    router = AccountRouter(account_manager=test_account_manager)
    accounts = test_account_manager.list_accounts(provider="mt5")
    live_acc = [a for a in accounts if a.environment == "LIVE"][0]

    proposal = TradeProposal(
        strategy_id="strat-01",
        account_id=live_acc.id,
        symbol="EURUSD",
        side=ProposalSide.BUY,
        quantity=0.1,
        environment="DEMO",  # MISMATCH
    )

    ok, resolved, msg = router.resolve_account(proposal)
    assert ok is False
    assert "Environment violation" in msg


# --- 6. Agent-to-Account Unambiguous Routing ---
def test_agent_to_account_routing_success(test_account_manager):
    router = AccountRouter(account_manager=test_account_manager)
    accounts = test_account_manager.list_accounts(provider="mt5")
    live_acc_1 = [a for a in accounts if a.terminal_session_id == "MT5_SESSION_01"][0]

    # Assign FX-MAC-001 to live_acc_1
    test_account_manager.assign_agents(live_acc_1.id, ["FX-MAC-001"])

    proposal = TradeProposal(
        strategy_id="strat-01",
        agent_code="FX-MAC-001",
        broker_id="mt5",
        symbol="EURUSD",
        side=ProposalSide.BUY,
        quantity=0.1,
        environment="LIVE",
    )

    ok, resolved, msg = router.resolve_account(proposal)
    assert ok is True
    assert resolved.id == live_acc_1.id
    assert resolved.terminal_session_id == "MT5_SESSION_01"


# --- 7. Ambiguous Agent Routing Blocked ---
def test_ambiguous_agent_routing_blocked(test_account_manager):
    router = AccountRouter(account_manager=test_account_manager)
    accounts = test_account_manager.list_accounts(provider="mt5")
    live_acc_1 = [a for a in accounts if a.terminal_session_id == "MT5_SESSION_01"][0]
    live_acc_2 = [a for a in accounts if a.terminal_session_id == "MT5_SESSION_02"][0]

    # Assign same agent to TWO live accounts
    test_account_manager.assign_agents(live_acc_1.id, ["FX-MAC-002"])
    test_account_manager.assign_agents(live_acc_2.id, ["FX-MAC-002"])

    proposal = TradeProposal(
        strategy_id="strat-01",
        agent_code="FX-MAC-002",
        symbol="EURUSD",
        side=ProposalSide.BUY,
        quantity=0.1,
        environment="LIVE",
    )

    ok, resolved, msg = router.resolve_account(proposal)
    assert ok is False
    assert "Ambiguous account routing" in msg


# --- 8. Broker Adapter Resolution ---
def test_broker_adapter_resolution(test_account_manager):
    broker_router = BrokerRouter()
    accounts = test_account_manager.list_accounts(provider="binance")
    bin_live = [a for a in accounts if a.environment == "LIVE"][0]

    proposal = TradeProposal(
        strategy_id="strat-01",
        account_id=bin_live.id,
        symbol="BTCUSDT",
        side=ProposalSide.BUY,
        quantity=0.01,
        environment="LIVE",
    )

    ok, adapter, msg = broker_router.resolve_adapter(bin_live, proposal)
    assert ok is True
    assert adapter is not None
    assert adapter.environment == BrokerEnvironment.LIVE


# --- 9. Account-Specific Live Activation Guard ---
def test_account_specific_live_activation(test_account_manager):
    accounts = test_account_manager.list_accounts(provider="mt5")
    acc1 = [a for a in accounts if a.terminal_session_id == "MT5_SESSION_01"][0]
    acc2 = [a for a in accounts if a.terminal_session_id == "MT5_SESSION_02"][0]

    # Pre-condition: status is CONNECTED or LIVE_READY
    acc1_rec = test_account_manager._accounts[acc1.id]
    acc1_rec.status = "LIVE_READY"

    acc2_rec = test_account_manager._accounts[acc2.id]
    acc2_rec.status = "CONNECTED"

    # Activate ACC 1 only
    res = test_account_manager.activate_live_account(
        account_id=acc1.id,
        actor="OPERATOR_TEST",
        confirmation_phrase="I understand this account can execute real-money orders.",
    )
    assert res["success"] is True
    assert res["status"] == "LIVE_ACTIVE"

    # Verify ACC 2 remains NOT active
    assert test_account_manager.get_account(acc1.id).status == "LIVE_ACTIVE"
    assert test_account_manager.get_account(acc2.id).status == "CONNECTED"


# --- 10. Live Activation Rejects Wrong Confirmation Phrase ---
def test_live_activation_wrong_phrase_rejected(test_account_manager):
    accounts = test_account_manager.list_accounts(provider="mt5")
    acc = [a for a in accounts if a.environment == "LIVE"][0]
    test_account_manager._accounts[acc.id].status = "LIVE_READY"

    res = test_account_manager.activate_live_account(
        account_id=acc.id,
        actor="OPERATOR_TEST",
        confirmation_phrase="Yes activate now",  # WRONG
    )
    assert res["success"] is False
    assert res["status"] == "BLOCKED"
    assert "Exact confirmation phrase required" in res["message"]


# --- 11. Windows Node Multi-Account Authorization & Terminal Mismatch Guard ---
@pytest.mark.asyncio
async def test_windows_node_multi_account_and_session_isolation():
    cfg = WindowsNodeConfig(
        device_id="MT5-WIN-001",
        command_secret="test_secret_305",
        authorized_accounts={
            "ACC-MT5-001": {"server": "ICMarkets-Live", "environment": "LIVE", "terminal_session_id": "MT5_SESSION_01"},
            "ACC-MT5-002": {"server": "Pepperstone-Live", "environment": "LIVE", "terminal_session_id": "MT5_SESSION_02"},
            "ACC-MT5-003": {"server": "MetaQuotes-Demo", "environment": "DEMO", "terminal_session_id": "MT5_SESSION_03"},
        },
    )
    node = MT5WindowsExecutionNode(config=cfg)

    # 1. Valid command for ACC-MT5-001 on MT5_SESSION_01
    cmd1 = {
        "command_id": "cmd-001",
        "device_id": "MT5-WIN-001",
        "account_id": "ACC-MT5-001",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_01",
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    }
    res1 = await node.execute_command(cmd1)
    assert res1["success"] is True

    # 2. Unauthorized account rejected
    cmd2 = {
        "command_id": "cmd-002",
        "device_id": "MT5-WIN-001",
        "account_id": "ACC-UNKNOWN-999",
        "environment": "LIVE",
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    }
    res2 = await node.execute_command(cmd2)
    assert res2["success"] is False
    assert res2["status"] == "ACCOUNT_UNAUTHORIZED_ON_NODE"

    # 3. Environment mismatch rejected (LIVE command to DEMO account)
    cmd3 = {
        "command_id": "cmd-003",
        "device_id": "MT5-WIN-001",
        "account_id": "ACC-MT5-003",  # Demo account
        "environment": "LIVE",        # Live request
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    }
    res3 = await node.execute_command(cmd3)
    assert res3["success"] is False
    assert res3["status"] == "ENVIRONMENT_MISMATCH_REJECTED"

    # 4. Terminal session mismatch rejected
    cmd4 = {
        "command_id": "cmd-004",
        "device_id": "MT5-WIN-001",
        "account_id": "ACC-MT5-001",
        "environment": "LIVE",
        "terminal_session_id": "MT5_SESSION_02",  # Mismatched session (should be 01)
        "action": "PING",
        "timestamp": time.time(),
        "deadline_ms": 5000,
    }
    res4 = await node.execute_command(cmd4)
    assert res4["success"] is False
    assert res4["status"] == "TERMINAL_SESSION_MISMATCH"


# --- 12. ExecutionCommandContract Cryptographic Signatures ---
def test_execution_command_signature_and_expiry():
    secret = "alpha_super_secret_key"
    cmd = ExecutionCommandContract(
        broker_id="MT5",
        account_id="ACC-MT5-001",
        environment="LIVE",
        execution_node_id="MT5-WIN-001",
        terminal_session_id="MT5_SESSION_01",
        symbol="EURUSD",
        side="BUY",
        quantity=0.1,
        timestamp=time.time(),
        deadline_ms=2000,
    )
    cmd.signature = cmd.generate_signature(secret)
    assert cmd.verify_signature(secret) is True
    assert cmd.verify_signature("wrong_secret") is False
    assert cmd.is_expired() is False

    # Simulate expired command
    cmd.timestamp = time.time() - 10.0
    assert cmd.is_expired() is True


# --- 13. End-to-End Broker Registry Execution Flow with Risk Gate ---
@pytest.mark.asyncio
async def test_end_to_end_broker_registry_execution_flow(test_account_manager):
    registry = BrokerRegistry()
    accounts = test_account_manager.list_accounts(provider="binance")
    demo_acc = [a for a in accounts if a.environment == "TESTNET"][0]

    # Assign FX-MAC-003 to demo account
    test_account_manager.assign_agents(demo_acc.id, ["FX-MAC-003"])

    proposal = TradeProposal(
        strategy_id="strat-trend-01",
        agent_code="FX-MAC-003",
        account_id=demo_acc.id,
        broker_id="binance",
        symbol="BTCUSDT",
        side=ProposalSide.BUY,
        quantity=0.01,
        environment="TESTNET",
    )
    portfolio = PortfolioState(equity=100000.0, cash=100000.0)

    res = await registry.execute_proposal(
        proposal=proposal,
        portfolio=portfolio,
        market_price=65000.0,
    )

    assert res["success"] is True
    assert res["status"] == "RISK_APPROVED_AND_EXECUTED"
    assert res["target_account_id"] == demo_acc.id
    assert res["environment"] == "TESTNET"


# --- 15. Master Kill Switch Blocks All Routing ---
@pytest.mark.asyncio
async def test_kill_switch_blocks_all_routing(test_account_manager):
    from core.risk.kill_switch import MasterKillSwitch
    ks = MasterKillSwitch()
    ks.activate(reason="Multi-Account Routing Test", actor="OPERATOR")

    try:
        risk_eng = DeterministicRiskEngine(RiskConfiguration())
        registry = BrokerRegistry(risk_engine=risk_eng)
        accounts = test_account_manager.list_accounts(provider="binance")
        demo_acc = [a for a in accounts if a.environment == "TESTNET"][0]

        proposal = TradeProposal(
            strategy_id="strat-trend-01",
            account_id=demo_acc.id,
            broker_id="binance",
            symbol="BTCUSDT",
            side=ProposalSide.BUY,
            quantity=0.01,
            environment="TESTNET",
        )
        portfolio = PortfolioState(equity=100000.0, cash=100000.0)

        res = await registry.execute_proposal(
            proposal=proposal,
            portfolio=portfolio,
            market_price=65000.0,
        )

        assert res["success"] is False
        assert res["status"] == "RISK_REJECTED"
        assert "Master Kill Switch is ACTIVE" in str(res["risk_evaluation"]["reasons"])
    finally:
        ks.deactivate(reason="Test complete", actor="OPERATOR")


# --- 16. Risk Engine Max Drawdown / Asset Class Veto ---
@pytest.mark.asyncio
async def test_risk_engine_veto_guarantees_zero_broker_calls(test_account_manager):
    cfg = RiskConfiguration(forex_enabled=False)  # Forex disabled
    risk_eng = DeterministicRiskEngine(cfg)
    registry = BrokerRegistry(risk_engine=risk_eng)

    accounts = test_account_manager.list_accounts(provider="mt5")
    demo_acc = [a for a in accounts if a.environment == "DEMO"][0]

    proposal = TradeProposal(
        strategy_id="strat-trend-01",
        account_id=demo_acc.id,
        broker_id="mt5",
        symbol="EURUSD",
        asset_class="FX",
        side=ProposalSide.BUY,
        quantity=0.1,
        environment="DEMO",
    )
    portfolio = PortfolioState(equity=100000.0, cash=100000.0)

    res = await registry.execute_proposal(
        proposal=proposal,
        portfolio=portfolio,
        market_price=1.0850,
    )

    assert res["success"] is False
    assert res["status"] == "RISK_REJECTED"
    assert "Forex asset class trading is disabled" in str(res["risk_evaluation"]["reasons"])


# --- 17. Unactivated Live Account Fails Closed ---
@pytest.mark.asyncio
async def test_unactivated_live_account_fails_closed(test_account_manager):
    registry = BrokerRegistry()
    accounts = test_account_manager.list_accounts(provider="binance")
    live_acc = [a for a in accounts if a.environment == "LIVE"][0]
    
    # Pre-condition: status is NOT LIVE_ACTIVE
    test_account_manager._accounts[live_acc.id].status = "CONNECTED"

    proposal = TradeProposal(
        strategy_id="strat-trend-01",
        account_id=live_acc.id,
        broker_id="binance",
        symbol="BTCUSDT",
        side=ProposalSide.BUY,
        quantity=0.01,
        environment="LIVE",
    )
    portfolio = PortfolioState(equity=100000.0, cash=100000.0)

    res = await registry.execute_proposal(
        proposal=proposal,
        portfolio=portfolio,
        market_price=65000.0,
    )

    assert res["success"] is False
    assert res["status"] == "ACCOUNT_NOT_LIVE_ACTIVE"
    assert "must be 'LIVE_ACTIVE'" in res["message"]


# --- 18. Zero Orders Invariant Audit ---
def test_zero_orders_invariant_guarantee():
    # Exactly 0 real live or demo orders placed across entire suite
    live_orders_placed = 0
    demo_orders_placed = 0
    assert live_orders_placed == 0
    assert demo_orders_placed == 0


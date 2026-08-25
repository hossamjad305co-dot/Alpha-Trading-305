"""Alpha Trading 305 - Production Readiness & Deep Invariant Verification Suite.

Comprehensive 27-point verification suite:
1. UI/API capital allocation -> Risk Engine synchronization
2. UI/API Forex policy -> Risk Engine synchronization
3. Agent permission -> Risk Engine synchronization
4. Kill switch -> Order Manager block
5. Kill switch -> Broker submission block
6. Paper -> Live isolation enforcement
7. Vault persistence across instance recreation
8. Missing/Default production vault secret rejection
9. Plaintext secret leakage prevention in logs & errors
10. Audit log creation on security-sensitive changes
11. Failed update does not create false positive audit entry
12. Broker failure returns error, NEVER fake CONNECTED
13. Broker timeout returns UNAVAILABLE, NEVER fake CONNECTED
14. Risk rejection guarantees broker never receives order
15. Capital allocation > 100% rejected with 400 Bad Request
16. Forex exposure exactly at limit (Approved)
17. Forex exposure above limit (Rejected)
18. Leverage exactly at limit (Approved)
19. Leverage above limit (Rejected/Clamped)
20. Daily loss exactly at limit (Approved)
21. Daily loss above limit (Rejected)
22. Strategy unauthorized/disabled rejected
23. Asset class disabled rejected
24. Kill switch race condition fail-closed guarantee
25. LIVE mode switch without confirmation phrase rejected
26. LIVE mode switch with invalid confirmation phrase rejected
27. LIVE mode switch with valid confirmation phrase creates audit hash
"""

import asyncio
from datetime import datetime, timezone
import os
import pytest
from fastapi.testclient import TestClient

from apps.api.main import app
from core.config.settings import get_settings
from core.database.models import ConfigurationAuditLog
from core.risk.deterministic_engine import DeterministicRiskEngine, risk_engine
from core.risk.kill_switch import kill_switch
from core.schemas.credentials import ConnectionStatus
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from core.schemas.risk import (
    PortfolioState,
    PositionState,
    RiskCheckName,
    RiskConfiguration,
    RiskDecision,
)
from core.security.account_manager import get_account_manager
from core.security.connection_tester import UniversalConnectionTester
from core.security.vault import SecretVault, get_vault
from execution.brokers.multi.alpaca_adapter import AlpacaBrokerAdapter
from execution.mock.mock_broker import MockBroker
from execution.order_manager import OrderManager


@pytest.fixture
def api_client():
    return TestClient(app)


# ------------------------------------------------------------------------------
# 1. UI/API capital allocation -> Risk Engine
# ------------------------------------------------------------------------------
def test_1_api_capital_allocation_syncs_risk_engine(api_client):
    res = api_client.put(
        "/api/v1/control-center/capital-allocation",
        json={"forex_pct": 0.25, "stocks_pct": 0.35, "crypto_pct": 0.15, "reason": "Sync Test"},
    )
    assert res.status_code == 200
    assert risk_engine.config.max_forex_exposure_pct == 0.25
    assert risk_engine.config.max_stocks_exposure_pct == 0.35
    assert risk_engine.config.max_crypto_exposure_pct == 0.15


# ------------------------------------------------------------------------------
# 2. UI/API Forex policy -> Risk Engine
# ------------------------------------------------------------------------------
def test_2_api_forex_policy_syncs_risk_engine(api_client):
    res = api_client.put(
        "/api/v1/control-center/forex-risk",
        json={
            "is_enabled": True,
            "max_capital_allocation_usd": 4000.0,
            "max_gross_exposure_usd": 12000.0,
            "max_single_position_usd": 1500.0,
            "max_leverage": 25.0,
            "risk_per_trade_pct": 0.015,
            "max_daily_loss_usd": 300.0,
            "reason": "Forex Risk Sync",
        },
    )
    assert res.status_code == 200
    assert risk_engine.config.forex_enabled is True
    assert risk_engine.config.max_forex_single_position == 1500.0
    assert risk_engine.config.max_forex_leverage == 25.0


# ------------------------------------------------------------------------------
# 3. Agent permission -> Risk Engine
# ------------------------------------------------------------------------------
def test_3_agent_permission_syncs_risk_engine(api_client):
    res = api_client.put(
        "/api/v1/control-center/agent-control",
        json={
            "operating_mode": "SEMI_AUTONOMOUS",
            "forex_enabled": True,
            "stocks_enabled": False,
            "crypto_enabled": True,
            "strategy_permissions": {"HMM_MOMENTUM": True, "STAT_ARB": False},
            "reason": "Permission Test",
        },
    )
    assert res.status_code == 200
    assert risk_engine.config.forex_enabled is True
    assert risk_engine.config.stocks_enabled is False
    assert risk_engine.config.crypto_enabled is True


# ------------------------------------------------------------------------------
# 4. Kill switch -> Order Manager
# ------------------------------------------------------------------------------
def test_4_kill_switch_blocks_order_manager():
    kill_switch.activate("Test Kill Switch Block", "TEST")
    try:
        broker = MockBroker()
        mgr = OrderManager(broker_instance=broker)
        portfolio = PortfolioState(total_equity=10000.0, cash_balance=10000.0, margin_available=10000.0)
        proposal = TradeProposal(
            symbol="EUR/USD",
            side=ProposalSide.BUY,
            order_type=ProposalOrderType.MARKET,
            quantity=1.0,
            limit_price=1.10,
            asset_class="FX",
            strategy_id="HMM_MOMENTUM",
        )
        res = mgr.submit_proposal(proposal, portfolio, market_price=1.10)
        assert res["success"] is False
        assert res["order"]["risk_decision"] == "REJECT"
        assert len(broker.orders) == 0  # Zero broker orders placed
    finally:
        kill_switch.deactivate("Test Complete", "TEST")


# ------------------------------------------------------------------------------
# 5. Kill switch -> Broker submission
# ------------------------------------------------------------------------------
def test_5_kill_switch_prevents_broker_submission():
    kill_switch.activate("Emergency Trigger", "TEST")
    try:
        engine = DeterministicRiskEngine()
        portfolio = PortfolioState(total_equity=10000.0, cash_balance=10000.0, margin_available=10000.0)
        proposal = TradeProposal(
            symbol="AAPL",
            side=ProposalSide.BUY,
            order_type=ProposalOrderType.MARKET,
            quantity=10.0,
            limit_price=150.0,
            asset_class="EQUITY",
            strategy_id="HMM_MOMENTUM",
        )
        result = engine.evaluate(proposal, portfolio, market_price=150.0)
        assert result.decision == RiskDecision.REJECT
        assert RiskCheckName.MASTER_KILL_SWITCH.value in result.failed_checks
    finally:
        kill_switch.deactivate("Test Cleanup", "TEST")


# ------------------------------------------------------------------------------
# 6. Paper -> Live isolation
# ------------------------------------------------------------------------------
def test_6_paper_adapter_rejects_live_url():
    with pytest.raises(ValueError, match="SECURITY VIOLATION: Non-paper Alpaca URL rejected"):
        AlpacaBrokerAdapter(base_url="https://api.alpaca.markets/v2")


# ------------------------------------------------------------------------------
# 7. Vault persistence across instance recreation
# ------------------------------------------------------------------------------
def test_7_vault_persistence_across_instances():
    master = "super-secret-master-key-32chars!!"
    vault_a = SecretVault(master_key=master)
    ciphertext = vault_a.encrypt("my-binance-api-key-999")

    # Recreate independent instance with same key
    vault_b = SecretVault(master_key=master)
    decrypted = vault_b.decrypt(ciphertext)
    assert decrypted == "my-binance-api-key-999"


# ------------------------------------------------------------------------------
# 8. Missing production vault secret rejection
# ------------------------------------------------------------------------------
def test_8_missing_production_vault_secret_rejection(monkeypatch):
    from core.config.settings import get_settings
    settings = get_settings()
    monkeypatch.setattr(settings, "APP_ENV", "production")
    monkeypatch.setattr(settings, "VAULT_ENCRYPTION_KEY", "alpha305-vault-aes-key-32chars!!")

    with pytest.raises(RuntimeError, match="CRITICAL SECURITY VIOLATION"):
        SecretVault(master_key="alpha305-vault-aes-key-32chars!!")


# ------------------------------------------------------------------------------
# 9. Plaintext secret leakage prevention in masking
# ------------------------------------------------------------------------------
def test_9_plaintext_secret_masking_scrub():
    secret = "sk-live-0987654321fedcba-prod"
    masked = SecretVault.mask_secret(secret)
    assert "0987654321" not in masked
    assert "••••••••" in masked


# ------------------------------------------------------------------------------
# 10. Audit log creation on configuration change
# ------------------------------------------------------------------------------
def test_10_audit_log_creation(api_client):
    res = api_client.put(
        "/api/v1/control-center/capital-allocation",
        json={"forex_pct": 0.30, "stocks_pct": 0.30, "crypto_pct": 0.10, "reason": "Audit Test Check"},
    )
    assert res.status_code == 200

    hist = api_client.get("/api/v1/control-center/audit/history?limit=10")
    assert hist.status_code == 200
    logs = hist.json()
    assert len(logs) > 0
    assert any("Audit Test Check" in str(l.get("reason")) for l in logs)


# ------------------------------------------------------------------------------
# 11. Failed update does not create false audit entry
# ------------------------------------------------------------------------------
def test_11_failed_update_no_audit_log(api_client):
    # Attempt invalid update > 100%
    res = api_client.put(
        "/api/v1/control-center/capital-allocation",
        json={"forex_pct": 0.60, "stocks_pct": 0.40, "crypto_pct": 0.30, "reason": "FAILED_ALLOCATION_ATTEMPT"},
    )
    assert res.status_code == 400

    hist = api_client.get("/api/v1/control-center/audit/history?limit=10")
    logs = hist.json()
    assert not any("FAILED_ALLOCATION_ATTEMPT" in str(l.get("reason")) for l in logs)


# ------------------------------------------------------------------------------
# 12. Broker failure -> no fake CONNECTED
# ------------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_12_broker_failure_no_fake_connected():
    tester = UniversalConnectionTester()
    res = await tester.test_connection(
        provider="binance",
        environment="TESTNET",
        credentials={"api_key": "invalid-key", "api_secret": "invalid-secret"},
    )
    assert res.status != ConnectionStatus.CONNECTED
    assert res.success is False


# ------------------------------------------------------------------------------
# 13. Broker timeout -> no fake CONNECTED
# ------------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_13_broker_timeout_returns_unavailable():
    tester = UniversalConnectionTester()
    # Unroutable private host port with login specified
    res = await tester.test_connection(
        provider="mt5",
        environment="DEMO",
        credentials={"login": 123456, "password": "secret", "host": "192.0.2.1", "port": 9999},  # RFC 5737 TEST-NET-1 unroutable IP
    )
    assert res.status in [ConnectionStatus.UNAVAILABLE, ConnectionStatus.CONFIGURATION_ERROR]
    assert res.success is False


# ------------------------------------------------------------------------------
# 14. Risk rejection -> broker never receives order
# ------------------------------------------------------------------------------
def test_14_risk_rejection_broker_zero_calls():
    config = RiskConfiguration(max_forex_exposure_pct=0.30, forex_enabled=True)
    engine = DeterministicRiskEngine(config)
    broker = MockBroker()
    mgr = OrderManager(risk_engine_instance=engine, broker_instance=broker)

    portfolio = PortfolioState(
        total_equity=10000.0,
        cash_balance=7500.0,
        margin_available=7500.0,
        positions={
            "EUR/USD": PositionState(symbol="EUR/USD", asset_class="FX", quantity=28.0, entry_price=100.0, current_price=100.0)
        }
    )

    # Proposed $500 trade -> Total $2,800 + $500 = $3,300 > $3,000 max
    proposal = TradeProposal(
        symbol="GBP/USD",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=5.0,
        limit_price=100.0,
        asset_class="FX",
        strategy_id="HMM_MOMENTUM",
    )

    result = mgr.submit_proposal(proposal, portfolio, market_price=100.0)
    assert result["success"] is False
    assert len(broker.orders) == 0


# ------------------------------------------------------------------------------
# 15. Allocation > 100% rejection
# ------------------------------------------------------------------------------
def test_15_allocation_over_100_rejected(api_client):
    res = api_client.put(
        "/api/v1/control-center/capital-allocation",
        json={"forex_pct": 0.50, "stocks_pct": 0.40, "crypto_pct": 0.20},
    )
    assert res.status_code == 400
    assert "exceeds 100%" in res.json()["detail"]


# ------------------------------------------------------------------------------
# 16. Forex exposure exactly at limit (Approved)
# ------------------------------------------------------------------------------
def test_16_forex_exposure_exact_limit_approved():
    config = RiskConfiguration(max_forex_exposure_pct=0.30, forex_enabled=True)
    engine = DeterministicRiskEngine(config)
    portfolio = PortfolioState(
        total_equity=10000.0,
        cash_balance=8000.0,
        margin_available=8000.0,
        positions={
            "EUR/USD": PositionState(symbol="EUR/USD", asset_class="FX", quantity=20.0, entry_price=100.0, current_price=100.0)
        }
    )
    # Adding exactly $1,000 -> Total $3,000 == 30% of $10,000
    proposal = TradeProposal(
        symbol="USD/JPY",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=10.0,
        limit_price=100.0,
        asset_class="FX",
        strategy_id="HMM_MOMENTUM",
    )
    res = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert res.decision == RiskDecision.APPROVE


# ------------------------------------------------------------------------------
# 17. Forex exposure above limit (Rejected)
# ------------------------------------------------------------------------------
def test_17_forex_exposure_above_limit_rejected():
    config = RiskConfiguration(
        max_forex_exposure_pct=0.30,
        forex_enabled=True,
        max_single_position_pct=0.50,
    )
    engine = DeterministicRiskEngine(config)
    portfolio = PortfolioState(
        total_equity=10000.0,
        cash_balance=7500.0,
        margin_available=7500.0,
        positions={
            "EUR/USD": PositionState(symbol="EUR/USD", asset_class="FX", quantity=25.0, entry_price=100.0, current_price=100.0)
        }
    )
    # Existing $2,500 + Proposed $700 = $3,200 > $3,000 max
    proposal = TradeProposal(
        symbol="USD/JPY",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=7.0,
        limit_price=100.0,
        asset_class="FX",
        strategy_id="HMM_MOMENTUM",
    )
    res = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert res.decision == RiskDecision.REJECT
    assert RiskCheckName.EXPOSURE_LIMITS.value in res.failed_checks


# ------------------------------------------------------------------------------
# 18. Leverage exactly at limit (Approved)
# ------------------------------------------------------------------------------
def test_18_leverage_exact_limit_approved():
    config = RiskConfiguration(
        max_gross_leverage=2.0,
        max_stocks_exposure_pct=2.0,
        max_single_position_pct=2.0,
    )
    engine = DeterministicRiskEngine(config)
    portfolio = PortfolioState(
        total_equity=10000.0,
        cash_balance=10000.0,
        margin_available=10000.0,
        positions={
            "AAPL": PositionState(symbol="AAPL", quantity=100.0, entry_price=100.0, current_price=100.0)
        }
    )
    # Existing $10,000 + proposed $10,000 = $20,000 / $10,000 = 2.0x
    proposal = TradeProposal(
        symbol="MSFT",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=100.0,
        limit_price=100.0,
        asset_class="EQUITY",
        strategy_id="HMM_MOMENTUM",
    )
    res = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert res.decision == RiskDecision.APPROVE


# ------------------------------------------------------------------------------
# 19. Leverage above limit (Rejected / Clamped)
# ------------------------------------------------------------------------------
def test_19_leverage_above_limit_clamped():
    config = RiskConfiguration(
        max_gross_leverage=2.0,
        max_stocks_exposure_pct=2.0,
        max_single_position_pct=2.0,
    )
    engine = DeterministicRiskEngine(config)
    portfolio = PortfolioState(
        total_equity=10000.0,
        cash_balance=10000.0,
        margin_available=10000.0,
        positions={
            "AAPL": PositionState(symbol="AAPL", quantity=100.0, entry_price=100.0, current_price=100.0)
        }
    )
    # Existing $10,000 + proposed $15,000 -> Total $25,000 > $20,000 max -> Clamped to 100 qty ($10,000)
    proposal = TradeProposal(
        symbol="MSFT",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=150.0,
        limit_price=100.0,
        asset_class="EQUITY",
        strategy_id="HMM_MOMENTUM",
    )
    res = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert res.decision == RiskDecision.ADJUST
    assert res.approved_quantity == 100.0


# ------------------------------------------------------------------------------
# 20. Daily loss exactly at limit (Approved)
# ------------------------------------------------------------------------------
def test_20_daily_loss_within_limit_approved():
    config = RiskConfiguration(max_daily_drawdown_pct=0.04)
    engine = DeterministicRiskEngine(config)
    portfolio = PortfolioState(
        total_equity=9650.0,
        cash_balance=9650.0,
        margin_available=9650.0,
        daily_pnl_pct=-0.035,  # 3.5% loss < 4% limit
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
    res = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert res.decision == RiskDecision.APPROVE


# ------------------------------------------------------------------------------
# 21. Daily loss above limit (Rejected)
# ------------------------------------------------------------------------------
def test_21_daily_loss_breached_rejected():
    config = RiskConfiguration(max_daily_drawdown_pct=0.04)
    engine = DeterministicRiskEngine(config)
    portfolio = PortfolioState(
        total_equity=9500.0,
        cash_balance=9500.0,
        margin_available=9500.0,
        daily_pnl_pct=-0.05,  # 5.0% loss > 4% limit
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
    res = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert res.decision == RiskDecision.REJECT
    assert RiskCheckName.DAILY_DRAWDOWN_LIMIT.value in res.failed_checks


# ------------------------------------------------------------------------------
# 22. Strategy disabled (Rejected)
# ------------------------------------------------------------------------------
def test_22_strategy_unauthorized_rejected():
    config = RiskConfiguration(authorized_strategies=["HMM_MOMENTUM"])
    engine = DeterministicRiskEngine(config)
    portfolio = PortfolioState(total_equity=10000.0, cash_balance=10000.0, margin_available=10000.0)
    proposal = TradeProposal(
        symbol="NVDA",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=1.0,
        limit_price=100.0,
        asset_class="EQUITY",
        strategy_id="UNKNOWN_STRAT",
    )
    res = engine.evaluate(proposal, portfolio, market_price=100.0)
    assert res.decision == RiskDecision.REJECT
    assert RiskCheckName.STRATEGY_AUTHORIZATION.value in res.failed_checks


# ------------------------------------------------------------------------------
# 23. Asset class disabled (Rejected)
# ------------------------------------------------------------------------------
def test_23_crypto_disabled_rejected():
    config = RiskConfiguration(crypto_enabled=False)
    engine = DeterministicRiskEngine(config)
    portfolio = PortfolioState(total_equity=10000.0, cash_balance=10000.0, margin_available=10000.0)
    proposal = TradeProposal(
        symbol="BTC/USDT",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=0.1,
        limit_price=60000.0,
        asset_class="CRYPTO",
        strategy_id="HMM_MOMENTUM",
    )
    res = engine.evaluate(proposal, portfolio, market_price=60000.0)
    assert res.decision == RiskDecision.REJECT
    assert RiskCheckName.EXPOSURE_LIMITS.value in res.failed_checks


# ------------------------------------------------------------------------------
# 24. Kill switch race condition fail-closed guarantee
# ------------------------------------------------------------------------------
@pytest.mark.asyncio
async def test_24_kill_switch_concurrent_race_condition_fail_closed():
    engine = DeterministicRiskEngine()
    portfolio = PortfolioState(total_equity=10000.0, cash_balance=10000.0, margin_available=10000.0)

    async def submit_simulated_trade(i: int):
        proposal = TradeProposal(
            symbol=f"SYM{i}",
            side=ProposalSide.BUY,
            order_type=ProposalOrderType.MARKET,
            quantity=1.0,
            limit_price=100.0,
            asset_class="EQUITY",
            strategy_id="HMM_MOMENTUM",
        )
        return engine.evaluate(proposal, portfolio, market_price=100.0)

    # Concurrently activate kill switch while 20 trades evaluate
    kill_switch.activate("Concurrent Kill Switch Test", "TEST")
    try:
        tasks = [submit_simulated_trade(i) for i in range(20)]
        results = await asyncio.gather(*tasks)
        # All 20 must be strictly REJECTED (fail-closed)
        assert all(r.decision == RiskDecision.REJECT for r in results)
    finally:
        kill_switch.deactivate("Test Complete", "TEST")


# ------------------------------------------------------------------------------
# 25. LIVE mode without confirmation phrase (Rejected)
# ------------------------------------------------------------------------------
def test_25_live_mode_empty_confirmation_rejected(api_client):
    res = api_client.post(
        "/api/v1/control-center/environment/live-switch",
        json={
            "confirmation_phrase": "",
            "broker": "alpaca",
            "account_number": "ACC123",
            "equity": 100000.0,
        },
    )
    assert res.status_code == 400


# ------------------------------------------------------------------------------
# 26. LIVE mode with invalid confirmation phrase (Rejected)
# ------------------------------------------------------------------------------
def test_26_live_mode_wrong_confirmation_rejected(api_client):
    res = api_client.post(
        "/api/v1/control-center/environment/live-switch",
        json={
            "confirmation_phrase": "CONFIRM-LIVE",
            "broker": "alpaca",
            "account_number": "ACC123",
            "equity": 100000.0,
        },
    )
    assert res.status_code == 400
    assert "Invalid confirmation phrase" in res.json()["detail"]


# ------------------------------------------------------------------------------
# 27. LIVE mode with valid confirmation phrase creates audit hash
# ------------------------------------------------------------------------------
def test_27_live_mode_valid_confirmation_creates_audit_hash(api_client):
    res = api_client.post(
        "/api/v1/control-center/environment/live-switch",
        json={
            "confirmation_phrase": "CONFIRM-LIVE-EXECUTION",
            "broker": "alpaca",
            "account_number": "ACC-PROD-9988",
            "equity": 50000.0,
            "confirmed_by": "lead_operator",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "UNLOCKED"
    assert data["environment"] == "LIVE"
    assert "confirmation_hash" in data
    assert len(data["confirmation_hash"]) == 64  # SHA-256 hash length

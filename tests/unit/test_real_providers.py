"""Unit tests for Real AI, Broker Sandbox, and Notification Provider Adapters."""

import pytest
from ai.providers.deepseek_provider import DeepSeekProvider
from ai.providers.gemini_provider import GeminiProvider
from ai.providers.manager import AIProviderManager
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from core.schemas.risk import PortfolioState, RiskConfiguration
from execution.brokers.alpaca_paper import AlpacaPaperBroker
from execution.brokers.binance_testnet import BinanceTestnetBroker
from execution.brokers.manager import BrokerManager
from integrations.telegram.notifier import TelegramNotifier


@pytest.mark.asyncio
async def test_gemini_provider_unconfigured_behavior():
    """Verify Gemini provider gracefully handles unconfigured state."""
    provider = GeminiProvider(api_key="")
    health = await provider.health_check()
    assert health["status"] == "NOT_CONFIGURED"

    with pytest.raises(ValueError, match="not configured"):
        await provider.complete("Test prompt")


@pytest.mark.asyncio
async def test_deepseek_provider_unconfigured_behavior():
    """Verify DeepSeek provider gracefully handles unconfigured state."""
    provider = DeepSeekProvider(api_key="")
    health = await provider.health_check()
    assert health["status"] == "NOT_CONFIGURED"

    with pytest.raises(ValueError, match="not configured"):
        await provider.complete("Test prompt")


@pytest.mark.asyncio
async def test_ai_provider_manager_aggregation():
    """Verify manager aggregates health checks without crashing."""
    manager = AIProviderManager()
    statuses = await manager.get_all_health_statuses()

    assert "openai" in statuses
    assert "anthropic" in statuses
    assert "gemini" in statuses
    assert "deepseek" in statuses
    assert "mock" in statuses
    assert statuses["mock"]["status"] == "CONNECTED"


def test_alpaca_broker_strictly_rejects_live_url():
    """Security Invariant: Alpaca adapter MUST reject any live API endpoint."""
    with pytest.raises(ValueError, match="SECURITY VIOLATION"):
        AlpacaPaperBroker(base_url="https://api.alpaca.markets/v2")


def test_binance_broker_strictly_rejects_live_url():
    """Security Invariant: Binance adapter MUST reject any live API endpoint."""
    with pytest.raises(ValueError, match="SECURITY VIOLATION"):
        BinanceTestnetBroker(base_url="https://api.binance.com/api/v3")


def test_telegram_notifier_secret_scrubbing():
    """Security Invariant: Telegram notifier must scrub API keys before dispatch."""
    notifier = TelegramNotifier(enabled=False)
    secret_text = "Alert: Found key sk-proj-1234567890abcdef1234567890 in log"
    scrubbed = notifier._sanitize_message(secret_text)
    assert "sk-proj-1234567890" not in scrubbed
    assert "[REDACTED_API_KEY]" in scrubbed


@pytest.mark.asyncio
async def test_broker_manager_zero_calls_on_risk_reject():
    """Security Invariant: Risk Engine REJECT guarantees ZERO broker calls."""
    risk = DeterministicRiskEngine(RiskConfiguration())
    manager = BrokerManager(risk_engine=risk)

    proposal = TradeProposal(
        strategy_id="TEST-STRAT",
        symbol="AAPL",
        side=ProposalSide.BUY,
        order_type=ProposalOrderType.MARKET,
        quantity=10.0,
    )
    # Suspended account causes hard REJECT by Pre-Trade Risk Check 9
    portfolio = PortfolioState(
        account_id="acc-suspended-01",
        account_status="SUSPENDED",
        total_equity=100000.0,
        cash_balance=100000.0,
        margin_available=100000.0,
    )

    res = await manager.execute_proposal(proposal, portfolio, market_price=150.0)

    assert res["success"] is False
    assert res["status"] == "RISK_REJECTED"
    assert res["broker_response"] is None
    assert "Zero broker calls" in res["message"]


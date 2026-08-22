"""Alpha Trading 305 - Unified Multi-Broker Connectivity API Router."""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from core.schemas.risk import PortfolioState
from execution.brokers.registry import get_broker_registry

router = APIRouter(prefix="/brokers", tags=["Broker Connectivity Center"])


@router.get("")
async def list_brokers() -> List[Dict[str, Any]]:
    """List all 17 registered broker and platform adapters."""
    registry = get_broker_registry()
    return registry.list_brokers()


@router.get("/health")
async def get_all_brokers_health() -> Dict[str, Any]:
    """Return live health, connectivity, and latency for all 17 brokers."""
    registry = get_broker_registry()
    return await registry.get_all_health_statuses()


@router.get("/{broker_key}/status")
async def get_broker_status(broker_key: str) -> Dict[str, Any]:
    """Fetch normalized account status for specific broker."""
    registry = get_broker_registry()
    adapter = registry.get_adapter(broker_key)
    acc = await adapter.account_status()
    health = await adapter.health_check()
    balances = await adapter.get_balances()
    positions = await adapter.get_positions()
    return {
        "broker": adapter.broker_name,
        "environment": adapter.environment.value,
        "health": health,
        "account": acc,
        "balances": balances,
        "positions": positions,
    }


@router.get("/{broker_key}/instruments/{symbol}")
async def get_instrument_specs(broker_key: str, symbol: str) -> Dict[str, Any]:
    """Fetch canonical normalized instrument specification."""
    registry = get_broker_registry()
    adapter = registry.get_adapter(broker_key)
    inst = await adapter.get_instrument(symbol)
    return inst.model_dump()


@router.post("/{broker_key}/test-order")
async def submit_test_paper_order(broker_key: str, symbol: str = "EUR_USD", side: str = "BUY", quantity: float = 1.0) -> Dict[str, Any]:
    """Submit paper test order through Deterministic Risk Engine."""
    registry = get_broker_registry()
    proposal = TradeProposal(
        strategy_id="TEST-CONNECTIVITY",
        symbol=symbol,
        side=ProposalSide.BUY if side.upper() == "BUY" else ProposalSide.SELL,
        order_type=ProposalOrderType.MARKET,
        quantity=quantity,
    )
    portfolio = PortfolioState(total_equity=100000.0, cash_balance=100000.0, margin_available=100000.0)
    res = await registry.execute_proposal(proposal, portfolio, market_price=1.0850, target_broker=broker_key)
    return res


@router.post("/{broker_key}/flatten")
async def emergency_flatten_broker(broker_key: str) -> Dict[str, Any]:
    """Emergency flatten: Cancel all open orders and close positions for broker."""
    registry = get_broker_registry()
    adapter = registry.get_adapter(broker_key)
    return await adapter.flatten_all()

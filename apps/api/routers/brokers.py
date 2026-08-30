"""Alpha Trading 305 - Canonical Broker Endpoints Router.

Provides REST endpoints to query supported broker entities, capabilities, environment specifications,
and real-time normalized health and instrument status.
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query
from core.schemas.brokers import CANONICAL_BROKERS, BrokerEntity
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal
from execution.brokers.registry import BrokerRegistry

router = APIRouter(prefix="/brokers", tags=["Brokers & Connectivity"])
_registry: Optional[BrokerRegistry] = None


def get_broker_registry() -> BrokerRegistry:
    global _registry
    if _registry is None:
        _registry = BrokerRegistry()
    return _registry


@router.get("", response_model=List[BrokerEntity])
async def list_brokers() -> List[BrokerEntity]:
    """List all 17 canonical brokers and trading platforms with supported environments and capabilities."""
    return list(CANONICAL_BROKERS.values())


@router.get("/health")
async def get_all_brokers_health() -> Dict[str, Any]:
    """Fetch real-time health checks across all registered broker adapters."""
    reg = get_broker_registry()
    return await reg.get_all_health_statuses()


@router.get("/{broker_id}/status")
async def get_broker_status(broker_id: str) -> Dict[str, Any]:
    """Get live health and connectivity status for a specific broker adapter."""
    reg = get_broker_registry()
    adapter = reg.get_adapter(broker_id)
    return await adapter.health_check()


@router.get("/{broker_id}/instruments/{symbol}")
async def get_broker_instrument(broker_id: str, symbol: str) -> Dict[str, Any]:
    """Get instrument specification and live quote from broker adapter."""
    reg = get_broker_registry()
    adapter = reg.get_adapter(broker_id)
    inst = await adapter.get_instrument(symbol)
    return {
        "symbol": inst.symbol,
        "asset_class": inst.asset_class.value,
        "base_currency": inst.base_currency,
        "quote_currency": inst.quote_currency,
        "tick_size": inst.tick_size,
        "min_order_size": inst.min_quantity,
        "min_quantity": inst.min_quantity,
        "margin_requirement": inst.margin_requirement,
        "is_tradable": inst.is_tradable,
    }


@router.post("/{broker_id}/test-order")
async def submit_broker_test_order(
    broker_id: str,
    symbol: str = Query(..., description="Asset symbol, e.g. EUR_USD"),
    quantity: float = Query(1.0, ge=0.0001, description="Order quantity"),
    side: str = Query("BUY", description="BUY or SELL"),
) -> Dict[str, Any]:
    """Submit a test order to sandbox/demo broker environment."""
    reg = get_broker_registry()
    adapter = reg.get_adapter(broker_id)
    try:
        res = await adapter.submit_order(symbol=symbol, side=side, quantity=quantity)
    except TypeError:
        proposal = TradeProposal(
            symbol=symbol,
            side=ProposalSide.BUY if side.upper() == "BUY" else ProposalSide.SELL,
            order_type=ProposalOrderType.MARKET,
            quantity=quantity,
            confidence_score=0.9,
            proposal_id="test-prop-001",
            strategy_id="strat-test-001",
            strategy_name="API_Test_Order",
            agent_id="test-operator",
            department="API_TEST",
            time_horizon="INTRADAY",
        )
        res = await adapter.submit_order(proposal)
    return {
        "success": True,
        "broker": adapter.broker_name,
        "environment": adapter.environment.value,
        "result": res,
    }


@router.get("/{broker_id}", response_model=BrokerEntity)
async def get_broker(broker_id: str) -> BrokerEntity:
    """Retrieve details for a specific canonical broker."""
    clean_id = broker_id.strip().upper()
    if clean_id not in CANONICAL_BROKERS:
        raise HTTPException(status_code=404, detail=f"Broker '{clean_id}' not found in canonical catalogue.")
    return CANONICAL_BROKERS[clean_id]


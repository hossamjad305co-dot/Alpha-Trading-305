"""Alpha Trading 305 - Canonical Broker Endpoints Router.

Provides REST endpoints to query supported broker entities, capabilities, and environment specifications.
"""

from typing import Any, Dict, List
from fastapi import APIRouter, HTTPException
from core.schemas.brokers import CANONICAL_BROKERS, BrokerEntity

router = APIRouter(prefix="/api/v1/brokers", tags=["Brokers & Connectivity"])


@router.get("", response_model=List[BrokerEntity])
async def list_brokers() -> List[BrokerEntity]:
    """List all 17 canonical brokers and trading platforms with supported environments and capabilities."""
    return list(CANONICAL_BROKERS.values())


@router.get("/{broker_id}", response_model=BrokerEntity)
async def get_broker(broker_id: str) -> BrokerEntity:
    """Retrieve details for a specific canonical broker."""
    clean_id = broker_id.strip().upper()
    if clean_id not in CANONICAL_BROKERS:
        raise HTTPException(status_code=404, detail=f"Broker '{clean_id}' not found in canonical catalogue.")
    return CANONICAL_BROKERS[clean_id]

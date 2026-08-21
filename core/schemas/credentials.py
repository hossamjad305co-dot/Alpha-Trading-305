"""Alpha Trading 305 - Credential Vault Schemas."""

from datetime import datetime
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class CredentialCreateRequest(BaseModel):
    provider: str = Field(..., description="e.g. openai, anthropic, binance, ibkr, news_api, telegram, linkedin")
    category: str = Field(..., description="ai | market_data | broker | social | notification")
    account_type: str = Field(default="paper", description="paper | live")
    permissions: str = Field(default="read_only", description="read_only | paper_trading | live_trading")
    secret_value: str = Field(..., description="API Key or secret string")
    extra_config: Dict[str, Any] = Field(default_factory=dict)


class CredentialResponse(BaseModel):
    id: str
    provider: str
    category: str
    account_type: str
    masked_identifier: str
    permissions: str
    is_active: bool
    is_validated: bool
    last_validated: Optional[datetime] = None
    created_at: datetime


class CredentialTestRequest(BaseModel):
    provider: str
    secret_value: Optional[str] = None


class CredentialTestResponse(BaseModel):
    provider: str
    success: bool
    message: str
    latency_ms: float = 0.0

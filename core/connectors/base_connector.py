"""Alpha Trading 305 - Generic Dynamic Connector Framework.

Defines the base interfaces, schema definitions, and validation logic for
dynamic AI providers, data feeds, broker sandboxes, and webhooks.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ConnectorCategory(str, Enum):
    AI_PROVIDER = "AI_PROVIDER"
    MARKET_DATA = "MARKET_DATA"
    NEWS_SENTIMENT = "NEWS_SENTIMENT"
    BROKER = "BROKER"
    SERVER = "SERVER"
    WEBHOOK = "WEBHOOK"
    DEVELOPER_TOOL = "DEVELOPER_TOOL"
    CUSTOM_REST = "CUSTOM_REST"


class AuthType(str, Enum):
    API_KEY = "API_KEY"
    BEARER_TOKEN = "BEARER_TOKEN"
    BASIC_AUTH = "BASIC_AUTH"
    OAUTH2 = "OAUTH2"
    SSH_KEY = "SSH_KEY"
    NONE = "NONE"


class SchemaField(BaseModel):
    name: str
    label: str
    type: str  # text | number | integer | boolean | secret | url | json | select
    description: Optional[str] = None
    required: bool = False
    default: Optional[Any] = None
    options: Optional[List[str]] = None
    is_vault_stored: bool = False


class ConnectorManifest(BaseModel):
    connector_id: str
    name: str
    category: ConnectorCategory
    version: str = "1.0.0"
    description: str
    author: str = "Alpha Trading 305"
    capabilities: List[str] = Field(default_factory=list)
    auth_type: AuthType = AuthType.API_KEY
    auth_fields: List[SchemaField] = Field(default_factory=list)
    config_fields: List[SchemaField] = Field(default_factory=list)
    supported_markets: List[str] = Field(default_factory=list)
    default_rate_limit: int = 60
    icon_name: str = "plug"


class ConnectorInstance(BaseModel):
    instance_id: str
    connector_id: str
    name: str
    category: ConnectorCategory
    is_enabled: bool = True
    config_values: Dict[str, Any] = Field(default_factory=dict)
    credential_ref_id: Optional[str] = None
    status: str = "UNCONFIGURED"  # UNCONFIGURED | CONNECTED | ERROR | DISABLED
    last_health_check_at: Optional[str] = None
    latency_ms: Optional[float] = None
    error_message: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class BaseConnector:
    """Base abstract connector instance."""

    def __init__(self, manifest: ConnectorManifest, instance: ConnectorInstance):
        self.manifest = manifest
        self.instance = instance

    async def test_connection(self) -> Dict[str, Any]:
        """Execute health check test against the target service."""
        raise NotImplementedError("Subclasses must implement test_connection")

    async def preview_data(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Fetch sample preview data from the connector."""
        raise NotImplementedError("Subclasses must implement preview_data")

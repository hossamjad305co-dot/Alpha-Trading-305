"""Alpha Trading 305 - Enterprise Credential & Account Management Schemas.

Defines schemas for:
- Provider field definitions and dynamic UI form schemas
- Account creation, update, and masked responses
- Connection testing requests and responses
- Zero-trust masked credentials for frontend display
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ProviderCategory(str, Enum):
    AI = "ai"
    FOREX = "forex"
    PLATFORMS = "platforms"
    MULTI_ASSET = "multi_asset"
    CRYPTO = "crypto"
    OTHER = "other"


class ConnectionStatus(str, Enum):
    CONNECTED = "CONNECTED"
    AUTH_FAILED = "AUTH_FAILED"
    UNAVAILABLE = "UNAVAILABLE"
    NOT_CONFIGURED = "NOT_CONFIGURED"
    INVALID_CREDENTIALS = "INVALID_CREDENTIALS"
    RATE_LIMITED = "RATE_LIMITED"
    CONFIGURATION_ERROR = "CONFIGURATION_ERROR"


class FieldType(str, Enum):
    TEXT = "text"
    PASSWORD = "password"
    NUMBER = "number"
    SELECT = "select"


class ProviderFieldSchema(BaseModel):
    """Specification for a single input field in the dynamic credential form."""
    key: str
    label: str
    field_type: FieldType = FieldType.TEXT
    required: bool = True
    placeholder: str = ""
    default_value: Optional[str] = None
    options: Optional[List[str]] = None
    description: Optional[str] = None


class ProviderDefinition(BaseModel):
    """Metadata and dynamic form specification for an external provider/broker."""
    id: str
    name: str
    category: ProviderCategory
    description: str
    default_environment: str = "DEMO"
    available_environments: List[str] = Field(default_factory=lambda: ["DEMO", "PAPER", "TESTNET", "SANDBOX", "LIVE"])
    fields: List[ProviderFieldSchema]


class AccountCreateRequest(BaseModel):
    """Request payload to create a new provider/broker account."""
    account_name: str = Field(..., min_length=2, max_length=64, description="User-friendly name, e.g. 'My OANDA Demo'")
    provider: str = Field(..., description="Provider identifier (e.g. oanda, ibkr, binance, mt5, openai)")
    environment: str = Field(default="DEMO", description="DEMO | PAPER | TESTNET | SANDBOX | LIVE")
    account_type: str = Field(default="paper", description="paper | live")
    currency: str = Field(default="USD", description="Base currency (USD, EUR, GBP, BTC, USDT)")
    server: Optional[str] = Field(default=None, description="Broker server name (e.g. ICMarkets-Live, MetaQuotes-Demo)")
    execution_node_id: Optional[str] = Field(default=None, description="Assigned Execution Node ID (e.g. MT5-WIN-001)")
    terminal_session_id: Optional[str] = Field(default=None, description="Assigned MT5 Terminal / Session ID (e.g. MT5_SESSION_01)")
    trading_permissions: List[str] = Field(default_factory=lambda: ["SPOT", "FOREX", "CFD"], description="Allowed trading permissions")
    credentials: Dict[str, Any] = Field(..., description="Raw field key-value pairs (encrypted immediately in vault)")
    is_enabled: bool = True


class AccountUpdateRequest(BaseModel):
    """Request payload to update an existing account."""
    account_name: Optional[str] = None
    environment: Optional[str] = None
    account_type: Optional[str] = None
    currency: Optional[str] = None
    server: Optional[str] = None
    execution_node_id: Optional[str] = None
    terminal_session_id: Optional[str] = None
    trading_permissions: Optional[List[str]] = None
    credentials: Optional[Dict[str, Any]] = None
    is_enabled: Optional[bool] = None


class ApiRestrictionsSchema(BaseModel):
    """Normalized API key permissions & restrictions schema."""
    enable_spot: bool = False
    enable_futures: bool = False
    enable_withdrawals: bool = False
    ip_restrict: bool = False
    create_time: Optional[int] = None
    security_warning: Optional[str] = None


class AccountResponse(BaseModel):
    """Safe, zero-trust account representation for frontend display with masked secrets."""
    id: str
    account_name: str
    provider: str
    category: str
    environment: str
    account_type: str
    currency: str
    server: Optional[str] = None
    execution_node_id: Optional[str] = None
    terminal_session_id: Optional[str] = None
    trading_permissions: List[str] = Field(default_factory=list)
    live_status: str = "NOT_ACTIVATED"
    masked_identifier: str = "••••••••"
    masked_credentials: Dict[str, str] = Field(default_factory=dict)
    is_enabled: bool
    connection_status: ConnectionStatus = ConnectionStatus.NOT_CONFIGURED
    status: str = "NOT_CONFIGURED"  # NOT_CONFIGURED | CREDENTIALS_STORED | AUTHENTICATION_FAILED | CONNECTED | LIVE_READY | LIVE_ACTIVE | STANDBY_OFFLINE | DISABLED | ERROR
    api_restrictions: Optional[Dict[str, Any]] = Field(default_factory=dict)
    security_warning: Optional[str] = None
    assigned_agents: List[str] = Field(default_factory=list)
    live_activated_at: Optional[str] = None
    balance_usd: float = 0.0
    equity_usd: float = 0.0
    latency_ms: Optional[float] = None
    last_tested_at: Optional[str] = None
    created_at: str
    updated_at: str


class AccountConnectionTestRequest(BaseModel):
    """Test connection directly with supplied credentials before saving."""
    provider: str
    environment: str = "DEMO"
    credentials: Dict[str, Any]


class AccountConnectionTestResponse(BaseModel):
    """Safe connection test diagnostic result."""
    account_id: Optional[str] = None
    provider: str
    environment: str
    status: ConnectionStatus
    success: bool
    message: str
    latency_ms: float = 0.0
    account_info: Dict[str, Any] = Field(default_factory=dict)
    api_restrictions: Optional[Dict[str, Any]] = Field(default_factory=dict)
    security_warning: Optional[str] = None
    tested_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


# ==============================================================================
# DYNAMIC PROVIDER FORM CATALOGUE (22 Supported External Providers)
# ==============================================================================

PROVIDER_CATALOGUE: Dict[str, ProviderDefinition] = {
    # --- 1. AI Providers ---
    "openai": ProviderDefinition(
        id="openai",
        name="OpenAI",
        category=ProviderCategory.AI,
        description="GPT-5.6 Sol, Terra, and Luna models via Responses API for multi-agent synthesis.",
        default_environment="API",
        available_environments=["API"],
        fields=[
            ProviderFieldSchema(key="api_key", label="API Key", field_type=FieldType.PASSWORD, required=True, placeholder="sk-proj-..."),
            ProviderFieldSchema(key="model", label="Default Model", field_type=FieldType.SELECT, required=True, options=["gpt-5.6-sol", "gpt-5.6-terra", "gpt-5.6-luna", "gpt-5.6"], default_value="gpt-5.6-terra"),
        ],
    ),
    "anthropic": ProviderDefinition(
        id="anthropic",
        name="Anthropic",
        category=ProviderCategory.AI,
        description="Claude 5 lineup (Fable, Opus, Sonnet, Haiku) for institutional analysis.",
        default_environment="API",
        available_environments=["API"],
        fields=[
            ProviderFieldSchema(key="api_key", label="API Key", field_type=FieldType.PASSWORD, required=True, placeholder="sk-ant-..."),
            ProviderFieldSchema(key="model", label="Default Model", field_type=FieldType.SELECT, required=True, options=["claude-fable-5", "claude-opus-5", "claude-sonnet-5", "claude-haiku-4-5-20251001"], default_value="claude-sonnet-5"),
        ],
    ),
    "gemini": ProviderDefinition(
        id="gemini",
        name="Google Gemini",
        category=ProviderCategory.AI,
        description="Gemini 3.7 Flash and 3.1 Pro Preview for high-velocity multimodal reasoning.",
        default_environment="API",
        available_environments=["API"],
        fields=[
            ProviderFieldSchema(key="api_key", label="API Key", field_type=FieldType.PASSWORD, required=True, placeholder="AIzaSy..."),
            ProviderFieldSchema(key="model", label="Default Model", field_type=FieldType.SELECT, required=True, options=["gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash-lite", "gemini-3.1-pro-preview"], default_value="gemini-3.7-flash"),
        ],
    ),
    "xai": ProviderDefinition(
        id="xai",
        name="xAI Grok",
        category=ProviderCategory.AI,
        description="Grok 4.6 for adversarial Devil's Advocate critique and live market narrative.",
        default_environment="API",
        available_environments=["API"],
        fields=[
            ProviderFieldSchema(key="api_key", label="API Key", field_type=FieldType.PASSWORD, required=True, placeholder="xai-..."),
            ProviderFieldSchema(key="model", label="Default Model", field_type=FieldType.SELECT, required=True, options=["grok-4.6"], default_value="grok-4.6"),
        ],
    ),
    "deepseek": ProviderDefinition(
        id="deepseek",
        name="DeepSeek",
        category=ProviderCategory.AI,
        description="DeepSeek-V4 Flash and Pro for high-efficiency quantitative math reasoning.",
        default_environment="API",
        available_environments=["API"],
        fields=[
            ProviderFieldSchema(key="api_key", label="API Key", field_type=FieldType.PASSWORD, required=True, placeholder="sk-..."),
            ProviderFieldSchema(key="model", label="Default Model", field_type=FieldType.SELECT, required=True, options=["deepseek-v4-flash", "deepseek-v4-pro"], default_value="deepseek-v4-flash"),
        ],
    ),
    "kimi": ProviderDefinition(
        id="kimi",
        name="Kimi / Moonshot",
        category=ProviderCategory.AI,
        description="Kimi K3 and K2.7 for long-context macro synthesis and research.",
        default_environment="API",
        available_environments=["API"],
        fields=[
            ProviderFieldSchema(key="api_key", label="API Key", field_type=FieldType.PASSWORD, required=True, placeholder="sk-..."),
            ProviderFieldSchema(key="model", label="Default Model", field_type=FieldType.SELECT, required=True, options=["kimi-k3", "kimi-k2.7-code", "kimi-k2.7-code-highspeed", "kimi-k2.6"], default_value="kimi-k3"),
        ],
    ),


    # --- 2. Forex Brokers ---
    "oanda": ProviderDefinition(
        id="oanda",
        name="OANDA",
        category=ProviderCategory.FOREX,
        description="OANDA v20 REST API for spot Forex and CFD trading.",
        default_environment="DEMO",
        available_environments=["DEMO", "PRACTICE", "LIVE"],
        fields=[
            ProviderFieldSchema(key="api_key", label="Personal Access Token / API Key", field_type=FieldType.PASSWORD, required=True, placeholder="Bearer Token..."),
            ProviderFieldSchema(key="account_id", label="Account ID", field_type=FieldType.TEXT, required=True, placeholder="101-001-xxxx-001"),
        ],
    ),
    "fxcm": ProviderDefinition(
        id="fxcm",
        name="FXCM",
        category=ProviderCategory.FOREX,
        description="FXCM REST & WebSocket Gateway for direct FX execution.",
        default_environment="DEMO",
        available_environments=["DEMO", "REAL"],
        fields=[
            ProviderFieldSchema(key="api_token", label="API Token", field_type=FieldType.PASSWORD, required=True, placeholder="FXCM Personal Token..."),
            ProviderFieldSchema(key="account_id", label="Account ID", field_type=FieldType.TEXT, required=True, placeholder="e.g. 1234567"),
        ],
    ),
    "forexcom": ProviderDefinition(
        id="forexcom",
        name="FOREX.com",
        category=ProviderCategory.FOREX,
        description="Gain Capital / FOREX.com OpenAPI connectivity.",
        default_environment="DEMO",
        available_environments=["DEMO", "LIVE"],
        fields=[
            ProviderFieldSchema(key="username", label="Username", field_type=FieldType.TEXT, required=True, placeholder="Username..."),
            ProviderFieldSchema(key="password", label="Password", field_type=FieldType.PASSWORD, required=True, placeholder="Password..."),
            ProviderFieldSchema(key="app_key", label="Application Key", field_type=FieldType.PASSWORD, required=True, placeholder="App Key..."),
            ProviderFieldSchema(key="account_id", label="Account ID", field_type=FieldType.TEXT, required=True, placeholder="Account Number..."),
        ],
    ),
    "ig": ProviderDefinition(
        id="ig",
        name="IG",
        category=ProviderCategory.FOREX,
        description="IG Group Lightstreamer & REST API for Global FX and Indices.",
        default_environment="DEMO",
        available_environments=["DEMO", "LIVE"],
        fields=[
            ProviderFieldSchema(key="api_key", label="API Key", field_type=FieldType.PASSWORD, required=True, placeholder="IG API Key..."),
            ProviderFieldSchema(key="username", label="Username", field_type=FieldType.TEXT, required=True, placeholder="IG Username..."),
            ProviderFieldSchema(key="password", label="Password", field_type=FieldType.PASSWORD, required=True, placeholder="IG Password..."),
            ProviderFieldSchema(key="account_id", label="Account ID", field_type=FieldType.TEXT, required=True, placeholder="e.g. Z9999"),
        ],
    ),
    "saxo": ProviderDefinition(
        id="saxo",
        name="Saxo Bank",
        category=ProviderCategory.FOREX,
        description="Saxo OpenAPI for multi-asset institutional trading.",
        default_environment="SIMULATION",
        available_environments=["SIMULATION", "LIVE"],
        fields=[
            ProviderFieldSchema(key="access_token", label="OAuth Access Token / App Key", field_type=FieldType.PASSWORD, required=True, placeholder="Bearer Token..."),
            ProviderFieldSchema(key="client_key", label="Client Key / Account ID", field_type=FieldType.TEXT, required=True, placeholder="Saxo Client Key..."),
        ],
    ),
    "pepperstone": ProviderDefinition(
        id="pepperstone",
        name="Pepperstone",
        category=ProviderCategory.FOREX,
        description="Pepperstone ECN / cTrader FIX connectivity.",
        default_environment="DEMO",
        available_environments=["DEMO", "LIVE"],
        fields=[
            ProviderFieldSchema(key="account_id", label="Account ID", field_type=FieldType.TEXT, required=True, placeholder="Account Number..."),
            ProviderFieldSchema(key="password", label="Trading Password", field_type=FieldType.PASSWORD, required=True, placeholder="Password..."),
            ProviderFieldSchema(key="server", label="Server Host", field_type=FieldType.TEXT, required=False, placeholder="demo.pepperstone.com"),
        ],
    ),
    "icmarkets": ProviderDefinition(
        id="icmarkets",
        name="IC Markets",
        category=ProviderCategory.FOREX,
        description="IC Markets Raw Spread ECN Gateway.",
        default_environment="DEMO",
        available_environments=["DEMO", "LIVE"],
        fields=[
            ProviderFieldSchema(key="account_id", label="Account ID", field_type=FieldType.TEXT, required=True, placeholder="Account Number..."),
            ProviderFieldSchema(key="password", label="Trading Password", field_type=FieldType.PASSWORD, required=True, placeholder="Password..."),
            ProviderFieldSchema(key="server", label="Server Host", field_type=FieldType.TEXT, required=False, placeholder="demo.icmarkets.com"),
        ],
    ),

    # --- 3. Platforms ---
    "mt5": ProviderDefinition(
        id="mt5",
        name="MetaTrader 5",
        category=ProviderCategory.PLATFORMS,
        description="MetaTrader 5 IPC / ZeroMQ Socket Bridge.",
        default_environment="DEMO",
        available_environments=["DEMO", "LIVE"],
        fields=[
            ProviderFieldSchema(key="login", label="Login ID", field_type=FieldType.NUMBER, required=True, placeholder="e.g. 50123456"),
            ProviderFieldSchema(key="password", label="Trader Password", field_type=FieldType.PASSWORD, required=True, placeholder="MT5 Password..."),
            ProviderFieldSchema(key="server", label="Broker Server", field_type=FieldType.TEXT, required=True, placeholder="e.g. MetaQuotes-Demo"),
            ProviderFieldSchema(key="bridge_host", label="Bridge Host", field_type=FieldType.TEXT, required=False, default_value="127.0.0.1", placeholder="127.0.0.1"),
            ProviderFieldSchema(key="bridge_port", label="Bridge Port", field_type=FieldType.NUMBER, required=False, default_value="5555", placeholder="5555"),
        ],
    ),
    "mt4": ProviderDefinition(
        id="mt4",
        name="MetaTrader 4",
        category=ProviderCategory.PLATFORMS,
        description="MetaTrader 4 IPC / Socket Bridge Adapter.",
        default_environment="DEMO",
        available_environments=["DEMO", "LIVE"],
        fields=[
            ProviderFieldSchema(key="login", label="Login ID", field_type=FieldType.NUMBER, required=True, placeholder="e.g. 40123456"),
            ProviderFieldSchema(key="password", label="Trader Password", field_type=FieldType.PASSWORD, required=True, placeholder="MT4 Password..."),
            ProviderFieldSchema(key="server", label="Broker Server", field_type=FieldType.TEXT, required=True, placeholder="e.g. Broker-Demo"),
            ProviderFieldSchema(key="bridge_port", label="Bridge Port", field_type=FieldType.NUMBER, required=False, default_value="4444", placeholder="4444"),
        ],
    ),
    "ctrader": ProviderDefinition(
        id="ctrader",
        name="cTrader",
        category=ProviderCategory.PLATFORMS,
        description="Spotware cTrader Open API 2.0 gateway.",
        default_environment="DEMO",
        available_environments=["DEMO", "LIVE"],
        fields=[
            ProviderFieldSchema(key="client_id", label="Client ID", field_type=FieldType.TEXT, required=True, placeholder="cTrader Client ID..."),
            ProviderFieldSchema(key="client_secret", label="Client Secret", field_type=FieldType.PASSWORD, required=True, placeholder="cTrader Client Secret..."),
            ProviderFieldSchema(key="access_token", label="Access Token", field_type=FieldType.PASSWORD, required=True, placeholder="OAuth Access Token..."),
            ProviderFieldSchema(key="account_id", label="Account ID", field_type=FieldType.TEXT, required=True, placeholder="Account Number..."),
        ],
    ),

    # --- 4. Multi-Asset Brokers ---
    "interactive_brokers": ProviderDefinition(
        id="interactive_brokers",
        name="Interactive Brokers",
        category=ProviderCategory.MULTI_ASSET,
        description="IBKR TWS Gateway & Client Portal Web API.",
        default_environment="PAPER",
        available_environments=["PAPER", "LIVE"],
        fields=[
            ProviderFieldSchema(key="host", label="TWS/Gateway Host", field_type=FieldType.TEXT, required=True, default_value="127.0.0.1", placeholder="127.0.0.1"),
            ProviderFieldSchema(key="port", label="Port", field_type=FieldType.NUMBER, required=True, default_value="7497", placeholder="7497 for Paper, 7496 for Live"),
            ProviderFieldSchema(key="client_id", label="Client ID", field_type=FieldType.NUMBER, required=True, default_value="1", placeholder="1"),
            ProviderFieldSchema(key="account_id", label="Account ID", field_type=FieldType.TEXT, required=False, placeholder="e.g. DU123456"),
        ],
    ),
    "alpaca": ProviderDefinition(
        id="alpaca",
        name="Alpaca",
        category=ProviderCategory.MULTI_ASSET,
        description="Alpaca Markets Commission-Free Stock & Crypto API.",
        default_environment="PAPER",
        available_environments=["PAPER", "LIVE"],
        fields=[
            ProviderFieldSchema(key="api_key", label="API Key ID", field_type=FieldType.PASSWORD, required=True, placeholder="PK..."),
            ProviderFieldSchema(key="secret_key", label="Secret Key", field_type=FieldType.PASSWORD, required=True, placeholder="Secret..."),
        ],
    ),

    # --- 5. Crypto Exchanges ---
    "binance": ProviderDefinition(
        id="binance",
        name="Binance",
        category=ProviderCategory.CRYPTO,
        description="Binance Spot & Futures Testnet / API v3.",
        default_environment="TESTNET",
        available_environments=["TESTNET", "LIVE"],
        fields=[
            ProviderFieldSchema(key="api_key", label="API Key", field_type=FieldType.PASSWORD, required=True, placeholder="Binance API Key..."),
            ProviderFieldSchema(key="api_secret", label="API Secret", field_type=FieldType.PASSWORD, required=True, placeholder="Binance API Secret..."),
        ],
    ),
    "bybit": ProviderDefinition(
        id="bybit",
        name="Bybit",
        category=ProviderCategory.CRYPTO,
        description="Bybit Unified V5 Testnet / Production REST API.",
        default_environment="TESTNET",
        available_environments=["TESTNET", "LIVE"],
        fields=[
            ProviderFieldSchema(key="api_key", label="API Key", field_type=FieldType.PASSWORD, required=True, placeholder="Bybit API Key..."),
            ProviderFieldSchema(key="api_secret", label="API Secret", field_type=FieldType.PASSWORD, required=True, placeholder="Bybit API Secret..."),
        ],
    ),
    "kraken": ProviderDefinition(
        id="kraken",
        name="Kraken",
        category=ProviderCategory.CRYPTO,
        description="Kraken Sandbox & REST API Gateway.",
        default_environment="SANDBOX",
        available_environments=["SANDBOX", "LIVE"],
        fields=[
            ProviderFieldSchema(key="api_key", label="API Key", field_type=FieldType.PASSWORD, required=True, placeholder="Kraken API Key..."),
            ProviderFieldSchema(key="api_secret", label="Private Key / Secret", field_type=FieldType.PASSWORD, required=True, placeholder="Kraken Private Key..."),
        ],
    ),
    "coinbase": ProviderDefinition(
        id="coinbase",
        name="Coinbase Advanced",
        category=ProviderCategory.CRYPTO,
        description="Coinbase Developer Platform (CDP) API v3.",
        default_environment="SANDBOX",
        available_environments=["SANDBOX", "LIVE"],
        fields=[
            ProviderFieldSchema(key="api_key", label="CDP API Key Name", field_type=FieldType.TEXT, required=True, placeholder="organizations/.../apiKeys/..."),
            ProviderFieldSchema(key="private_key", label="CDP Private Key", field_type=FieldType.PASSWORD, required=True, placeholder="-----BEGIN EC PRIVATE KEY-----..."),
        ],
    ),
    "okx": ProviderDefinition(
        id="okx",
        name="OKX",
        category=ProviderCategory.CRYPTO,
        description="OKX v5 Unified Simulated & Live Trading Gateway.",
        default_environment="TESTNET",
        available_environments=["TESTNET", "LIVE"],
        fields=[
            ProviderFieldSchema(key="api_key", label="API Key", field_type=FieldType.PASSWORD, required=True, placeholder="OKX API Key..."),
            ProviderFieldSchema(key="api_secret", label="Secret Key", field_type=FieldType.PASSWORD, required=True, placeholder="OKX Secret Key..."),
            ProviderFieldSchema(key="passphrase", label="Passphrase", field_type=FieldType.PASSWORD, required=True, placeholder="OKX Passphrase..."),
        ],
    ),

    # --- 6. Other Integrations ---
    "telegram": ProviderDefinition(
        id="telegram",
        name="Telegram Bot",
        category=ProviderCategory.OTHER,
        description="Telegram bot integration for immediate execution and risk alerts.",
        default_environment="PRODUCTION",
        available_environments=["PRODUCTION"],
        fields=[
            ProviderFieldSchema(key="bot_token", label="Bot Token", field_type=FieldType.PASSWORD, required=True, placeholder="123456789:ABCdef..."),
            ProviderFieldSchema(key="chat_id", label="Chat ID / Channel ID", field_type=FieldType.TEXT, required=True, placeholder="-100123456789"),
        ],
    ),
    "qdrant": ProviderDefinition(
        id="qdrant",
        name="Qdrant Vector Memory",
        category=ProviderCategory.OTHER,
        description="Vector database for post-trade autopsies and episodic reasoning memory.",
        default_environment="LOCAL",
        available_environments=["LOCAL", "CLOUD"],
        fields=[
            ProviderFieldSchema(key="url", label="Qdrant URL", field_type=FieldType.TEXT, required=True, default_value="http://localhost:6333", placeholder="http://localhost:6333"),
            ProviderFieldSchema(key="api_key", label="API Key (Optional for Cloud)", field_type=FieldType.PASSWORD, required=False, placeholder="API Key..."),
        ],
    ),
    "github": ProviderDefinition(
        id="github",
        name="GitHub",
        category=ProviderCategory.OTHER,
        description="GitHub repository synchronization and workflow triggers.",
        default_environment="PRODUCTION",
        available_environments=["PRODUCTION"],
        fields=[
            ProviderFieldSchema(key="personal_access_token", label="Personal Access Token", field_type=FieldType.PASSWORD, required=True, placeholder="ghp_..."),
            ProviderFieldSchema(key="repo_name", label="Repository (Owner/Repo)", field_type=FieldType.TEXT, required=True, placeholder="Owner/Alpha-Trading-305"),
        ],
    ),
}

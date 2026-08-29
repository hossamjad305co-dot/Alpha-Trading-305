"""Alpha Trading 305 - Core Configuration and Settings Management."""

from functools import lru_cache
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central configuration for Alpha Trading 305 platform."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    # Application Information
    APP_NAME: str = "Alpha Trading 305"
    APP_VERSION: str = "1.0.0"
    APP_ENV: str = Field(default="development", description="development | staging | production")
    APP_PORT: int = Field(default=8000, description="Backend API port")
    DASHBOARD_PORT: int = Field(default=3000, description="Frontend dashboard port")
    DEBUG: bool = Field(default=True, description="Debug mode")
    LOG_LEVEL: str = Field(default="INFO", description="Logging level")
    CORS_ORIGINS: str = Field(
        default="*",
        description="Comma-separated allowed CORS origins, e.g. 'https://alpha-trading-305.vercel.app,http://localhost:3000'",
    )

    # Security & Encryption (AES-256-GCM Vault & JWT)
    SECRET_KEY: str = Field(
        default="alpha-trading-305-dev-jwt-secret-key-minimum-32-chars-long-abc",
        description="JWT signature secret key",
    )
    VAULT_ENCRYPTION_KEY: str = Field(
        default="alpha305-vault-aes-key-32chars!!",
        description="Key used for AES-256-GCM credential vault",
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # Database & Persistence (Default to local async sqlite with postgres support)
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///./alpha_trading_305.db",
        description="Async SQLAlchemy database URL (SQLite/aiosqlite or PostgreSQL/asyncpg)",
    )
    REDIS_URL: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection URL for caching and job queues",
    )

    # CRITICAL EXECUTION SAFETY SWITCH & TRADING MODE
    # Must remain False by default. Live real-money trading is strictly disabled.
    ENABLE_LIVE_EXECUTION: bool = Field(
        default=False,
        description="SAFETY SWITCH: Must be explicitly True to route orders to live brokers",
    )
    TRADING_MODE: str = Field(
        default="demo",
        description="Trading operation mode: demo | paper | live",
    )
    ENABLE_PAPER_TRADING: bool = Field(
        default=False,
        description="Enable automated paper-trading background orchestrator and scheduler",
    )

    # ZERO-COST PURE QUANT MODE
    # If True, enforces 100% mathematical/quant execution with $0.00 LLM token spend.
    ZERO_TOKEN_QUANT_MODE: bool = Field(
        default=True,
        description="Zero-Cost Pure Quant Mode: 100% mathematical engine execution with 0 LLM API spend",
    )

    # Default Paper / Demo Trading Capital
    PAPER_INITIAL_CAPITAL: float = Field(
        default=100000.0,
        description="Initial starting cash for demo / paper trading portfolio",
    )

    # URLs & Gateways
    FASTAPI_BACKEND_URL: str = "http://localhost:8000"
    NEXT_PUBLIC_API_URL: str = "/api/v1"

    # AI Provider Optional Default Keys
    OPENAI_API_KEY: Optional[str] = None
    XAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None
    GEMINI_API_KEY: Optional[str] = None
    DEEPSEEK_API_KEY: Optional[str] = None
    KIMI_API_KEY: Optional[str] = None
    MOONSHOT_API_KEY: Optional[str] = None
    KIMI_BASE_URL: str = "https://api.moonshot.cn/v1"
    KIMI_MODEL: Optional[str] = None
    NVIDIA_API_KEY: Optional[str] = None
    NVIDIA_BASE_URL: str = "https://integrate.api.nvidia.com/v1"
    NVIDIA_DEFAULT_MODEL: str = "meta/llama-3.1-70b-instruct"
    MAGNIFIC_API_KEY: Optional[str] = None
    MAGNIFIC_BASE_URL: str = "https://api.magnific.ai/v1"
    CUSTOM_LLM_BASE_URL: Optional[str] = None
    CUSTOM_LLM_API_KEY: Optional[str] = None

    # Local LLM Runtime & Resource Governance
    LOCAL_LLM_ENABLED: bool = Field(default=True, description="Enable local LLM inference runtime")
    LOCAL_LLM_BASE_URL: str = Field(default="http://127.0.0.1:11434", description="Base URL for local Ollama runtime")
    LOCAL_LLM_MODEL: str = Field(default="qwen2.5:1.5b-instruct", description="Active quantized model for local inference")
    LOCAL_LLM_MAX_CPU_PERCENT: float = Field(default=60.0, description="Max CPU percent allocated to local LLM")
    LOCAL_LLM_MAX_MEMORY_MB: float = Field(default=3500.0, description="Max RAM in MB allocated to local LLM")
    LOCAL_LLM_MAX_CONCURRENCY: int = Field(default=2, description="Max concurrent inferences")
    LOCAL_LLM_REQUEST_TIMEOUT_MS: int = Field(default=15000, description="Request timeout in milliseconds")
    LOCAL_LLM_QUEUE_ENABLED: bool = Field(default=True, description="Enable bounded inference queue")
    LOCAL_LLM_CACHE_ENABLED: bool = Field(default=True, description="Enable LRU prompt/response cache")

    # Market Data & News Optional Keys
    FINANCIAL_MODELING_PREP_API_KEY: Optional[str] = None
    ALPHA_VANTAGE_API_KEY: Optional[str] = None
    POLYGON_API_KEY: Optional[str] = None
    FRED_API_KEY: Optional[str] = None
    NEWS_API_KEY: Optional[str] = None

    # Exchange & Broker Optional Keys
    ALPACA_API_KEY: Optional[str] = None
    ALPACA_SECRET_KEY: Optional[str] = None
    ALPACA_PAPER_URL: str = "https://paper-api.alpaca.markets"
    BINANCE_API_KEY: Optional[str] = None
    BINANCE_API_SECRET: Optional[str] = None
    COINBASE_API_KEY: Optional[str] = None
    COINBASE_API_SECRET: Optional[str] = None
    IBKR_HOST: str = "127.0.0.1"
    IBKR_PORT: int = 7497
    IBKR_CLIENT_ID: int = 1

    # Authentication & OAuth
    GOOGLE_OAUTH_CLIENT_ID: Optional[str] = None
    GOOGLE_OAUTH_CLIENT_SECRET: Optional[str] = None
    FACEBOOK_APP_ID: Optional[str] = None

    # Notifications & OTP Gateways
    TWILIO_ACCOUNT_SID: Optional[str] = None
    TWILIO_AUTH_TOKEN: Optional[str] = None
    TWILIO_PHONE_NUMBER: Optional[str] = None
    META_WHATSAPP_TOKEN: Optional[str] = None
    WHATSAPP_API_KEY: Optional[str] = None
    TELEGRAM_BOT_TOKEN: Optional[str] = None
    TELEGRAM_CHAT_ID: Optional[str] = None
    DISCORD_WEBHOOK_URL: Optional[str] = None
    SMTP_HOST: Optional[str] = None
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    ALERT_EMAIL_TO: Optional[str] = None

    # LinkedIn OAuth
    LINKEDIN_CLIENT_ID: Optional[str] = None
    LINKEDIN_CLIENT_SECRET: Optional[str] = None
    LINKEDIN_REDIRECT_URI: str = "http://localhost:8000/api/v1/integrations/linkedin/callback"

    # Automation Webhooks
    WORKSPACE_STUDIO_WEBHOOK_SECRET: Optional[str] = None
    N8N_WEBHOOK_SECRET: str = "alpha-trading-305-n8n-webhook-secret"



@lru_cache()
def get_settings() -> Settings:
    """Return cached application settings singleton."""
    return Settings()


settings = get_settings()


"""Alpha Trading 305 - Connector Schema Validator and Built-in Registry."""

from typing import Any, Dict, List, Optional
from core.connectors.base_connector import (
    AuthType,
    ConnectorCategory,
    ConnectorManifest,
    SchemaField,
)


class ConnectorRegistry:
    """Registry of verified connector manifests for dynamic UI form generation."""

    def __init__(self):
        self._manifests: Dict[str, ConnectorManifest] = {}
        self._load_builtin_manifests()

    def _load_builtin_manifests(self):
        # 1. OpenAI
        self.register(
            ConnectorManifest(
                connector_id="openai",
                name="OpenAI",
                category=ConnectorCategory.AI_PROVIDER,
                description="OpenAI official Responses API for GPT-5.6 Sol, Terra, and Luna models.",
                capabilities=["TEXT_GENERATION", "STRUCTURED_OUTPUT", "EMBEDDINGS", "REASONING"],
                auth_type=AuthType.API_KEY,
                auth_fields=[
                    SchemaField(name="api_key", label="OpenAI API Key", type="secret", required=True, is_vault_stored=True)
                ],
                config_fields=[
                    SchemaField(name="base_url", label="Base URL", type="url", default="https://api.openai.com/v1", required=True),
                    SchemaField(name="organization_id", label="Organization ID (Optional)", type="text", required=False),
                    SchemaField(name="timeout_seconds", label="Timeout (s)", type="number", default=30.0),
                    SchemaField(name="max_retries", label="Max Retries", type="integer", default=3),
                ],
                icon_name="openai",
            )
        )

        # 2. xAI Grok
        self.register(
            ConnectorManifest(
                connector_id="xai",
                name="xAI Grok",
                category=ConnectorCategory.AI_PROVIDER,
                description="xAI official Grok 4.6 API for real-time market search & adversarial critique.",
                capabilities=["TEXT_GENERATION", "REALTIME_SEARCH", "ADVERSARIAL_CRITIQUE"],
                auth_type=AuthType.API_KEY,
                auth_fields=[
                    SchemaField(name="api_key", label="xAI API Key", type="secret", required=True, is_vault_stored=True)
                ],
                config_fields=[
                    SchemaField(name="base_url", label="Base URL", type="url", default="https://api.x.ai/v1", required=True),
                    SchemaField(name="timeout_seconds", label="Timeout (s)", type="number", default=30.0),
                ],
                icon_name="xai",
            )
        )

        # 3. Google Gemini
        self.register(
            ConnectorManifest(
                connector_id="gemini",
                name="Google Gemini",
                category=ConnectorCategory.AI_PROVIDER,
                description="Google Gemini 3.7 Flash and 3.1 Pro Preview multimodal reasoning API.",
                capabilities=["TEXT_GENERATION", "MULTIMODAL", "LONG_CONTEXT", "MACRO_ANALYSIS"],
                auth_type=AuthType.API_KEY,
                auth_fields=[
                    SchemaField(name="api_key", label="Gemini API Key", type="secret", required=True, is_vault_stored=True)
                ],
                config_fields=[
                    SchemaField(name="base_url", label="Base URL", type="url", default="https://generativelanguage.googleapis.com", required=True),
                ],
                icon_name="google",
            )
        )

        # 4. Anthropic Claude
        self.register(
            ConnectorManifest(
                connector_id="anthropic",
                name="Anthropic Claude",
                category=ConnectorCategory.AI_PROVIDER,
                description="Anthropic Claude 5 (Fable, Opus, Sonnet, Haiku 4.5) for institutional reasoning and risk audit.",
                capabilities=["TEXT_GENERATION", "SYSTEMATIC_REASONING", "RISK_AUDIT"],
                auth_type=AuthType.API_KEY,
                auth_fields=[
                    SchemaField(name="api_key", label="Anthropic API Key", type="secret", required=True, is_vault_stored=True)
                ],
                config_fields=[
                    SchemaField(name="base_url", label="Base URL", type="url", default="https://api.anthropic.com/v1", required=True),
                ],
                icon_name="anthropic",
            )
        )

        # 5. DeepSeek
        self.register(
            ConnectorManifest(
                connector_id="deepseek",
                name="DeepSeek",
                category=ConnectorCategory.AI_PROVIDER,
                description="DeepSeek-V4 Flash and Pro reasoning models for quantitative math.",
                capabilities=["QUANT_REASONING", "MATH_ANALYSIS", "LOW_COST"],
                auth_type=AuthType.API_KEY,
                auth_fields=[
                    SchemaField(name="api_key", label="DeepSeek API Key", type="secret", required=True, is_vault_stored=True)
                ],
                config_fields=[
                    SchemaField(name="base_url", label="Base URL", type="url", default="https://api.deepseek.com/v1", required=True),
                ],
                icon_name="deepseek",
            )
        )

        # 6. Kimi / Moonshot
        self.register(
            ConnectorManifest(
                connector_id="kimi",
                name="Kimi / Moonshot",
                category=ConnectorCategory.AI_PROVIDER,
                description="Kimi K3 and K2.7 for long-context macro synthesis and research.",
                capabilities=["LONG_CONTEXT", "MACRO_SYNTHESIS", "CODE_QUANT"],
                auth_type=AuthType.API_KEY,
                auth_fields=[
                    SchemaField(name="api_key", label="Kimi API Key", type="secret", required=True, is_vault_stored=True)
                ],
                config_fields=[
                    SchemaField(name="base_url", label="Base URL", type="url", default="https://api.moonshot.cn/v1", required=True),
                ],
                icon_name="kimi",
            )
        )

        # 7. Local Ollama / vLLM

        self.register(
            ConnectorManifest(
                connector_id="ollama_local",
                name="Local Ollama / vLLM",
                category=ConnectorCategory.AI_PROVIDER,
                description="Self-hosted local LLM endpoint (Ollama, vLLM, LM Studio) for zero-cloud privacy.",
                capabilities=["LOCAL_EXECUTION", "ZERO_API_COST", "CUSTOM_WEIGHTS"],
                auth_type=AuthType.NONE,
                auth_fields=[],
                config_fields=[
                    SchemaField(name="base_url", label="Endpoint URL", type="url", default="http://localhost:11434/v1", required=True),
                    SchemaField(name="model_name", label="Default Model Name", type="text", default="llama3.1:8b", required=True),
                    SchemaField(name="gpu_cost_per_hour_usd", label="Estimated Server Cost ($/hr)", type="number", default=0.25),
                ],
                icon_name="server",
            )
        )

        # 7. Market Data - AlphaVantage
        self.register(
            ConnectorManifest(
                connector_id="alphavantage",
                name="AlphaVantage Data Feed",
                category=ConnectorCategory.MARKET_DATA,
                description="Real-time and historical stock, forex, and crypto intraday feeds.",
                capabilities=["OHLCV_BARS", "INTRADAY_TICKS", "TECHNICAL_INDICATORS"],
                auth_type=AuthType.API_KEY,
                auth_fields=[
                    SchemaField(name="api_key", label="AlphaVantage API Key", type="secret", required=True, is_vault_stored=True)
                ],
                config_fields=[
                    SchemaField(name="base_url", label="Base URL", type="url", default="https://www.alphavantage.co/query", required=True),
                    SchemaField(name="rate_limit_per_min", label="Rate Limit (req/min)", type="integer", default=5),
                ],
                supported_markets=["FOREX", "EQUITIES", "CRYPTO"],
                icon_name="chart-line",
            )
        )

        # 8. Broker - Alpaca Paper
        self.register(
            ConnectorManifest(
                connector_id="alpaca_paper",
                name="Alpaca Paper Sandbox",
                category=ConnectorCategory.BROKER,
                description="Alpaca Securities Commission-Free Paper Trading API.",
                capabilities=["STOCK_ORDERS", "CRYPTO_ORDERS", "REALTIME_STREAM", "PORTFOLIO_SYNC"],
                auth_type=AuthType.API_KEY,
                auth_fields=[
                    SchemaField(name="api_key", label="Alpaca Key ID", type="text", required=True, is_vault_stored=True),
                    SchemaField(name="secret_key", label="Alpaca Secret Key", type="secret", required=True, is_vault_stored=True),
                ],
                config_fields=[
                    SchemaField(name="base_url", label="Base URL", type="url", default="https://paper-api.alpaca.markets/v2", required=True),
                    SchemaField(name="account_id", label="Account ID", type="text", required=False),
                ],
                supported_markets=["EQUITIES", "CRYPTO"],
                icon_name="shield",
            )
        )

        # 9. Server - Linux VPS
        self.register(
            ConnectorManifest(
                connector_id="linux_vps",
                name="Linux VPS Server",
                category=ConnectorCategory.SERVER,
                description="Ubuntu / Debian Linux host node managing Docker containers and background workers.",
                capabilities=["DOCKER_CONTAINERS", "SYSTEM_METRICS", "SERVICE_RESTART", "AUTOMATED_BACKUP"],
                auth_type=AuthType.SSH_KEY,
                auth_fields=[
                    SchemaField(name="ssh_user", label="SSH Username", type="text", default="root", required=True),
                    SchemaField(name="ssh_private_key", label="SSH Private Key / Passphrase", type="secret", required=True, is_vault_stored=True),
                ],
                config_fields=[
                    SchemaField(name="host_ip", label="Host IP or FQDN", type="text", required=True),
                    SchemaField(name="ssh_port", label="SSH Port", type="integer", default=22, required=True),
                    SchemaField(name="health_endpoint", label="HTTPS Health Check URL", type="url", required=False),
                ],
                icon_name="server",
            )
        )

    def register(self, manifest: ConnectorManifest):
        self._manifests[manifest.connector_id] = manifest

    def get_manifest(self, connector_id: str) -> Optional[ConnectorManifest]:
        return self._manifests.get(connector_id)

    def list_manifests(self, category: Optional[ConnectorCategory] = None) -> List[ConnectorManifest]:
        if category:
            return [m for m in self._manifests.values() if m.category == category]
        return list(self._manifests.values())


# Global Singleton Registry
connector_registry = ConnectorRegistry()


def get_connector_registry() -> ConnectorRegistry:
    return connector_registry

"""Alpha Trading 305 - Forex Broker Adapters Module."""

from core.schemas.instruments import BrokerEnvironment
from execution.brokers.forex.generic_forex_adapter import GenericForexBrokerAdapter
from execution.brokers.forex.oanda_adapter import OandaBrokerAdapter


class FxcmBrokerAdapter(GenericForexBrokerAdapter):
    def __init__(self, environment: BrokerEnvironment = BrokerEnvironment.DEMO):
        super().__init__(broker_name="FXCM", api_key_env_var="FXCM_API_TOKEN", account_id_env_var="FXCM_ACCOUNT_ID", environment=environment)


class ForexComBrokerAdapter(GenericForexBrokerAdapter):
    def __init__(self, environment: BrokerEnvironment = BrokerEnvironment.DEMO):
        super().__init__(broker_name="FOREX.com", api_key_env_var="FOREXCOM_API_KEY", account_id_env_var="FOREXCOM_ACCOUNT_ID", environment=environment)


class IgBrokerAdapter(GenericForexBrokerAdapter):
    def __init__(self, environment: BrokerEnvironment = BrokerEnvironment.DEMO):
        super().__init__(broker_name="IG", api_key_env_var="IG_API_KEY", account_id_env_var="IG_ACCOUNT_ID", environment=environment)


class SaxoBrokerAdapter(GenericForexBrokerAdapter):
    def __init__(self, environment: BrokerEnvironment = BrokerEnvironment.DEMO):
        super().__init__(broker_name="Saxo", api_key_env_var="SAXO_ACCESS_TOKEN", account_id_env_var="SAXO_CLIENT_ID", environment=environment)


class PepperstoneBrokerAdapter(GenericForexBrokerAdapter):
    def __init__(self, environment: BrokerEnvironment = BrokerEnvironment.DEMO):
        super().__init__(broker_name="Pepperstone", api_key_env_var="PEPPERSTONE_ACCOUNT", account_id_env_var="PEPPERSTONE_ENVIRONMENT", environment=environment)


class IcMarketsBrokerAdapter(GenericForexBrokerAdapter):
    def __init__(self, environment: BrokerEnvironment = BrokerEnvironment.DEMO):
        super().__init__(broker_name="IC Markets", api_key_env_var="ICMARKETS_ACCOUNT", account_id_env_var="ICMARKETS_ENVIRONMENT", environment=environment)


__all__ = [
    "OandaBrokerAdapter",
    "FxcmBrokerAdapter",
    "ForexComBrokerAdapter",
    "IgBrokerAdapter",
    "SaxoBrokerAdapter",
    "PepperstoneBrokerAdapter",
    "IcMarketsBrokerAdapter",
]

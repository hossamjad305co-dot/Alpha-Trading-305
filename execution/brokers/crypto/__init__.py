"""Alpha Trading 305 - Crypto Exchange Adapters Module."""

from core.schemas.instruments import BrokerEnvironment
from execution.brokers.crypto.generic_crypto_adapter import GenericCryptoBrokerAdapter


from execution.brokers.crypto.binance_live_adapter import BinanceLiveBrokerAdapter


class BinanceBrokerAdapter(GenericCryptoBrokerAdapter):
    def __init__(self, environment: BrokerEnvironment = BrokerEnvironment.TESTNET):
        super().__init__(broker_name="Binance", api_key_env_var="BINANCE_API_KEY", api_secret_env_var="BINANCE_API_SECRET", environment=environment)
        self.live_adapter = BinanceLiveBrokerAdapter(environment=environment)


class BybitBrokerAdapter(GenericCryptoBrokerAdapter):
    def __init__(self, environment: BrokerEnvironment = BrokerEnvironment.TESTNET):
        super().__init__(broker_name="Bybit", api_key_env_var="BYBIT_API_KEY", api_secret_env_var="BYBIT_API_SECRET", environment=environment)


class KrakenBrokerAdapter(GenericCryptoBrokerAdapter):
    def __init__(self, environment: BrokerEnvironment = BrokerEnvironment.SANDBOX):
        super().__init__(broker_name="Kraken", api_key_env_var="KRAKEN_API_KEY", api_secret_env_var="KRAKEN_API_SECRET", environment=environment)


class CoinbaseBrokerAdapter(GenericCryptoBrokerAdapter):
    def __init__(self, environment: BrokerEnvironment = BrokerEnvironment.SANDBOX):
        super().__init__(broker_name="Coinbase", api_key_env_var="COINBASE_API_KEY", api_secret_env_var="COINBASE_API_SECRET", environment=environment)


class OkxBrokerAdapter(GenericCryptoBrokerAdapter):
    def __init__(self, environment: BrokerEnvironment = BrokerEnvironment.TESTNET):
        super().__init__(broker_name="OKX", api_key_env_var="OKX_API_KEY", api_secret_env_var="OKX_API_SECRET", environment=environment)


__all__ = [
    "BinanceBrokerAdapter",
    "BinanceLiveBrokerAdapter",
    "BybitBrokerAdapter",
    "KrakenBrokerAdapter",
    "CoinbaseBrokerAdapter",
    "OkxBrokerAdapter",
]


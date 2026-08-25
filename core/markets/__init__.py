"""Alpha Trading 305 - 12 Independent Market Engines Registry.

Provides central coordination, lifecycle dispatch, and isolation boundaries
for all 12 independent market engines.
"""

from typing import Dict, List, Optional
from core.markets.base_market_engine import BaseMarketEngine
from core.markets.carbon_engine.carbon_engine import CarbonMarketEngine
from core.markets.commodities_engine.commodities_engine import CommoditiesMarketEngine
from core.markets.crypto_engine.crypto_engine import CryptoMarketEngine
from core.markets.equities_engine.equities_engine import EquitiesMarketEngine
from core.markets.etf_engine.etf_engine import ETFMarketEngine
from core.markets.fixed_income_engine.fixed_income_engine import FixedIncomeMarketEngine
from core.markets.forex_engine.forex_engine import ForexMarketEngine
from core.markets.futures_engine.futures_engine import FuturesMarketEngine
from core.markets.indices_engine.indices_engine import IndicesMarketEngine
from core.markets.interest_rates_engine.interest_rates_engine import InterestRatesMarketEngine
from core.markets.options_engine.options_engine import OptionsMarketEngine
from core.markets.reits_engine.reits_engine import REITsMarketEngine


class MarketEngineRegistry:
    """Registry coordinating all 12 independent market engines."""

    def __init__(self):
        self.engines: Dict[str, BaseMarketEngine] = {
            "FOREX": ForexMarketEngine(),
            "CRYPTO": CryptoMarketEngine(),
            "EQUITIES": EquitiesMarketEngine(),
            "ETF": ETFMarketEngine(),
            "COMMODITIES": CommoditiesMarketEngine(),
            "INDICES": IndicesMarketEngine(),
            "FUTURES": FuturesMarketEngine(),
            "OPTIONS": OptionsMarketEngine(),
            "BONDS": FixedIncomeMarketEngine(),
            "REITS": REITsMarketEngine(),
            "CARBON_MARKETS": CarbonMarketEngine(),
            "INTEREST_RATES": InterestRatesMarketEngine(),
        }

    def get_engine(self, market_id: str) -> Optional[BaseMarketEngine]:
        """Get an engine by market identifier."""
        return self.engines.get(market_id.upper().strip())

    def list_all_engines(self) -> List[BaseMarketEngine]:
        """List all 12 independent market engines."""
        return list(self.engines.values())

    def get_total_engine_count(self) -> int:
        """Return total active market engines."""
        return len(self.engines)


_market_engine_registry_instance: Optional[MarketEngineRegistry] = None


def get_market_engine_registry() -> MarketEngineRegistry:
    """Singleton accessor for MarketEngineRegistry."""
    global _market_engine_registry_instance
    if _market_engine_registry_instance is None:
        _market_engine_registry_instance = MarketEngineRegistry()
    return _market_engine_registry_instance


__all__ = [
    "BaseMarketEngine",
    "ForexMarketEngine",
    "CryptoMarketEngine",
    "EquitiesMarketEngine",
    "ETFMarketEngine",
    "CommoditiesMarketEngine",
    "IndicesMarketEngine",
    "FuturesMarketEngine",
    "OptionsMarketEngine",
    "FixedIncomeMarketEngine",
    "REITsMarketEngine",
    "CarbonMarketEngine",
    "InterestRatesMarketEngine",
    "MarketEngineRegistry",
    "get_market_engine_registry",
]

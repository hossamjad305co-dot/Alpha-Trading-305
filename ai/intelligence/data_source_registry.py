"""Alpha Trading 305 - Data Source Registry.

Manages data source metadata, reliability scores, licensing status, API health,
and fallback chains across all 12 market departments.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class DataSourceType(str, Enum):
    OFFICIAL_ECONOMIC = "OFFICIAL_ECONOMIC"
    CENTRAL_BANK = "CENTRAL_BANK"
    EXCHANGE_DATA = "EXCHANGE_DATA"
    REGULATORY_FILING = "REGULATORY_FILING"
    ON_CHAIN = "ON_CHAIN"
    ORDER_BOOK = "ORDER_BOOK"
    OPTIONS_CHAIN = "OPTIONS_CHAIN"
    FUTURES_CURVE = "FUTURES_CURVE"
    COMMODITY_INVENTORY = "COMMODITY_INVENTORY"
    FINANCIAL_NEWS = "FINANCIAL_NEWS"
    WEATHER_SATELLITE = "WEATHER_SATELLITE"
    CARBON_AUCTION = "CARBON_AUCTION"


class DataSourceProfile(BaseModel):
    """Profile describing an authorized market data source."""
    source_id: str
    source_name: str
    market: str
    data_type: DataSourceType
    reliability_score: float = Field(default=95.0, ge=0.0, le=100.0)
    latency_ms: float = 25.0
    licensing_status: str = "OFFICIAL / LICENSED"
    api_status: str = "ONLINE"  # ONLINE | DEGRADED | OFFLINE | NOT_CONFIGURED
    fallback_source: Optional[str] = None
    health_status: str = "HEALTHY"
    last_probe_timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class DataSourceRegistry:
    """Registry maintaining authoritative data feeds for all 12 trading markets."""

    def __init__(self):
        self.sources: Dict[str, DataSourceProfile] = {}
        self._init_default_sources()

    def _init_default_sources(self) -> None:
        default_profiles = [
            # Forex
            DataSourceProfile(source_id="src-fx-fixings", source_name="Global FX Benchmark Fixings", market="FOREX", data_type=DataSourceType.EXCHANGE_DATA, reliability_score=99.0, latency_ms=12.0, fallback_source="src-fx-currenex"),
            DataSourceProfile(source_id="src-fed-fred", source_name="Federal Reserve Economic Data (FRED)", market="FOREX", data_type=DataSourceType.CENTRAL_BANK, reliability_score=99.5, latency_ms=45.0, fallback_source="src-ecb-stats"),

            # Crypto
            DataSourceProfile(source_id="src-crypto-onchain", source_name="Glassnode / CryptoQuant On-Chain Node", market="CRYPTO", data_type=DataSourceType.ON_CHAIN, reliability_score=97.0, latency_ms=85.0, fallback_source="src-crypto-public-node"),
            DataSourceProfile(source_id="src-crypto-derivatives", source_name="Deribit / Binance Futures Aggregator", market="CRYPTO", data_type=DataSourceType.ORDER_BOOK, reliability_score=96.5, latency_ms=28.0, fallback_source="src-crypto-coinglass"),

            # Equities & ETFs
            DataSourceProfile(source_id="src-sec-edgar", source_name="SEC EDGAR Corporate Filings API", market="EQUITIES", data_type=DataSourceType.REGULATORY_FILING, reliability_score=99.8, latency_ms=65.0, fallback_source="src-company-ir"),
            DataSourceProfile(source_id="src-nyse-tape", source_name="Consolidated Tape Association (CTA)", market="EQUITIES", data_type=DataSourceType.EXCHANGE_DATA, reliability_score=99.9, latency_ms=8.0, fallback_source="src-nasdaq-utp"),
            DataSourceProfile(source_id="src-etf-nscc", source_name="NSCC ETF Creation/Redemption Feed", market="ETF", data_type=DataSourceType.EXCHANGE_DATA, reliability_score=98.5, latency_ms=35.0, fallback_source="src-bloomberg-etf"),

            # Commodities
            DataSourceProfile(source_id="src-eia-energy", source_name="US Energy Information Administration (EIA)", market="COMMODITIES", data_type=DataSourceType.COMMODITY_INVENTORY, reliability_score=99.0, latency_ms=40.0, fallback_source="src-api-petroleum"),
            DataSourceProfile(source_id="src-cme-agri", source_name="CME Group Agricultural & Metals Feed", market="COMMODITIES", data_type=DataSourceType.FUTURES_CURVE, reliability_score=99.5, latency_ms=14.0, fallback_source="src-ice-futures"),

            # Indices & Futures
            DataSourceProfile(source_id="src-cboe-vix", source_name="CBOE Volatility & S&P 500 Feed", market="INDICES", data_type=DataSourceType.EXCHANGE_DATA, reliability_score=99.9, latency_ms=10.0, fallback_source="src-cme-equity-index"),
            DataSourceProfile(source_id="src-cftc-cot", source_name="CFTC Commitment of Traders (COT)", market="FUTURES", data_type=DataSourceType.REGULATORY_FILING, reliability_score=99.0, latency_ms=120.0, fallback_source="src-cme-cot"),

            # Options
            DataSourceProfile(source_id="src-opra-feed", source_name="Options Price Reporting Authority (OPRA)", market="OPTIONS", data_type=DataSourceType.OPTIONS_CHAIN, reliability_score=99.8, latency_ms=15.0, fallback_source="src-cboe-options"),

            # Bonds / Fixed Income & Interest Rates
            DataSourceProfile(source_id="src-treasury-direct", source_name="US Treasury Auction & Yield Engine", market="BONDS", data_type=DataSourceType.CENTRAL_BANK, reliability_score=99.9, latency_ms=22.0, fallback_source="src-ny-fed-markets"),
            DataSourceProfile(source_id="src-nyfed-sofr", source_name="NY Fed Reference Rates & SOFR Engine", market="INTEREST_RATES", data_type=DataSourceType.CENTRAL_BANK, reliability_score=99.9, latency_ms=18.0, fallback_source="src-cme-sofr-futures"),

            # REITs
            DataSourceProfile(source_id="src-nareit-feed", source_name="NAREIT Real Estate Data Feed", market="REITS", data_type=DataSourceType.OFFICIAL_ECONOMIC, reliability_score=97.5, latency_ms=55.0, fallback_source="src-co-star-data"),

            # Carbon Markets
            DataSourceProfile(source_id="src-eex-eua", source_name="European Energy Exchange (EEX) Carbon Auctions", market="CARBON_MARKETS", data_type=DataSourceType.CARBON_AUCTION, reliability_score=98.8, latency_ms=32.0, fallback_source="src-ice-endex-eua"),
        ]

        for p in default_profiles:
            self.sources[p.source_id] = p

    def get_source(self, source_id: str) -> Optional[DataSourceProfile]:
        """Retrieve source profile by ID."""
        return self.sources.get(source_id)

    def list_sources_for_market(self, market: str) -> List[DataSourceProfile]:
        """Retrieve sources configured for a specific market."""
        market_upper = market.upper().strip()
        return [s for s in self.sources.values() if s.market == market_upper]

    def list_all_sources(self) -> List[DataSourceProfile]:
        """List all registered data sources."""
        return list(self.sources.values())


_data_source_registry_instance: Optional[DataSourceRegistry] = None


def get_data_source_registry() -> DataSourceRegistry:
    """Singleton accessor for DataSourceRegistry."""
    global _data_source_registry_instance
    if _data_source_registry_instance is None:
        _data_source_registry_instance = DataSourceRegistry()
    return _data_source_registry_instance

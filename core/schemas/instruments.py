"""Alpha Trading 305 - Canonical Normalized Instrument Model.

Provides a unified multi-asset specification across Forex, Equities, Crypto, Commodities, and Indices:
- Pips, ticks, lot sizes, contract specifications
- Minimum order sizes and precision
- Margin and leverage requirements
"""

from enum import Enum
from typing import Any, Dict, Optional
from pydantic import BaseModel, Field


class AssetClass(str, Enum):
    """Supported asset classes."""
    FOREX = "FOREX"
    EQUITY = "EQUITY"
    CRYPTO = "CRYPTO"
    COMMODITY = "COMMODITY"
    INDEX = "INDEX"
    FIXED_INCOME = "FIXED_INCOME"


class BrokerEnvironment(str, Enum):
    """Allowed broker environment types (Strictly non-live by default)."""
    PAPER = "PAPER"
    SANDBOX = "SANDBOX"
    TESTNET = "TESTNET"
    DEMO = "DEMO"
    LIVE = "LIVE"


class Instrument(BaseModel):
    """Canonical instrument contract specification across all brokers and asset classes."""
    broker: str = Field(..., description="Broker or exchange name (e.g. OANDA, IBKR, Binance)")
    symbol: str = Field(..., description="Normalized symbol (e.g. EUR_USD, AAPL, BTCUSDT)")
    asset_class: AssetClass = Field(..., description="Asset class classification")
    base_currency: str = Field(..., description="Base currency (e.g. EUR in EUR/USD, BTC in BTC/USDT)")
    quote_currency: str = Field(..., description="Quote/settlement currency (e.g. USD, EUR, USDT)")
    
    # Contract specs
    tick_size: float = Field(0.0001, description="Minimum price movement")
    pip_size: float = Field(0.0001, description="Pip value size (0.0001 for standard FX, 0.01 for JPY pairs)")
    contract_size: float = Field(1.0, description="Contract or lot multiplier (e.g. 100,000 for standard FX lot)")
    min_quantity: float = Field(1.0, description="Minimum allowed order quantity")
    price_precision: int = Field(5, description="Number of decimal places for prices")
    quantity_precision: int = Field(2, description="Number of decimal places for order quantities")
    
    # Margin & Leverage
    leverage: float = Field(30.0, description="Maximum broker leverage allowed (e.g. 30:1 for major FX)")
    margin_requirement: float = Field(0.0333, description="Initial margin requirement percentage (e.g. 3.33%)")
    
    # Additional Broker Specific Metadata
    broker_symbol: Optional[str] = Field(None, description="Native broker symbol if different from normalized symbol")
    is_tradable: bool = Field(True, description="Whether trading is currently active for this instrument")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Arbitrary broker contract metadata")

    def calculate_pip_value(self, exchange_rate: float, lot_quantity: float = 1.0) -> float:
        """Calculate the USD value of 1 pip for a given lot size."""
        if self.asset_class == AssetClass.FOREX:
            # For direct quote (EUR/USD, GBP/USD), Pip Value = Pip Size * (Contract Size * Lots)
            if self.quote_currency == "USD":
                return self.pip_size * (self.contract_size * lot_quantity)
            # For indirect quote (USD/JPY, USD/CHF), Pip Value = (Pip Size / Exchange Rate) * (Contract Size * Lots)
            elif self.base_currency == "USD" and exchange_rate > 0:
                return (self.pip_size / exchange_rate) * (self.contract_size * lot_quantity)
        return self.tick_size * lot_quantity

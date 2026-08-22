"""Alpha Trading 305 - Multi-Asset Market Data Manager & Synthetic Feed Generator."""

from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd
from core.domain.entities import AssetClass
from quant.indicators.technical import calculate_all_indicators


class MarketDataManager:
    """Manages historical and real-time market data across Stocks, ETFs, Crypto, and FX."""

    def __init__(self):
        self._price_cache: Dict[str, Dict[str, Any]] = {
            "AAPL": {"price": 224.50, "change_24h_pct": 1.45, "high_24h": 226.10, "low_24h": 222.80, "volume_24h": 48200000.0, "asset_class": "EQUITY"},
            "NVDA": {"price": 128.80, "change_24h_pct": 3.80, "high_24h": 131.00, "low_24h": 124.50, "volume_24h": 62500000.0, "asset_class": "EQUITY"},
            "MSFT": {"price": 448.20, "change_24h_pct": 0.65, "high_24h": 451.00, "low_24h": 445.10, "volume_24h": 21300000.0, "asset_class": "EQUITY"},
            "TSLA": {"price": 218.40, "change_24h_pct": -1.85, "high_24h": 224.00, "low_24h": 215.20, "volume_24h": 78900000.0, "asset_class": "EQUITY"},
            "SPY":  {"price": 558.90, "change_24h_pct": 0.42, "high_24h": 560.20, "low_24h": 556.80, "volume_24h": 39500000.0, "asset_class": "ETF"},
            "QQQ":  {"price": 482.10, "change_24h_pct": 0.88, "high_24h": 484.50, "low_24h": 479.20, "volume_24h": 31200000.0, "asset_class": "ETF"},
            "BTC/USDT": {"price": 64250.00, "change_24h_pct": 2.65, "high_24h": 65100.00, "low_24h": 62800.00, "volume_24h": 28400.0, "asset_class": "CRYPTO"},
            "ETH/USDT": {"price": 3480.00, "change_24h_pct": 1.95, "high_24h": 3540.00, "low_24h": 3390.00, "volume_24h": 145000.0, "asset_class": "CRYPTO"},
            "SOL/USDT": {"price": 154.20, "change_24h_pct": 4.15, "high_24h": 158.00, "low_24h": 147.50, "volume_24h": 890000.0, "asset_class": "CRYPTO"},
            "EUR/USD":  {"price": 1.0895, "change_24h_pct": -0.12, "high_24h": 1.0920, "low_24h": 1.0875, "volume_24h": 5200000.0, "asset_class": "FX"},
        }

    def get_latest_price(self, symbol: str) -> Dict[str, Any]:
        """Return latest snapshot for a symbol."""
        if symbol in self._price_cache:
            data = self._price_cache[symbol].copy()
            data["symbol"] = symbol
            data["last_updated"] = datetime.now(timezone.utc).isoformat()
            return data

        # Default fallback asset
        return {
            "symbol": symbol,
            "price": 100.00,
            "change_24h_pct": 0.00,
            "high_24h": 102.00,
            "low_24h": 98.00,
            "volume_24h": 1000000.0,
            "asset_class": "EQUITY",
            "last_updated": datetime.now(timezone.utc).isoformat(),
        }

    def get_all_prices(self) -> List[Dict[str, Any]]:
        """Return all tracked asset prices."""
        return [self.get_latest_price(s) for s in self._price_cache.keys()]

    def generate_synthetic_bars(
        self,
        symbol: str,
        num_bars: int = 100,
        timeframe_minutes: int = 60,
    ) -> pd.DataFrame:
        """Generate realistic geometric Brownian motion synthetic bars for testing and simulation."""
        base_info = self.get_latest_price(symbol)
        curr_price = base_info["price"]

        np.random.seed(abs(hash(symbol)) % 100000)
        dt = 1.0 / 252.0
        mu = 0.08  # 8% annual drift
        sigma = 0.22 # 22% annual volatility

        # Geometric Brownian Motion
        daily_returns = np.random.normal((mu - 0.5 * sigma**2) * dt, sigma * np.sqrt(dt), num_bars)
        price_multipliers = np.exp(daily_returns)

        # Work backwards from current price
        prices = [curr_price]
        for mult in reversed(price_multipliers[1:]):
            prices.insert(0, prices[0] / mult)

        end_time = datetime.now(timezone.utc)
        timestamps = [end_time - timedelta(minutes=timeframe_minutes * (num_bars - 1 - i)) for i in range(num_bars)]

        records = []
        for i in range(num_bars):
            close_p = prices[i]
            # Add intra-bar spread
            high_p = close_p * (1.0 + abs(np.random.normal(0, 0.004)))
            low_p = close_p * (1.0 - abs(np.random.normal(0, 0.004)))
            open_p = (high_p + low_p) / 2.0
            volume = float(np.random.uniform(50000, 200000))

            records.append({
                "timestamp": timestamps[i].isoformat(),
                "open": round(open_p, 4 if "EUR" in symbol else 2),
                "high": round(high_p, 4 if "EUR" in symbol else 2),
                "low": round(low_p, 4 if "EUR" in symbol else 2),
                "close": round(close_p, 4 if "EUR" in symbol else 2),
                "volume": round(volume, 2),
                "vwap": round((open_p + high_p + low_p + close_p) / 4.0, 2),
            })

        return pd.DataFrame(records)

    def get_historical_bars(self, symbol: str, bars: int = 50) -> List[Dict[str, Any]]:
        """Return list of historical OHLCV bars as dictionaries."""
        df = self.generate_synthetic_bars(symbol=symbol, num_bars=bars)
        return df.to_dict(orient="records")


    def get_order_book(self, symbol: str) -> Dict[str, Any]:
        """Generate realistic bid/ask order book depth."""
        curr_price = self.get_latest_price(symbol)["price"]
        bids = []
        asks = []

        for i in range(1, 11):
            spread_step = curr_price * 0.0005 * i
            bid_p = round(curr_price - spread_step, 2)
            ask_p = round(curr_price + spread_step, 2)
            bids.append({"price": bid_p, "size": round(float(np.random.uniform(10, 250)), 2)})
            asks.append({"price": ask_p, "size": round(float(np.random.uniform(10, 250)), 2)})

        return {
            "symbol": symbol,
            "bids": bids,
            "asks": asks,
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }


_market_manager_instance: Optional[MarketDataManager] = None


def get_market_data_manager() -> MarketDataManager:
    """Singleton accessor for MarketDataManager."""
    global _market_manager_instance
    if _market_manager_instance is None:
        _market_manager_instance = MarketDataManager()
    return _market_manager_instance

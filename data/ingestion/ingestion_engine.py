"""Alpha Trading 305 - Resilient Market Data Ingestion Engine.

Processes high-frequency ticks and orderbook updates with strict validation,
deduplication, normalization, bar aggregation, and storage buffering.
Survives network jitter, malformed packets, duplicate ticks, and stale data.
"""

from collections import deque
from datetime import datetime, timezone
import hashlib
import json
import logging
import math
import time
from typing import Any, Callable, Deque, Dict, List, Optional, Tuple
from pydantic import BaseModel, Field
from data.simulator.market_simulator import SimulatedTick

logger = logging.getLogger("alpha.data.ingestion")


class IngestionStats(BaseModel):
    """Real-time telemetry metrics for the data ingestion layer."""
    total_received: int = 0
    total_valid: int = 0
    total_rejected: int = 0
    total_duplicates: int = 0
    total_bars_generated: int = 0
    last_tick_timestamp: Optional[str] = None
    avg_processing_latency_ms: float = 0.0


class IngestionEngine:
    """Institutional data ingestion pipeline with validation and deduplication."""

    def __init__(self, deduplication_window_size: int = 10000):
        self.stats = IngestionStats()
        self.seen_fingerprints: Deque[str] = deque(maxlen=deduplication_window_size)
        self.seen_set: set = set()
        self.active_candles: Dict[str, Dict[str, Any]] = {}
        self.persisted_ticks: List[Dict[str, Any]] = []
        self.persisted_bars: List[Dict[str, Any]] = []
        self.subscribers: List[Callable[[Dict[str, Any]], Any]] = []

    def register_subscriber(self, callback: Callable[[Dict[str, Any]], Any]) -> None:
        """Register real-time event listener (e.g. Strategy Engine or UI WebSocket)."""
        self.subscribers.append(callback)

    def process_tick(self, raw_data: Any) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """Validate, deduplicate, normalize, and process an incoming raw tick.

        Returns:
            (is_valid: bool, normalized_tick: Optional[dict], rejection_reason: Optional[str])
        """
        start_time = time.perf_counter()
        self.stats.total_received += 1

        # 1. Parse & Type Extraction
        if isinstance(raw_data, SimulatedTick):
            tick_dict = raw_data.model_dump()
        elif isinstance(raw_data, dict):
            tick_dict = dict(raw_data)
        elif isinstance(raw_data, str):
            try:
                tick_dict = json.loads(raw_data)
            except Exception as e:
                self.stats.total_rejected += 1
                return False, None, f"JSON parse failure: {e}"
        else:
            self.stats.total_rejected += 1
            return False, None, f"Unsupported tick data type: {type(raw_data)}"

        # 2. Validation Checks
        symbol = str(tick_dict.get("symbol", "")).strip().upper()
        if not symbol or len(symbol) > 32:
            self.stats.total_rejected += 1
            return False, None, "Invalid or missing asset symbol"

        try:
            last_price = float(tick_dict.get("last_price", 0.0))
            bid_price = float(tick_dict.get("bid_price", last_price))
            ask_price = float(tick_dict.get("ask_price", last_price))
            size = float(tick_dict.get("last_size", tick_dict.get("size", 0.0)))
            vol = float(tick_dict.get("volume", 0.0))
        except (ValueError, TypeError) as e:
            self.stats.total_rejected += 1
            return False, None, f"Invalid numeric fields in tick payload: {e}"

        if last_price <= 0.0 or math.isnan(last_price) or math.isinf(last_price):
            self.stats.total_rejected += 1
            return False, None, f"Invalid last_price: {last_price}"

        if bid_price < 0.0 or ask_price < 0.0:
            self.stats.total_rejected += 1
            return False, None, "Negative bid or ask price"

        if bid_price > ask_price and ask_price > 0.0:
            self.stats.total_rejected += 1
            return False, None, f"Inverted crossed market: bid {bid_price} > ask {ask_price}"

        # 3. Timestamp Normalization
        raw_ts = tick_dict.get("timestamp")
        try:
            if isinstance(raw_ts, (int, float)):
                ts_dt = datetime.fromtimestamp(raw_ts, tz=timezone.utc)
            elif isinstance(raw_ts, str):
                ts_dt = datetime.fromisoformat(raw_ts.replace("Z", "+00:00"))
            else:
                ts_dt = datetime.now(timezone.utc)
        except Exception:
            self.stats.total_rejected += 1
            return False, None, f"Invalid timestamp format: {raw_ts}"

        normalized_timestamp = ts_dt.isoformat()

        # 4. Cryptographic Deduplication Check
        payload_str = f"{symbol}|{normalized_timestamp}|{last_price:.4f}|{size:.4f}|{bid_price:.4f}|{ask_price:.4f}"
        fingerprint = hashlib.sha256(payload_str.encode("utf-8")).hexdigest()

        if fingerprint in self.seen_set:
            self.stats.total_duplicates += 1
            return False, None, f"Duplicate tick detected (fingerprint: {fingerprint[:12]})"

        # Track fingerprint in ring buffer
        if len(self.seen_fingerprints) == self.seen_fingerprints.maxlen:
            oldest = self.seen_fingerprints.popleft()
            self.seen_set.discard(oldest)

        self.seen_fingerprints.append(fingerprint)
        self.seen_set.add(fingerprint)

        # 5. Build Normalized Tick
        normalized_tick = {
            "symbol": symbol,
            "timestamp": normalized_timestamp,
            "bid_price": round(bid_price, 4),
            "ask_price": round(ask_price, 4),
            "last_price": round(last_price, 4),
            "size": round(size, 4),
            "volume": round(vol, 4),
            "exchange": tick_dict.get("exchange", "DEFAULT"),
            "fingerprint": fingerprint,
        }

        self.persisted_ticks.append(normalized_tick)
        self.stats.total_valid += 1
        self.stats.last_tick_timestamp = normalized_timestamp

        # 6. Real-time 1m Candle Aggregation
        self._aggregate_candle(normalized_tick, ts_dt)

        # 7. Notify Subscribers
        for sub in self.subscribers:
            try:
                sub(normalized_tick)
            except Exception as e:
                logger.error(f"Error notifying ingestion subscriber: {e}")

        latency = (time.perf_counter() - start_time) * 1000.0
        self.stats.avg_processing_latency_ms = (
            (self.stats.avg_processing_latency_ms * 0.9) + (latency * 0.1)
        )

        return True, normalized_tick, None

    def _aggregate_candle(self, tick: Dict[str, Any], ts_dt: datetime) -> None:
        """Aggregate tick into current 1-minute OHLCV bar."""
        symbol = tick["symbol"]
        minute_bucket = ts_dt.replace(second=0, microsecond=0).isoformat()
        candle_key = f"{symbol}:{minute_bucket}"

        price = tick["last_price"]
        size = tick["size"]

        if candle_key not in self.active_candles:
            self.active_candles[candle_key] = {
                "symbol": symbol,
                "timeframe": "1m",
                "timestamp": minute_bucket,
                "open": price,
                "high": price,
                "low": price,
                "close": price,
                "volume": size,
                "trades_count": 1,
            }
            self.stats.total_bars_generated += 1
        else:
            bar = self.active_candles[candle_key]
            bar["high"] = max(bar["high"], price)
            bar["low"] = min(bar["low"], price)
            bar["close"] = price
            bar["volume"] = round(bar["volume"] + size, 4)
            bar["trades_count"] += 1

    def get_latest_bars(self, symbol: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Retrieve aggregated bars for a symbol."""
        bars = [b for b in self.active_candles.values() if b["symbol"] == symbol]
        return sorted(bars, key=lambda x: x["timestamp"])[-limit:]

    def reset_for_testing(self) -> None:
        """Reset state for clean unit tests."""
        self.stats = IngestionStats()
        self.seen_fingerprints.clear()
        self.seen_set.clear()
        self.active_candles.clear()
        self.persisted_ticks.clear()
        self.persisted_bars.clear()
        self.subscribers.clear()


# Global Singleton Ingestion Engine
ingestion_engine = IngestionEngine()

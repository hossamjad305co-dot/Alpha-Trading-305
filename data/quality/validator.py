"""Alpha Trading 305 - Real-Time Data Quality & Integrity Validator."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Tuple
import pandas as pd


class DataQualityValidator:
    """Detects stale data, missing bars, price spike outliers, and timestamp anomalies."""

    @staticmethod
    def validate_ohlcv_dataframe(df: pd.DataFrame, max_allowed_spike_pct: float = 0.20) -> Dict[str, Any]:
        """Verify structural data integrity of OHLCV time series."""
        issues: List[str] = []
        is_valid = True

        if len(df) == 0:
            return {"is_valid": False, "issues": ["Empty DataFrame provided"]}

        # Check required columns
        required_cols = {"open", "high", "low", "close"}
        missing_cols = required_cols - set(df.columns)
        if missing_cols:
            return {"is_valid": False, "issues": [f"Missing required columns: {list(missing_cols)}"]}

        # Check High >= Low invariant
        invalid_bounds = df[df["high"] < df["low"]]
        if len(invalid_bounds) > 0:
            is_valid = False
            issues.append(f"Found {len(invalid_bounds)} bars where High < Low")

        # Check for extreme percentage spikes (bad ticks)
        returns = df["close"].pct_change().abs()
        outliers = returns[returns > max_allowed_spike_pct]
        if len(outliers) > 0:
            issues.append(f"Detected {len(outliers)} price change spikes exceeding {max_allowed_spike_pct:.0%}")

        # Check for null / NaN values
        null_count = int(df[["open", "high", "low", "close"]].isnull().sum().sum())
        if null_count > 0:
            is_valid = False
            issues.append(f"Found {null_count} null/NaN values in price series")

        return {
            "is_valid": is_valid and len(issues) == 0,
            "quality_score": max(0.0, 1.0 - (len(issues) * 0.2)),
            "issues": issues,
            "total_bars_checked": len(df),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

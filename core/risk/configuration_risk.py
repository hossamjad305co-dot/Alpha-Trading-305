"""Alpha Trading 305 - Deterministic Configuration Risk Scoring Engine.

Computes a deterministic 0-100 configuration risk score based on transparent mathematical drivers:
- Concurrency Limits (Positions & Orders)
- Trading Frequency (Hourly & Daily Limits)
- Capital & Portfolio Exposure Limits
- Entry Quality Filters (Min AI Confidence & Min Expected R:R)
- Asset Class & Volatile Instrument Allocations (Crypto Exposure)

Risk Levels:
- LOW: 0 - 24
- MODERATE: 25 - 49
- HIGH: 50 - 74 (Requires explicit warning)
- EXTREME: 75 - 100 (Requires step-up multi-factor authentication)
"""

from typing import List
from core.schemas.execution_policy import (
    ConfigurationRiskDriver,
    ConfigurationRiskLevel,
    ConfigurationRiskReport,
    TradingVelocityConfig,
)


class ConfigurationRiskEngine:
    """Deterministic configuration risk analyzer."""

    @staticmethod
    def calculate_risk(config: TradingVelocityConfig) -> ConfigurationRiskReport:
        """Calculate deterministic risk score and driver breakdown."""
        drivers: List[ConfigurationRiskDriver] = []
        total_score = 0.0

        # Driver 1: Concurrent Positions (Max 15 pts)
        # 5 positions = 2 pts, 15 = 6 pts, 25 = 10 pts, 40+ = 15 pts
        pos_pts = min(15.0, max(0.0, (config.max_concurrent_positions / 50.0) * 15.0))
        total_score += pos_pts
        drivers.append(
            ConfigurationRiskDriver(
                name="Concurrent Position Capacity",
                category="CONCURRENCY",
                points=round(pos_pts, 1),
                max_points=15.0,
                value_display=f"{config.max_concurrent_positions} Positions",
                assessment="High simultaneous open position capacity increases aggregate portfolio variance." if pos_pts > 10.0 else "Controlled concurrency capacity.",
            )
        )

        # Driver 2: Trade Frequency (Hourly & Daily Limits) (Max 20 pts)
        # Hourly limit (10 pts) + Daily limit (10 pts)
        hour_pts = min(10.0, max(0.0, (config.max_trades_per_hour / 30.0) * 10.0))
        day_pts = min(10.0, max(0.0, (config.max_trades_per_day / 100.0) * 10.0))
        freq_pts = hour_pts + day_pts
        total_score += freq_pts
        drivers.append(
            ConfigurationRiskDriver(
                name="Trading Frequency & Velocity Limits",
                category="FREQUENCY",
                points=round(freq_pts, 1),
                max_points=20.0,
                value_display=f"{config.max_trades_per_hour}/hr, {config.max_trades_per_day}/day",
                assessment="Aggressive trade entry rate increases transaction friction and turnover volatility." if freq_pts > 12.0 else "Moderate turnover boundaries.",
            )
        )

        # Driver 3: Active Capital Deployment & Portfolio Exposure (Max 25 pts)
        # Deployment (15 pts) + Exposure (10 pts)
        deploy_pts = min(15.0, max(0.0, (config.max_active_capital_deployment_pct / 100.0) * 15.0))
        expo_pts = min(10.0, max(0.0, (config.max_portfolio_exposure_pct / 100.0) * 10.0))
        cap_pts = deploy_pts + expo_pts
        total_score += cap_pts
        drivers.append(
            ConfigurationRiskDriver(
                name="Active Capital & Exposure Deployment",
                category="CAPITAL",
                points=round(cap_pts, 1),
                max_points=25.0,
                value_display=f"Deploy: {config.max_active_capital_deployment_pct:.0f}%, Exposure: {config.max_portfolio_exposure_pct:.0f}%",
                assessment="High capital utilization leaves smaller cash buffers during adverse market swings." if cap_pts > 16.0 else "Prudent liquidity conservation.",
            )
        )

        # Driver 4: AI Confidence & Entry Quality Threshold (Max 20 pts)
        # Lower confidence = higher risk (10 pts) + Lower R:R = higher risk (10 pts)
        conf_risk_pts = min(10.0, max(0.0, ((85.0 - config.min_ai_confidence_pct) / 35.0) * 10.0))
        rr_risk_pts = min(10.0, max(0.0, ((2.50 - config.min_expected_risk_reward) / 1.50) * 10.0))
        entry_pts = conf_risk_pts + rr_risk_pts
        total_score += entry_pts
        drivers.append(
            ConfigurationRiskDriver(
                name="Entry Quality & Confidence Hurdle",
                category="ENTRY_QUALITY",
                points=round(entry_pts, 1),
                max_points=20.0,
                value_display=f"Min Conf: {config.min_ai_confidence_pct:.0f}%, Min R:R: {config.min_expected_risk_reward:.2f}",
                assessment="Lower confidence and risk/reward thresholds allow trades with higher statistical dispersion." if entry_pts > 12.0 else "High conviction entry filtering.",
            )
        )

        # Driver 5: Volatile Asset Class Allocation (Crypto) (Max 10 pts)
        crypto_limit = config.asset_limits.get("CRYPTO")
        crypto_enabled = crypto_limit.enabled if crypto_limit else False
        crypto_alloc = crypto_limit.max_capital_allocation_pct if crypto_limit else 0.0
        crypto_pts = min(10.0, (crypto_alloc / 0.30) * 10.0) if crypto_enabled else 0.0
        total_score += crypto_pts
        drivers.append(
            ConfigurationRiskDriver(
                name="High Volatility Asset Exposure (Crypto)",
                category="ASSET_CLASS",
                points=round(crypto_pts, 1),
                max_points=10.0,
                value_display=f"{'Enabled (' + str(round(crypto_alloc * 100)) + '%)' if crypto_enabled else 'Disabled'}",
                assessment="Elevated cryptocurrency allocation increases tail-risk drawdown probability." if crypto_pts > 6.0 else "Restricted crypto asset limits.",
            )
        )

        # Driver 6: Minimum Entry Interval (Max 10 pts)
        # Faster entry interval = higher burst risk
        interval_pts = min(10.0, max(0.0, ((180.0 - config.min_entry_interval_sec) / 180.0) * 10.0))
        total_score += interval_pts
        drivers.append(
            ConfigurationRiskDriver(
                name="Minimum Time Between Trade Entries",
                category="BURST_CONTROL",
                points=round(interval_pts, 1),
                max_points=10.0,
                value_display=f"{config.min_entry_interval_sec} seconds",
                assessment="Sub-minute entry intervals allow rapid order clustering during volatility spikes." if interval_pts > 6.0 else "Adequate inter-trade spacing.",
            )
        )

        # Total points scaled to 0-100
        score = min(100.0, max(0.0, total_score))

        # Categorize level
        if score < 25.0:
            level = ConfigurationRiskLevel.LOW
            summary = "Conservative operating parameters with strict concurrency and high liquidity preservation."
        elif score < 50.0:
            level = ConfigurationRiskLevel.MODERATE
            summary = "Balanced operational profile with controlled turnover and moderate capital deployment."
        elif score < 75.0:
            level = ConfigurationRiskLevel.HIGH
            summary = "Active velocity configuration with elevated trade frequency and higher capital utilization."
        else:
            level = ConfigurationRiskLevel.EXTREME
            summary = "Aggressive configuration with high concurrency, fast entry intervals, and heavy capital exposure."

        return ConfigurationRiskReport(
            score=round(score, 1),
            level=level,
            summary=summary,
            drivers=drivers,
            requires_warning=(level in (ConfigurationRiskLevel.HIGH, ConfigurationRiskLevel.EXTREME)),
            requires_step_up_auth=(level == ConfigurationRiskLevel.EXTREME),
        )


def calculate_configuration_risk(config: TradingVelocityConfig) -> ConfigurationRiskReport:
    """Convenience helper for configuration risk evaluation."""
    return ConfigurationRiskEngine.calculate_risk(config)

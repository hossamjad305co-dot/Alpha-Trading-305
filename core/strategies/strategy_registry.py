"""Alpha Trading 305 - Central Strategy Registry.

Manages strategy configurations, lifecycle states, performance metrics,
and market-specific tactical/investment strategies across all 12 markets.
"""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from core.strategies.models import (
    StrategyDefinition,
    StrategyLifecycleStatus,
    StrategyPerformanceRating,
    StrategyPerformanceStats,
)


class StrategyRegistry:
    """Central registry of all tactical trading and strategic investment strategies."""

    def __init__(self):
        self.strategies: Dict[str, StrategyDefinition] = {}
        self._init_default_strategies()

    def _init_default_strategies(self) -> None:
        defaults = [
            # 1. Forex
            StrategyDefinition(
                strategy_id="strat-fx-momentum",
                name="FX Session Momentum & Breakout",
                market="FOREX",
                asset_class="FOREX",
                horizon="INTRADAY",
                regime_compatibility=["TRENDING", "BULLISH_MOMENTUM", "BEARISH_BREAKDOWN"],
                entry_conditions=["Session overlap volume spike", "Spread < 3.0 bps", "RSI > 60 breakout"],
                exit_conditions=["Target 1.8R reached", "Session close"],
                expected_gross_edge_pct=0.85,
                expected_net_edge_pct=0.65,
                transaction_cost_pct=0.20,
                preferred_ai_profiles=["cog-fx-intraday"],
            ),
            StrategyDefinition(
                strategy_id="strat-fx-carry",
                name="FX Interest Rate Differential Carry",
                market="FOREX",
                asset_class="FOREX",
                horizon="SHORT_TACTICAL",
                regime_compatibility=["RANGE_BOUND", "LOW_VOLATILITY", "RISK_ON"],
                entry_conditions=["Rate differential > 200 bps", "Low implied volatility VIX < 18"],
                exit_conditions=["Central bank rate cut alert", "Volatility cone expansion"],
                expected_gross_edge_pct=0.95,
                expected_net_edge_pct=0.75,
                transaction_cost_pct=0.20,
                preferred_ai_profiles=["cog-fx-intraday"],
            ),

            # 2. Crypto
            StrategyDefinition(
                strategy_id="strat-crypto-funding",
                name="Crypto Perp Funding Rate Arbitrage",
                market="CRYPTO",
                asset_class="CRYPTO",
                horizon="SWING",
                regime_compatibility=["HIGH_VOLATILITY", "RANGE_BOUND"],
                entry_conditions=["8h funding rate > +0.05% or < -0.05%", "Exchange open interest stable"],
                exit_conditions=["Funding rate normalizes to baseline (0.01%)"],
                expected_gross_edge_pct=1.20,
                expected_net_edge_pct=0.90,
                transaction_cost_pct=0.30,
            ),
            StrategyDefinition(
                strategy_id="strat-crypto-onchain",
                name="Crypto Whale Accumulation & Netflow Momentum",
                market="CRYPTO",
                asset_class="CRYPTO",
                horizon="SHORT_TACTICAL",
                regime_compatibility=["TRENDING", "BULLISH_MOMENTUM"],
                entry_conditions=["Exchange net outflow spike", "Active wallet count 7D acceleration"],
                exit_conditions=["Whale deposit alert > $50M", "Trend reversal"],
                expected_gross_edge_pct=1.45,
                expected_net_edge_pct=1.15,
                transaction_cost_pct=0.30,
            ),

            # 3. Equities
            StrategyDefinition(
                strategy_id="strat-equity-quality",
                name="Equity Quality & Free Cash Flow Compounder",
                market="EQUITIES",
                asset_class="EQUITIES",
                horizon="LONG_TERM",
                regime_compatibility=["TRENDING", "RISK_ON", "LOW_VOLATILITY"],
                entry_conditions=["ROIC > 18%", "FCF yield > 5%", "Net Debt / EBITDA < 1.5x"],
                exit_conditions=["Valuation P/E > 2x peer median", "Moat degradation"],
                expected_gross_edge_pct=1.10,
                expected_net_edge_pct=0.95,
                transaction_cost_pct=0.15,
                preferred_ai_profiles=["cog-equity-longterm"],
            ),
            StrategyDefinition(
                strategy_id="strat-equity-dividend",
                name="Dividend Aristocrat & Growth Compounder",
                market="EQUITIES",
                asset_class="EQUITIES",
                horizon="STRATEGIC",
                regime_compatibility=["RANGE_BOUND", "LOW_VOLATILITY", "RISK_OFF"],
                entry_conditions=["10+ years consecutive dividend growth", "Payout ratio < 65% FCF", "Investment grade credit"],
                exit_conditions=["Dividend cut announced", "Payout ratio > 90% FCF"],
                expected_gross_edge_pct=0.90,
                expected_net_edge_pct=0.80,
                transaction_cost_pct=0.10,
                preferred_ai_profiles=["cog-dividend-income"],
            ),

            # 4. ETFs
            StrategyDefinition(
                strategy_id="strat-etf-sector-rotation",
                name="ETF GICS Sector Momentum Rotation",
                market="ETF",
                asset_class="ETF",
                horizon="SHORT_TACTICAL",
                regime_compatibility=["TRENDING", "MACRO_TRANSITION"],
                entry_conditions=["Top 2 relative strength GICS sectors", "Positive net creation flow"],
                exit_conditions=["Sector relative strength drops below rank 5"],
                expected_gross_edge_pct=0.80,
                expected_net_edge_pct=0.68,
                transaction_cost_pct=0.12,
            ),

            # 5. Commodities
            StrategyDefinition(
                strategy_id="strat-comm-term-structure",
                name="Commodity Futures Term Structure & Roll Yield",
                market="COMMODITIES",
                asset_class="COMMODITIES",
                horizon="SWING",
                regime_compatibility=["TRENDING", "HIGH_VOLATILITY"],
                entry_conditions=["Prompt-month backwardation > 1.5%", "Inventory below 5Y average"],
                exit_conditions=["Curve shifts into contango"],
                expected_gross_edge_pct=1.05,
                expected_net_edge_pct=0.85,
                transaction_cost_pct=0.20,
            ),

            # 6. Indices
            StrategyDefinition(
                strategy_id="strat-idx-breadth-momentum",
                name="Index Breadth Confirmation & Breakout",
                market="INDICES",
                asset_class="INDICES",
                horizon="INTRADAY",
                regime_compatibility=["TRENDING", "BULLISH_MOMENTUM"],
                entry_conditions=["NYSE A/D ratio > 2.5:1", "% stocks above 50 SMA > 65%", "VIX term structure in contango"],
                exit_conditions=["Target 2R reached", "VIX spike > 10% intraday"],
                expected_gross_edge_pct=0.85,
                expected_net_edge_pct=0.70,
                transaction_cost_pct=0.15,
            ),

            # 7. Futures
            StrategyDefinition(
                strategy_id="strat-fut-cot-reversal",
                name="Futures COT Positioning & Order Flow Reversal",
                market="FUTURES",
                asset_class="FUTURES",
                horizon="SWING",
                regime_compatibility=["RANGE_BOUND", "HIGH_VOLATILITY"],
                entry_conditions=["Speculator COT net long at 3-year extreme", "Cumulative Volume Delta (CVD) divergence"],
                exit_conditions=["Mean reversion to 20-day Volume Weighted Average Price (VWAP)"],
                expected_gross_edge_pct=1.15,
                expected_net_edge_pct=0.90,
                transaction_cost_pct=0.25,
            ),

            # 8. Options
            StrategyDefinition(
                strategy_id="strat-opt-iron-condor",
                name="Defined-Risk Delta-Neutral Iron Condor",
                market="OPTIONS",
                asset_class="OPTIONS",
                horizon="SWING",
                regime_compatibility=["RANGE_BOUND", "LOW_VOLATILITY"],
                entry_conditions=["IV Rank > 55", "30-45 DTE", "Delta 16 short strikes", "Defined max loss checked"],
                exit_conditions=["50% max profit collected or 21 DTE reached"],
                expected_gross_edge_pct=1.30,
                expected_net_edge_pct=0.98,
                transaction_cost_pct=0.32,
                preferred_ai_profiles=["cog-options-volatility"],
            ),

            # 9. Bonds / Fixed Income
            StrategyDefinition(
                strategy_id="strat-bonds-curve-steepener",
                name="Treasury 2Y/10Y Curve Steepener Trade",
                market="BONDS",
                asset_class="BONDS",
                horizon="SHORT_TACTICAL",
                regime_compatibility=["MACRO_TRANSITION", "RISK_OFF"],
                entry_conditions=["FOMC easing cycle initiation signal", "2Y/10Y inversion narrowing"],
                exit_conditions=["Curve un-inverts past +50 bps"],
                expected_gross_edge_pct=0.75,
                expected_net_edge_pct=0.62,
                transaction_cost_pct=0.13,
            ),

            # 10. REITs
            StrategyDefinition(
                strategy_id="strat-reits-nav-discount",
                name="REITs NAV Discount & Occupancy Arbitrage",
                market="REITS",
                asset_class="REITS",
                horizon="LONG_TERM",
                regime_compatibility=["LOW_VOLATILITY", "RISK_ON"],
                entry_conditions=["Stock price discount to NAV > 20%", "Occupancy > 95%", "Fixed rate debt > 85%"],
                exit_conditions=["Price converges to NAV fair value"],
                expected_gross_edge_pct=0.95,
                expected_net_edge_pct=0.82,
                transaction_cost_pct=0.13,
            ),

            # 11. Carbon Markets
            StrategyDefinition(
                strategy_id="strat-carbon-fuel-switching",
                name="EUA Carbon Clean Spark Spread Arbitrage",
                market="CARBON_MARKETS",
                asset_class="CARBON_MARKETS",
                horizon="SWING",
                regime_compatibility=["TRENDING", "EVENT_DRIVEN"],
                entry_conditions=["Coal-to-gas fuel switching parity breached", "Industrial compliance auction demand confirmed"],
                exit_conditions=["Power sector fuel economics equalize"],
                expected_gross_edge_pct=1.25,
                expected_net_edge_pct=0.95,
                transaction_cost_pct=0.30,
            ),

            # 12. Interest Rate Products
            StrategyDefinition(
                strategy_id="strat-rates-sofr-butterfly",
                name="SOFR 3-Month Futures Pack & Fly Arbitrage",
                market="INTEREST_RATES",
                asset_class="INTEREST_RATES",
                horizon="SWING",
                regime_compatibility=["MACRO_TRANSITION", "RANGE_BOUND"],
                entry_conditions=["SOFR quarterly forward pricing misaligned with Fed dot plot", "OIS basis divergence"],
                exit_conditions=["Forward rate curve normalizes to policy baseline"],
                expected_gross_edge_pct=0.70,
                expected_net_edge_pct=0.58,
                transaction_cost_pct=0.12,
            ),
        ]

        for s in defaults:
            self.strategies[s.strategy_id] = s

    def get_strategy(self, strategy_id: str) -> Optional[StrategyDefinition]:
        """Retrieve strategy by ID."""
        return self.strategies.get(strategy_id)

    def list_all_strategies(self) -> List[StrategyDefinition]:
        """List all strategies across all 12 markets."""
        return list(self.strategies.values())

    def list_strategies_for_market(self, market: str) -> List[StrategyDefinition]:
        """List strategies for a specific market."""
        market_upper = market.upper().strip()
        return [s for s in self.strategies.values() if s.market == market_upper]

    def list_strategies_by_regime(self, regime: str) -> List[StrategyDefinition]:
        """List strategies compatible with a specific market regime."""
        regime_upper = regime.upper().strip()
        return [s for s in self.strategies.values() if regime_upper in s.regime_compatibility and s.is_enabled]

    def set_strategy_status(self, strategy_id: str, status: StrategyLifecycleStatus) -> bool:
        """Update strategy lifecycle status."""
        strat = self.strategies.get(strategy_id)
        if strat:
            strat.lifecycle_status = status
            strat.last_updated = datetime.now(timezone.utc).isoformat()
            return True
        return False


_strategy_registry_instance: Optional[StrategyRegistry] = None


def get_strategy_registry() -> StrategyRegistry:
    """Singleton accessor for StrategyRegistry."""
    global _strategy_registry_instance
    if _strategy_registry_instance is None:
        _strategy_registry_instance = StrategyRegistry()
    return _strategy_registry_instance

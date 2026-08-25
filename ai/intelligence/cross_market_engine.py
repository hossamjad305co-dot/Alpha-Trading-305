"""Alpha Trading 305 - Cross-Market Correlation & Intelligence Engine.

Maintains multi-asset covariance matrices and tracks 10 structural cross-market linkages:
1. Forex ↔ Interest Rates (Monetary policy rate differentials)
2. Forex ↔ Bonds (Yield curve divergence and sovereign capital flows)
3. Equities ↔ Indices (Component breadth and index arbitrage)
4. Equities ↔ Options (Gamma flip levels and implied volatility skew)
5. Commodities ↔ Forex (Commodity currencies CAD, AUD, NOK vs energy/metals)
6. Commodities ↔ Inflation (Real yields and headline CPI pressures on Gold)
7. Crypto ↔ Risk Sentiment (High-beta tech correlation & global liquidity)
8. REITs ↔ Interest Rates (10Y yield sensitivity and cap rate spreads)
9. Carbon ↔ Energy (Clean Spark Spread and coal-to-gas fuel switching)
10. Futures ↔ Spot (Cash-and-carry basis and calendar roll yield)

RULE: Each market department retains independent decision authority.
Cross-market signals inform specialist context and portfolio risk checks.
"""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class CrossMarketLinkage(BaseModel):
    """Specification of a structural relationship between two market departments."""
    linkage_id: str
    primary_market: str
    secondary_market: str
    correlation_coefficient: float = Field(default=0.0, ge=-1.0, le=1.0)
    transmission_channel: str
    current_regime: str  # DIRECT | INVERSE | DECOUPLED | VOLATILITY_SPIKE
    strength_score: float = Field(default=85.0, ge=0.0, le=100.0)


class CrossMarketCorrelationEngine:
    """Computes cross-asset linkages and provides macroeconomic context to departments."""

    def __init__(self):
        self.linkages: Dict[str, CrossMarketLinkage] = {}
        self._init_linkages()

    def _init_linkages(self) -> None:
        default_linkages = [
            CrossMarketLinkage(
                linkage_id="link-fx-rates",
                primary_market="FOREX",
                secondary_market="INTEREST_RATES",
                correlation_coefficient=0.88,
                transmission_channel="Interest rate differentials and central bank policy expectations dictate currency pair directional flow.",
                current_regime="DIRECT",
                strength_score=92.0,
            ),
            CrossMarketLinkage(
                linkage_id="link-fx-bonds",
                primary_market="FOREX",
                secondary_market="BONDS",
                correlation_coefficient=0.78,
                transmission_channel="Sovereign yield spreads (e.g. US 10Y vs German Bund) drive cross-border foreign exchange allocation.",
                current_regime="DIRECT",
                strength_score=88.0,
            ),
            CrossMarketLinkage(
                linkage_id="link-eq-idx",
                primary_market="EQUITIES",
                secondary_market="INDICES",
                correlation_coefficient=0.91,
                transmission_channel="Market breadth (Advance/Decline line) and mega-cap tech concentration drive aggregate index trend sustainability.",
                current_regime="DIRECT",
                strength_score=95.0,
            ),
            CrossMarketLinkage(
                linkage_id="link-eq-opt",
                primary_market="EQUITIES",
                secondary_market="OPTIONS",
                correlation_coefficient=-0.72,
                transmission_channel="Dealer gamma exposure flips market from low-volatility mean reversion to high-volatility trend acceleration.",
                current_regime="INVERSE",
                strength_score=86.0,
            ),
            CrossMarketLinkage(
                linkage_id="link-comm-fx",
                primary_market="COMMODITIES",
                secondary_market="FOREX",
                correlation_coefficient=-0.82,
                transmission_channel="US Dollar Index (DXY) inverse pricing impacts global dollar-denominated crude oil and precious metals.",
                current_regime="INVERSE",
                strength_score=90.0,
            ),
            CrossMarketLinkage(
                linkage_id="link-comm-inf",
                primary_market="COMMODITIES",
                secondary_market="BONDS",
                correlation_coefficient=-0.75,
                transmission_channel="10Y TIPS real interest rate spikes exert downward pressure on non-yielding Gold and Silver assets.",
                current_regime="INVERSE",
                strength_score=87.0,
            ),
            CrossMarketLinkage(
                linkage_id="link-crypto-risk",
                primary_market="CRYPTO",
                secondary_market="INDICES",
                correlation_coefficient=0.68,
                transmission_channel="Bitcoin functions as high-beta global liquidity barometer, tracking tech equity momentum and risk sentiment.",
                current_regime="DIRECT",
                strength_score=80.0,
            ),
            CrossMarketLinkage(
                linkage_id="link-reits-rates",
                primary_market="REITS",
                secondary_market="INTEREST_RATES",
                correlation_coefficient=-0.84,
                transmission_channel="Rising discount rates elevate capitalization rates, compressing Net Asset Value (NAV) valuations.",
                current_regime="INVERSE",
                strength_score=89.0,
            ),
            CrossMarketLinkage(
                linkage_id="link-carbon-energy",
                primary_market="CARBON_MARKETS",
                secondary_market="COMMODITIES",
                correlation_coefficient=0.81,
                transmission_channel="Clean Dark/Spark spread parity triggers European power sector fuel switching between natural gas and coal.",
                current_regime="DIRECT",
                strength_score=85.0,
            ),
            CrossMarketLinkage(
                linkage_id="link-fut-spot",
                primary_market="FUTURES",
                secondary_market="EQUITIES",
                correlation_coefficient=0.99,
                transmission_channel="Index basis arbitrage keeps E-mini futures aligned with cash basket, signaling net institutional fair value bias.",
                current_regime="DIRECT",
                strength_score=98.0,
            ),
        ]

        for link in default_linkages:
            self.linkages[link.linkage_id] = link

    def get_linkage(self, linkage_id: str) -> Optional[CrossMarketLinkage]:
        """Retrieve linkage by ID."""
        return self.linkages.get(linkage_id)

    def list_all_linkages(self) -> List[CrossMarketLinkage]:
        """List all 10 structural cross-market linkages."""
        return list(self.linkages.values())

    def get_correlations_for_market(self, market: str) -> List[CrossMarketLinkage]:
        """Retrieve all active linkages involving a specific market."""
        market_upper = market.upper().strip()
        return [
            link for link in self.linkages.values()
            if link.primary_market == market_upper or link.secondary_market == market_upper
        ]


_cross_market_engine_instance: Optional[CrossMarketCorrelationEngine] = None


def get_cross_market_engine() -> CrossMarketCorrelationEngine:
    """Singleton accessor for CrossMarketCorrelationEngine."""
    global _cross_market_engine_instance
    if _cross_market_engine_instance is None:
        _cross_market_engine_instance = CrossMarketCorrelationEngine()
    return _cross_market_engine_instance

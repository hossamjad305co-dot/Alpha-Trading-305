"""Alpha Trading 305 - Market-Specific Regime Adapter.

Translates global macroeconomic and volatility regimes into contextual,
market-specific regime interpretations for all 12 independent engines.
"""

from typing import Dict
from core.regime.regime_selector import MarketRegime


class MarketRegimeAdapter:
    """Adapts global macro regimes into independent market perspectives."""

    @staticmethod
    def get_market_interpretation(global_regime: MarketRegime, market_id: str) -> Dict[str, str]:
        """Return the contextual interpretation of a global regime for a specific market."""
        market = market_id.upper().strip()

        interpretations = {
            MarketRegime.RISK_OFF: {
                "FOREX": "USD Safe-Haven Momentum & Carry Unwind",
                "CRYPTO": "High-Volatility Liquidation & Risk-Off Net Outflows",
                "EQUITIES": "Defensive Sector Rotation & Low-Beta Quality Accumulation",
                "ETF": "Broad Market Outflows & Flight to Treasury ETFs (TLT/SHV)",
                "COMMODITIES": "Real Yield Compression & Industrial Metals Drawdown",
                "INDICES": "Downside Breadth Breakdown & SKEW Tail Protection",
                "FUTURES": "Short Speculative CVD & Spreader Contango Compression",
                "OPTIONS": "Elevated Put Skew & Volatility Expansion (Long Vol)",
                "BONDS": "Flight to Sovereign Quality & Duration Bid (Curve Flattening)",
                "REITS": "Cap Rate Expansion Buffers & Defensive Triple-Net Weighting",
                "CARBON_MARKETS": "Industrial Compliance Cycle Slowdown",
                "INTEREST_RATES": "Central Bank Policy Easing Anticipation",
            },
            MarketRegime.TRENDING: {
                "FOREX": "Session Breakout Continuation & Rate Differential Momentum",
                "CRYPTO": "On-Chain Whale Accumulation & Perpetual Trend Following",
                "EQUITIES": "High-ROIC Quality Expansion & Earnings Momentum Breakout",
                "ETF": "Sector Leader Inflows & Factor Momentum",
                "COMMODITIES": "Prompt Backwardation & Structural Supply Deficit",
                "INDICES": "NYSE Advance/Decline Breadth Expansion & VIX Contango",
                "FUTURES": "Positive Basis Spread & Order Flow Continuation",
                "OPTIONS": "Directional Vertical Spreads & Defined-Risk Delta Capture",
                "BONDS": "Macro Trend Carry & Roll-Down Optimization",
                "REITS": "Accretive NOI Growth & NAV Discount Compression",
                "CARBON_MARKETS": "Clean Spark Spread Fuel Switching Arbitrage",
                "INTEREST_RATES": "SOFR Forward Rate Curve Shift Following Policy Guidance",
            },
            MarketRegime.HIGH_VOLATILITY: {
                "FOREX": "Wide ATR Pip Stops & Session Breakout Fades",
                "CRYPTO": "Perp Funding Rate Extremes & Cascade Mean Reversion",
                "EQUITIES": "Earnings Volatility Shocks & Selective Value Accumulation",
                "ETF": "High Volume Market-Making Creation/Redemption Arbitrage",
                "COMMODITIES": "Geopolitical Inventory Shocks & Wider Contango Spreads",
                "INDICES": "VIX Spike > 25 & Intraday Mean-Reversion Pivots",
                "FUTURES": "Elevated Intraday Margin & Order Book Imbalances",
                "OPTIONS": "High IV Rank Net Selling (Defined-Risk Iron Condors)",
                "BONDS": "Rate Volatility Spikes (MOVE Index Expansion)",
                "REITS": "Yield Spread Volatility & Debt Maturity Wall Hedging",
                "CARBON_MARKETS": "EEX Auction Volatility & Regulatory Policy Rumors",
                "INTEREST_RATES": "Money Market Dislocation & OIS Basis Widening",
            },
        }

        regime_map = interpretations.get(global_regime, interpretations[MarketRegime.TRENDING])
        market_interpretation = regime_map.get(market, "Standard Market Alignment")

        return {
            "market_id": market,
            "global_regime": global_regime.value,
            "market_interpretation": market_interpretation,
        }

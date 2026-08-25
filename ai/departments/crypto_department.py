"""Alpha Trading 305 - Crypto Agent Department.

Specialists:
1. Crypto Market Structure Agent (24/7 regime, BTC dominance, altcoin rotation)
2. Crypto Technical Agent (Orderbook clusters, VWAP, support/resistance, breakouts)
3. Crypto On-Chain Agent (Exchange inflows/outflows, whale wallets, miner reserves)
4. Crypto Liquidity Agent (Orderbook depth, slippage bounds, DEX/CEX spreads)
5. Crypto Funding Agent (Perpetual swap funding rates, annualized carry yield)
6. Crypto Derivatives Agent (Open interest, futures basis, liquidation heatmaps)
7. Crypto Sentiment Agent (Fear & Greed index, social media velocity, retail positioning)
8. Crypto News Agent (Regulatory developments, ETF inflows, protocol upgrades)
9. Crypto Volatility Agent (Realized vs Implied volatility, ATR expansion)
10. Crypto Correlation Agent (NASDAQ / Tech correlation, bond yield sensitivity)
11. Crypto Risk Agent (De-peg risk, exchange insolvency guard, position caps)
12. Crypto Strategy Agent (Consensus synthesis across 24/7 crypto dynamics)
13. Crypto Devil's Advocate (Adversarial challenge on leverage & liquidation traps)
"""

from ai.departments.base_department import AgentDepartment, SpecialistAgent


class CryptoAgentDepartment(AgentDepartment):
    """Crypto & Digital Assets Specialist Department."""

    def __init__(self):
        super().__init__(asset_class="CRYPTO", department_name="Crypto & Digital Assets Department")
        self._init_specialists()

    def _init_specialists(self) -> None:
        self.register_specialist(SpecialistAgent(
            agent_id="crypto-market-structure",
            name="Crypto Market Structure Specialist",
            role="MARKET_STRUCTURE",
            asset_class="CRYPTO",
            description="Analyzes 24/7 crypto market regime, BTC dominance, and altcoin capital rotation.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="crypto-technical",
            name="Crypto Technical Specialist",
            role="TECHNICAL",
            asset_class="CRYPTO",
            description="Evaluates price action, high-volume nodes, VWAP bands, and breakout patterns.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="crypto-on-chain",
            name="Crypto On-Chain Analytics Specialist",
            role="ON_CHAIN",
            asset_class="CRYPTO",
            description="Monitors exchange netflow balances, active addresses, and whale transaction velocity.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="crypto-liquidity",
            name="Crypto Liquidity & Slippage Specialist",
            role="LIQUIDITY",
            asset_class="CRYPTO",
            description="Measures CEX/DEX bid-ask depth and models execution slippage under volatility.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="crypto-funding",
            name="Crypto Perpetual Funding Specialist",
            role="FUNDING",
            asset_class="CRYPTO",
            description="Analyzes 8h perpetual funding rates to detect crowded long/short positioning.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="crypto-derivatives",
            name="Crypto Derivatives & Open Interest Specialist",
            role="DERIVATIVES",
            asset_class="CRYPTO",
            description="Tracks aggregated Open Interest (OI), options skew, and liquidation cascade clusters.",
            preferred_model_id="deepseek-reasoner",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="crypto-sentiment",
            name="Crypto Sentiment & Social Velocity Specialist",
            role="SENTIMENT",
            asset_class="CRYPTO",
            description="Monitors Crypto Fear & Greed index, social sentiment momentum, and retail hype.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="crypto-news",
            name="Crypto Regulatory & Macro News Specialist",
            role="NEWS",
            asset_class="CRYPTO",
            description="Tracks SEC/CFTC filings, spot ETF daily inflows, and institutional custody flows.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="crypto-volatility",
            name="Crypto Volatility & ATR Specialist",
            role="VOLATILITY",
            asset_class="CRYPTO",
            description="Calculates DVOL implied volatility index, historical volatility cones, and regime shifts.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="crypto-correlation",
            name="Crypto Macro Correlation Specialist",
            role="CORRELATION",
            asset_class="CRYPTO",
            description="Tracks BTC correlation to NASDAQ, DXY, and global liquidity expansion metrics.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="crypto-risk",
            name="Crypto Risk & Margin Safety Gatekeeper",
            role="RISK",
            asset_class="CRYPTO",
            description="Enforces strict 10% NAV allocation cap, zero unhedged exposure, and volatility stops.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="crypto-strategy",
            name="Crypto Strategy & Execution Synthesizer",
            role="STRATEGY",
            asset_class="CRYPTO",
            description="Integrates on-chain, funding, and technical signals into executable paper orders.",
            preferred_model_id="claude-3-7-sonnet-20250219",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="crypto-devils-advocate",
            name="Crypto Devil's Advocate (Liquidation Trap Hunter)",
            role="DEVILS_ADVOCATE",
            asset_class="CRYPTO",
            description="Identifies potential long squeeze / short squeeze traps and structural sell-offs.",
            preferred_model_id="deepseek-reasoner",
            tier_level="L3",
        ))

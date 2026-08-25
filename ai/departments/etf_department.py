"""Alpha Trading 305 - ETF Agent Department.

Specialists:
1. ETF Flow Agent (Creation/redemption units, institutional fund flows)
2. ETF Holdings Analysis Agent (Underlying constituent breakdown, overlap matrix)
3. ETF Sector Exposure Agent (GICS weighting, industry cluster risk)
4. ETF Macro Agent (Yield curve, inflation, global liquidity impacts)
5. ETF Technical Agent (NAV premium/discount, volume breakouts, trend momentum)
6. ETF Liquidity Agent (Secondary market bid-ask spread, underlying basket liquidity)
7. ETF Tracking Error Agent (Beta drift, expense drag, synthetic replication risk)
8. ETF Risk Agent (Concentration caps, multi-asset volatility gates)
9. ETF Strategy Agent (Multi-theme asset allocation & hedging thesis)
10. ETF Devil's Advocate (Liquidity mismatch stress testing, underlying illiquidity trap)
"""

from ai.departments.base_department import AgentDepartment, SpecialistAgent


class ETFAgentDepartment(AgentDepartment):
    """ETF & Thematic Basket Specialist Department."""

    def __init__(self):
        super().__init__(asset_class="ETF", department_name="ETF & Thematic Basket Department")
        self._init_specialists()

    def _init_specialists(self) -> None:
        self.register_specialist(SpecialistAgent(
            agent_id="etf-flow",
            name="ETF Flow & Creation/Redemption Specialist",
            role="ETF_FLOW",
            asset_class="ETF",
            description="Monitors institutional AUM net flows, creation/redemption activity, and Authorized Participant liquidity.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="etf-holdings",
            name="ETF Holdings & Constituent Specialist",
            role="HOLDINGS",
            asset_class="ETF",
            description="Deconstructs top 10 constituents, weightings, and cross-fund holding overlap matrices.",
            preferred_model_id="moonshot-v1-128k",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="etf-sector-exposure",
            name="ETF Sector & Factor Exposure Specialist",
            role="SECTOR_ROTATION",
            asset_class="ETF",
            description="Quantifies factor exposures (Momentum, Value, Low Volatility, Quality) and sector tilts.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="etf-macro",
            name="ETF Macro & Rates Specialist",
            role="MACRO",
            asset_class="ETF",
            description="Models fixed-income duration, interest rate shifts, and commodities cycle alignment.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="etf-technical",
            name="ETF Technical & NAV Spread Specialist",
            role="TECHNICAL",
            asset_class="ETF",
            description="Tracks market price vs Intraday Indicative Value (iNAV) premium/discount and momentum.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="etf-liquidity",
            name="ETF Liquidity & Basket Depth Specialist",
            role="LIQUIDITY",
            asset_class="ETF",
            description="Measures implied liquidity based on constituent trading volume and secondary market bid-ask spread.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="etf-tracking-error",
            name="ETF Tracking Error & Rebalancing Specialist",
            role="TRACKING_ERROR",
            asset_class="ETF",
            description="Audits historical tracking difference, index rebalancing turnover, and expense drag.",
            preferred_model_id="deepseek-chat",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="etf-risk",
            name="ETF Risk & Concentration Gatekeeper",
            role="RISK",
            asset_class="ETF",
            description="Verifies max 10% NAV allocation cap ($40.00) and sector risk parity compliance.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="etf-strategy",
            name="ETF Asset Allocation Strategist",
            role="STRATEGY",
            asset_class="ETF",
            description="Synthesizes thematic trends into broad-market tactical asset allocation recommendations.",
            preferred_model_id="claude-3-7-sonnet-20250219",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="etf-devils-advocate",
            name="ETF Devil's Advocate (Liquidity Mismatch Hunter)",
            role="DEVILS_ADVOCATE",
            asset_class="ETF",
            description="Stress tests bond and niche thematic ETFs for underlying liquidity freezes during market turmoil.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L3",
        ))

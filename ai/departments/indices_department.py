"""Alpha Trading 305 - Indices Agent Department.

Specialists:
1. Indices Macro Agent (Global GDP, central bank liquidity injections, fiscal policy)
2. Indices Technical Agent (Index price action, Fibonacci levels, market structure, pivot points)
3. Indices Breadth Agent (Advance/Decline ratio, % stocks above 50/200 DMA, McClellan Oscillator)
4. Indices Volatility Agent (VIX term structure, VVIX, SKEW tail risk index, VIX futures curve)
5. Indices Rates Agent (Yield curve slope, Fed funds futures probabilities, term premium)
6. Indices Earnings Agent (S&P 500 blended EPS, aggregate revenue growth, operating leverage)
7. Indices Sector Rotation Agent (Growth vs Value, Tech vs Utilities, Cyclical vs Defensive)
8. Indices Sentiment Agent (AAII Bull/Bear spread, NAAIM Exposure Index, Equity Put/Call ratio)
9. Indices Risk Agent (Global index circuit breakers, maximum drawdown buffers, correlation risk)
10. Indices Strategy Agent (Intraday momentum, VWAP reversion, multi-index relative value)
11. Indices Devil's Advocate (Liquidity shock modeling, sudden volatility spike / flash crash risks)
"""

from ai.departments.base_department import AgentDepartment, SpecialistAgent


class IndicesAgentDepartment(AgentDepartment):
    """Global Equity Indices (S&P 500, Nasdaq, DAX, FTSE, Nikkei) Specialist Department."""

    def __init__(self):
        super().__init__(asset_class="INDICES", department_name="Global Equity Indices Department")
        self._init_specialists()

    def _init_specialists(self) -> None:
        self.register_specialist(SpecialistAgent(
            agent_id="idx-macro",
            name="Indices Global Macro Specialist",
            role="MACRO",
            asset_class="INDICES",
            description="Analyzes Federal Reserve liquidity, global central bank balance sheets, and GDP growth.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="idx-technical",
            name="Indices Technical Specialist",
            role="TECHNICAL",
            asset_class="INDICES",
            description="Evaluates intraday ES/NQ futures price action, key pivot points, and VWAP value areas.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="idx-breadth",
            name="Indices Market Breadth Specialist",
            role="BREADTH",
            asset_class="INDICES",
            description="Monitors NYSE/Nasdaq Advance-Decline volume, McClellan Oscillator, and % stocks above 50 SMA.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="idx-volatility",
            name="Indices Volatility (VIX/VVIX) Specialist",
            role="VOLATILITY",
            asset_class="INDICES",
            description="Analyzes CBOE VIX term structure (contango vs backwardation), VVIX, and SKEW tail risk.",
            preferred_model_id="deepseek-reasoner",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="idx-rates",
            name="Indices Rates & Yield Curve Specialist",
            role="RATES",
            asset_class="INDICES",
            description="Models 2Y/10Y yield curve inversion/steepening and FOMC target rate probabilities.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="idx-earnings",
            name="Indices Earnings & Valuation Specialist",
            role="EARNINGS",
            asset_class="INDICES",
            description="Aggregates consensus S&P 500 EPS projections and equity risk premium (ERP).",
            preferred_model_id="moonshot-v1-128k",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="idx-sector-rotation",
            name="Indices Sector Leadership Specialist",
            role="SECTOR_ROTATION",
            asset_class="INDICES",
            description="Monitors Mega-cap Tech weighting vs equal-weight S&P 500 (RSP) performance divergence.",
            preferred_model_id="gemini-1.5-pro",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="idx-sentiment",
            name="Indices Sentiment & Positioning Specialist",
            role="SENTIMENT",
            asset_class="INDICES",
            description="Tracks institutional CTA trend positioning, NAAIM active manager exposure, and AAII sentiment.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="idx-risk",
            name="Indices Risk & Circuit Breaker Gatekeeper",
            role="RISK",
            asset_class="INDICES",
            description="Enforces 10% NAV allocation cap ($40.00) and halts trading if index enters limit-down status.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="idx-strategy",
            name="Indices Strategy Synthesizer",
            role="STRATEGY",
            asset_class="INDICES",
            description="Executes index breakout, mean-reversion, and cross-market relative value index pairs.",
            preferred_model_id="claude-3-7-sonnet-20250219",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="idx-devils-advocate",
            name="Indices Devil's Advocate (Liquidity Trap Hunter)",
            role="DEVILS_ADVOCATE",
            asset_class="INDICES",
            description="Stresses index trade setups for sudden liquidity pullbacks, Gamma flips, and 0DTE option crashes.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L3",
        ))

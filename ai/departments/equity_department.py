"""Alpha Trading 305 - Equity Agent Department.

Specialists:
1. Equity Fundamental Agent (Revenue growth, margins, balance sheet health, FCF)
2. Equity Technical Agent (Breakouts, trend strength, moving average alignment)
3. Equity Earnings Agent (EPS surprise, guidance revisions, whisper numbers)
4. Equity Valuation Agent (DCF, P/E, EV/EBITDA, relative peer multiples)
5. Equity Sector Rotation Agent (Business cycle phase, defensive vs cyclical flow)
6. Equity Institutional Flow Agent (13F filings, dark pool volume, block trades)
7. Equity News Agent (Analyst upgrades/downgrades, FDA/SEC filings, corporate actions)
8. Equity Macro Impact Agent (Treasury yields, dollar sensitivity, economic indicators)
9. Equity Volatility Agent (Option implied volatility, earnings IV crush)
10. Equity Risk Agent (Position sizing, single-stock concentration cap, beta exposure)
11. Equity Portfolio Correlation Agent (Factor exposure, momentum/value/growth correlation)
12. Equity Strategy Agent (Synthesis of fundamental & technical conviction)
13. Equity Devil's Advocate (Bear case construction, thesis invalidation, accounting red flags)
"""

from ai.departments.base_department import AgentDepartment, SpecialistAgent


class EquityAgentDepartment(AgentDepartment):
    """Equities & Single Stocks Specialist Department."""

    def __init__(self):
        super().__init__(asset_class="EQUITIES", department_name="Equities & Single Stocks Department")
        self._init_specialists()

    def _init_specialists(self) -> None:
        self.register_specialist(SpecialistAgent(
            agent_id="equity-fundamental",
            name="Equity Fundamental Specialist",
            role="FUNDAMENTAL",
            asset_class="EQUITIES",
            description="Analyzes quarterly income statements, EBITDA margins, Free Cash Flow, and ROIC.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="equity-technical",
            name="Equity Technical Specialist",
            role="TECHNICAL",
            asset_class="EQUITIES",
            description="Evaluates daily/weekly chart breakouts, moving averages (20/50/200 SMA), and volume expansion.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="equity-earnings",
            name="Equity Earnings & Guidance Specialist",
            role="EARNINGS",
            asset_class="EQUITIES",
            description="Models earnings surprises, forward EPS guidance revisions, and revenue beat probability.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="equity-valuation",
            name="Equity Valuation & Multiples Specialist",
            role="VALUATION",
            asset_class="EQUITIES",
            description="Performs DCF intrinsic value estimation and comparative peer multiple benchmarking.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="equity-sector-rotation",
            name="Equity Sector Rotation Specialist",
            role="SECTOR_ROTATION",
            asset_class="EQUITIES",
            description="Tracks 11 S&P 500 GICS sectors relative momentum and macroeconomic cycle positioning.",
            preferred_model_id="gemini-1.5-pro",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="equity-institutional-flow",
            name="Equity Institutional & Dark Pool Specialist",
            role="INSTITUTIONAL_FLOW",
            asset_class="EQUITIES",
            description="Detects institutional accumulation, block trade volume, and dark pool print concentration.",
            preferred_model_id="deepseek-chat",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="equity-news",
            name="Equity News & Corporate Actions Specialist",
            role="NEWS",
            asset_class="EQUITIES",
            description="Scans SEC 8-K/10-Q filings, rating agency revisions, and breaking press releases.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="equity-macro-impact",
            name="Equity Macro & Rates Sensitivity Specialist",
            role="MACRO",
            asset_class="EQUITIES",
            description="Analyzes discount rate sensitivity (10Y yield) and foreign revenue FX exposure.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="equity-volatility",
            name="Equity Volatility & Options Skew Specialist",
            role="VOLATILITY",
            asset_class="EQUITIES",
            description="Calculates implied volatility rank (IV Rank), put/call ratio, and post-earnings crush.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="equity-risk",
            name="Equity Risk & Sizing Gatekeeper",
            role="RISK",
            asset_class="EQUITIES",
            description="Enforces maximum 10% NAV capital cap ($40.00) and beta-adjusted stop limits.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="equity-correlation",
            name="Equity Portfolio Correlation Specialist",
            role="CORRELATION",
            asset_class="EQUITIES",
            description="Prevents excessive single-sector or factor concentration against broader portfolio.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="equity-strategy",
            name="Equity Strategy Synthesizer",
            role="STRATEGY",
            asset_class="EQUITIES",
            description="Combines fundamental valuation with technical momentum into high-expectancy setups.",
            preferred_model_id="claude-3-7-sonnet-20250219",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="equity-devils-advocate",
            name="Equity Devil's Advocate (Short Thesis Hunter)",
            role="DEVILS_ADVOCATE",
            asset_class="EQUITIES",
            description="Constructs rigorous bear case: competitor threats, margin compression, and multiple de-rating.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L3",
        ))

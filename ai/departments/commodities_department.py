"""Alpha Trading 305 - Commodities Agent Department.

Specialists:
1. Commodity Supply/Demand Agent (Physical production, mining output, refinery utilization)
2. Commodity Inventory Agent (EIA petroleum, API crude, LME metals, COMEX gold warehouses)
3. Commodity Macro Agent (Global industrial production, purchasing managers indices, inflation)
4. Commodity Dollar Correlation Agent (DXY inverse pricing, US 10Y TIPS real yields)
5. Commodity Geopolitical Agent (OPEC+ quotas, Strait of Hormuz/Suez chokepoints, export bans)
6. Commodity Technical Agent (Futures term structure, contango/backwardation, roll yield)
7. Commodity Seasonality Agent (Weather anomalies, planting/harvest cycles, winter heating demand)
8. Commodity Volatility Agent (CBOE Crude Oil Volatility OVX, Gold Volatility GVZ)
9. Commodity Risk Agent (Futures exchange margins, daily price limits, position limits)
10. Commodity Strategy Agent (Calendar spreads, crack spreads, spark spreads, Gold/Silver ratio)
11. Commodity Devil's Advocate (Demand destruction analysis, rapid supply substitution risks)
"""

from ai.departments.base_department import AgentDepartment, SpecialistAgent


class CommoditiesAgentDepartment(AgentDepartment):
    """Commodities (Energy, Metals, Agriculture) Specialist Department."""

    def __init__(self):
        super().__init__(asset_class="COMMODITIES", department_name="Commodities & Real Assets Department")
        self._init_specialists()

    def _init_specialists(self) -> None:
        self.register_specialist(SpecialistAgent(
            agent_id="comm-supply-demand",
            name="Commodity Supply/Demand Specialist",
            role="SUPPLY_DEMAND",
            asset_class="COMMODITIES",
            description="Models global crude supply, mine output, agricultural acreage, and refinery utilization.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="comm-inventory",
            name="Commodity Inventory & Stockpile Specialist",
            role="INVENTORY",
            asset_class="COMMODITIES",
            description="Tracks EIA petroleum reports, API crude stocks, LME metals inventories, and COMEX vault data.",
            preferred_model_id="moonshot-v1-128k",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="comm-macro",
            name="Commodity Global Macro Specialist",
            role="MACRO",
            asset_class="COMMODITIES",
            description="Analyzes global manufacturing PMIs, China infrastructure demand, and headline CPI inflation.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="comm-dollar-corr",
            name="Commodity Dollar & Real Yield Specialist",
            role="CORRELATION",
            asset_class="COMMODITIES",
            description="Monitors US Dollar Index (DXY) inverse correlation and 10Y TIPS real interest rate pressure on Gold/Silver.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="comm-geopolitical",
            name="Commodity Geopolitical & Sanctions Specialist",
            role="GEOPOLITICAL",
            asset_class="COMMODITIES",
            description="Assesses OPEC+ ministerial compliance, Middle East maritime transit, and critical minerals export bans.",
            preferred_model_id="gemini-1.5-pro",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="comm-technical",
            name="Commodity Futures Term Structure Specialist",
            role="TECHNICAL",
            asset_class="COMMODITIES",
            description="Analyzes front-month futures momentum, prompt-month contango/backwardation, and roll yields.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="comm-seasonality",
            name="Commodity Seasonality & Weather Specialist",
            role="SEASONALITY",
            asset_class="COMMODITIES",
            description="Evaluates NOAA weather forecasts, hurricane season, and seasonal natural gas injection cycles.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="comm-volatility",
            name="Commodity Volatility (OVX/GVZ) Specialist",
            role="VOLATILITY",
            asset_class="COMMODITIES",
            description="Measures CBOE Crude Oil Volatility (OVX) and Gold Volatility (GVZ) skew.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="comm-risk",
            name="Commodity Risk & Margin Gatekeeper",
            role="RISK",
            asset_class="COMMODITIES",
            description="Enforces 10% NAV allocation cap ($40.00) and exchange limit up/down circuit breaker protection.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="comm-strategy",
            name="Commodity Multi-Asset Strategy Synthesizer",
            role="STRATEGY",
            asset_class="COMMODITIES",
            description="Executes cross-commodity relative value trades (Gold/Silver ratio, 3-2-1 Crack Spread).",
            preferred_model_id="claude-3-7-sonnet-20250219",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="comm-devils-advocate",
            name="Commodity Devil's Advocate (Demand Destruction Hunter)",
            role="DEVILS_ADVOCATE",
            asset_class="COMMODITIES",
            description="Simulates demand destruction thresholds where high commodity prices trigger rapid economic substitution.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L3",
        ))

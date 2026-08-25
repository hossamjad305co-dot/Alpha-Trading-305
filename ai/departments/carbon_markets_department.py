"""Alpha Trading 305 - Carbon Markets & Environmental Commodities Department.

Specialists (14 Domain Experts):
1. Carbon Allowance Specialist (EU ETS Allowances [EUA], UK ETS, California WCI compliance)
2. Regulatory Specialist (EU Fit for 55, Carbon Border Adjustment Mechanism [CBAM] rules)
3. Emissions Policy Specialist (Linear Reduction Factor [LRF], free allocation phase-out)
4. Carbon Supply/Demand Specialist (Verified emissions vs scheduled primary auction volume)
5. EUA Contract Specialist (EUA prompt vs December benchmark futures term structure)
6. Energy Correlation Specialist (Coal-to-gas fuel switching economics, Clean Spark Spread)
7. Industrial Demand Specialist (Power generation, steel, cement, and chemical compliance)
8. Weather & Wind Specialist (Winter heating degree days, wind/solar renewable output variations)
9. Carbon Macro Specialist (European industrial activity, power demand, and GDP growth)
10. Carbon Technical Specialist (EUA futures trend momentum, VWAP support, volume nodes)
11. Carbon Volatility Specialist (EUA options implied volatility and historical distribution)
12. Carbon Risk Specialist (Policy intervention risk, 10% NAV capital allocation cap)
13. Carbon Strategy Specialist (Fuel-switching relative value, compliance cycle seasonal setups)
14. Carbon Devil's Advocate (Industrial demand destruction, sudden policy quota surge hunter)
"""

from typing import Any, Dict, List, Optional
from ai.departments.base_department import BaseMarketDepartment, SpecialistAgent


class CarbonMarketsDepartment(BaseMarketDepartment):
    """Independent Carbon Markets & Environmental Commodities Department."""

    def __init__(self):
        super().__init__(asset_class="CARBON_MARKETS", department_name="Carbon Markets & Environmental Commodities Department")
        self._init_specialists()

    def _init_specialists(self) -> None:
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-allowance",
            name="Carbon Allowance & ETS Specialist",
            role="CARBON_ALLOWANCE",
            asset_class="CARBON_MARKETS",
            description="Tracks primary government auction clearing prices for EU ETS Allowances (EUA) and UK ETS.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-regulatory",
            name="Carbon Regulatory & CBAM Specialist",
            role="REGULATORY",
            asset_class="CARBON_MARKETS",
            description="Analyzes EU legislative directives, Carbon Border Adjustment Mechanism (CBAM), and ETS reforms.",
            preferred_model_id="gemini-1.5-pro",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-emissions-policy",
            name="Emissions Cap & Allocation Specialist",
            role="EMISSIONS_POLICY",
            asset_class="CARBON_MARKETS",
            description="Models tightening emissions caps, annual Linear Reduction Factors (LRF), and Market Stability Reserve (MSR) withdrawals.",
            preferred_model_id="moonshot-v1-128k",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-supply-demand",
            name="Carbon Supply/Demand Balance Specialist",
            role="SUPPLY_DEMAND",
            asset_class="CARBON_MARKETS",
            description="Estimates annual verified compliance emissions deficit against auction supply schedule.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-eua-contract",
            name="EUA Futures Term Structure Specialist",
            role="EUA_CONTRACT",
            asset_class="CARBON_MARKETS",
            description="Monitors December benchmark EUA futures curve contango/backwardation and cost-of-carry.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-energy-corr",
            name="Clean Spark/Dark Spread Specialist",
            role="ENERGY_CORRELATION",
            asset_class="CARBON_MARKETS",
            description="Calculates coal-to-gas fuel switching price thresholds in European power generation.",
            preferred_model_id="deepseek-chat",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-industrial",
            name="Industrial Compliance Demand Specialist",
            role="INDUSTRIAL_DEMAND",
            asset_class="CARBON_MARKETS",
            description="Tracks allowance procurement behavior of heavy manufacturing (steel, chemicals, cement).",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-weather",
            name="Weather & Renewable Dispatch Specialist",
            role="WEATHER",
            asset_class="CARBON_MARKETS",
            description="Evaluates seasonal temperatures, wind speed forecasts, and hydro power availability.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-macro",
            name="European Industrial Macro Specialist",
            role="MACRO",
            asset_class="CARBON_MARKETS",
            description="Monitors Eurozone industrial production indices, electricity consumption, and gas storage levels.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-technical",
            name="Carbon Technical & Chart Specialist",
            role="TECHNICAL",
            asset_class="CARBON_MARKETS",
            description="Evaluates price breakouts, moving average support, and high-volume auction price nodes.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-volatility",
            name="Carbon Volatility & Options Specialist",
            role="VOLATILITY",
            asset_class="CARBON_MARKETS",
            description="Calculates implied volatility on EUA options and models asymmetric tail moves.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-risk",
            name="Carbon Risk & Policy Gatekeeper",
            role="RISK",
            asset_class="CARBON_MARKETS",
            description="Enforces strict 10% NAV capital allocation ($40.00 cap) and policy volatility buffers.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-strategy",
            name="Carbon Multi-Asset Strategist",
            role="STRATEGY",
            asset_class="CARBON_MARKETS",
            description="Synthesizes energy spreads and compliance cycles into directional and relative value trade proposals.",
            preferred_model_id="claude-3-7-sonnet-20250219",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="carbon-devils-advocate",
            name="Carbon Devil's Advocate (Policy Intervention Hunter)",
            role="DEVILS_ADVOCATE",
            asset_class="CARBON_MARKETS",
            description="Stresses carbon long positions against sudden emergency allowance releases and industrial shutdowns.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L3",
        ))

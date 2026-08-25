"""Alpha Trading 305 - Forex Agent Department.

Specialists:
1. FX Macro Agent (Interest rates, central banks, inflation, monetary policy)
2. FX Technical Agent (Price action, market structure, support/resistance, momentum)
3. FX Session Agent (London, New York, Tokyo, session overlap liquidity)
4. FX Liquidity Agent (Spreads, depth, execution quality, volatility)
5. FX News Agent (Economic calendar, non-farm payrolls, central bank statements)
6. FX Carry Agent (Interest rate differentials, carry cost/yield opportunities)
7. FX Correlation Agent (USD DXY relationships, bonds, commodities, risk-on/off)
8. FX Risk Agent (Leverage, pip risk, position sizing, stop distance)
9. FX Strategy Agent (Combines specialist outputs into unified directional thesis)
10. FX Devil's Advocate (Adversarially attempts to invalidate trade thesis)
"""

from typing import Any, Dict
from ai.departments.base_department import AgentDepartment, SpecialistAgent


class ForexAgentDepartment(AgentDepartment):
    """Forex Asset Class Specialist Department."""

    def __init__(self):
        super().__init__(asset_class="FOREX", department_name="Forex Investment Intelligence Department")
        self._init_specialists()

    def _init_specialists(self) -> None:
        self.register_specialist(SpecialistAgent(
            agent_id="fx-macro",
            name="FX Macro Specialist",
            role="MACRO",
            asset_class="FOREX",
            description="Analyzes central bank rate differentials, CPI inflation trends, and macro monetary policy.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fx-technical",
            name="FX Technical Specialist",
            role="TECHNICAL",
            asset_class="FOREX",
            description="Analyzes multi-timeframe price action, support/resistance, ATR volatility, and trend momentum.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fx-session",
            name="FX Session & Timing Specialist",
            role="SESSION",
            asset_class="FOREX",
            description="Monitors Tokyo/London/NY session overlaps, volatility timing, and liquidity concentration.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fx-liquidity",
            name="FX Liquidity & Spread Specialist",
            role="LIQUIDITY",
            asset_class="FOREX",
            description="Evaluates bid-ask spread expansion, slippage friction, and market depth across ECN brokers.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fx-news",
            name="FX News & Economic Calendar Specialist",
            role="NEWS",
            asset_class="FOREX",
            description="Filters scheduled Tier-1 economic releases (NFP, CPI, FOMC, ECB) and breaking geopolitical headlines.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fx-carry",
            name="FX Carry & Swap Specialist",
            role="CARRY",
            asset_class="FOREX",
            description="Calculates overnight rollover interest differentials and positive carry alignment.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fx-correlation",
            name="FX Cross-Asset Correlation Specialist",
            role="CORRELATION",
            asset_class="FOREX",
            description="Monitors US Dollar Index (DXY), 10Y Treasury yields, and Gold/Oil correlation matrix.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fx-risk",
            name="FX Risk & Leverage Gatekeeper",
            role="RISK",
            asset_class="FOREX",
            description="Enforces 10% NAV maximum position sizing, pip value normalization, and stop loss verification.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fx-strategy",
            name="FX Master Strategy Synthesizer",
            role="STRATEGY",
            asset_class="FOREX",
            description="Synthesizes all FX specialist votes into coherent directional trade hypothesis.",
            preferred_model_id="claude-3-7-sonnet-20250219",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fx-devils-advocate",
            name="FX Devil's Advocate (Adversarial Critique)",
            role="DEVILS_ADVOCATE",
            asset_class="FOREX",
            description="Rigorously stress-tests trade hypothesis to uncover hidden reversal risks and slippage traps.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L3",
        ))

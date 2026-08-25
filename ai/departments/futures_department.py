"""Alpha Trading 305 - Futures Market Department.

Specialists (14 Domain Experts):
1. Futures Curve Specialist (Term structure, contango/backwardation, forward curves)
2. Futures Basis Specialist (Spot vs Futures price convergence, cash-and-carry basis)
3. Futures Open Interest Specialist (Aggregate OI expansion/contraction, money flow)
4. Futures Volume Profile Specialist (Point of Control [POC], Value Area High/Low [VAH/VAL])
5. Futures Order Flow Specialist (Aggressive market orders vs passive resting limit depth)
6. Futures Commitment of Traders (COT) Specialist (Commercial hedgers vs Non-commercial funds)
7. Futures Contract Rollover Specialist (Front-to-back month liquidity migration & calendar rolls)
8. Futures Margin & Leverage Specialist (Initial/Maintenance margin requirements, leverage bounds)
9. Futures Volatility Specialist (Historical vs implied volatility cones, settlement ranges)
10. Futures Macro Specialist (Global macro regime, physical deliverable dynamics)
11. Futures Liquidity Specialist (Book depth, slippage bounds under fast market conditions)
12. Futures Risk Specialist (Exchange circuit breakers, limit up/down halts, margin stops)
13. Futures Strategy Specialist (Calendar spreads, inter-commodity pairs, momentum breakouts)
14. Futures Devil's Advocate (Liquidity void stress testing, rollover roll yield traps)
"""

from typing import Any, Dict, List, Optional
from ai.departments.base_department import BaseMarketDepartment, SpecialistAgent


class FuturesDepartment(BaseMarketDepartment):
    """Independent Futures Market Department."""

    def __init__(self):
        super().__init__(asset_class="FUTURES", department_name="Futures & Derivatives Market Department")
        self._init_specialists()

    def _init_specialists(self) -> None:
        self.register_specialist(SpecialistAgent(
            agent_id="fut-curve",
            name="Futures Curve Specialist",
            role="CURVE",
            asset_class="FUTURES",
            description="Models term structure shape, prompt-month contango/backwardation, and implied storage costs.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fut-basis",
            name="Futures Basis & Arbitrage Specialist",
            role="BASIS",
            asset_class="FUTURES",
            description="Calculates spot vs futures basis mispricings and institutional cash-and-carry arbitrage windows.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fut-open-interest",
            name="Futures Open Interest Specialist",
            role="OPEN_INTEREST",
            asset_class="FUTURES",
            description="Monitors changes in total open interest relative to price velocity to detect new capital deployment.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fut-volume-profile",
            name="Futures Volume Profile Specialist",
            role="VOLUME_PROFILE",
            asset_class="FUTURES",
            description="Computes volume point of control (POC) and value area boundaries to identify structural support.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fut-order-flow",
            name="Futures Order Flow & Delta Specialist",
            role="ORDER_FLOW",
            asset_class="FUTURES",
            description="Analyzes Cumulative Volume Delta (CVD) and aggressive market buying/selling at key liquidity levels.",
            preferred_model_id="deepseek-chat",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fut-cot",
            name="Commitment of Traders (COT) Specialist",
            role="COT",
            asset_class="FUTURES",
            description="Decodes weekly CFTC COT positioning: commercial hedger accumulation vs speculative trend funds.",
            preferred_model_id="moonshot-v1-128k",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fut-rollover",
            name="Futures Contract Rollover Specialist",
            role="ROLLOVER",
            asset_class="FUTURES",
            description="Monitors contract expiry dates, first notice days, and liquidity transitions across expirations.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fut-margin-leverage",
            name="Futures Margin & Leverage Specialist",
            role="MARGIN",
            asset_class="FUTURES",
            description="Verifies exchange initial and maintenance margin requirements to eliminate liquidation risk.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fut-volatility",
            name="Futures Volatility Specialist",
            role="VOLATILITY",
            asset_class="FUTURES",
            description="Estimates annualized realized volatility and daily expected settlement ranges.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fut-macro",
            name="Futures Macro & Fundamental Specialist",
            role="MACRO",
            asset_class="FUTURES",
            description="Assesses physical deliverable macro trends and currency/interest rate influences on contract pricing.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fut-liquidity",
            name="Futures Liquidity & Slippage Specialist",
            role="LIQUIDITY",
            asset_class="FUTURES",
            description="Monitors top-of-book depth and tick size slippage to guarantee clean execution bounds.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fut-risk",
            name="Futures Risk & Circuit Breaker Gatekeeper",
            role="RISK",
            asset_class="FUTURES",
            description="Enforces 10% NAV capital cap ($40.00) and exchange limit up/down halt safeguards.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fut-strategy",
            name="Futures Multi-Contract Strategist",
            role="STRATEGY",
            asset_class="FUTURES",
            description="Synthesizes basis, volume profile, and COT positioning into directional and spread trade proposals.",
            preferred_model_id="claude-3-7-sonnet-20250219",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fut-devils-advocate",
            name="Futures Devil's Advocate (Rollover Trap Hunter)",
            role="DEVILS_ADVOCATE",
            asset_class="FUTURES",
            description="Stresses futures trade setups against sudden liquidity voids, squeeze traps, and negative roll yield.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L3",
        ))

"""Alpha Trading 305 - Interest Rate Products Market Department.

Specialists (15 Domain Experts):
1. Central Bank Specialist (Monetary policy frameworks: Fed, ECB, Bank of England, Bank of Japan)
2. Rate Decision Specialist (Market-implied probabilities of rate hikes, pauses, and cuts)
3. Yield Curve Specialist (Money market curve, 1M to 2Y front-end yield term structure)
4. OIS & Swap Specialist (Overnight Index Swaps [OIS], SOFR/ESTR swap spreads)
5. SOFR & Repo Specialist (Secured Overnight Financing Rate volume, Treasury General Account [TGA])
6. Futures Rate Specialist (Fed Funds 30-day futures, 3-Month SOFR futures curve)
7. Inflation Expectations Specialist (University of Michigan consumer sentiment, 5Y5Y forward inflation)
8. Real Yield Specialist (Short-term real interest rates vs neutral rate R* estimation)
9. Duration Specialist (Front-end duration, basis point value of interest rate instruments)
10. Macro Specialist (High-frequency economic indicators: Non-Farm Payrolls, Core PCE, Retail Sales)
11. Economic Calendar Specialist (Event timing, release surprise indexes, blackout periods)
12. Rate Volatility Specialist (MOVE Index, Swaption implied volatility skew)
13. Rate Risk Specialist (Basis point shock exposure, 10% NAV capital allocation cap)
14. Rate Strategy Specialist (SOFR butterflies, curve steepeners, policy meeting date options)
15. Rate Devil's Advocate (Interbank liquidity seizure, sudden emergency rate hike hunter)
"""

from typing import Any, Dict, List, Optional
from ai.departments.base_department import BaseMarketDepartment, SpecialistAgent


class InterestRatesDepartment(BaseMarketDepartment):
    """Independent Interest Rate Products Market Department."""

    def __init__(self):
        super().__init__(asset_class="INTEREST_RATES", department_name="Interest Rate Products Market Department")
        self._init_specialists()

    def _init_specialists(self) -> None:
        self.register_specialist(SpecialistAgent(
            agent_id="ir-central-bank",
            name="Central Bank Policy Specialist",
            role="CENTRAL_BANK",
            asset_class="INTEREST_RATES",
            description="Analyzes Federal Reserve, ECB, and BOE policy statements, press conferences, and dot plots.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-rate-decision",
            name="Rate Decision Probability Specialist",
            role="RATE_DECISION",
            asset_class="INTEREST_RATES",
            description="Derives exact market-implied probabilities for upcoming FOMC and ECB rate decisions.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-yield-curve",
            name="Money Market Term Structure Specialist",
            role="YIELD_CURVE",
            asset_class="INTEREST_RATES",
            description="Models 1M to 2Y short-end yield curves to identify policy mispricings.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-ois-swap",
            name="OIS & Swap Spread Specialist",
            role="OIS_SWAP",
            asset_class="INTEREST_RATES",
            description="Tracks Overnight Index Swap (OIS) pricing and cross-currency basis swaps.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-sofr-repo",
            name="SOFR & Tri-Party Repo Specialist",
            role="SOFR_REPO",
            asset_class="INTEREST_RATES",
            description="Monitors daily SOFR fixing, repo volume spikes, and Fed Reverse Repo (RRP) balances.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-futures-rate",
            name="Fed Funds & SOFR Futures Specialist",
            role="FUTURES_RATE",
            asset_class="INTEREST_RATES",
            description="Analyzes contract pricing across consecutive 3-Month SOFR futures quarterly contracts.",
            preferred_model_id="deepseek-chat",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-inflation-exp",
            name="Inflation Expectations Specialist",
            role="INFLATION_EXPECTATIONS",
            asset_class="INTEREST_RATES",
            description="Decodes consumer and market-based forward inflation expectations.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-real-yield",
            name="Neutral Rate (R*) & Real Yield Specialist",
            role="REAL_YIELD",
            asset_class="INTEREST_RATES",
            description="Estimates equilibrium neutral interest rate R* and real restrictive policy stance.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-duration",
            name="Front-End Duration Specialist",
            role="DURATION",
            asset_class="INTEREST_RATES",
            description="Calculates interest rate tick sensitivity and basis point price risk.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-macro",
            name="High-Frequency Macro Data Specialist",
            role="MACRO",
            asset_class="INTEREST_RATES",
            description="Models real-time economic momentum: NFP, ISM Manufacturing/Services, and Core CPI.",
            preferred_model_id="moonshot-v1-128k",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-economic-calendar",
            name="Economic Release & Blackout Specialist",
            role="ECONOMIC_CALENDAR",
            asset_class="INTEREST_RATES",
            description="Tracks data release timing, consensus estimates, and central bank quiet periods.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-volatility",
            name="Rate Volatility (MOVE Index) Specialist",
            role="VOLATILITY",
            asset_class="INTEREST_RATES",
            description="Monitors ICE BofA MOVE Index and swaption implied volatility skew.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-risk",
            name="Interest Rate Risk & Limit Gatekeeper",
            role="RISK",
            asset_class="INTEREST_RATES",
            description="Enforces 10% NAV capital cap ($40.00) and limits maximum rate shock exposure.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-strategy",
            name="Rates Relative Value Strategist",
            role="STRATEGY",
            asset_class="INTEREST_RATES",
            description="Designs SOFR calendar spreads, rate hike/cut asymmetry proposals, and pack/bundle trades.",
            preferred_model_id="claude-3-7-sonnet-20250219",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="ir-devils-advocate",
            name="Rates Devil's Advocate (Liquidity Seizure Hunter)",
            role="DEVILS_ADVOCATE",
            asset_class="INTEREST_RATES",
            description="Simulates unexpected emergency interbank liquidity squeezes and hawkish central bank surprises.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L3",
        ))

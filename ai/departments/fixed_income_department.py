"""Alpha Trading 305 - Bonds & Fixed Income Market Department.

Specialists (14 Domain Experts):
1. Yield Curve Specialist (2Y/10Y, 3M/10Y slope, inversion/steepening dynamics)
2. Duration Specialist (Macaulay and Modified duration, DV01 price sensitivity)
3. Convexity Specialist (Second-order price curvature under large rate shocks)
4. Credit Spread Specialist (Option-Adjusted Spread OAS, Investment Grade vs High Yield)
5. Treasury Specialist (US 2Y, 5Y, 10Y, 30Y Treasury auctions and primary dealer bids)
6. Corporate Bond Specialist (Default probability models, debt-to-EBITDA coverage)
7. Inflation Specialist (Treasury Inflation-Protected Securities TIPS, breakeven rates)
8. Central Bank Specialist (Monetary policy path, quantitative tightening/easing)
9. Real Yield Specialist (10Y real interest rates and capital cost benchmarks)
10. Fixed Income Macro Specialist (Global sovereign debt dynamics, fiscal deficits)
11. Fixed Income Liquidity Specialist (On-the-run vs off-the-run liquidity spreads)
12. Fixed Income Risk Specialist (Interest rate shock limits, 10% NAV capital cap)
13. Fixed Income Strategy Specialist (Curve steepener/flattener trades, barbell/bullet portfolios)
14. Fixed Income Devil's Advocate (Sovereign rating downgrade, liquidity freeze stress tester)
"""

from typing import Any, Dict, List, Optional
from ai.departments.base_department import BaseMarketDepartment, SpecialistAgent


class FixedIncomeDepartment(BaseMarketDepartment):
    """Independent Bonds & Fixed Income Market Department."""

    def __init__(self):
        super().__init__(asset_class="BONDS", department_name="Bonds & Fixed Income Market Department")
        self._init_specialists()

    def _init_specialists(self) -> None:
        self.register_specialist(SpecialistAgent(
            agent_id="fi-yield-curve",
            name="Yield Curve Dynamics Specialist",
            role="YIELD_CURVE",
            asset_class="BONDS",
            description="Analyzes 2Y/10Y and 3M/10Y yield curve slope, inversion signals, and term premium.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fi-duration",
            name="Duration & DV01 Specialist",
            role="DURATION",
            asset_class="BONDS",
            description="Calculates portfolio modified duration and dollar value of a basis point (DV01).",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fi-convexity",
            name="Convexity & Curvature Specialist",
            role="CONVEXITY",
            asset_class="BONDS",
            description="Models positive/negative convexity and price behavior during massive interest rate moves.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fi-credit-spread",
            name="Credit Spread & OAS Specialist",
            role="CREDIT_SPREAD",
            asset_class="BONDS",
            description="Monitors High Yield (HY) and Investment Grade (IG) Option-Adjusted Spreads (OAS).",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fi-treasury",
            name="Treasury Auction & Issuance Specialist",
            role="TREASURY",
            asset_class="BONDS",
            description="Tracks US Treasury auction bid-to-cover ratios and dealer tail metrics.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fi-corporate",
            name="Corporate Credit & Default Specialist",
            role="CORPORATE_BOND",
            asset_class="BONDS",
            description="Evaluates corporate balance sheet leverage, interest coverage ratios, and rating agency downgrades.",
            preferred_model_id="moonshot-v1-128k",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fi-inflation",
            name="Inflation & TIPS Breakeven Specialist",
            role="INFLATION",
            asset_class="BONDS",
            description="Models 5Y/10Y TIPS breakeven inflation rates and headline CPI trajectory.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fi-central-bank",
            name="Central Bank Policy Specialist",
            role="CENTRAL_BANK",
            asset_class="BONDS",
            description="Decodes FOMC dot plots, ECB policy paths, and central bank balance sheet tapering.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fi-real-yield",
            name="Real Yields & Discount Rate Specialist",
            role="REAL_YIELD",
            asset_class="BONDS",
            description="Monitors 10Y real interest rates and their multi-asset valuation drag.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fi-macro",
            name="Sovereign Macro Debt Specialist",
            role="MACRO",
            asset_class="BONDS",
            description="Assesses sovereign fiscal deficits, debt-to-GDP ratios, and global cross-border bond flows.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fi-liquidity",
            name="Fixed Income Liquidity Specialist",
            role="LIQUIDITY",
            asset_class="BONDS",
            description="Tracks bid-ask spreads on benchmark on-the-run vs illiquid off-the-run paper.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fi-risk",
            name="Fixed Income Risk & Limit Gatekeeper",
            role="RISK",
            asset_class="BONDS",
            description="Enforces 10% NAV allocation cap ($40.00) and strict DV01 risk bounds.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fi-strategy",
            name="Fixed Income Curve Strategist",
            role="STRATEGY",
            asset_class="BONDS",
            description="Designs 2Y/10Y curve steepeners, flatteners, and credit spread relative value proposals.",
            preferred_model_id="claude-3-7-sonnet-20250219",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="fi-devils-advocate",
            name="Fixed Income Devil's Advocate (Liquidity Freeze Hunter)",
            role="DEVILS_ADVOCATE",
            asset_class="BONDS",
            description="Simulates market dislocation where secondary bond market liquidity evaporates rapidly.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L3",
        ))

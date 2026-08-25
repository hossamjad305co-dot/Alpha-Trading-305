"""Alpha Trading 305 - Real Estate Investment Trusts (REITs) Market Department.

Specialists (14 Domain Experts):
1. Property Sector Specialist (Industrial/Logistics, Data Centers, Multifamily, Retail, Healthcare)
2. Net Asset Value (NAV) Specialist (Cap rate benchmarking, underlying real estate valuation)
3. FFO / AFFO Specialist (Funds From Operations, Adjusted FFO multiple analysis)
4. Occupancy & Lease Specialist (Weighted Average Lease Expiry WALE, tenant retention)
5. Rental Growth Specialist (Same-store Net Operating Income NOI growth trends)
6. Interest Rate Sensitivity Specialist (Sensitivity to 10Y Treasury yield shifts)
7. Debt & Refinancing Specialist (Fixed vs floating rate debt, debt maturity wall)
8. Dividend Sustainability Specialist (AFFO payout ratio, distribution coverage safety)
9. Real Estate Macro Specialist (Demographic migration, construction costs, urban absorption)
10. REITs Technical Specialist (Price action, volume profile, sector relative strength)
11. REITs Liquidity Specialist (Average daily trading volume, bid-ask spreads)
12. REITs Risk Specialist (Concentration caps, tenant credit risk, 10% NAV allocation cap)
13. REITs Strategy Specialist (Sub-sector tactical rotation: data centers vs residential)
14. REITs Devil's Advocate (Cap rate expansion shock, commercial default stress tester)
"""

from typing import Any, Dict, List, Optional
from ai.departments.base_department import BaseMarketDepartment, SpecialistAgent


class REITsDepartment(BaseMarketDepartment):
    """Independent REITs & Real Estate Market Department."""

    def __init__(self):
        super().__init__(asset_class="REITS", department_name="Real Estate & REITs Market Department")
        self._init_specialists()

    def _init_specialists(self) -> None:
        self.register_specialist(SpecialistAgent(
            agent_id="reit-sector",
            name="Property Sector Specialist",
            role="PROPERTY_SECTOR",
            asset_class="REITS",
            description="Analyzes structural demand across Industrial, Data Center, Cell Tower, and Residential REITs.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="reit-nav",
            name="NAV & Cap Rate Valuation Specialist",
            role="NAV_VALUATION",
            asset_class="REITS",
            description="Calculates Net Asset Value (NAV) discount/premium based on local property capitalization rates.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="reit-ffo",
            name="FFO / AFFO Multiple Specialist",
            role="FFO_AFFO",
            asset_class="REITS",
            description="Evaluates Funds From Operations (FFO) and Adjusted FFO per share growth and price multiples.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="reit-occupancy",
            name="Occupancy & WALE Specialist",
            role="OCCUPANCY",
            asset_class="REITS",
            description="Audits portfolio occupancy rates, tenant lease rollover schedules, and lease renewal spreads.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="reit-rent-growth",
            name="Same-Store NOI Growth Specialist",
            role="RENTAL_GROWTH",
            asset_class="REITS",
            description="Tracks organic same-store Net Operating Income (NOI) growth and inflation pass-through clauses.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="reit-rates-sensitivity",
            name="Rate Sensitivity & Cost of Capital Specialist",
            role="RATE_SENSITIVITY",
            asset_class="REITS",
            description="Models equity valuation impact from shifts in benchmark 10Y Treasury bond yields.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="reit-debt",
            name="Debt Structure & Refinancing Specialist",
            role="DEBT_LEVERAGE",
            asset_class="REITS",
            description="Analyzes Net Debt to EBITDA, fixed-rate debt percentage, and near-term maturity refinancing risks.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="reit-dividend",
            name="Dividend & AFFO Coverage Specialist",
            role="DIVIDEND",
            asset_class="REITS",
            description="Calculates forward dividend yield safety, AFFO payout ratio buffer, and distribution growth history.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="reit-macro",
            name="Real Estate Macro & Supply Specialist",
            role="MACRO",
            asset_class="REITS",
            description="Evaluates new commercial construction starts, regional migration patterns, and building permit trends.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="reit-technical",
            name="REITs Technical & Momentum Specialist",
            role="TECHNICAL",
            asset_class="REITS",
            description="Tracks price action, sector moving average alignment, and momentum breakouts.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="reit-liquidity",
            name="REITs Liquidity & Trading Depth Specialist",
            role="LIQUIDITY",
            asset_class="REITS",
            description="Measures daily share trading volume and secondary market bid-ask spreads.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="reit-risk",
            name="REITs Risk & Capital Allocation Gatekeeper",
            role="RISK",
            asset_class="REITS",
            description="Enforces 10% NAV capital cap ($40.00) and limits single-tenant concentration.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="reit-strategy",
            name="REITs Sub-Sector Strategist",
            role="STRATEGY",
            asset_class="REITS",
            description="Executes sub-sector rotation proposals capitalizing on cyclical growth and high dividend yield.",
            preferred_model_id="claude-3-7-sonnet-20250219",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="reit-devils-advocate",
            name="REITs Devil's Advocate (Cap Rate Shock Hunter)",
            role="DEVILS_ADVOCATE",
            asset_class="REITS",
            description="Stresses REIT trade setups against rapid cap rate expansion, tenant bankruptcies, and rising refinancing costs.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L3",
        ))

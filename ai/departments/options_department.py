"""Alpha Trading 305 - Options Market Department.

Specialists (17 Domain Experts):
1. Options Chain Specialist (Strike grid selection, liquidity filters, bid-ask spreads)
2. Implied Volatility Specialist (Model vs market IV, volatility premium)
3. IV Rank / Percentile Specialist (52-week IV rank normalization, mean-reversion)
4. Greeks Specialist (Portfolio Greeks aggregation & delta-neutral hedging)
5. Delta Specialist (Directional sensitivity, equivalent share exposure)
6. Gamma Specialist (Acceleration of delta, convexity and tail risk)
7. Vega Specialist (Sensitivity to 1% shift in implied volatility)
8. Theta Specialist (Time decay harvesting vs decay drag)
9. Skew Specialist (OTM Put vs Call volatility smile & tail risk pricing)
10. Term Structure Specialist (Front vs back month IV slope, calendar spread edge)
11. Open Interest Specialist (Max pain theory, gamma flip levels, strike pin risk)
12. Options Flow Specialist (Smart money block trade detection)
13. Unusual Activity Specialist (Sweep order alerts, abnormal volume-to-OI ratio)
14. Volatility Surface Specialist (Full 3D strike/maturity surface calibration)
15. Options Strategy Specialist (Multi-leg spreads: Iron Condors, Verticals, Straddles)
16. Options Risk Specialist (Assignment risk, early exercise on ex-dividend, maximum loss cap)
17. Options Devil's Advocate (IV crush hunter, liquidity trap on wide bid-ask spreads)
"""

import math
from typing import Any, Dict, List, Optional
from ai.departments.base_department import BaseMarketDepartment, SpecialistAgent


def black_scholes_greeks(
    spot: float,
    strike: float,
    time_to_expiry_years: float,
    risk_free_rate: float,
    volatility: float,
    option_type: str = "CALL",
) -> Dict[str, float]:
    """Deterministic Black-Scholes pricing and Greeks calculation engine."""
    if time_to_expiry_years <= 0 or volatility <= 0 or spot <= 0 or strike <= 0:
        return {"price": 0.0, "delta": 0.0, "gamma": 0.0, "theta": 0.0, "vega": 0.0}

    d1 = (math.log(spot / strike) + (risk_free_rate + 0.5 * volatility ** 2) * time_to_expiry_years) / (volatility * math.sqrt(time_to_expiry_years))
    d2 = d1 - volatility * math.sqrt(time_to_expiry_years)

    # Standard normal cumulative distribution function approximation
    def norm_cdf(x: float) -> float:
        return (1.0 + math.erf(x / math.sqrt(2.0))) / 2.0

    def norm_pdf(x: float) -> float:
        return (1.0 / math.sqrt(2.0 * math.pi)) * math.exp(-0.5 * x ** 2)

    pdf_d1 = norm_pdf(d1)

    if option_type.upper() == "CALL":
        price = spot * norm_cdf(d1) - strike * math.exp(-risk_free_rate * time_to_expiry_years) * norm_cdf(d2)
        delta = norm_cdf(d1)
        theta = (- (spot * pdf_d1 * volatility) / (2.0 * math.sqrt(time_to_expiry_years))
                 - risk_free_rate * strike * math.exp(-risk_free_rate * time_to_expiry_years) * norm_cdf(d2)) / 365.0
    else:
        price = strike * math.exp(-risk_free_rate * time_to_expiry_years) * norm_cdf(-d2) - spot * norm_cdf(-d1)
        delta = norm_cdf(d1) - 1.0
        theta = (- (spot * pdf_d1 * volatility) / (2.0 * math.sqrt(time_to_expiry_years))
                 + risk_free_rate * strike * math.exp(-risk_free_rate * time_to_expiry_years) * norm_cdf(-d2)) / 365.0

    gamma = pdf_d1 / (spot * volatility * math.sqrt(time_to_expiry_years))
    vega = (spot * math.sqrt(time_to_expiry_years) * pdf_d1) / 100.0  # 1% move

    return {
        "price": round(max(0.0, price), 4),
        "delta": round(delta, 4),
        "gamma": round(gamma, 4),
        "theta": round(theta, 4),
        "vega": round(vega, 4),
    }


class OptionsDepartment(BaseMarketDepartment):
    """Independent Options & Volatility Market Department."""

    def __init__(self):
        super().__init__(asset_class="OPTIONS", department_name="Options & Volatility Market Department")
        self._init_specialists()

    def _init_specialists(self) -> None:
        self.register_specialist(SpecialistAgent(
            agent_id="opt-chain",
            name="Options Chain & Strike Specialist",
            role="OPTIONS_CHAIN",
            asset_class="OPTIONS",
            description="Evaluates options strike ladder, liquidity depth, and bid-ask spreads across expiration cycles.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-iv",
            name="Implied Volatility Specialist",
            role="IV",
            asset_class="OPTIONS",
            description="Measures implied volatility vs realized historical volatility to identify rich/cheap option premiums.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-iv-rank",
            name="IV Rank & Percentile Specialist",
            role="IV_RANK",
            asset_class="OPTIONS",
            description="Normalizes 52-week IV rank to determine whether to deploy net-premium selling or buying strategies.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-greeks",
            name="Master Greeks Coordinator",
            role="GREEKS",
            asset_class="OPTIONS",
            description="Aggregates overall portfolio Delta, Gamma, Vega, and Theta exposure for balance.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-delta",
            name="Delta & Directional Specialist",
            role="DELTA",
            asset_class="OPTIONS",
            description="Models probability of expiring In-The-Money (ITM) and share-equivalent directional exposure.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-gamma",
            name="Gamma & Acceleration Specialist",
            role="GAMMA",
            asset_class="OPTIONS",
            description="Monitors near-term strike gamma risk and pin risk into expiration.",
            preferred_model_id="deepseek-reasoner",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-vega",
            name="Vega & Volatility Sensitivity Specialist",
            role="VEGA",
            asset_class="OPTIONS",
            description="Models profit/loss sensitivity to sudden spikes or collapses in market implied volatility.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-theta",
            name="Theta & Time Decay Specialist",
            role="THETA",
            asset_class="OPTIONS",
            description="Optimizes time decay collection rate across 30–45 DTE trading windows.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-skew",
            name="Volatility Skew & Smile Specialist",
            role="SKEW",
            asset_class="OPTIONS",
            description="Analyzes put vs call volatility skew to price downside protection demand.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-term-structure",
            name="Options Term Structure Specialist",
            role="TERM_STRUCTURE",
            asset_class="OPTIONS",
            description="Evaluates backwardation vs contango in the options term structure.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-open-interest",
            name="Open Interest & Max Pain Specialist",
            role="OPEN_INTEREST",
            asset_class="OPTIONS",
            description="Calculates option market Max Pain strike and market maker hedging gamma flip points.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-flow",
            name="Institutional Options Flow Specialist",
            role="OPTIONS_FLOW",
            asset_class="OPTIONS",
            description="Detects large institutional block trades and dark pool options positioning.",
            preferred_model_id="deepseek-chat",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-unusual-activity",
            name="Unusual Options Activity Specialist",
            role="UNUSUAL_ACTIVITY",
            asset_class="OPTIONS",
            description="Identifies aggressive intermarket sweep orders signaling asymmetric information.",
            preferred_model_id="gemini-2.0-flash",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-vol-surface",
            name="Volatility Surface Calibration Specialist",
            role="VOLATILITY_SURFACE",
            asset_class="OPTIONS",
            description="Calibrates full 3D volatility surface to find arbitrage and mispriced wings.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-strategy",
            name="Multi-Leg Options Strategist",
            role="STRATEGY",
            asset_class="OPTIONS",
            description="Designs defined-risk vertical spreads, iron condors, and calendar spreads with positive net edge.",
            preferred_model_id="claude-3-7-sonnet-20250219",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-risk",
            name="Options Assignment & Max Loss Gatekeeper",
            role="RISK",
            asset_class="OPTIONS",
            description="Enforces strict 10% NAV capital allocation ($40.00 cap) and 100% defined-risk structures only.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="opt-devils-advocate",
            name="Options Devil's Advocate (IV Crush Hunter)",
            role="DEVILS_ADVOCATE",
            asset_class="OPTIONS",
            description="Stresses options trades against earnings volatility crush, gap risk past breakevens, and wide spreads.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L3",
        ))

"""Alpha Trading 305 - Multi-Asset Portfolio Agent Department.

Specialists:
1. Portfolio Risk Agent (Overall portfolio VaR, expected shortfall, tail risk)
2. Portfolio Correlation Agent (Cross-asset covariance matrix, hidden risk clustering)
3. Portfolio Exposure Agent (Gross & Net exposure, asset class percentage caps)
4. Capital Allocation Agent (Enforces $400 base capital distribution, max 10% per trade)
5. Portfolio Drawdown Agent (Tracks peak-to-trough NAV, enforces 1.5% daily loss limit)
6. Diversification Agent (Shannon entropy, effective number of uncorrelated bets)
7. Concentration Agent (Single-issuer cap, sector concentration limits)
8. Portfolio Strategy Agent (Cross-asset rebalancing, macro risk parity allocation)
9. Portfolio Hedging Agent (Tail risk hedges, dynamic beta reduction, USD hedges)
10. Portfolio Devil's Advocate (Systemic contagion stress tester, multi-market liquidation)
"""

from ai.departments.base_department import AgentDepartment, SpecialistAgent


class PortfolioAgentDepartment(AgentDepartment):
    """Multi-Asset Portfolio Governance & Risk Parity Department."""

    def __init__(self):
        super().__init__(asset_class="PORTFOLIO", department_name="Multi-Asset Portfolio Governance Department")
        self._init_specialists()

    def _init_specialists(self) -> None:
        self.register_specialist(SpecialistAgent(
            agent_id="port-risk",
            name="Portfolio Risk & VaR Specialist",
            role="PORTFOLIO_RISK",
            asset_class="PORTFOLIO",
            description="Calculates 99% Parametric and Historical Value at Risk (VaR) across active portfolio positions.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="port-correlation",
            name="Portfolio Cross-Asset Correlation Specialist",
            role="CORRELATION",
            asset_class="PORTFOLIO",
            description="Continuously computes pairwise rolling correlation across Forex, Crypto, Equities, ETFs, and Commodities.",
            preferred_model_id="moonshot-v1-32k",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="port-exposure",
            name="Portfolio Net & Gross Exposure Specialist",
            role="EXPOSURE",
            asset_class="PORTFOLIO",
            description="Monitors aggregate gross leverage, net long/short beta exposure, and directional bias.",
            preferred_model_id="gpt-4o",
            tier_level="L2",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="port-capital-allocation",
            name="Capital Allocation & Margin Gatekeeper",
            role="CAPITAL_ALLOCATION",
            asset_class="PORTFOLIO",
            description="Enforces $400.00 base capital limits and guarantees maximum $40.00 (10% NAV) allocation per opportunity.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="port-drawdown",
            name="Portfolio Drawdown & Daily Loss Lock Guardian",
            role="DRAWDOWN",
            asset_class="PORTFOLIO",
            description="Audits current daily P&L against $6.00 (1.5%) Daily Loss Lock threshold with zero tolerance.",
            preferred_model_id="o3-mini",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="port-diversification",
            name="Portfolio Diversification & Entropy Specialist",
            role="DIVERSIFICATION",
            asset_class="PORTFOLIO",
            description="Computes effective number of independent risk factors and ensures cross-asset diversification.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="port-concentration",
            name="Portfolio Concentration & Single-Asset Specialist",
            role="CONCENTRATION",
            asset_class="PORTFOLIO",
            description="Prevents clustered exposure in correlated currency pairs, single tech stocks, or single sectors.",
            preferred_model_id="gpt-4o-mini",
            tier_level="L1",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="port-strategy",
            name="Master Portfolio Strategy Synthesizer",
            role="PORTFOLIO_STRATEGY",
            asset_class="PORTFOLIO",
            description="Oversees multi-asset rebalancing, macro risk parity weights, and capital deployment cadence.",
            preferred_model_id="claude-3-7-sonnet-20250219",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="port-hedging",
            name="Portfolio Tail Hedging & Beta Offset Specialist",
            role="HEDGING",
            asset_class="PORTFOLIO",
            description="Designs delta-neutral and inverse hedges (e.g. long DXY or VIX options proxy) during macro stress.",
            preferred_model_id="deepseek-reasoner",
            tier_level="L3",
        ))
        self.register_specialist(SpecialistAgent(
            agent_id="port-devils-advocate",
            name="Portfolio Devil's Advocate (Contagion Stress Tester)",
            role="DEVILS_ADVOCATE",
            asset_class="PORTFOLIO",
            description="Simulates 2008 liquidity freezes, 2020 sudden halts, and multi-asset simultaneous correlation to 1.0.",
            preferred_model_id="claude-3-5-sonnet-20241022",
            tier_level="L3",
        ))

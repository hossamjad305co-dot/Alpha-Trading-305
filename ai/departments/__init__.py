"""Alpha Trading 305 - 12-Market Specialized Agent Departments Package."""

from ai.departments.base_department import (
    AgentDepartment,
    AgentSignal,
    AgentVote,
    BaseMarketDepartment,
    ConsensusResult,
    CouncilDecision,
    DepartmentAnalysisResult,
    PaperTradeProposal,
    SpecialistAgent,
)
from ai.departments.carbon_markets_department import CarbonMarketsDepartment
from ai.departments.commodities_department import CommoditiesAgentDepartment
from ai.departments.crypto_department import CryptoAgentDepartment
from ai.departments.equity_department import EquityAgentDepartment
from ai.departments.etf_department import ETFAgentDepartment
from ai.departments.fixed_income_department import FixedIncomeDepartment
from ai.departments.forex_department import ForexAgentDepartment
from ai.departments.futures_department import FuturesDepartment
from ai.departments.indices_department import IndicesAgentDepartment
from ai.departments.interest_rates_department import InterestRatesDepartment
from ai.departments.options_department import OptionsDepartment, black_scholes_greeks
from ai.departments.portfolio_department import PortfolioAgentDepartment
from ai.departments.reits_department import REITsDepartment
from ai.departments.agent_council import AgentCouncil, get_agent_council

__all__ = [
    "BaseMarketDepartment",
    "AgentDepartment",
    "AgentSignal",
    "AgentVote",
    "ConsensusResult",
    "CouncilDecision",
    "DepartmentAnalysisResult",
    "PaperTradeProposal",
    "SpecialistAgent",
    "ForexAgentDepartment",
    "CryptoAgentDepartment",
    "EquityAgentDepartment",
    "ETFAgentDepartment",
    "CommoditiesAgentDepartment",
    "IndicesAgentDepartment",
    "FuturesDepartment",
    "OptionsDepartment",
    "FixedIncomeDepartment",
    "REITsDepartment",
    "CarbonMarketsDepartment",
    "InterestRatesDepartment",
    "PortfolioAgentDepartment",
    "AgentCouncil",
    "get_agent_council",
    "black_scholes_greeks",
]

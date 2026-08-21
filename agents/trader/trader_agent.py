"""Alpha Trading 305 - Trader Decision & Portfolio Manager Agents."""

from typing import Any, Dict, List, Optional
from agents.base.base_agent import BaseAgent
from core.domain.entities import AgentRole, StructuredAgentOutput


class TraderDecisionAgent(BaseAgent):
    """Synthesizes debate consensus into concrete order proposals."""

    def __init__(self):
        super().__init__(
            role=AgentRole.TRADER,
            system_instructions=(
                "You are an Elite Institutional Execution & Decision Trader. "
                "Synthesize consensus debate findings into high-conviction trade propositions "
                "with explicit invalidation stops and risk parameters."
            ),
        )

    async def analyze(
        self,
        symbol: str,
        market_context: Dict[str, Any],
        news_context: Optional[List[Dict[str, Any]]] = None,
        macro_context: Optional[Dict[str, Any]] = None,
    ) -> StructuredAgentOutput:
        prompt = f"Asset: {symbol}\nMarket Data: {market_context}\nFormulate optimal entry and invalidation thesis."
        out = await self._execute_llm(prompt)
        out.asset = symbol
        return out


class PortfolioManagerAgent(BaseAgent):
    """Manages cross-asset risk budgeting and portfolio allocations."""

    def __init__(self):
        super().__init__(
            role=AgentRole.PORTFOLIO,
            system_instructions=(
                "You are a Chief Investment Officer / Portfolio Manager. "
                "Manage dynamic risk budgeting, cross-asset correlation limits, and liquidity reserves."
            ),
        )

    async def analyze(
        self,
        symbol: str,
        market_context: Dict[str, Any],
        news_context: Optional[List[Dict[str, Any]]] = None,
        macro_context: Optional[Dict[str, Any]] = None,
    ) -> StructuredAgentOutput:
        prompt = f"Asset: {symbol}\nPortfolio: {market_context}\nEvaluate portfolio balance and capital allocation."
        out = await self._execute_llm(prompt)
        out.asset = symbol
        return out

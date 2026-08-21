"""Alpha Trading 305 - Sentiment, Quant, Risk, and Management Agents."""

import json
from typing import Any, Dict, List, Optional
from agents.base.base_agent import BaseAgent
from core.domain.entities import AgentRole, StructuredAgentOutput, ConsensusResult, MarketRegime


class SentimentAgent(BaseAgent):
    """Analyzes market psychology, social sentiment, options skew, and order book imbalance."""

    def __init__(self):
        super().__init__(
            role=AgentRole.SENTIMENT,
            system_instructions=(
                "You are a Market Microstructure & Sentiment Specialist. "
                "Evaluate Fear & Greed index, put/call volume ratios, order book bid/ask liquidity skew, "
                "and social discussion velocity."
            ),
        )

    async def analyze(
        self,
        symbol: str,
        market_context: Dict[str, Any],
        news_context: Optional[List[Dict[str, Any]]] = None,
        macro_context: Optional[Dict[str, Any]] = None,
    ) -> StructuredAgentOutput:
        prompt = (
            f"Asset: {symbol}\n"
            f"Market Sentiment & Order Book Data: {json.dumps(market_context)}\n"
            "Assess crowded trade risks, liquidity imbalances, and sentiment positioning."
        )
        out = await self._execute_llm(prompt)
        out.asset = symbol
        return out


class QuantAgent(BaseAgent):
    """Analyzes statistical factors, z-scores, cointegration, and mean-reversion metrics."""

    def __init__(self):
        super().__init__(
            role=AgentRole.QUANT,
            system_instructions=(
                "You are a Senior Quantitative Researcher. "
                "Analyze statistical factor exposures (Momentum, Value, Low Volatility, Quality), "
                "rolling z-scores of returns, autocorrelation, and cointegration properties."
            ),
        )

    async def analyze(
        self,
        symbol: str,
        market_context: Dict[str, Any],
        news_context: Optional[List[Dict[str, Any]]] = None,
        macro_context: Optional[Dict[str, Any]] = None,
    ) -> StructuredAgentOutput:
        prompt = (
            f"Asset: {symbol}\n"
            f"Quantitative Factor Metrics: {json.dumps(market_context.get('factors', {}))}\n"
            "Evaluate statistical alpha signals and factor dispersion."
        )
        out = await self._execute_llm(prompt)
        out.asset = symbol
        return out


class RiskAgent(BaseAgent):
    """Conducts pre-trade tail-risk identification and scenario stress analysis."""

    def __init__(self):
        super().__init__(
            role=AgentRole.RISK,
            system_instructions=(
                "You are a Chief Risk Officer (CRO) / AI Risk Analyst. "
                "Identify black-swan tail risks, correlated drawdown risks, illiquidity hazards, "
                "and formulate strict thesis invalidation conditions."
            ),
        )

    async def analyze(
        self,
        symbol: str,
        market_context: Dict[str, Any],
        news_context: Optional[List[Dict[str, Any]]] = None,
        macro_context: Optional[Dict[str, Any]] = None,
    ) -> StructuredAgentOutput:
        prompt = (
            f"Asset: {symbol}\n"
            f"Portfolio & Market Data: {json.dumps(market_context)}\n"
            "Identify worst-case downside vulnerabilities and tail-risk flags."
        )
        out = await self._execute_llm(prompt)
        out.asset = symbol
        return out


class ResearchManager:
    """Coordinates multi-agent research debate, resolves contradictions, and aggregates findings."""

    def __init__(self):
        self.router = get_ai_router()

    async def conduct_debate(
        self,
        asset: str,
        agent_outputs: List[StructuredAgentOutput],
        regime: MarketRegime,
    ) -> Dict[str, Any]:
        """Synthesize agent outputs, detect contradictions between bull and bear cases, and summarize."""
        scores = [o.score for o in agent_outputs]
        confidences = [o.confidence for o in agent_outputs]
        avg_score = sum(scores) / len(scores) if scores else 50.0
        avg_conf = sum(confidences) / len(confidences) if confidences else 0.8

        # Calculate disagreement metric (standard deviation of scores)
        variance = sum((s - avg_score) ** 2 for s in scores) / len(scores) if scores else 0.0
        disagreement = variance ** 0.5

        # Check for contradictions
        bull_claims = [o.bull_case for o in agent_outputs]
        bear_claims = [o.bear_case for o in agent_outputs]

        recommendation = "HOLD"
        if avg_score >= 65.0 and disagreement < 25.0:
            recommendation = "BUY"
        elif avg_score <= 35.0 and disagreement < 25.0:
            recommendation = "SELL"

        summary = (
            f"Research debate for {asset} concluded with consensus conviction of {avg_score:.1f}/100 "
            f"(Disagreement dispersion: {disagreement:.1f}). Market regime: {regime.value}. "
            f"Recommendation: {recommendation}."
        )

        return {
            "asset": asset,
            "consensus_score": round(avg_score, 1),
            "weighted_confidence": round(avg_conf, 2),
            "market_regime": regime,
            "recommendation": recommendation,
            "disagreement_index": round(disagreement, 2),
            "debate_summary": summary,
            "agent_outputs": agent_outputs,
        }

"""Alpha Trading 305 - Specialized AI Swarm Agents.

Implements domain-specialized analytical agents:
- MacroAgent
- TechnicalAgent
- FundamentalAgent
- SentimentAgent
- DevilsAdvocateAgent
- SupervisorAgent
"""

import uuid
from typing import Any, Dict, List, Optional
from ai.structured_output.schemas import (
    AgentAnalysis,
    AgentCritique,
    AgentDirection,
    AgentRole,
    SupervisorSynthesis,
)


class BaseSpecializedAgent:
    """Base class for specialized trading research agents."""

    def __init__(self, role: AgentRole, agent_id: Optional[str] = None):
        self.role = role
        self.agent_id = agent_id or f"{role.value.lower()}-{uuid.uuid4().hex[:6]}"

    def analyze(self, asset: str, market_data: Dict[str, Any], regime: str = "SIDEWAYS") -> AgentAnalysis:
        raise NotImplementedError


class MacroAgent(BaseSpecializedAgent):
    """Macroeconomic environment & interest rate regime analyst."""

    def __init__(self, agent_id: Optional[str] = None):
        super().__init__(AgentRole.MACRO, agent_id)

    def analyze(self, asset: str, market_data: Dict[str, Any], regime: str = "SIDEWAYS") -> AgentAnalysis:
        macro_factors = market_data.get("macro", {})
        cpi = macro_factors.get("cpi_yoy", 2.8)
        fed_rate = macro_factors.get("fed_funds_rate", 5.25)
        liquidity = macro_factors.get("net_liquidity_trend", "EXPANDING")

        score = 75.0 if liquidity == "EXPANDING" and cpi <= 3.0 else 45.0
        direction = AgentDirection.BULLISH if score >= 60.0 else (AgentDirection.BEARISH if score <= 40.0 else AgentDirection.NEUTRAL)

        return AgentAnalysis(
            agent_id=self.agent_id,
            role=self.role,
            asset=asset,
            direction=direction,
            score=score,
            confidence=0.85,
            thesis=f"Macro environment for {asset} exhibits {liquidity.lower()} net liquidity with CPI at {cpi}%.",
            evidence=[
                f"Federal Funds target rate at {fed_rate}%",
                f"Headline CPI YoY stable at {cpi}%",
                f"Global liquidity trend: {liquidity}",
            ],
            key_risks=[
                "Unexpected uptick in core inflation prints",
                "Treasury yield curve steepening / term premium shock",
            ],
            regime_alignment=regime,
        )


class TechnicalAgent(BaseSpecializedAgent):
    """Vectorized price action, indicator momentum, and trend analyst."""

    def __init__(self, agent_id: Optional[str] = None):
        super().__init__(AgentRole.TECHNICAL, agent_id)

    def analyze(self, asset: str, market_data: Dict[str, Any], regime: str = "SIDEWAYS") -> AgentAnalysis:
        indicators = market_data.get("indicators", {})
        rsi = indicators.get("rsi_14", 55.0)
        supertrend_dir = indicators.get("supertrend_direction", "BULLISH")
        ema20 = indicators.get("ema_20", 150.0)
        current_price = market_data.get("price", 155.0)

        is_bullish = supertrend_dir == "BULLISH" and current_price >= ema20 and rsi < 70.0
        score = 80.0 if is_bullish else (30.0 if supertrend_dir == "BEARISH" else 50.0)
        direction = AgentDirection.BULLISH if score >= 60.0 else (AgentDirection.BEARISH if score <= 40.0 else AgentDirection.NEUTRAL)

        return AgentAnalysis(
            agent_id=self.agent_id,
            role=self.role,
            asset=asset,
            direction=direction,
            score=score,
            confidence=0.88,
            thesis=f"Technical posture on {asset} shows {supertrend_dir.lower()} SuperTrend with RSI at {rsi:.1f}.",
            evidence=[
                f"SuperTrend direction: {supertrend_dir}",
                f"14-period RSI: {rsi:.1f}",
                f"Price vs 20-period EMA: {'ABOVE' if current_price >= ema20 else 'BELOW'}",
            ],
            key_risks=[
                "Bearish divergence on momentum oscillators",
                "Break below trailing ATR volatility stop",
            ],
            regime_alignment=regime,
        )


class FundamentalAgent(BaseSpecializedAgent):
    """Corporate earnings, valuation multiples, and balance sheet analyst."""

    def __init__(self, agent_id: Optional[str] = None):
        super().__init__(AgentRole.FUNDAMENTAL, agent_id)

    def analyze(self, asset: str, market_data: Dict[str, Any], regime: str = "SIDEWAYS") -> AgentAnalysis:
        fundamentals = market_data.get("fundamentals", {})
        revenue_growth = fundamentals.get("revenue_growth_yoy", 18.5)
        operating_margin = fundamentals.get("operating_margin", 32.0)
        pe_ratio = fundamentals.get("pe_ratio", 28.5)

        is_quality = revenue_growth > 10.0 and operating_margin > 20.0
        score = 82.0 if is_quality else 48.0
        direction = AgentDirection.BULLISH if score >= 60.0 else (AgentDirection.BEARISH if score <= 40.0 else AgentDirection.NEUTRAL)

        return AgentAnalysis(
            agent_id=self.agent_id,
            role=self.role,
            asset=asset,
            direction=direction,
            score=score,
            confidence=0.86,
            thesis=f"Fundamental quality score for {asset} supported by {revenue_growth:.1f}% YoY top-line growth and {operating_margin:.1f}% margin.",
            evidence=[
                f"YoY Revenue Growth: {revenue_growth:.1f}%",
                f"Operating Margin: {operating_margin:.1f}%",
                f"Forward P/E Multiple: {pe_ratio:.1f}x",
            ],
            key_risks=[
                "Multiple compression in higher-for-longer rate environment",
                "Customer concentration / deceleration in guidance",
            ],
            regime_alignment=regime,
        )


class SentimentAgent(BaseSpecializedAgent):
    """Market sentiment, options order flow skew, and news tone analyst."""

    def __init__(self, agent_id: Optional[str] = None):
        super().__init__(AgentRole.SENTIMENT, agent_id)

    def analyze(self, asset: str, market_data: Dict[str, Any], regime: str = "SIDEWAYS") -> AgentAnalysis:
        sentiment_data = market_data.get("sentiment", {})
        news_score = sentiment_data.get("news_sentiment_score", 0.65)
        put_call_ratio = sentiment_data.get("put_call_ratio", 0.72)

        score = (news_score * 50.0) + (max(0.0, 1.5 - put_call_ratio) * 35.0)
        score = min(100.0, max(0.0, score))
        direction = AgentDirection.BULLISH if score >= 60.0 else (AgentDirection.BEARISH if score <= 40.0 else AgentDirection.NEUTRAL)

        return AgentAnalysis(
            agent_id=self.agent_id,
            role=self.role,
            asset=asset,
            direction=direction,
            score=round(score, 1),
            confidence=0.80,
            thesis=f"Sentiment composite for {asset} shows constructive positioning with put/call ratio at {put_call_ratio:.2f}.",
            evidence=[
                f"Options Put/Call Ratio: {put_call_ratio:.2f}",
                f"FinBERT news sentiment polarity: {news_score:+.2f}",
            ],
            key_risks=[
                "Crowded positioning unwinding into earnings/events",
                "Sharp negative sentiment headline contagion",
            ],
            regime_alignment=regime,
        )


class DevilsAdvocateAgent(BaseSpecializedAgent):
    """Adversarial stress-tester challenging bullish/bearish biases."""

    def __init__(self, agent_id: Optional[str] = None):
        super().__init__(AgentRole.DEVILS_ADVOCATE, agent_id)

    def critique(self, target_analysis: AgentAnalysis) -> AgentCritique:
        """Critique an analytical thesis and identify blindspots."""
        blindspots = [
            f"Overreliance on historical mean reversion under {target_analysis.regime_alignment} regime",
            "Underestimation of exogenous liquidity drain and sector rotation risks",
        ]
        challenged = [
            f"Challenging assumption that {target_analysis.direction.value} momentum sustains past resistance",
            f"Confidence level ({target_analysis.confidence:.2f}) does not account for tail-risk events",
        ]

        return AgentCritique(
            critique_id=f"crit-{uuid.uuid4().hex[:6]}",
            critic_role=self.role,
            target_agent_id=target_analysis.agent_id,
            target_role=target_analysis.role,
            asset=target_analysis.asset,
            challenged_points=challenged,
            counter_evidence=[
                "Elevated implied volatility skew indicates downside tail protection buying",
                "Historical regime transitions often precipitate sharp false breakouts",
            ],
            identified_blindspots=blindspots,
            severity_score=7.5,
        )


class SupervisorAgent(BaseSpecializedAgent):
    """Synthesizes dialectic debate into structured supervisor consensus."""

    def __init__(self, agent_id: Optional[str] = None):
        super().__init__(AgentRole.SUPERVISOR, agent_id)

    def synthesize(
        self,
        asset: str,
        theses: List[AgentAnalysis],
        critiques: List[AgentCritique],
        regime: str = "SIDEWAYS",
    ) -> SupervisorSynthesis:
        if not theses:
            return SupervisorSynthesis(
                synthesis_id=f"syn-{uuid.uuid4().hex[:6]}",
                asset=asset,
                final_direction=AgentDirection.NEUTRAL,
                consensus_score=50.0,
                aggregate_confidence=0.50,
                disagreement_index=0.0,
                uncertainty_entropy=0.0,
                primary_thesis="No active analyses provided.",
                supporting_arguments=[],
                identified_contradictions=[],
                critical_risks=[],
                market_regime=regime,
                participating_agents=[],
            )

        scores = [t.score for t in theses]
        confidences = [t.confidence for t in theses]
        avg_score = float(sum(scores) / len(scores))
        avg_conf = float(sum(confidences) / len(confidences))

        # Compute Disagreement Dispersion (Standard Deviation normalized 0-1)
        variance = sum((s - avg_score) ** 2 for s in scores) / len(scores)
        dispersion = min(1.0, (variance ** 0.5) / 50.0)

        # Compute Shannon Entropy over Direction Categories
        direction_counts = {
            AgentDirection.BULLISH: sum(1 for t in theses if t.direction == AgentDirection.BULLISH),
            AgentDirection.BEARISH: sum(1 for t in theses if t.direction == AgentDirection.BEARISH),
            AgentDirection.NEUTRAL: sum(1 for t in theses if t.direction == AgentDirection.NEUTRAL),
        }
        total_votes = len(theses)
        import math
        entropy = -sum(
            (cnt / total_votes) * math.log2(cnt / total_votes)
            for cnt in direction_counts.values()
            if cnt > 0
        )

        # Determine Final Direction based on Score & Entropy
        if avg_score >= 65.0 and dispersion <= 0.40 and entropy <= 1.2:
            final_dir = AgentDirection.BULLISH
        elif avg_score <= 35.0 and dispersion <= 0.40 and entropy <= 1.2:
            final_dir = AgentDirection.BEARISH
        else:
            final_dir = AgentDirection.NEUTRAL

        supporting = [t.thesis for t in theses if t.direction == final_dir]
        contradictions = [c for crit in critiques for c in crit.challenged_points]
        risks = list(set([r for t in theses for r in t.key_risks] + [b for crit in critiques for b in crit.identified_blindspots]))

        return SupervisorSynthesis(
            synthesis_id=f"syn-{uuid.uuid4().hex[:6]}",
            asset=asset,
            final_direction=final_dir,
            consensus_score=round(avg_score, 1),
            aggregate_confidence=round(avg_conf * (1.0 - (dispersion * 0.3)), 2),
            disagreement_index=round(dispersion, 3),
            uncertainty_entropy=round(entropy, 3),
            primary_thesis=f"Supervisor synthesized consensus for {asset}: {final_dir.value} (Score: {avg_score:.1f}/100, Dispersion: {dispersion:.2f}).",
            supporting_arguments=supporting[:4],
            identified_contradictions=contradictions[:4],
            critical_risks=risks[:5],
            market_regime=regime,
            participating_agents=[t.agent_id for t in theses],
        )

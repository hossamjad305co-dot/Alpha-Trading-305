"""Alpha Trading 305 - Dialectic Multi-Agent Debate Engine.

Coordinates two-round dialectic debate:
- ROUND 1: Independent domain-specific theses
- ROUND 2: Adversarial stress testing & critique by Devil's Advocate
- SUPERVISOR SYNTHESIS: Calibrated consensus & contradiction mapping
"""

import uuid
from typing import Any, Dict, List, Optional
from ai.agents.specialized_agents import (
    DevilsAdvocateAgent,
    FundamentalAgent,
    MacroAgent,
    SentimentAgent,
    SupervisorAgent,
    TechnicalAgent,
)
from ai.structured_output.schemas import (
    AgentAnalysis,
    AgentCritique,
    AgentDirection,
    SupervisorSynthesis,
)
from core.schemas.proposals import (
    ProposalOrderType,
    ProposalSide,
    TimeInForce,
    TradeProposal,
)



class DialecticDebateEngine:
    """Orchestrates structured two-round multi-agent debate."""

    def __init__(self):
        self.macro_agent = MacroAgent()
        self.tech_agent = TechnicalAgent()
        self.fund_agent = FundamentalAgent()
        self.sent_agent = SentimentAgent()
        self.devils_advocate = DevilsAdvocateAgent()
        self.supervisor = SupervisorAgent()

    def run_debate(
        self,
        asset: str,
        market_data: Dict[str, Any],
        regime: str = "SIDEWAYS_LOW_VOL",
    ) -> Dict[str, Any]:
        """Execute full two-round dialectic debate."""
        # ROUND 1: Independent domain analyses
        theses: List[AgentAnalysis] = [
            self.macro_agent.analyze(asset, market_data, regime),
            self.tech_agent.analyze(asset, market_data, regime),
            self.fund_agent.analyze(asset, market_data, regime),
            self.sent_agent.analyze(asset, market_data, regime),
        ]

        # ROUND 2: Adversarial critique of leading thesis
        leading_thesis = max(theses, key=lambda t: t.score)
        critiques: List[AgentCritique] = [
            self.devils_advocate.critique(leading_thesis)
        ]

        # SUPERVISOR SYNTHESIS
        synthesis = self.supervisor.synthesize(asset, theses, critiques, regime)

        # Generate TradeProposal if conviction meets requirements
        proposal = self._generate_trade_proposal_if_warranted(asset, synthesis, market_data)

        return {
            "asset": asset,
            "round_1_theses": [t.model_dump() for t in theses],
            "round_2_critiques": [c.model_dump() for c in critiques],
            "synthesis": synthesis.model_dump(),
            "trade_proposal": proposal.model_dump() if proposal else None,
        }

    def _generate_trade_proposal_if_warranted(
        self,
        asset: str,
        synthesis: SupervisorSynthesis,
        market_data: Dict[str, Any],
    ) -> Optional[TradeProposal]:
        """Convert synthesized consensus into TradeProposal only if strict criteria are met."""
        if synthesis.final_direction == AgentDirection.NEUTRAL:
            return None

        # Guard: Require consensus score and low disagreement
        if synthesis.disagreement_index > 0.45 or synthesis.uncertainty_entropy > 1.3:
            return None

        current_price = float(market_data.get("price", 100.0))
        side = ProposalSide.BUY if synthesis.final_direction == AgentDirection.BULLISH else ProposalSide.SELL

        stop_price = current_price * 0.96 if side == ProposalSide.BUY else current_price * 1.04
        target_price = current_price * 1.08 if side == ProposalSide.BUY else current_price * 0.92

        return TradeProposal(
            proposal_id=f"prop-ai-{uuid.uuid4().hex[:8]}",
            strategy_id="AI-DIALECTIC-SWARM",
            account_id="acc-prod-01",
            symbol=asset,
            side=side,
            order_type=ProposalOrderType.LIMIT,
            quantity=10.0,
            limit_price=round(current_price, 2),
            stop_loss_price=round(stop_price, 2),
            take_profit_price=round(target_price, 2),
            time_in_force=TimeInForce.GTC,
            confidence=synthesis.aggregate_confidence,
            regime=synthesis.market_regime,
            metadata={
                "primary_catalyst": synthesis.primary_thesis,
                "supporting_factors": synthesis.supporting_arguments,
                "risk_factors": synthesis.critical_risks,
                "disagreement_index": synthesis.disagreement_index,
            },
        )

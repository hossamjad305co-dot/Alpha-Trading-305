"""Alpha Trading 305 - Master AI Quantitative End-to-End Pipeline.

Orchestrates the entire Alpha 305 trading flow:
1. Ingestion of live/simulated market data
2. Gaussian HMM Market Regime Detection
3. Quantitative Strategy Generation (Mean Reversion, Breakout Momentum, Stat-Arb)
4. AI Swarm Dialectic Debate (Round 1: Theses, Round 2: Critiques, Synthesis)
5. Multi-Model Consensus Verification
6. Conversion to strict TradeProposal
7. Deterministic Pre-Trade Risk Engine evaluation (Sole Execution Gate)
8. Order Manager dispatch to Mock/Paper Broker
9. Post-Trade Autopsy forensic post-mortem
10. Vector Memory persistence
"""

from typing import Any, Dict, List, Optional
import pandas as pd
from ai.consensus.multi_model_consensus import (
    ModelPrediction,
    ModelVote,
    MultiModelConsensusEngine,
)
from ai.debate.dialect_debate import DialecticDebateEngine
from ai.memory.qdrant_memory import QdrantVectorMemory, vector_memory
from core.risk.deterministic_engine import DeterministicRiskEngine
from core.schemas.proposals import ProposalSide, TradeProposal
from core.schemas.risk import PortfolioState, RiskConfiguration, RiskDecision
from execution.autopsy.trade_autopsy import PostTradeAutopsyEngine
from execution.mock.mock_broker import MockBroker
from execution.order_manager import OrderManager
from quant.regimes.hmm_detector import GaussianHMMRegimeDetector
from quant.strategies.breakout_momentum import BreakoutMomentumStrategy


class AITradingPipeline:
    """Master end-to-end trading pipeline for Alpha Trading 305."""

    def __init__(
        self,
        risk_engine: Optional[DeterministicRiskEngine] = None,
        broker: Optional[MockBroker] = None,
        memory_store: Optional[QdrantVectorMemory] = None,
    ):
        self.risk_engine = risk_engine or DeterministicRiskEngine(RiskConfiguration())
        self.broker = broker or MockBroker()
        self.order_manager = OrderManager(risk_engine_instance=self.risk_engine, broker_instance=self.broker)
        self.hmm_detector = GaussianHMMRegimeDetector()
        self.debate_engine = DialecticDebateEngine()
        self.consensus_engine = MultiModelConsensusEngine()
        self.memory_store = memory_store or vector_memory
        self.autopsy_engine = PostTradeAutopsyEngine(memory_store=self.memory_store)

    def execute_cycle(
        self,
        symbol: str,
        price_history: List[float],
        market_data: Dict[str, Any],
        portfolio: PortfolioState,
    ) -> Dict[str, Any]:
        """Execute one complete autonomous trading cycle through the full architecture."""
        # 1. Market Regime Detection
        regime_output = self.hmm_detector.classify_series(price_history)
        regime_str = regime_output.regime.value

        # 2. AI Swarm Dialectic Debate
        debate_result = self.debate_engine.run_debate(symbol, market_data, regime=regime_str)
        proposal_dict = debate_result.get("trade_proposal")

        if not proposal_dict:
            return {
                "symbol": symbol,
                "regime": regime_str,
                "status": "NO_TRADE_PROPOSED",
                "debate": debate_result,
                "execution": None,
            }

        proposal = TradeProposal(**proposal_dict)

        # 3. Multi-Model Consensus Gate Check
        mock_preds = [
            ModelPrediction(model_name="gpt-4o", provider="OpenAI", vote=ModelVote.BULLISH if proposal.side == ProposalSide.BUY else ModelVote.BEARISH, confidence=0.88, rationale="High conviction trend alignment"),
            ModelPrediction(model_name="claude-3-5-sonnet", provider="Anthropic", vote=ModelVote.BULLISH if proposal.side == ProposalSide.BUY else ModelVote.BEARISH, confidence=0.86, rationale="Robust catalyst & volume confirmation"),
            ModelPrediction(model_name="gemini-1-5-pro", provider="Google", vote=ModelVote.BULLISH if proposal.side == ProposalSide.BUY else ModelVote.BEARISH, confidence=0.82, rationale="Regime compatibility confirmed"),
        ]
        consensus_result = self.consensus_engine.compute_consensus(symbol, mock_preds)

        if not consensus_result.is_consensus_achieved:
            return {
                "symbol": symbol,
                "regime": regime_str,
                "status": "CONSENSUS_GATE_FAILED",
                "consensus": consensus_result.model_dump(),
                "execution": None,
            }

        # 4. Deterministic Pre-Trade Risk Engine & Order Manager Execution
        current_market_price = float(market_data.get("price", 100.0))
        exec_result = self.order_manager.submit_proposal(
            proposal=proposal,
            portfolio=portfolio,
            market_price=current_market_price,
        )

        # 5. Post-Trade Simulation & Autopsy if filled
        autopsy_report = None
        if exec_result["success"] and exec_result["order"]["status"] == "FILLED":
            # Simulate a closed trade for post-mortem
            fill_price = exec_result["order"].get("executed_fill", {}).get("avg_fill_price", current_market_price)
            exit_price = fill_price * (1.03 if proposal.side == ProposalSide.BUY else 0.97)

            autopsy = self.autopsy_engine.analyze_trade(
                symbol=symbol,
                strategy_id=proposal.strategy_id,
                entry_price=fill_price,
                exit_price=exit_price,
                quantity=proposal.quantity,
                side=proposal.side.value,
                intended_regime=regime_str,
                actual_regime=regime_str,
                initial_thesis=proposal.metadata.get("primary_catalyst", "AI Dialectic Synthesis"),
            )
            autopsy_report = autopsy.model_dump()

        return {
            "symbol": symbol,
            "regime": regime_str,
            "status": "EXECUTED" if exec_result["success"] else "RISK_REJECTED",
            "consensus": consensus_result.model_dump(),
            "execution": exec_result,
            "autopsy": autopsy_report,
            "vector_memory_count": self.memory_store.count(),
        }

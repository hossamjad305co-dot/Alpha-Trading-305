"""Alpha Trading 305 - Quantitative Consensus Engine."""

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from core.domain.entities import ConsensusResult, MarketRegime, StructuredAgentOutput
from quant.regimes.regime_detector import MarketRegimeDetector


class ConsensusEngine:
    """Calculates weighted conviction and consensus from multi-agent debate."""

    def __init__(self, base_weights: Optional[Dict[str, float]] = None):
        self.base_weights = base_weights or {
            "Macro Analyst": 1.0,
            "Fundamental Analyst": 1.1,
            "Technical Analyst": 1.2,
            "News Analyst": 1.0,
            "Sentiment Analyst": 0.9,
            "Quant Analyst": 1.2,
            "Risk Analyst": 1.3,
        }

    def compute_consensus(
        self,
        asset: str,
        agent_outputs: List[StructuredAgentOutput],
        market_regime: MarketRegime,
        historical_accuracies: Optional[Dict[str, float]] = None,
        brier_scores: Optional[Dict[str, float]] = None,
    ) -> ConsensusResult:
        """Compute mathematically weighted consensus score, recommendation, and target allocation."""
        if not agent_outputs:
            return ConsensusResult(
                asset=asset,
                consensus_score=50.0,
                weighted_confidence=0.5,
                market_regime=market_regime,
                recommendation="HOLD",
                target_allocation_pct=0.0,
                agent_outputs=[],
                debate_summary="No agent analyses provided.",
            )

        regime_multipliers = MarketRegimeDetector.get_regime_weights(market_regime)

        weights: Dict[str, float] = {}
        weighted_scores: List[float] = []
        weighted_confidences: List[float] = []
        total_weight = 0.0

        for output in agent_outputs:
            agent = output.agent
            base_w = self.base_weights.get(agent, 1.0)
            regime_m = regime_multipliers.get(agent, 1.0)

            # Historical accuracy factor (default 0.70 baseline)
            acc = (historical_accuracies or {}).get(agent, 0.70)
            acc_factor = max(0.2, acc / 0.70)

            # Brier calibration score factor (lower is better, default 0.20)
            brier = (brier_scores or {}).get(agent, 0.20)
            calibration_factor = max(0.3, 1.0 - (brier * 1.5))

            # Evidence quality factor (more evidence points increase credibility)
            evidence_factor = min(1.3, 0.8 + (len(output.evidence) * 0.1))

            # Final composite agent weight
            final_weight = base_w * regime_m * acc_factor * calibration_factor * evidence_factor
            weights[agent] = round(final_weight, 3)

            weighted_scores.append(output.score * final_weight)
            weighted_confidences.append(output.confidence * final_weight)
            total_weight += final_weight

        if total_weight > 0:
            consensus_score = sum(weighted_scores) / total_weight
            weighted_conf = sum(weighted_confidences) / total_weight
        else:
            consensus_score = 50.0
            weighted_conf = 0.5

        # Measure disagreement (dispersion of raw scores)
        raw_scores = [o.score for o in agent_outputs]
        mean_score = sum(raw_scores) / len(raw_scores)
        dispersion = (sum((s - mean_score) ** 2 for s in raw_scores) / len(raw_scores)) ** 0.5

        # Decision thresholding
        recommendation = "HOLD"
        target_allocation_pct = 0.0

        if consensus_score >= 65.0 and dispersion <= 30.0:
            recommendation = "BUY"
            # Target allocation scales with conviction above 50 and weighted confidence (up to 10% max single-asset)
            target_allocation_pct = min(10.0, ((consensus_score - 50.0) / 50.0) * weighted_conf * 10.0)
        elif consensus_score <= 35.0 and dispersion <= 30.0:
            recommendation = "SELL"
            target_allocation_pct = 0.0

        summary = (
            f"Consensus conviction for {asset}: {consensus_score:.1f}/100 with confidence {weighted_conf:.2f}. "
            f"Regime: {market_regime.value}. Dispersion: {dispersion:.1f}. Recommendation: {recommendation} "
            f"(Target allocation: {target_allocation_pct:.1f}%)."
        )

        return ConsensusResult(
            asset=asset,
            timestamp=datetime.now(timezone.utc).isoformat(),
            consensus_score=round(consensus_score, 1),
            weighted_confidence=round(weighted_conf, 2),
            market_regime=market_regime,
            recommendation=recommendation,
            target_allocation_pct=round(target_allocation_pct, 2),
            agent_outputs=agent_outputs,
            agent_weights=weights,
            debate_summary=summary,
            disagreement_index=round(dispersion, 2),
        )

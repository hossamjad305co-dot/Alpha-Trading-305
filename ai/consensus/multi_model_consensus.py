"""Alpha Trading 305 - Multi-Model Consensus Engine.

Aggregates structured trading predictions across diverse LLM providers:
- OpenAI (GPT-4o)
- Anthropic (Claude 3.5 Sonnet)
- Google (Gemini 1.5 Pro)
- DeepSeek (DeepSeek-V3 / R1)
- Groq / Local Llama-3

Calculates:
- Per-model vote and confidence
- Model weights & historical accuracy
- Disagreement index (dispersion)
- Shannon uncertainty entropy
- Final consensus decision & conviction thresholding
"""

from datetime import datetime, timezone
from enum import Enum
import math
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ModelVote(str, Enum):
    BULLISH = "BULLISH"
    BEARISH = "BEARISH"
    NEUTRAL = "NEUTRAL"


class ModelPrediction(BaseModel):
    """Structured response from a single LLM provider."""
    model_name: str
    provider: str
    vote: ModelVote
    confidence: float = Field(..., ge=0.0, le=1.0)
    expected_return_pct: float = 0.0
    rationale: str
    latency_ms: float = 0.0
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class MultiModelConsensusResult(BaseModel):
    """Aggregate multi-model consensus decision."""
    asset: str
    final_vote: ModelVote
    consensus_score: float = Field(..., ge=0.0, le=100.0)
    weighted_confidence: float = Field(..., ge=0.0, le=1.0)
    disagreement_index: float = Field(..., ge=0.0, le=1.0)
    uncertainty_entropy: float = Field(..., ge=0.0, le=2.0)
    is_consensus_achieved: bool
    participating_models_count: int
    model_predictions: List[ModelPrediction]
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class MultiModelConsensusEngine:
    """Consensus engine for multi-provider LLM voting."""

    def __init__(
        self,
        consensus_threshold: float = 65.0,
        max_entropy_allowed: float = 1.20,
        model_weights: Optional[Dict[str, float]] = None,
    ):
        self.consensus_threshold = consensus_threshold
        self.max_entropy_allowed = max_entropy_allowed
        self.model_weights = model_weights or {
            "gpt-4o": 1.2,
            "claude-3-5-sonnet": 1.25,
            "gemini-1-5-pro": 1.15,
            "deepseek-v3": 1.1,
            "llama-3-70b": 1.0,
            "mock-model": 1.0,
        }

    def compute_consensus(
        self,
        asset: str,
        predictions: List[ModelPrediction],
    ) -> MultiModelConsensusResult:
        """Compute mathematically rigorous consensus across model predictions."""
        if not predictions:
            return MultiModelConsensusResult(
                asset=asset,
                final_vote=ModelVote.NEUTRAL,
                consensus_score=50.0,
                weighted_confidence=0.50,
                disagreement_index=0.0,
                uncertainty_entropy=0.0,
                is_consensus_achieved=False,
                participating_models_count=0,
                model_predictions=[],
            )

        total_weight = 0.0
        vote_weights: Dict[ModelVote, float] = {
            ModelVote.BULLISH: 0.0,
            ModelVote.BEARISH: 0.0,
            ModelVote.NEUTRAL: 0.0,
        }
        weighted_conf_sum = 0.0

        for pred in predictions:
            weight = self.model_weights.get(pred.model_name, 1.0)
            # Weight is scaled by model's individual confidence
            effective_weight = weight * pred.confidence
            vote_weights[pred.vote] += effective_weight
            weighted_conf_sum += pred.confidence * weight
            total_weight += weight

        # Normalize vote probabilities
        sum_effective = sum(vote_weights.values())
        prob_dist = {
            v: (w / sum_effective) if sum_effective > 0 else 0.333
            for v, w in vote_weights.items()
        }

        # Calculate Shannon Entropy
        entropy = -sum(
            p * math.log2(p) for p in prob_dist.values() if p > 1e-6
        )

        # Bullish vs Bearish score (0 to 100)
        # 50 = Neutral, 100 = 100% Bullish, 0 = 100% Bearish
        bull_pct = prob_dist[ModelVote.BULLISH]
        bear_pct = prob_dist[ModelVote.BEARISH]
        consensus_score = round(50.0 + ((bull_pct - bear_pct) * 50.0), 1)

        # Disagreement index (dispersion from unanimity)
        max_prob = max(prob_dist.values())
        disagreement_index = round(1.0 - max_prob, 3)

        avg_confidence = round(weighted_conf_sum / max(total_weight, 1e-4), 2)

        # Consensus Gate Verification
        is_achieved = False
        final_vote = ModelVote.NEUTRAL

        if consensus_score >= self.consensus_threshold and entropy <= self.max_entropy_allowed:
            final_vote = ModelVote.BULLISH
            is_achieved = True
        elif consensus_score <= (100.0 - self.consensus_threshold) and entropy <= self.max_entropy_allowed:
            final_vote = ModelVote.BEARISH
            is_achieved = True

        return MultiModelConsensusResult(
            asset=asset,
            final_vote=final_vote,
            consensus_score=consensus_score,
            weighted_confidence=avg_confidence,
            disagreement_index=disagreement_index,
            uncertainty_entropy=round(entropy, 3),
            is_consensus_achieved=is_achieved,
            participating_models_count=len(predictions),
            model_predictions=predictions,
        )

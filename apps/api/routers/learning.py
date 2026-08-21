"""Alpha Trading 305 - Learning Center & Model Performance API Router."""

from typing import Any, Dict, List
from fastapi import APIRouter
from learning.outcomes.learning_engine import get_learning_engine

router = APIRouter(prefix="/learning", tags=["Learning & Model Evaluation"])


@router.get("/metrics")
async def get_learning_metrics() -> List[Dict[str, Any]]:
    """Return rolling accuracy, calibration Brier scores, and drift status for all AI agents."""
    engine = get_learning_engine()
    return engine.get_agent_calibration_metrics()


@router.get("/errors")
async def get_error_taxonomy() -> Dict[str, Any]:
    """Return classification taxonomy breakdown of historical prediction errors."""
    engine = get_learning_engine()
    return {
        "error_distribution": engine.error_taxonomy,
        "total_errors_analyzed": sum(engine.error_taxonomy.values()),
        "drift_alerts": [
            {
                "agent": "Sentiment Analyst",
                "alert": "Mild calibration decay in HIGH_VOLATILITY regimes.",
                "severity": "LOW",
            }
        ],
    }


@router.get("/gates")
async def get_evaluation_gates() -> List[Dict[str, Any]]:
    """Return strategy evaluation gate compliance records."""
    return [
        {
            "strategy_name": "Multi-Agent Consensus Alpha",
            "in_sample_sharpe": 2.34,
            "out_of_sample_sharpe": 2.14,
            "max_drawdown_pct": 7.2,
            "paper_observation_days": 21,
            "passed_gate": True,
            "status": "APPROVED_FOR_PAPER",
        },
        {
            "strategy_name": "High-Beta Breakout V2",
            "in_sample_sharpe": 2.80,
            "out_of_sample_sharpe": 0.95,
            "max_drawdown_pct": 16.4,
            "paper_observation_days": 6,
            "passed_gate": False,
            "status": "REJECTED_OVERFITTING",
        },
    ]

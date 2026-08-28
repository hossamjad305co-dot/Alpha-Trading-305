"""Alpha Trading 305 - Strategy x Regime Conditional Activation Matrix.

Maps historical strategy performance across the 11 macroeconomic regimes to conditionally
activate, scale, or restrict strategies based on the current detected macro environment.
"""

from typing import Any, Dict, List, Optional, Tuple
from pydantic import BaseModel
from core.regime.regime_selector import MarketRegime


class StrategyRegimePerformance(BaseModel):
    strategy_id: str
    strategy_name: str
    market_id: str
    optimal_regimes: List[str]
    restricted_regimes: List[str]
    historical_sharpe_by_regime: Dict[str, float]
    activation_weight: float = 1.0  # 0.0 (Paused) to 1.5 (Aggressive)


class RegimeStrategyMatrixEngine:
    """Evaluates and manages Strategy x Regime conditional activation weights."""

    def __init__(self):
        self.strategy_matrices: Dict[str, StrategyRegimePerformance] = {
            "strat-fx-momentum": StrategyRegimePerformance(
                strategy_id="strat-fx-momentum",
                strategy_name="Forex Session Momentum",
                market_id="FOREX",
                optimal_regimes=["TRENDING", "RISK_ON", "EVENT_DRIVEN"],
                restricted_regimes=["RANGE_BOUND", "LOW_VOLATILITY"],
                historical_sharpe_by_regime={"TRENDING": 2.85, "RANGE_BOUND": 0.85, "HIGH_VOLATILITY": 2.10, "RISK_OFF": 1.95},
                activation_weight=1.2,
            ),
            "strat-fx-carry": StrategyRegimePerformance(
                strategy_id="strat-fx-carry",
                strategy_name="Forex Macro Carry",
                market_id="FOREX",
                optimal_regimes=["LOW_VOLATILITY", "RISK_ON", "RANGE_BOUND"],
                restricted_regimes=["HIGH_VOLATILITY", "CRISIS"],
                historical_sharpe_by_regime={"LOW_VOLATILITY": 3.10, "HIGH_VOLATILITY": -0.40, "CRISIS": -1.20, "TRENDING": 1.70},
                activation_weight=1.0,
            ),
            "strat-crypto-funding": StrategyRegimePerformance(
                strategy_id="strat-crypto-funding",
                strategy_name="Crypto Perp Funding Arbitrage",
                market_id="CRYPTO",
                optimal_regimes=["HIGH_VOLATILITY", "TRENDING", "EVENT_DRIVEN"],
                restricted_regimes=["LOW_VOLATILITY"],
                historical_sharpe_by_regime={"HIGH_VOLATILITY": 3.20, "TRENDING": 2.60, "LOW_VOLATILITY": 1.10, "CRISIS": 2.40},
                activation_weight=1.3,
            ),
            "strat-equity-quality": StrategyRegimePerformance(
                strategy_id="strat-equity-quality",
                strategy_name="Equity High ROIC Quality Compounders",
                market_id="EQUITIES",
                optimal_regimes=["RISK_ON", "TRENDING", "MACRO_TRANSITION", "LOW_VOLATILITY"],
                restricted_regimes=["CRISIS"],
                historical_sharpe_by_regime={"TRENDING": 2.95, "RISK_ON": 3.15, "LOW_VOLATILITY": 2.80, "CRISIS": 0.90},
                activation_weight=1.2,
            ),
            "strat-opt-iron-condor": StrategyRegimePerformance(
                strategy_id="strat-opt-iron-condor",
                strategy_name="Defined-Risk Iron Condor",
                market_id="OPTIONS",
                optimal_regimes=["RANGE_BOUND", "LOW_VOLATILITY", "HIGH_VOLATILITY"],
                restricted_regimes=["CRISIS", "EVENT_DRIVEN"],
                historical_sharpe_by_regime={"RANGE_BOUND": 3.40, "LOW_VOLATILITY": 3.25, "HIGH_VOLATILITY": 2.70, "CRISIS": 0.40},
                activation_weight=1.25,
            ),
            "strat-bonds-curve-steepener": StrategyRegimePerformance(
                strategy_id="strat-bonds-curve-steepener",
                strategy_name="US Treasury 2Y/10Y Curve Steepener",
                market_id="BONDS",
                optimal_regimes=["MACRO_TRANSITION", "RISK_OFF", "CRISIS"],
                restricted_regimes=["RISK_ON"],
                historical_sharpe_by_regime={"MACRO_TRANSITION": 3.05, "CRISIS": 3.20, "RISK_OFF": 2.80, "RISK_ON": 1.10},
                activation_weight=1.2,
            ),
        }

    def evaluate_strategy_activation(self, strategy_id: str, current_regime: MarketRegime) -> Dict[str, Any]:
        """Compute regime-adjusted activation weight and recommendation."""
        perf = self.strategy_matrices.get(strategy_id)
        if not perf:
            return {"strategy_id": strategy_id, "activation_weight": 1.0, "status": "ACTIVE_STANDARD"}

        regime_str = current_regime.value if hasattr(current_regime, "value") else str(current_regime)

        if regime_str in perf.optimal_regimes:
            return {
                "strategy_id": strategy_id,
                "activation_weight": 1.25,
                "status": "OPTIMAL_ACTIVE",
                "historical_sharpe": perf.historical_sharpe_by_regime.get(regime_str, 2.5),
            }
        elif regime_str in perf.restricted_regimes:
            return {
                "strategy_id": strategy_id,
                "activation_weight": 0.4,
                "status": "RESTRICTED_SCALED_DOWN",
                "historical_sharpe": perf.historical_sharpe_by_regime.get(regime_str, 0.5),
            }

        return {
            "strategy_id": strategy_id,
            "activation_weight": 1.0,
            "status": "ACTIVE_NEUTRAL",
            "historical_sharpe": perf.historical_sharpe_by_regime.get(regime_str, 2.0),
        }


_regime_strategy_matrix_instance = RegimeStrategyMatrixEngine()


def get_regime_strategy_matrix() -> RegimeStrategyMatrixEngine:
    """Singleton accessor for RegimeStrategyMatrixEngine."""
    global _regime_strategy_matrix_instance
    return _regime_strategy_matrix_instance

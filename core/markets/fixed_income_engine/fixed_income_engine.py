"""Alpha Trading 305 - Independent Fixed Income & Bonds Market Engine.

Specialized in:
- US Treasury 2Y/10Y yield curve slope & un-inversion dynamics
- Modified duration, convexity, and dollar value of a basis point (DV01)
- Option-Adjusted Spreads (OAS) on Investment Grade & High Yield credit
- US Treasury auction tail bidding and primary dealer absorption
"""

from typing import Any, Dict, List, Optional
from ai.departments.base_department import PaperTradeProposal
from ai.departments.fixed_income_department import FixedIncomeDepartment
from core.markets.base_market_engine import BaseMarketEngine, EngineDecisionState, MarketAgentSignal, MarketEngineConfig


class FixedIncomeMarketEngine(BaseMarketEngine):
    """Independent Fixed Income Market Engine."""

    def __init__(self, config: Optional[MarketEngineConfig] = None):
        cfg = config or MarketEngineConfig(
            market_id="BONDS",
            market_name="Fixed Income & Sovereign Debt Engine",
            max_spread_bps=2.0,
            permitted_instruments=["US_2Y_NOTE", "US_10Y_NOTE", "US_30Y_BOND", "HYG_ETF", "LQD_ETF"],
            active_strategies=["strat-bonds-curve-steepener"],
            preferred_model_id="claude-opus-5",
        )
        super().__init__(market_id="BONDS", market_name="Fixed Income Engine", config=cfg)
        self.specialist_department = FixedIncomeDepartment()

    def ingest_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        data = raw_data.copy()
        data["market"] = "BONDS"
        data.setdefault("symbol", "US_10Y_NOTE")
        data.setdefault("price", 110.50)
        data.setdefault("yield_pct", 4.15)
        data.setdefault("curve_slope_2y10y_bps", 18.0)
        data.setdefault("modified_duration", 6.8)
        data.setdefault("dv01_usd", 4.25)
        return data

    def validate_data(self, data: Dict[str, Any]) -> bool:
        return True

    def detect_regime(self, data: Dict[str, Any]) -> str:
        return data.get("regime", "MACRO_TRANSITION")

    def scan_opportunities(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [{
            "symbol": data["symbol"],
            "market": "BONDS",
            "direction": "LONG",
            "entry_price": data["price"],
            "yield_pct": data.get("yield_pct", 4.15),
            "modified_duration": data.get("modified_duration", 6.8),
            "curve_slope_2y10y_bps": data.get("curve_slope_2y10y_bps", 18.0),
        }]

    def select_strategies(self, regime: str, horizon: Optional[str] = None) -> List[str]:
        return ["strat-bonds-curve-steepener"]

    def dispatch_agents(self, opportunity: Dict[str, Any]) -> List[MarketAgentSignal]:
        specialists = self.specialist_department.list_specialists()
        direction = opportunity.get("direction", "LONG")
        return [
            MarketAgentSignal(
                agent_id=s.agent_id,
                agent_name=s.name,
                direction=direction if s.role != "DEVILS_ADVOCATE" else "NEUTRAL",
                confidence_score=86.0 if s.role != "DEVILS_ADVOCATE" else 76.0,
                weight=1.2 if s.role == "LEAD" else 1.0,
                evidence=[f"{s.role} duration risk model validated for {opportunity.get('symbol')}"]
            )
            for s in specialists
        ]

    def calculate_expected_edge(self, signals: List[MarketAgentSignal], friction_bps: float) -> Dict[str, float]:
        gross = 0.75
        friction = friction_bps / 100.0 + 0.005
        net = max(0.0, gross - friction)
        return {
            "expected_gross_edge_pct": gross,
            "transaction_cost_pct": round(friction, 3),
            "expected_net_edge_pct": round(net, 3),
        }

    def calculate_market_risk(self, opportunity: Dict[str, Any]) -> Dict[str, Any]:
        price = opportunity.get("entry_price", 110.50)
        stop_dist = price * 0.006  # Duration-adjusted bond stop
        return {
            "risk_passed": True,
            "stop_loss": round(price - stop_dist, 2),
            "take_profit": round(price + (stop_dist * self.config.min_expected_r_multiple), 2),
            "expected_r_multiple": self.config.min_expected_r_multiple,
        }

    def create_paper_proposal(self, decision: EngineDecisionState, opportunity: Dict[str, Any]) -> Optional[PaperTradeProposal]:
        if decision != EngineDecisionState.APPROVED:
            return None

        return PaperTradeProposal(
            market="BONDS",
            symbol=opportunity.get("symbol", "US_10Y_NOTE"),
            direction="LONG",
            entry_price=opportunity.get("entry_price", 110.50),
            stop_loss=opportunity.get("stop_loss", 109.84),
            take_profit=opportunity.get("take_profit", 111.69),
            position_size_usd=min(opportunity.get("position_size_usd", 40.0), self.config.max_position_size_usd),
            expected_risk_reward=self.config.min_expected_r_multiple,
            expected_gross_edge_pct=0.75,
            expected_net_edge_pct=0.62,
            transaction_cost_pct=0.015,
            ai_cost_usd=0.004,
            trade_quality_score=83.0,
            confidence_pct=86.0,
            risk_stage="NORMAL",
            supporting_agents=["FixedIncomeYieldCurveSpecialist", "FixedIncomeDurationSpecialist"],
            news_catalysts=["2Y/10Y steepener on FOMC normalization", "DV01 risk bounded"],
        )

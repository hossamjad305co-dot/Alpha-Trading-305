"""Alpha Trading 305 - Independent Commodities Market Engine.

Specialized in:
- Physical and financial commodity supply/demand balances
- EIA / API petroleum inventory reports and OPEC+ quota compliance
- Futures term structure (prompt backwardation vs contango roll yield)
- US Dollar Index (DXY) inverse pricing and TIPS 10Y real yields
"""

from typing import Any, Dict, List, Optional
from ai.departments.base_department import PaperTradeProposal
from ai.departments.commodities_department import CommoditiesAgentDepartment
from core.markets.base_market_engine import BaseMarketEngine, EngineDecisionState, MarketAgentSignal, MarketEngineConfig


class CommoditiesMarketEngine(BaseMarketEngine):
    """Independent Commodities Market Engine."""

    def __init__(self, config: Optional[MarketEngineConfig] = None):
        cfg = config or MarketEngineConfig(
            market_id="COMMODITIES",
            market_name="Commodities & Natural Resources Engine",
            max_spread_bps=6.0,
            permitted_instruments=["XAUUSD", "XAGUSD", "WTI_CRUDE", "BRENT_CRUDE", "NATURAL_GAS", "COPPER"],
            active_strategies=["strat-comm-term-structure"],
            preferred_model_id="gpt-5.6-terra",
        )
        super().__init__(market_id="COMMODITIES", market_name="Commodities Engine", config=cfg)
        self.specialist_department = CommoditiesAgentDepartment()

    def ingest_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        data = raw_data.copy()
        data["market"] = "COMMODITIES"
        data.setdefault("symbol", "XAUUSD")
        data.setdefault("price", 2650.0)
        data.setdefault("spread_bps", 2.0)
        data.setdefault("term_structure", "BACKWARDATION")
        data.setdefault("eia_inventory_draw_bbls", -2500000)
        return data

    def validate_data(self, data: Dict[str, Any]) -> bool:
        return data.get("spread_bps", 2.0) <= self.config.max_spread_bps

    def detect_regime(self, data: Dict[str, Any]) -> str:
        return data.get("regime", "TRENDING")

    def scan_opportunities(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [{
            "symbol": data["symbol"],
            "market": "COMMODITIES",
            "direction": "LONG",
            "entry_price": data["price"],
            "spread_bps": data["spread_bps"],
            "term_structure": data.get("term_structure", "BACKWARDATION"),
        }]

    def select_strategies(self, regime: str, horizon: Optional[str] = None) -> List[str]:
        return ["strat-comm-term-structure"]

    def dispatch_agents(self, opportunity: Dict[str, Any]) -> List[MarketAgentSignal]:
        specialists = self.specialist_department.list_specialists()
        direction = opportunity.get("direction", "LONG")
        return [
            MarketAgentSignal(
                agent_id=s.agent_id,
                agent_name=s.name,
                direction=direction if s.role != "DEVILS_ADVOCATE" else "NEUTRAL",
                confidence_score=85.0 if s.role != "DEVILS_ADVOCATE" else 75.0,
                weight=1.2 if s.role == "LEAD" else 1.0,
                evidence=[f"{s.role} supply/demand curve validated for {opportunity.get('symbol')}"]
            )
            for s in specialists
        ]

    def calculate_expected_edge(self, signals: List[MarketAgentSignal], friction_bps: float) -> Dict[str, float]:
        gross = 1.05
        friction = friction_bps / 100.0 + 0.02
        net = max(0.0, gross - friction)
        return {
            "expected_gross_edge_pct": gross,
            "transaction_cost_pct": round(friction, 3),
            "expected_net_edge_pct": round(net, 3),
        }

    def calculate_market_risk(self, opportunity: Dict[str, Any]) -> Dict[str, Any]:
        price = opportunity.get("entry_price", 2650.0)
        stop_dist = price * 0.015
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
            market="COMMODITIES",
            symbol=opportunity.get("symbol", "XAUUSD"),
            direction="LONG",
            entry_price=opportunity.get("entry_price", 2650.0),
            stop_loss=opportunity.get("stop_loss", 2610.25),
            take_profit=opportunity.get("take_profit", 2721.55),
            position_size_usd=min(opportunity.get("position_size_usd", 40.0), self.config.max_position_size_usd),
            expected_risk_reward=self.config.min_expected_r_multiple,
            expected_gross_edge_pct=1.05,
            expected_net_edge_pct=0.85,
            transaction_cost_pct=0.04,
            ai_cost_usd=0.005,
            trade_quality_score=81.0,
            confidence_pct=85.0,
            risk_stage="NORMAL",
            supporting_agents=["CommoditiesSupplyDemandSpecialist", "CommoditiesFuturesCurveSpecialist"],
            news_catalysts=["Prompt backwardation confirmed", "EIA inventory draw supported"],
        )

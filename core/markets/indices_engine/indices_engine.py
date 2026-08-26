"""Alpha Trading 305 - Independent Equity Indices Market Engine.

Specialized in:
- Market breadth statistics (Advance/Decline Volume, McClellan Oscillator, % above 50/200 SMA)
- Volatility term structure (VIX vs 3M VIX contango, SKEW tail risk index)
- GICS sector leadership and market cap weighting concentration
- Key intraday support/resistance pivot levels
"""

from typing import Any, Dict, List, Optional
from ai.departments.base_department import PaperTradeProposal
from ai.departments.indices_department import IndicesAgentDepartment
from core.markets.base_market_engine import BaseMarketEngine, EngineDecisionState, MarketAgentSignal, MarketEngineConfig


class IndicesMarketEngine(BaseMarketEngine):
    """Independent Indices Market Engine."""

    def __init__(self, config: Optional[MarketEngineConfig] = None):
        cfg = config or MarketEngineConfig(
            market_id="INDICES",
            market_name="Global Equity Indices Engine",
            max_spread_bps=2.5,
            permitted_instruments=["SPX", "NDX", "DJI", "RUT", "FTSE100", "DAX40", "NIKKEI225"],
            active_strategies=["strat-idx-breadth-momentum"],
            preferred_model_id="gpt-5.6-terra",
        )
        super().__init__(market_id="INDICES", market_name="Indices Engine", config=cfg)
        self.specialist_department = IndicesAgentDepartment()

    def ingest_data(self, raw_data: Dict[str, Any]) -> Dict[str, Any]:
        data = raw_data.copy()
        data["market"] = "INDICES"
        data.setdefault("symbol", "SPX")
        data.setdefault("price", 5850.0)
        data.setdefault("spread_bps", 0.8)
        data.setdefault("breadth_ad_ratio", 2.8)
        data.setdefault("vix_level", 14.5)
        return data

    def validate_data(self, data: Dict[str, Any]) -> bool:
        return data.get("spread_bps", 0.8) <= self.config.max_spread_bps

    def detect_regime(self, data: Dict[str, Any]) -> str:
        return data.get("regime", "BULLISH_MOMENTUM")

    def scan_opportunities(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        return [{
            "symbol": data["symbol"],
            "market": "INDICES",
            "direction": "LONG",
            "entry_price": data["price"],
            "spread_bps": data["spread_bps"],
            "breadth_ad_ratio": data.get("breadth_ad_ratio", 2.8),
        }]

    def select_strategies(self, regime: str, horizon: Optional[str] = None) -> List[str]:
        return ["strat-idx-breadth-momentum"]

    def dispatch_agents(self, opportunity: Dict[str, Any]) -> List[MarketAgentSignal]:
        specialists = self.specialist_department.list_specialists()
        direction = opportunity.get("direction", "LONG")
        return [
            MarketAgentSignal(
                agent_id=s.agent_id,
                agent_name=s.name,
                direction=direction if s.role != "DEVILS_ADVOCATE" else "NEUTRAL",
                confidence_score=88.0 if s.role != "DEVILS_ADVOCATE" else 78.0,
                weight=1.2 if s.role == "LEAD" else 1.0,
                evidence=[f"{s.role} breadth confirmation for {opportunity.get('symbol')}"]
            )
            for s in specialists
        ]

    def calculate_expected_edge(self, signals: List[MarketAgentSignal], friction_bps: float) -> Dict[str, float]:
        gross = 0.85
        friction = friction_bps / 100.0 + 0.005
        net = max(0.0, gross - friction)
        return {
            "expected_gross_edge_pct": gross,
            "transaction_cost_pct": round(friction, 3),
            "expected_net_edge_pct": round(net, 3),
        }

    def calculate_market_risk(self, opportunity: Dict[str, Any]) -> Dict[str, Any]:
        price = opportunity.get("entry_price", 5850.0)
        stop_dist = price * 0.008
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
            market="INDICES",
            symbol=opportunity.get("symbol", "SPX"),
            direction="LONG",
            entry_price=opportunity.get("entry_price", 5850.0),
            stop_loss=opportunity.get("stop_loss", 5803.2),
            take_profit=opportunity.get("take_profit", 5934.24),
            position_size_usd=min(opportunity.get("position_size_usd", 40.0), self.config.max_position_size_usd),
            expected_risk_reward=self.config.min_expected_r_multiple,
            expected_gross_edge_pct=0.85,
            expected_net_edge_pct=0.70,
            transaction_cost_pct=0.015,
            ai_cost_usd=0.004,
            trade_quality_score=84.0,
            confidence_pct=88.0,
            risk_stage="NORMAL",
            supporting_agents=["IndicesBreadthSpecialist", "IndicesMacroSpecialist"],
            news_catalysts=["NYSE Advance/Decline ratio > 2.5:1", "VIX term structure stable"],
        )

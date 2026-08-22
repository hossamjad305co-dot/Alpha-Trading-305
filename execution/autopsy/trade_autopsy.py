"""Alpha Trading 305 - Post-Trade Autopsy & Mistake Taxonomy Engine.

Conducts automated forensic post-mortems on closed paper and live trades:
- Thesis & Catalyst validation
- Regime alignment analysis
- Slippage & execution timing efficiency
- Position sizing critique
- Mistake taxonomy classification
- Vector Memory synchronization for continuous reinforcement learning
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
import uuid
from pydantic import BaseModel, Field
from ai.memory.qdrant_memory import QdrantVectorMemory, vector_memory


class MistakeCategory(str, Enum):
    """Forensic mistake taxonomy."""
    NONE = "NONE"
    FOMO_ENTRY = "FOMO_ENTRY"
    EARLY_EXIT = "EARLY_EXIT"
    LATE_EXIT = "LATE_EXIT"
    REGIME_MISMATCH = "REGIME_MISMATCH"
    SLIPPAGE_DRAG = "SLIPPAGE_DRAG"
    OVERSIZED_POSITION = "OVERSIZED_POSITION"
    UNEXPECTED_CATALYST = "UNEXPECTED_CATALYST"
    STOP_LOSS_TOO_TIGHT = "STOP_LOSS_TOO_TIGHT"
    EXECUTION_FLAWLESS = "EXECUTION_FLAWLESS"


class TradeAutopsyReport(BaseModel):
    """Structured forensic report on a closed trade."""
    autopsy_id: str
    symbol: str
    strategy_id: str
    realized_pnl: float
    realized_pnl_pct: float
    holding_period_minutes: float
    thesis_validated: bool
    regime_matched: bool
    slippage_cost_usd: float
    mistake_category: MistakeCategory
    lesson_learned: str
    recommendations: List[str]
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class PostTradeAutopsyEngine:
    """Automated forensic autopsy generator."""

    def __init__(self, memory_store: Optional[QdrantVectorMemory] = None):
        self.memory_store = memory_store or vector_memory

    def analyze_trade(
        self,
        symbol: str,
        strategy_id: str,
        entry_price: float,
        exit_price: float,
        quantity: float,
        side: str = "BUY",
        slippage_pct: float = 0.0005,
        intended_regime: str = "BULL_TRENDING",
        actual_regime: str = "BULL_TRENDING",
        initial_thesis: str = "Momentum breakout expected on strong earnings catalyst",
        holding_time_minutes: float = 60.0,
    ) -> TradeAutopsyReport:
        """Perform deep forensic autopsy and persist lesson into vector memory."""
        is_long = side.upper() in ["BUY", "LONG"]
        gross_return_pct = ((exit_price - entry_price) / entry_price) * 100.0 if is_long else ((entry_price - exit_price) / entry_price) * 100.0
        slippage_cost = quantity * entry_price * slippage_pct * 2.0
        realized_pnl = (quantity * (exit_price - entry_price) if is_long else quantity * (entry_price - exit_price)) - slippage_cost
        realized_pnl_pct = gross_return_pct - (slippage_pct * 200.0)

        thesis_validated = gross_return_pct > 0.0
        regime_matched = intended_regime == actual_regime

        # Classify Mistake Category
        if realized_pnl > 0 and regime_matched:
            mistake = MistakeCategory.EXECUTION_FLAWLESS
            lesson = f"Flawless execution on {symbol}: {strategy_id} aligned with {actual_regime} regime yielding {realized_pnl_pct:+.2f}%."
            recs = ["Maintain current risk sizing", "Log winning setup to vector memory"]
        elif not regime_matched:
            mistake = MistakeCategory.REGIME_MISMATCH
            lesson = f"Regime mismatch on {symbol}: Strategy designed for {intended_regime} but market was in {actual_regime}."
            recs = ["Wait for regime confirmation before scaling position", "Require higher HMM detector probability"]
        elif gross_return_pct < -3.0:
            mistake = MistakeCategory.STOP_LOSS_TOO_TIGHT if holding_time_minutes < 15 else MistakeCategory.UNEXPECTED_CATALYST
            lesson = f"Loss on {symbol}: Adverse price movement triggered stop loss ({gross_return_pct:.2f}%)."
            recs = ["Re-calibrate ATR multiplier on stops", "Verify macro news feed prior to entry"]
        elif slippage_cost > (abs(realized_pnl) * 0.30):
            mistake = MistakeCategory.SLIPPAGE_DRAG
            lesson = f"Slippage drag on {symbol}: Total transaction costs ($ {slippage_cost:.2f}) eroded trade profitability."
            recs = ["Use passive limit orders only", "Avoid trading during high spread market sessions"]
        else:
            mistake = MistakeCategory.NONE
            lesson = f"Standard trade closed on {symbol} with PnL {realized_pnl:+.2f} USD."
            recs = ["Review journal logs"]

        autopsy_id = f"autopsy-{uuid.uuid4().hex[:8]}"

        report = TradeAutopsyReport(
            autopsy_id=autopsy_id,
            symbol=symbol,
            strategy_id=strategy_id,
            realized_pnl=round(realized_pnl, 2),
            realized_pnl_pct=round(realized_pnl_pct, 2),
            holding_period_minutes=holding_time_minutes,
            thesis_validated=thesis_validated,
            regime_matched=regime_matched,
            slippage_cost_usd=round(slippage_cost, 2),
            mistake_category=mistake,
            lesson_learned=lesson,
            recommendations=recs,
        )

        # Store in Qdrant Vector Memory
        self.memory_store.store_memory(
            memory_id=autopsy_id,
            symbol=symbol,
            strategy_id=strategy_id,
            market_regime=actual_regime,
            trade_pnl=realized_pnl,
            trade_pnl_pct=realized_pnl_pct,
            lesson_learned=lesson,
            mistake_category=mistake.value,
            metadata={"initial_thesis": initial_thesis, "recommendations": recs},
        )

        return report

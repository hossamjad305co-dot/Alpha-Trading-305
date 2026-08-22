"""Alpha Trading 305 - Canonical Quantitative Strategy Signal Schema.

Standardizes all signals emitted by quantitative, statistical, and AI-hybrid strategies.
Enforces the mandatory bridge: StrategySignal -> TradeProposal -> Pre-Trade Risk Engine.
"""

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, Optional
import uuid
from pydantic import BaseModel, Field
from core.schemas.proposals import ProposalOrderType, ProposalSide, TradeProposal


class SignalDirection(str, Enum):
    """Direction of the generated quantitative signal."""
    BUY = "BUY"
    SELL = "SELL"
    FLAT = "FLAT"


class StrategySignal(BaseModel):
    """Canonical standardized signal schema emitted by all trading strategies."""

    signal_id: str = Field(default_factory=lambda: f"sig-{uuid.uuid4().hex[:10]}")
    strategy_id: str = Field(..., description="Unique strategy identifier (e.g. STRAT-MOM-01)")
    strategy_name: str = Field(default="Quantitative Strategy")
    symbol: str = Field(..., description="Normalized asset ticker (e.g. AAPL, BTC/USDT)")
    asset_class: str = Field(default="EQUITY", description="EQUITY | ETF | CRYPTO | FX | COMMODITY")
    sector: Optional[str] = Field(default=None)
    direction: SignalDirection = Field(..., description="BUY | SELL | FLAT")
    entry_price: float = Field(..., gt=0.0, description="Suggested reference entry price")
    stop_price: Optional[float] = Field(default=None, gt=0.0, description="Protective stop-loss price")
    target_price: Optional[float] = Field(default=None, gt=0.0, description="Profit target price")
    confidence: float = Field(default=0.80, ge=0.0, le=1.0, description="Signal conviction score (0.0 to 1.0)")
    expected_return: float = Field(default=0.03, description="Expected return e.g. 0.03 for 3%")
    expected_risk: float = Field(default=0.015, description="Estimated downside risk e.g. 0.015 for 1.5%")
    regime: str = Field(default="SIDEWAYS_LOW_VOL", description="Market regime under which signal was generated")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Strategy-specific indicator values and telemetry")
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_trade_proposal(
        self,
        account_id: str = "acc-main-default",
        quantity: float = 1.0,
        order_type: ProposalOrderType = ProposalOrderType.LIMIT,
    ) -> Optional[TradeProposal]:
        """Convert strategy signal into a TradeProposal for Pre-Trade Risk Engine evaluation.

        Returns None if direction is FLAT (no order generated).
        """
        if self.direction == SignalDirection.FLAT:
            return None

        side = ProposalSide.BUY if self.direction == SignalDirection.BUY else ProposalSide.SELL

        return TradeProposal(
            proposal_id=f"prop-from-{self.signal_id}",
            strategy_id=self.strategy_id,
            account_id=account_id,
            symbol=self.symbol,
            asset_class=self.asset_class,
            sector=self.sector,
            side=side,
            order_type=order_type,
            quantity=quantity,
            limit_price=self.entry_price,
            stop_loss_price=self.stop_price,
            take_profit_price=self.target_price,
            expected_return=self.expected_return,
            expected_risk=self.expected_risk,
            confidence=self.confidence,
            regime=self.regime,
            metadata=self.metadata,
        )

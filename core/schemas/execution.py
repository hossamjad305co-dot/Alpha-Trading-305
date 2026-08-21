"""Alpha Trading 305 - Quant, Risk and Execution Schemas."""

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field
from core.domain.entities import OrderSide, OrderType, OrderStatus, RiskDecision


class TechnicalIndicatorsResponse(BaseModel):
    symbol: str
    timeframe: str
    sma_20: float
    sma_50: float
    sma_200: float
    ema_12: float
    ema_26: float
    rsi_14: float
    macd_line: float
    macd_signal: float
    macd_hist: float
    bollinger_upper: float
    bollinger_middle: float
    bollinger_lower: float
    atr_14: float
    adx_14: float
    supertrend: float
    supertrend_direction: str  # BULLISH | BEARISH


class FactorScoreResponse(BaseModel):
    symbol: str
    momentum_score: float
    value_score: float
    quality_score: float
    low_vol_score: float
    composite_factor: float


class RiskCheckRequest(BaseModel):
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: float
    limit_price: Optional[float] = None
    is_paper: bool = True


class RiskCheckResponse(BaseModel):
    decision: RiskDecision
    proposed_size: float
    approved_size: float
    asset: str
    reasons: List[str]
    violated_limits: List[str]
    portfolio_drawdown_pct: float
    var_95: float
    circuit_breaker_active: bool


class OrderSubmitRequest(BaseModel):
    symbol: str
    side: OrderSide
    order_type: OrderType = OrderType.MARKET
    quantity: float = Field(..., gt=0.0)
    limit_price: Optional[float] = None
    stop_price: Optional[float] = None
    is_paper: bool = True


class OrderResponse(BaseModel):
    id: str
    order_id: str
    symbol: str
    side: OrderSide
    order_type: OrderType
    quantity: float
    limit_price: Optional[float]
    stop_price: Optional[float]
    status: OrderStatus
    filled_quantity: float
    avg_fill_price: float
    is_paper: bool
    submitted_at: str


class PositionResponse(BaseModel):
    id: str
    symbol: str
    side: str
    quantity: float
    entry_price: float
    current_price: float
    unrealized_pnl: float
    realized_pnl: float
    pnl_pct: float
    is_paper: bool
    updated_at: str


class PortfolioSummaryResponse(BaseModel):
    total_equity: float
    cash: float
    margin_used: float
    unrealized_pnl: float
    realized_pnl: float
    total_pnl_pct: float
    positions_count: int
    is_paper: bool
    live_execution_enabled: bool
    currency: str = "USD"


class BacktestRequest(BaseModel):
    strategy_name: str
    symbol: str
    start_date: str
    end_date: str
    initial_capital: float = 100000.0
    commission_pct: float = 0.001
    slippage_pct: float = 0.0005
    parameters: Dict[str, Any] = Field(default_factory=dict)


class BacktestResponse(BaseModel):
    run_id: str
    strategy_name: str
    symbol: str
    start_date: str
    end_date: str
    total_return_pct: float
    cagr_pct: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown_pct: float
    win_rate_pct: float
    profit_factor: float
    total_trades: int
    equity_curve: List[Dict[str, Any]]
    monthly_returns: List[Dict[str, Any]]
    metrics: Dict[str, Any]

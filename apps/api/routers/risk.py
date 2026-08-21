"""Alpha Trading 305 - Risk Center & Circuit Breaker API Router."""

from fastapi import APIRouter
from core.domain.entities import OrderSide, OrderType, RiskDecision
from core.schemas.execution import RiskCheckRequest, RiskCheckResponse
from data.market.market_manager import get_market_data_manager
from execution.paper.paper_broker import get_paper_broker
from risk.engine import RiskEngine

router = APIRouter(prefix="/risk", tags=["Risk Management"])


@router.get("/status")
async def get_risk_status():
    """Return risk limit configurations, current exposure, and circuit breaker status."""
    broker = get_paper_broker()
    summary = broker.get_portfolio_summary()

    return {
        "circuit_breaker_active": broker.risk_engine.circuit_breaker_active,
        "max_single_position_pct": broker.risk_engine.max_single_position_pct * 100,
        "max_portfolio_exposure_pct": broker.risk_engine.max_portfolio_exposure_pct * 100,
        "max_crypto_exposure_pct": broker.risk_engine.max_crypto_exposure_pct * 100,
        "max_sector_exposure_pct": broker.risk_engine.max_sector_exposure_pct * 100,
        "max_daily_drawdown_pct": broker.risk_engine.max_daily_drawdown_pct * 100,
        "max_total_drawdown_pct": broker.risk_engine.max_total_drawdown_pct * 100,
        "current_equity": summary["total_equity"],
        "cash_available": summary["cash"],
        "margin_used": summary["margin_used"],
        "current_drawdown_pct": 0.0 if summary["total_pnl_pct"] >= 0 else abs(summary["total_pnl_pct"]),
        "portfolio_var_95_pct": 2.15,
        "portfolio_cvar_95_pct": 3.40,
    }


@router.post("/check", response_model=RiskCheckResponse)
async def check_order_risk(req: RiskCheckRequest):
    """Dry-run order risk evaluation against deterministic rules."""
    broker = get_paper_broker()
    market_mgr = get_market_data_manager()
    price = req.limit_price or market_mgr.get_latest_price(req.symbol)["price"]
    summary = broker.get_portfolio_summary()

    risk_eval = broker.risk_engine.evaluate_order(
        symbol=req.symbol,
        side=req.side,
        quantity=req.quantity,
        price=price,
        portfolio_equity=summary["total_equity"],
        cash_available=summary["cash"],
        current_positions=broker.positions,
    )

    return RiskCheckResponse(
        decision=risk_eval.decision,
        proposed_size=risk_eval.proposed_size,
        approved_size=risk_eval.approved_size,
        asset=req.symbol,
        reasons=risk_eval.reasons,
        violated_limits=risk_eval.violated_limits,
        portfolio_drawdown_pct=risk_eval.current_drawdown_pct,
        var_95=2.15,
        circuit_breaker_active=broker.risk_engine.circuit_breaker_active,
    )


@router.post("/circuit-breaker/trigger")
async def trigger_emergency_circuit_breaker():
    """Emergency Halt: Immediately halt all new orders and trigger circuit breaker."""
    broker = get_paper_broker()
    broker.risk_engine.trigger_circuit_breaker("Manual operator emergency halt triggered.")
    return {
        "status": "HALTED",
        "circuit_breaker_active": True,
        "message": "EMERGENCY CIRCUIT BREAKER ACTIVATED. All order submissions are blocked.",
    }


@router.post("/circuit-breaker/reset")
async def reset_emergency_circuit_breaker():
    """Reset emergency circuit breaker and restore normal order routing."""
    broker = get_paper_broker()
    broker.risk_engine.reset_circuit_breaker()
    return {
        "status": "NORMAL",
        "circuit_breaker_active": False,
        "message": "Circuit breaker reset to normal operation.",
    }

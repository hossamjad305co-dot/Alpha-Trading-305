"""Alpha Trading 305 - Integrations API Router (n8n, LinkedIn, Notifications)."""

from typing import Any, Dict
from fastapi import APIRouter, HTTPException, Request
from consensus.engine import ConsensusEngine
from core.domain.entities import MarketRegime, StructuredAgentOutput
from integrations.linkedin.linkedin_service import get_linkedin_service
from integrations.n8n.webhook_handler import get_n8n_service
from integrations.notifications.notification_manager import get_notification_manager

router = APIRouter(prefix="/integrations", tags=["Integrations & Automation"])


# ==========================================
# n8n Automation Webhook Endpoints
# ==========================================

@router.post("/webhooks/news")
async def webhook_news_ingest(request: Request):
    """Webhook endpoint for n8n news ingestion."""
    service = get_n8n_service()
    body = await request.json()
    return await service.handle_news_webhook(body)


@router.post("/webhooks/daily-report")
async def webhook_daily_report():
    """Webhook endpoint for n8n scheduled daily reporting."""
    service = get_n8n_service()
    return await service.handle_daily_report_trigger()


# ==========================================
# LinkedIn Research Studio Endpoints
# ==========================================

@router.get("/linkedin/drafts")
async def list_linkedin_drafts():
    """List generated LinkedIn research drafts awaiting human review."""
    service = get_linkedin_service()
    if not service.drafts:
        # Generate initial sample draft
        consensus = ConsensusEngine().compute_consensus(
            asset="NVDA",
            agent_outputs=[
                StructuredAgentOutput(
                    agent="Technical Analyst", asset="NVDA", thesis="Bullish breakout confirmed above $128.",
                    bull_case="Volume expansion.", bear_case="Short term consolidation.", score=82.0, confidence=0.90,
                ),
            ],
            market_regime=MarketRegime.BULL_TRENDING,
        )
        service.generate_research_draft(consensus)
    return service.drafts


@router.post("/linkedin/drafts/generate")
async def generate_linkedin_draft(asset: str = "AAPL"):
    """Generate a new market commentary draft from current AI consensus."""
    service = get_linkedin_service()
    consensus = ConsensusEngine().compute_consensus(
        asset=asset,
        agent_outputs=[
            StructuredAgentOutput(
                agent="Fundamental Analyst", asset=asset, thesis=f"Constructive capital allocation in {asset}.",
                bull_case="Expanding operating leverage.", bear_case="Macro volatility.", score=78.0, confidence=0.85,
            ),
        ],
        market_regime=MarketRegime.SIDEWAYS_LOW_VOL,
    )
    return service.generate_research_draft(consensus)


@router.post("/linkedin/drafts/{draft_id}/approve")
async def approve_linkedin_draft(draft_id: str):
    """Explicit human approval gate for LinkedIn draft publication."""
    service = get_linkedin_service()
    try:
        return service.approve_draft(draft_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/linkedin/drafts/{draft_id}/publish")
async def publish_linkedin_draft(draft_id: str):
    """Publish approved draft (enforces zero auto-posting without explicit user approval)."""
    service = get_linkedin_service()
    try:
        return service.publish_draft(draft_id)
    except (ValueError, PermissionError) as e:
        raise HTTPException(status_code=400, detail=str(e))


# ==========================================
# Notification Endpoints
# ==========================================

@router.get("/notifications/history")
async def get_notification_history():
    """Return historical notification dispatch logs."""
    mgr = get_notification_manager()
    return mgr.notification_history


@router.post("/notifications/test")
async def send_test_notification(title: str = "Test Alert", message: str = "Alpha Trading 305 notification test."):
    """Send test alert across configured notification channels."""
    mgr = get_notification_manager()
    return await mgr.send_alert(title=title, message=message, severity="INFO", channel="ALL")

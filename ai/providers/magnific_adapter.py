"""Alpha Trading 305 - Magnific AI Visual Enhancement Adapter.

NOTE & STRICT ARCHITECTURAL INVARIANT:
Magnific AI is classified strictly as a specialized visual/image enhancement and upscaling provider.
It is NOT a general reasoning LLM, NOT a trading strategy engine, and has ZERO execution or risk authority.
It is strictly isolated to visual chart clarity enhancement, presentation reporting, and preprocessing
before passing to multimodal reasoning models.
"""

from datetime import datetime, timezone
import logging
import os
import time
from typing import Any, Dict, List, Optional
import httpx
from pydantic import BaseModel, Field

logger = logging.getLogger("alpha.ai.providers.magnific")

# Verified capabilities supported by Magnific API
VERIFIED_MAGNIFIC_CAPABILITIES = [
    "IMAGE_ENHANCEMENT",
    "UPSCALE",
    "IMAGE_PROCESSING",
    "VISUAL_CHART_ENHANCEMENT",
]

UNSUPPORTED_TASK_TYPES = [
    "RISK_DECISION",
    "TRADE_APPROVAL",
    "EXECUTION_AUTHORIZATION",
    "POSITION_SIZING",
    "KILL_SWITCH_CONTROL",
    "EXECUTION_POLICY_OVERRIDE",
    "BROKER_ACCESS",
    "TEXT_REASONING",
    "STRATEGY_GENERATION",
]


class MagnificCreditUsage(BaseModel):
    """Credit and operation telemetry for Magnific visual jobs."""
    provider: str = "magnific"
    operation: str  # UPSCALE | ENHANCE
    credits_used: int = 1
    estimated_cost: str = "PRICING DATA NOT VERIFIED"
    request_count: int = 1
    latency_ms: float = 0.0
    status: str = "COMPLETED"
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class VisualEnhancementResult(BaseModel):
    """Standard result structure for chart image enhancement."""
    source_chart_url: str
    enhanced_chart_url: Optional[str] = None
    upscale_factor: int = 2
    resolution: str = "1920x1080"
    operation: str = "VISUAL_CHART_ENHANCEMENT"
    credits_used: int = 1
    status: str = "COMPLETED"  # COMPLETED | FAILED | NOT_CONFIGURED
    is_simulated: bool = True
    error: Optional[str] = None
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class MagnificAdapter:
    """Magnific AI Visual Enhancement Adapter."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.magnific.ai/v1",
        timeout_sec: float = 45.0,
    ):
        self.api_key = api_key or os.getenv("MAGNIFIC_API_KEY")
        self.base_url = (os.getenv("MAGNIFIC_BASE_URL") or base_url).rstrip("/")
        self.timeout_sec = timeout_sec
        self.total_credits_used = 0
        self.total_operations_count = 0

    def validate_task_eligibility(self, task_type: str) -> bool:
        """Enforce strict task isolation preventing Magnific from executing reasoning/trading tasks."""
        if task_type.upper() in UNSUPPORTED_TASK_TYPES:
            raise ValueError(
                f"Task '{task_type}' is REJECTED. Magnific AI is strictly a visual processing provider "
                f"and is not eligible for reasoning, risk, strategy, or execution tasks."
            )
        return True

    async def enhance_chart_image(
        self,
        chart_image_path: str,
        upscale_factor: int = 2,
        prompt_guide: Optional[str] = None,
    ) -> VisualEnhancementResult:
        """Upscale or enhance visual clarity of a financial chart screenshot."""
        start_time = time.perf_counter()
        self.validate_task_eligibility("VISUAL_CHART_ENHANCEMENT")

        if not self.api_key:
            # Offline simulated enhancement
            latency = (time.perf_counter() - start_time) * 1000.0
            return VisualEnhancementResult(
                source_chart_url=chart_image_path,
                enhanced_chart_url=f"enhanced_{chart_image_path}",
                upscale_factor=upscale_factor,
                status="COMPLETED",
                is_simulated=True,
            )

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "image_url": chart_image_path,
            "scale": upscale_factor,
            "prompt": prompt_guide or "High resolution financial trading candlestick chart with crisp indicators",
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout_sec) as client:
                resp = await client.post(f"{self.base_url}/upscale", json=payload, headers=headers)
                latency = (time.perf_counter() - start_time) * 1000.0
                if resp.status_code == 200:
                    data = resp.json()
                    self.total_credits_used += 1
                    self.total_operations_count += 1
                    return VisualEnhancementResult(
                        source_chart_url=chart_image_path,
                        enhanced_chart_url=data.get("output_url", f"enhanced_{chart_image_path}"),
                        upscale_factor=upscale_factor,
                        status="COMPLETED",
                        is_simulated=False,
                    )
                else:
                    return VisualEnhancementResult(
                        source_chart_url=chart_image_path,
                        status="FAILED",
                        is_simulated=False,
                        error=f"HTTP {resp.status_code}: {resp.text[:100]}",
                    )
        except Exception as e:
            logger.warning(f"Magnific API call failed: {e}. Returning safe simulated result.")
            return VisualEnhancementResult(
                source_chart_url=chart_image_path,
                status="FAILED",
                is_simulated=False,
                error=str(e),
            )

    async def health_check(self) -> Dict[str, Any]:
        """Perform health check for Magnific API."""
        start = time.perf_counter()
        if not self.api_key:
            return {
                "status": "NOT_CONFIGURED",
                "provider": "magnific",
                "display_name": "Magnific AI",
                "category": "VISUAL_PROCESSING_SPECIALIST",
                "latency_ms": 0.0,
                "message": "PROVIDER NOT CONNECTED — API KEY REQUIRED",
                "is_in_execution_path": False,
                "verified_capabilities": VERIFIED_MAGNIFIC_CAPABILITIES,
            }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
        }
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(f"{self.base_url}/health", headers=headers)
                latency = (time.perf_counter() - start) * 1000.0
                if resp.status_code in [200, 204]:
                    return {
                        "status": "CONNECTED",
                        "provider": "magnific",
                        "display_name": "Magnific AI",
                        "category": "VISUAL_PROCESSING_SPECIALIST",
                        "latency_ms": round(latency, 2),
                        "is_in_execution_path": False,
                        "verified_capabilities": VERIFIED_MAGNIFIC_CAPABILITIES,
                    }
                else:
                    return {
                        "status": "DEGRADED",
                        "provider": "magnific",
                        "display_name": "Magnific AI",
                        "latency_ms": round(latency, 2),
                        "error": f"HTTP {resp.status_code}",
                        "is_in_execution_path": False,
                    }
        except Exception as e:
            latency = (time.perf_counter() - start) * 1000.0
            return {
                "status": "OFFLINE",
                "provider": "magnific",
                "display_name": "Magnific AI",
                "latency_ms": round(latency, 2),
                "error": str(e),
                "is_in_execution_path": False,
            }

    def get_telemetry(self) -> MagnificCreditUsage:
        """Return credit and usage metrics."""
        return MagnificCreditUsage(
            operation="UPSCALE_ENHANCE",
            credits_used=self.total_credits_used,
            request_count=self.total_operations_count,
        )

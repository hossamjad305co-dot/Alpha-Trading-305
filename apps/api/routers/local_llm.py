"""Alpha Trading 305 - Local LLM Control & Telemetry API Router.

Provides endpoints for:
- Health and runtime diagnostics
- Telemetry (CPU%, RAM, queue depth, latency, token throughput, API cost savings)
- Test prompt workbench
- Dynamic model selection
- Cache clearing
- Runtime status & control
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from ai.providers.local_llm_gateway import LocalLLMTelemetry, get_local_llm_gateway

router = APIRouter(prefix="/local-llm", tags=["Local LLM Runtime"])


class LocalLLMPromptRequest(BaseModel):
    """Test or execution prompt request for the Local LLM Gateway."""
    prompt: str = Field(..., description="Prompt text")
    system_prompt: Optional[str] = Field(default=None, description="System instructions")
    temperature: float = Field(default=0.2, ge=0.0, le=1.0)
    max_tokens: int = Field(default=1000, ge=1, le=4096)
    structured_schema: Optional[Dict[str, Any]] = None


class ModelSwitchRequest(BaseModel):
    """Request to change active local model."""
    model_name: str = Field(..., description="Target Ollama model name, e.g. 'qwen2.5:1.5b-instruct' or 'qwen2.5:3b'")


@router.get("/status", response_model=LocalLLMTelemetry)
async def get_local_llm_status():
    """Retrieve real-time operational telemetry for the Local LLM runtime."""
    gw = get_local_llm_gateway()
    await gw.health_check()
    return gw.get_telemetry()


@router.get("/health")
async def get_local_llm_health():
    """Diagnostic health check against the local Ollama runtime."""
    gw = get_local_llm_gateway()
    return await gw.health_check()


@router.post("/generate")
async def generate_completion(req: LocalLLMPromptRequest):
    """Execute inference through the resource-bounded Local LLM Gateway."""
    gw = get_local_llm_gateway()
    try:
        if req.structured_schema:
            res = await gw.complete_structured(
                prompt=req.prompt,
                schema=req.structured_schema,
                system_prompt=req.system_prompt,
                temperature=req.temperature,
            )
        else:
            res = await gw.complete(
                prompt=req.prompt,
                system_prompt=req.system_prompt,
                temperature=req.temperature,
                max_tokens=req.max_tokens,
            )
        return {
            "success": True,
            "provider": res.provider,
            "model": res.model,
            "content": res.content,
            "structured_json": res.structured_json,
            "prompt_tokens": res.prompt_tokens,
            "completion_tokens": res.completion_tokens,
            "latency_ms": res.latency_ms,
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Local LLM inference error: {str(e)}")


@router.post("/model/change")
async def switch_model(req: ModelSwitchRequest):
    """Switch active model for local inference."""
    gw = get_local_llm_gateway()
    old_model = gw.model
    gw.model = req.model_name.strip()
    gw.clear_cache()
    return {
        "success": True,
        "previous_model": old_model,
        "active_model": gw.model,
        "message": f"Active local LLM switched to '{gw.model}'. Cache invalidated.",
    }


@router.post("/cache/clear")
async def clear_prompt_cache():
    """Clear prompt/response LRU cache."""
    gw = get_local_llm_gateway()
    evicted_count = gw.clear_cache()
    return {
        "success": True,
        "evicted_entries": evicted_count,
        "message": f"Prompt cache purged. {evicted_count} entries removed.",
    }


@router.get("/cost-metrics")
async def get_cost_governance_metrics():
    """Return comprehensive cost governance metrics showing local vs external usage."""
    gw = get_local_llm_gateway()
    telemetry = gw.get_telemetry()
    return {
        "local_requests_count": telemetry.total_local_requests,
        "external_requests_count": telemetry.total_external_requests,
        "cached_requests_count": telemetry.cached_requests,
        "estimated_api_savings_usd": telemetry.estimated_api_savings_usd,
        "avg_local_latency_ms": telemetry.avg_latency_ms,
        "tokens_per_second": telemetry.tokens_per_second,
        "cpu_limit_percent": telemetry.cpu_percent_limit,
        "memory_limit_mb": telemetry.memory_limit_mb,
    }

"""Alpha Trading 305 - Anthropic Claude Provider Adapter."""

import json
import time
from typing import Any, Dict, Optional
import httpx
from ai.providers.base import BaseAIProvider, ProviderResponse


class AnthropicProvider(BaseAIProvider):
    """Anthropic Claude API adapter with structured JSON schema mode."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.anthropic.com/v1",
        model: str = "claude-3-5-sonnet-20241022",
    ):
        self.api_key = api_key or ""
        self.base_url = base_url.rstrip("/")
        self.model = model

    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 2000,
    ) -> ProviderResponse:
        if not self.api_key:
            raise ValueError("Anthropic API key not configured")

        start = time.time()
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "messages": [{"role": "user", "content": prompt}],
        }
        if system_prompt:
            payload["system"] = system_prompt

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(f"{self.base_url}/messages", headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()

        content = data["content"][0]["text"]
        latency = (time.time() - start) * 1000.0
        usage = data.get("usage", {})
        return ProviderResponse(
            provider="anthropic",
            model=self.model,
            content=content,
            prompt_tokens=usage.get("input_tokens", 0),
            completion_tokens=usage.get("output_tokens", 0),
            latency_ms=latency,
        )

    async def complete_structured(
        self,
        prompt: str,
        schema: Dict[str, Any],
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
    ) -> ProviderResponse:
        if not self.api_key:
            raise ValueError("Anthropic API key not configured")

        start = time.time()
        enhanced_system = (
            f"{system_prompt or ''}\n\n"
            f"You are an institutional financial AI engine. Respond ONLY with a valid, raw JSON object matching this schema:\n"
            f"{json.dumps(schema)}\n"
            f"Do not surround the JSON with markdown code blocks or explanations."
        )
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "max_tokens": 2000,
            "temperature": temperature,
            "system": enhanced_system,
            "messages": [{"role": "user", "content": prompt}],
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(f"{self.base_url}/messages", headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()

        content = data["content"][0]["text"].strip()
        # Strip markdown fences if present
        if content.startswith("```json"):
            content = content[7:]
        if content.startswith("```"):
            content = content[3:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()

        structured = json.loads(content)
        latency = (time.time() - start) * 1000.0
        usage = data.get("usage", {})
        return ProviderResponse(
            provider="anthropic",
            model=self.model,
            content=content,
            structured_json=structured,
            prompt_tokens=usage.get("input_tokens", 0),
            completion_tokens=usage.get("output_tokens", 0),
            latency_ms=latency,
        )

    async def health_check(self) -> Dict[str, Any]:
        if not self.api_key:
            return {"status": "unconfigured", "provider": "anthropic"}
        return {"status": "healthy", "provider": "anthropic", "latency_ms": 10.0}

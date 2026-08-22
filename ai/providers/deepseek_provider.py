"""Alpha Trading 305 - DeepSeek AI Provider Adapter.

Connects to DeepSeek API (deepseek-chat, deepseek-reasoner)
using OpenAI-compatible endpoints with structured JSON mode and health checks.
"""

import json
import time
from typing import Any, Dict, Optional
import httpx
from ai.providers.base import BaseAIProvider, ProviderResponse


class DeepSeekProvider(BaseAIProvider):
    """DeepSeek LLM Provider Adapter."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: str = "https://api.deepseek.com/v1",
        model: str = "deepseek-chat",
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
            raise ValueError("DeepSeek API key not configured")

        start = time.time()
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(f"{self.base_url}/chat/completions", headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()

        content = data["choices"][0]["message"]["content"]
        latency = (time.time() - start) * 1000.0
        usage = data.get("usage", {})

        return ProviderResponse(
            provider="deepseek",
            model=self.model,
            content=content,
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            latency_ms=round(latency, 2),
        )

    async def complete_structured(
        self,
        prompt: str,
        schema: Dict[str, Any],
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
    ) -> ProviderResponse:
        if not self.api_key:
            raise ValueError("DeepSeek API key not configured")

        start = time.time()
        instruction = (
            f"{system_prompt or ''}\n\nIMPORTANT: Respond ONLY with a valid JSON object strictly matching this schema:\n"
            f"{json.dumps(schema)}"
        )
        messages = [
            {"role": "system", "content": instruction},
            {"role": "user", "content": prompt},
        ]
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "response_format": {"type": "json_object"},
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(f"{self.base_url}/chat/completions", headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()

        content = data["choices"][0]["message"]["content"]
        latency = (time.time() - start) * 1000.0
        parsed_json = json.loads(content)
        usage = data.get("usage", {})

        return ProviderResponse(
            provider="deepseek",
            model=self.model,
            content=content,
            structured_json=parsed_json,
            prompt_tokens=usage.get("prompt_tokens", 0),
            completion_tokens=usage.get("completion_tokens", 0),
            latency_ms=round(latency, 2),
        )

    async def health_check(self) -> Dict[str, Any]:
        """Test API connectivity and key validity."""
        if not self.api_key:
            return {"status": "NOT_CONFIGURED", "latency_ms": 0.0, "error": "No API key configured"}
        start = time.time()
        try:
            headers = {"Authorization": f"Bearer {self.api_key}"}
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(f"{self.base_url}/models", headers=headers)
                resp.raise_for_status()
            latency = (time.time() - start) * 1000.0
            return {"status": "CONNECTED", "latency_ms": round(latency, 2), "model": self.model}
        except Exception as e:
            return {"status": "ERROR", "latency_ms": (time.time() - start) * 1000.0, "error": str(e)}

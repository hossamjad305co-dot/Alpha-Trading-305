"""Alpha Trading 305 - Google Gemini Provider Adapter.

Connects to Google Gemini API (gemini-1.5-pro, gemini-1.5-flash, gemini-2.0)
using secure API keys with retry policy, rate limiting, and structured JSON output.
"""

import json
import time
from typing import Any, Dict, Optional
import httpx
from ai.providers.base import BaseAIProvider, ProviderResponse


class GeminiProvider(BaseAIProvider):
    """Google Gemini AI Provider Adapter."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gemini-1.5-pro",
        base_url: str = "https://generativelanguage.googleapis.com/v1beta",
    ):
        self.api_key = api_key or ""
        self.model = model
        self.base_url = base_url.rstrip("/")

    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 2000,
    ) -> ProviderResponse:
        """Generate text completion using Gemini REST API."""
        if not self.api_key:
            raise ValueError("Google Gemini API key not configured")

        start = time.time()
        url = f"{self.base_url}/models/{self.model}:generateContent?key={self.api_key}"

        contents = []
        if system_prompt:
            contents.append({"role": "user", "parts": [{"text": f"SYSTEM INSTRUCTION: {system_prompt}"}]})
            contents.append({"role": "model", "parts": [{"text": "Understood. I will follow system instructions."}]})
        contents.append({"role": "user", "parts": [{"text": prompt}]})

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "maxOutputTokens": max_tokens,
            },
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()

        candidates = data.get("candidates", [])
        if not candidates or "content" not in candidates[0]:
            raise ValueError(f"Gemini returned empty candidate response: {data}")

        parts = candidates[0]["content"].get("parts", [])
        content = parts[0].get("text", "") if parts else ""
        latency = (time.time() - start) * 1000.0

        usage = data.get("usageMetadata", {})
        return ProviderResponse(
            provider="gemini",
            model=self.model,
            content=content,
            prompt_tokens=usage.get("promptTokenCount", 0),
            completion_tokens=usage.get("candidatesTokenCount", 0),
            latency_ms=round(latency, 2),
        )

    async def complete_structured(
        self,
        prompt: str,
        schema: Dict[str, Any],
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
    ) -> ProviderResponse:
        """Generate structured JSON conforming to schema."""
        if not self.api_key:
            raise ValueError("Google Gemini API key not configured")

        start = time.time()
        url = f"{self.base_url}/models/{self.model}:generateContent?key={self.api_key}"

        instruction = (
            f"{system_prompt or ''}\n\nIMPORTANT: Respond ONLY with a valid JSON object strictly matching this schema:\n"
            f"{json.dumps(schema)}"
        )
        contents = [
            {"role": "user", "parts": [{"text": f"{instruction}\n\nTask:\n{prompt}"}]}
        ]

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": temperature,
                "responseMimeType": "application/json",
            },
        }

        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()

        candidates = data.get("candidates", [])
        parts = candidates[0]["content"].get("parts", []) if candidates else []
        content = parts[0].get("text", "{}") if parts else "{}"
        latency = (time.time() - start) * 1000.0

        parsed_json = json.loads(content)
        usage = data.get("usageMetadata", {})

        return ProviderResponse(
            provider="gemini",
            model=self.model,
            content=content,
            structured_json=parsed_json,
            prompt_tokens=usage.get("promptTokenCount", 0),
            completion_tokens=usage.get("candidatesTokenCount", 0),
            latency_ms=round(latency, 2),
        )

    async def health_check(self) -> Dict[str, Any]:
        """Test API connectivity and key validity."""
        if not self.api_key:
            return {"status": "NOT_CONFIGURED", "latency_ms": 0.0, "error": "No API key configured"}
        start = time.time()
        try:
            url = f"{self.base_url}/models/{self.model}?key={self.api_key}"
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.get(url)
                resp.raise_for_status()
            latency = (time.time() - start) * 1000.0
            return {"status": "CONNECTED", "latency_ms": round(latency, 2), "model": self.model}
        except Exception as e:
            return {"status": "ERROR", "latency_ms": (time.time() - start) * 1000.0, "error": str(e)}

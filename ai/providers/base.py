"""Alpha Trading 305 - AI Provider Abstraction Interface."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class ProviderResponse(BaseModel):
    """Standardized AI completion response."""
    provider: str
    model: str
    content: str
    structured_json: Optional[Dict[str, Any]] = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    latency_ms: float = 0.0
    is_mock: bool = False


class BaseAIProvider(ABC):
    """Abstract interface for all LLM and reasoning providers."""

    @abstractmethod
    async def complete(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.2,
        max_tokens: int = 2000,
    ) -> ProviderResponse:
        """Generate unstructured text completion."""
        pass

    @abstractmethod
    async def complete_structured(
        self,
        prompt: str,
        schema: Dict[str, Any],
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
    ) -> ProviderResponse:
        """Generate guaranteed structured JSON completion conforming to JSON schema."""
        pass

    @abstractmethod
    async def health_check(self) -> Dict[str, Any]:
        """Verify provider reachability and key validity."""
        pass

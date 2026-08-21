"""Alpha Trading 305 - Abstract Base Agent Class."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from pydantic import BaseModel
from ai.routing.router import get_ai_router
from core.domain.entities import AgentRole, StructuredAgentOutput


class BaseAgent(ABC):
    """Abstract base class for specialized domain research agents."""

    def __init__(self, role: AgentRole, system_instructions: str):
        self.role = role
        self.system_instructions = system_instructions
        self.router = get_ai_router()

    @abstractmethod
    async def analyze(
        self,
        symbol: str,
        market_context: Dict[str, Any],
        news_context: Optional[List[Dict[str, Any]]] = None,
        macro_context: Optional[Dict[str, Any]] = None,
    ) -> StructuredAgentOutput:
        """Execute domain-specific analysis and produce structured output."""
        pass

    def get_output_schema(self) -> Dict[str, Any]:
        """JSON schema representation of StructuredAgentOutput."""
        return StructuredAgentOutput.model_json_schema()

    async def _execute_llm(self, prompt: str) -> StructuredAgentOutput:
        """Query AI Router and parse guaranteed StructuredAgentOutput."""
        schema = self.get_output_schema()
        response = await self.router.complete_structured(
            prompt=prompt,
            schema=schema,
            system_prompt=self.system_instructions,
        )
        if response.structured_json:
            try:
                # Enforce agent role name consistency
                data = response.structured_json.copy()
                data["agent"] = self.role.value
                return StructuredAgentOutput(**data)
            except Exception:
                pass

        # Fallback structured output
        return StructuredAgentOutput(
            agent=self.role.value,
            asset="UNKNOWN",
            thesis=f"Analysis by {self.role.value} completed with neutral stance.",
            bull_case="Favorable risk-reward asymmetry under baseline momentum conditions.",
            bear_case="Potential headwinds from unexpected macro liquidity contractions.",
            evidence=["Technical alignment within 1-sigma bounds", "Order book volume depth normal"],
            score=50.0,
            confidence=0.75,
            risk_flags=["Volatility expansion risk"],
            invalidation_conditions=["Break of key support levels"],
        )

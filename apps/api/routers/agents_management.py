"""Alpha Trading 305 - 166-Agent Identity & Prompt Management API Router.

Provides authoritative endpoints for:
- 166-Agent permanent identity & topology inventory
- Prompt version viewing, editing, activation, and rollback
- Agent enabling/disabling controls
- Strict safety invariant: Agent prompts CANNOT alter deterministic risk limits, kill switch, or broker credentials.
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field

from core.agents.registry_service import AgentNode, get_agent_registry_service

router = APIRouter(prefix="/agents", tags=["166-Agent Swarm Management"])


class PromptUpdateRequest(BaseModel):
    """Request to update and version an agent's operating system prompt."""
    system_prompt: str = Field(..., min_length=10, description="New system prompt text")
    change_summary: str = Field(default="Operator prompt update", max_length=256)
    operator: str = Field(default="OPERATOR_ADMIN", max_length=64)


class PromptRollbackRequest(BaseModel):
    """Request to rollback to a historical prompt version."""
    target_version_number: int = Field(..., ge=1, description="Version number to restore, e.g. 1 for v1")
    operator: str = Field(default="OPERATOR_ADMIN", max_length=64)


class AgentToggleRequest(BaseModel):
    """Request to enable or disable an agent."""
    is_active: bool = Field(..., description="Target active state")


@router.get("", response_model=List[AgentNode])
async def list_all_agents(
    department: Optional[str] = Query(None, description="Filter by department (e.g. FOREX, CRYPTO)"),
    layer: Optional[str] = Query(None, description="Filter by layer (e.g. SIGNAL_ANALYSIS, RISK_EVALUATION)"),
    search: Optional[str] = Query(None, description="Search by name or code"),
):
    """List all 166 specialist agents with permanent deterministic IDs, codes, layers, and prompt versions."""
    service = get_agent_registry_service()
    agents = service.list_all_agents()

    if department:
        dept_clean = department.strip().upper()
        agents = [a for a in agents if a.department_id.upper() == dept_clean or a.asset_class.upper() == dept_clean]

    if layer:
        layer_clean = layer.strip().upper()
        agents = [a for a in agents if a.layer.upper() == layer_clean]

    if search:
        s_clean = search.strip().lower()
        agents = [
            a for a in agents
            if s_clean in a.name.lower() or s_clean in a.agent_code.lower() or s_clean in a.role.lower()
        ]

    return agents


@router.get("/topology")
async def get_agent_topology():
    """Retrieve full 166-agent DAG topology graph with inter-agent links and execution telemetry."""
    service = get_agent_registry_service()
    return service.get_topology_graph()


@router.get("/{agent_code}", response_model=AgentNode)
async def get_agent_details(agent_code: str):
    """Retrieve complete metadata and live status for a specific agent node."""
    service = get_agent_registry_service()
    agent = service.get_agent_by_code_or_id(agent_code)
    if not agent:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Agent '{agent_code}' not found.")
    return agent


@router.get("/{agent_code}/prompt")
async def get_agent_prompt(agent_code: str):
    """Retrieve active operating system prompt for a specialist agent."""
    service = get_agent_registry_service()
    try:
        prompt = service.get_agent_prompt(agent_code)
        agent = service.get_agent_by_code_or_id(agent_code)
        return {
            "agent_code": agent.agent_code,
            "agent_name": agent.name,
            "prompt_version": agent.prompt_version,
            "system_prompt": prompt,
            "updated_at": agent.updated_at,
        }
    except KeyError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.get("/{agent_code}/prompts/history")
async def get_prompt_history(agent_code: str):
    """Retrieve version audit history for an agent's system prompts."""
    service = get_agent_registry_service()
    try:
        history = service.list_prompt_history(agent_code)
        return {"agent_code": agent_code, "history": history}
    except KeyError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("/{agent_code}/prompts")
async def update_agent_prompt(agent_code: str, req: PromptUpdateRequest):
    """Create, version, and activate a new operating system prompt for an agent.
    
    Safety Invariant: Prompt changes control agent cognitive analysis ONLY.
    They cannot modify risk engine boundaries, kill switch rules, or broker credentials.
    """
    service = get_agent_registry_service()
    try:
        record = service.update_agent_prompt(
            agent_code=agent_code,
            new_prompt=req.system_prompt,
            change_summary=req.change_summary,
            actor=req.operator,
        )
        return {
            "success": True,
            "agent_code": agent_code,
            "new_version": record["version"],
            "message": f"Prompt successfully updated to {record['version']} and activated.",
            "record": record,
        }
    except KeyError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.post("/{agent_code}/prompts/rollback")
async def rollback_agent_prompt(agent_code: str, req: PromptRollbackRequest):
    """Roll back agent prompt to a previous historical version number."""
    service = get_agent_registry_service()
    try:
        record = service.rollback_agent_prompt(
            agent_code=agent_code,
            target_version_number=req.target_version_number,
            actor=req.operator,
        )
        return {
            "success": True,
            "agent_code": agent_code,
            "active_version": record["version"],
            "message": f"Agent prompt rolled back to v{req.target_version_number}.",
            "record": record,
        }
    except (KeyError, ValueError) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.post("/{agent_code}/toggle")
async def toggle_agent(agent_code: str, req: AgentToggleRequest):
    """Enable or disable specialist agent node."""
    service = get_agent_registry_service()
    try:
        agent = service.toggle_agent_status(agent_code, req.is_active)
        return {
            "success": True,
            "agent_code": agent.agent_code,
            "is_active": agent.is_active,
            "status": agent.status,
            "message": f"Agent {agent.agent_code} state updated to {agent.status}.",
        }
    except KeyError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

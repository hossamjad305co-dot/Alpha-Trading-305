"""Alpha Trading 305 - Enterprise Credential & Account Management API Router.

Provides secure REST endpoints for:
- Dynamic provider form schema discovery
- Multi-account creation, modification, deletion, and toggling
- In-memory decrypted connection diagnostics (zero-trust, masked responses)
- Active account selection for trading operations
- Immutable security audit logging
"""

from typing import Any, Dict, List, Optional
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from core.schemas.credentials import (
    AccountConnectionTestRequest,
    AccountConnectionTestResponse,
    AccountCreateRequest,
    AccountResponse,
    AccountUpdateRequest,
    PROVIDER_CATALOGUE,
    ProviderDefinition,
)
from core.security.account_manager import get_account_manager
from core.security.connection_tester import get_connection_tester

router = APIRouter(prefix="", tags=["Credentials & Account Center"])


# ==============================================================================
# 1. DYNAMIC PROVIDER FORM SCHEMAS
# ==============================================================================

@router.get("/credentials/providers", response_model=List[ProviderDefinition])
async def list_supported_providers(category: Optional[str] = None):
    """Return catalogue of all 22 supported providers with their dynamic form field definitions."""
    providers = list(PROVIDER_CATALOGUE.values())
    if category:
        providers = [p for p in providers if p.category.value == category.lower()]
    return providers


@router.get("/credentials/providers/{provider_id}", response_model=ProviderDefinition)
async def get_provider_schema(provider_id: str):
    """Return field definition for a specific provider."""
    prov_key = provider_id.lower().replace("-", "_")
    if prov_key not in PROVIDER_CATALOGUE:
        raise HTTPException(status_code=404, detail=f"Provider '{provider_id}' not found in catalogue")
    return PROVIDER_CATALOGUE[prov_key]


# ==============================================================================
# 2. ACCOUNT & CREDENTIAL MANAGEMENT (Both /accounts and /credentials routes)
# ==============================================================================

@router.get("/accounts", response_model=List[AccountResponse])
@router.get("/credentials", response_model=List[AccountResponse])
async def list_accounts(provider: Optional[str] = None):
    """List all registered accounts with securely masked secrets (zero plaintext)."""
    mgr = get_account_manager()
    accounts = mgr.list_accounts(provider=provider)
    if not accounts and not provider:
        # Provide default initialized template entries for key providers if vault empty
        default_defs = [
            ("openai", "Default OpenAI Key", "API"),
            ("anthropic", "Default Anthropic Key", "API"),
            ("oanda", "Default OANDA Demo", "DEMO"),
            ("interactive_brokers", "Default IBKR Paper", "PAPER"),
            ("binance", "Default Binance Testnet", "TESTNET"),
            ("telegram", "Default Telegram Alerts", "PRODUCTION"),
        ]
        for p, name, env in default_defs:
            mgr.create_account(AccountCreateRequest(
                account_name=name,
                provider=p,
                environment=env,
                credentials={"api_key": "not_configured"},
                is_enabled=True,
            ), actor="System Initializer")
        accounts = mgr.list_accounts()
    return accounts


@router.post("/accounts", response_model=AccountResponse, status_code=201)
@router.post("/credentials", response_model=AccountResponse, status_code=201)
async def create_account(req: AccountCreateRequest, actor: str = Query("Website User")):
    """Encrypt credentials via AES-256-GCM and register a new provider account."""
    mgr = get_account_manager()
    return mgr.create_account(req, actor=actor)


@router.get("/accounts/{account_id}", response_model=AccountResponse)
@router.get("/credentials/{account_id}", response_model=AccountResponse)
async def get_account_details(account_id: str):
    """Retrieve masked account metadata."""
    mgr = get_account_manager()
    acc = mgr.get_account(account_id)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    return acc


@router.put("/accounts/{account_id}", response_model=AccountResponse)
@router.put("/credentials/{account_id}", response_model=AccountResponse)
async def update_account(account_id: str, req: AccountUpdateRequest, actor: str = Query("Website User")):
    """Update account name, environment, status, or rotate credentials."""
    mgr = get_account_manager()
    acc = mgr.update_account(account_id, req, actor=actor)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    return acc


@router.delete("/accounts/{account_id}")
@router.delete("/credentials/{account_id}")
async def delete_account(account_id: str, actor: str = Query("Website User")):
    """Delete an account and purge its encrypted secrets from the vault."""
    mgr = get_account_manager()
    deleted = mgr.delete_account(account_id, actor=actor)
    if not deleted:
        raise HTTPException(status_code=404, detail="Account not found")
    return {"status": "DELETED", "account_id": account_id, "message": "Account purged successfully."}


@router.post("/accounts/{account_id}/toggle", response_model=AccountResponse)
@router.post("/credentials/{account_id}/toggle", response_model=AccountResponse)
async def toggle_account(account_id: str, is_enabled: bool, actor: str = Query("Website User")):
    """Enable or disable an account."""
    mgr = get_account_manager()
    acc = mgr.toggle_account_enabled(account_id, is_enabled, actor=actor)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    return acc


@router.post("/accounts/{account_id}/select")
@router.post("/credentials/{account_id}/select")
async def select_active_account(account_id: str, provider: str, actor: str = Query("Website User")):
    """Select the active default account for a provider during trading."""
    mgr = get_account_manager()
    selected = mgr.select_active_account(provider, account_id, actor=actor)
    if not selected:
        raise HTTPException(status_code=400, detail="Failed to select active account (invalid ID or provider mismatch)")
    return {"status": "SELECTED", "provider": provider, "account_id": account_id}


# ==============================================================================
# 3. CONNECTION TESTING & DIAGNOSTICS
# ==============================================================================

@router.post("/accounts/{account_id}/test", response_model=AccountConnectionTestResponse)
@router.post("/credentials/{account_id}/test", response_model=AccountConnectionTestResponse)
async def test_saved_account_connection(account_id: str, actor: str = Query("Website User")):
    """Test connection using an existing saved account's encrypted credentials."""
    mgr = get_account_manager()
    res = await mgr.test_saved_account_connection(account_id, actor=actor)
    if not res:
        raise HTTPException(status_code=404, detail="Account not found")
    return res


@router.post("/accounts/test-direct", response_model=AccountConnectionTestResponse)
async def test_direct_connection(req: AccountConnectionTestRequest):
    """Test connection directly with input form values before saving to the vault."""
    tester = get_connection_tester()
    return await tester.test_connection(
        provider=req.provider,
        environment=req.environment,
        credentials=req.credentials,
    )


# ==============================================================================
# 4. AGENT ASSIGNMENT & LIVE ACTIVATION GUARD
# ==============================================================================

class AssignAgentsRequest(BaseModel):
    agent_codes: List[str] = Field(..., min_length=0, max_length=166, description="List of authorized agent codes (e.g. FX-MAC-001)")


class LiveAccountActivationRequest(BaseModel):
    confirmation_phrase: str = Field(..., description="Exact phrase: 'I understand this account can execute real-money orders.'")
    mfa_token: Optional[str] = None


@router.post("/accounts/{account_id}/assign-agents", response_model=AccountResponse)
async def assign_agents_to_account(account_id: str, req: AssignAgentsRequest, actor: str = Query("OPERATOR_ADMIN")):
    """Assign specific subsets of the 166 agents to a broker account."""
    mgr = get_account_manager()
    acc = mgr.assign_agents(account_id, req.agent_codes, actor=actor)
    if not acc:
        raise HTTPException(status_code=404, detail="Account not found")
    return acc


@router.post("/accounts/{account_id}/activate-live")
async def activate_live_trading_account(account_id: str, req: LiveAccountActivationRequest, actor: str = Query("OPERATOR_ADMIN")):
    """Explicitly activate a live broker account for real-money trade routing."""
    mgr = get_account_manager()
    res = mgr.activate_live_account(
        account_id=account_id,
        actor=actor,
        confirmation_phrase=req.confirmation_phrase,
        mfa_token=req.mfa_token or "",
    )
    if not res.get("success"):
        raise HTTPException(status_code=400, detail=res.get("message"))
    return res


# ==============================================================================
# 5. AUDIT LOGGING
# ==============================================================================

@router.get("/credentials/audit")
async def get_credential_audit_logs():
    """Return immutable security audit logs for credential lifecycle operations."""
    mgr = get_account_manager()
    return mgr.get_audit_logs()

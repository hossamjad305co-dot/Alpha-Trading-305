"""Alpha Trading 305 - Enterprise Account Registry & Secure Credential Vault Service.

Manages:
- Multi-account registry with unique UUIDs (supporting multiple accounts per provider)
- AES-256-GCM authenticated encryption for all sensitive secrets
- Zero-trust masked credentials for safe UI/REST responses
- Centralized credential retrieval for Broker & AI adapters
- Operator audit logging for all credential mutations
- Active account selection per provider for automated paper execution
"""

from datetime import datetime, timezone
import json
import logging
from typing import Any, Dict, List, Optional
import uuid
from core.events.bus import Event, EventType, get_event_bus
from core.schemas.credentials import (
    AccountConnectionTestResponse,
    AccountCreateRequest,
    AccountResponse,
    AccountUpdateRequest,
    ConnectionStatus,
    PROVIDER_CATALOGUE,
)
from core.security.connection_tester import get_connection_tester
from core.security.vault import SecretVault, get_vault

logger = logging.getLogger("alpha.security.accounts")


class StoredAccountRecord:
    """Internal encrypted account record representation."""

    def __init__(
        self,
        account_id: str,
        account_name: str,
        provider: str,
        category: str,
        environment: str,
        account_type: str,
        currency: str,
        encrypted_credentials_payload: str,
        server: Optional[str] = None,
        execution_node_id: Optional[str] = None,
        terminal_session_id: Optional[str] = None,
        trading_permissions: Optional[List[str]] = None,
        live_status: str = "NOT_ACTIVATED",
        is_enabled: bool = True,
        connection_status: ConnectionStatus = ConnectionStatus.NOT_CONFIGURED,
        status: str = "NOT_CONFIGURED",
        api_restrictions: Optional[Dict[str, Any]] = None,
        security_warning: Optional[str] = None,
        assigned_agents: Optional[List[str]] = None,
        live_activated_at: Optional[str] = None,
        live_activated_by: Optional[str] = None,
        balance_usd: float = 0.0,
        equity_usd: float = 0.0,
        latency_ms: Optional[float] = None,
        last_tested_at: Optional[str] = None,
        created_at: Optional[str] = None,
        updated_at: Optional[str] = None,
    ):
        self.account_id = account_id
        self.account_name = account_name
        self.provider = provider.lower().replace("-", "_")
        self.category = category
        self.environment = environment.upper()
        self.account_type = account_type.lower()
        self.currency = currency.upper()
        self.encrypted_credentials_payload = encrypted_credentials_payload
        self.server = server
        self.execution_node_id = execution_node_id
        self.terminal_session_id = terminal_session_id
        self.trading_permissions = trading_permissions or ["SPOT", "FOREX", "CFD"]
        self.live_status = live_status
        self.is_enabled = is_enabled
        self.connection_status = connection_status
        self.status = status
        self.api_restrictions = api_restrictions or {}
        self.security_warning = security_warning
        self.assigned_agents = assigned_agents or []
        self.live_activated_at = live_activated_at
        self.live_activated_by = live_activated_by
        self.balance_usd = balance_usd
        self.equity_usd = equity_usd
        self.latency_ms = latency_ms
        self.last_tested_at = last_tested_at
        now = datetime.now(timezone.utc).isoformat()
        self.created_at = created_at or now
        self.updated_at = updated_at or now


class AccountManager:
    """Centralized Account Registry and Credential Vault Engine."""

    def __init__(self, vault: Optional[SecretVault] = None):
        self.vault = vault or get_vault()
        self.tester = get_connection_tester()
        self.event_bus = get_event_bus()
        self._accounts: Dict[str, StoredAccountRecord] = {}
        self._active_account_by_provider: Dict[str, str] = {}
        self._audit_log: List[Dict[str, Any]] = []

    def create_account(self, req: AccountCreateRequest, actor: str = "Website User") -> AccountResponse:
        """Encrypt and register a new provider account."""
        acc_id = f"acc-{uuid.uuid4().hex[:12]}"
        prov_key = req.provider.lower().replace("-", "_")

        category = "other"
        if prov_key in PROVIDER_CATALOGUE:
            category = PROVIDER_CATALOGUE[prov_key].category.value

        # Encrypt the raw credentials dictionary into AES-256-GCM ciphertext
        encrypted_payload = self.vault.encrypt_json(req.credentials)

        initial_status = "CREDENTIALS_STORED" if req.credentials and any(v for v in req.credentials.values() if v != "not_configured") else "NOT_CONFIGURED"

        record = StoredAccountRecord(
            account_id=acc_id,
            account_name=req.account_name,
            provider=prov_key,
            category=category,
            environment=req.environment,
            account_type=req.account_type,
            currency=req.currency,
            encrypted_credentials_payload=encrypted_payload,
            server=req.server,
            execution_node_id=req.execution_node_id,
            terminal_session_id=req.terminal_session_id,
            trading_permissions=req.trading_permissions,
            live_status="NOT_ACTIVATED",
            is_enabled=req.is_enabled,
            connection_status=ConnectionStatus.NOT_CONFIGURED,
            status=initial_status,
        )

        self._accounts[acc_id] = record
        self._active_account_by_provider[prov_key] = acc_id

        self._record_audit(
            action="CREATE_ACCOUNT",
            account_id=acc_id,
            provider=prov_key,
            actor=actor,
            details={
                "account_name": req.account_name,
                "environment": req.environment,
                "server": req.server,
                "execution_node_id": req.execution_node_id,
                "terminal_session_id": req.terminal_session_id,
                "status": initial_status,
            },
        )

        return self._to_response(record)

    def get_account(self, account_id: str) -> Optional[AccountResponse]:
        """Return masked account details for safe UI display."""
        record = self._accounts.get(account_id)
        if not record:
            return None
        return self._to_response(record)

    def get_account_credentials(self, account_id: str) -> Optional[Dict[str, Any]]:
        """Internal only: Decrypt credentials in backend memory for authorized provider execution."""
        record = self._accounts.get(account_id)
        if not record or not record.is_enabled:
            return None
        return self.vault.decrypt_json(record.encrypted_credentials_payload)

    def get_active_credentials_for_provider(self, provider: str) -> Optional[Dict[str, Any]]:
        """Retrieve decrypted credentials for the currently active account of a provider."""
        import os
        prov_key = provider.lower().replace("-", "_")
        acc_id = self._active_account_by_provider.get(prov_key)
        if not acc_id:
            # Fallback to first enabled account for this provider
            for acc in self._accounts.values():
                if acc.provider == prov_key and acc.is_enabled:
                    return self.get_account_credentials(acc.account_id)
            
            # Fallback to process environment variables
            if prov_key in ["binance", "binance_futures", "binance_spot"]:
                k = os.getenv("BINANCE_API_KEY")
                s = os.getenv("BINANCE_API_SECRET")
                if k and s:
                    return {"api_key": k, "api_secret": s}
            elif prov_key in ["mt5", "metatrader_5", "metatrader5"]:
                srv = os.getenv("MT5_SERVER")
                lgn = os.getenv("MT5_LOGIN")
                pwd = os.getenv("MT5_PASSWORD")
                if srv and lgn:
                    return {
                        "server": srv,
                        "login": lgn,
                        "password": pwd or "",
                        "bridge_host": os.getenv("MT5_BRIDGE_HOST", "127.0.0.1"),
                        "bridge_port": os.getenv("MT5_BRIDGE_PORT", "5555"),
                    }
            return None
        return self.get_account_credentials(acc_id)

    def list_accounts(self, provider: Optional[str] = None) -> List[AccountResponse]:
        """List all registered accounts with zero plaintext secrets exposed."""
        prov_filter = provider.lower().replace("-", "_") if provider else None
        results = []
        for acc in self._accounts.values():
            if prov_filter is None or acc.provider == prov_filter:
                results.append(self._to_response(acc))
        return results

    def update_account(self, account_id: str, req: AccountUpdateRequest, actor: str = "Website User") -> Optional[AccountResponse]:
        """Update account parameters or rotate credentials."""
        record = self._accounts.get(account_id)
        if not record:
            return None

        if req.account_name is not None:
            record.account_name = req.account_name
        if req.environment is not None:
            record.environment = req.environment.upper()
        if req.account_type is not None:
            record.account_type = req.account_type.lower()
        if req.currency is not None:
            record.currency = req.currency.upper()
        if req.server is not None:
            record.server = req.server
        if req.execution_node_id is not None:
            record.execution_node_id = req.execution_node_id
        if req.terminal_session_id is not None:
            record.terminal_session_id = req.terminal_session_id
        if req.trading_permissions is not None:
            record.trading_permissions = req.trading_permissions
        if req.is_enabled is not None:
            record.is_enabled = req.is_enabled
        if req.credentials is not None:
            record.encrypted_credentials_payload = self.vault.encrypt_json(req.credentials)
            record.connection_status = ConnectionStatus.NOT_CONFIGURED

        record.updated_at = datetime.now(timezone.utc).isoformat()

        self._record_audit(
            action="UPDATE_ACCOUNT",
            account_id=account_id,
            provider=record.provider,
            actor=actor,
            details={"updated_fields": [k for k, v in req.model_dump().items() if v is not None]},
        )

        return self._to_response(record)

    def delete_account(self, account_id: str, actor: str = "Website User") -> bool:
        """Remove account and purge encrypted credentials."""
        if account_id not in self._accounts:
            return False

        record = self._accounts.pop(account_id)
        if self._active_account_by_provider.get(record.provider) == account_id:
            del self._active_account_by_provider[record.provider]

        self._record_audit(
            action="DELETE_ACCOUNT",
            account_id=account_id,
            provider=record.provider,
            actor=actor,
            details={"account_name": record.account_name},
        )
        return True

    def toggle_account_enabled(self, account_id: str, is_enabled: bool, actor: str = "Website User") -> Optional[AccountResponse]:
        """Enable or disable an account."""
        record = self._accounts.get(account_id)
        if not record:
            return None
        record.is_enabled = is_enabled
        record.updated_at = datetime.now(timezone.utc).isoformat()

        self._record_audit(
            action="ENABLE_ACCOUNT" if is_enabled else "DISABLE_ACCOUNT",
            account_id=account_id,
            provider=record.provider,
            actor=actor,
            details={"is_enabled": is_enabled},
        )
        return self._to_response(record)

    def select_active_account(self, provider: str, account_id: str, actor: str = "Website User") -> bool:
        """Select default account for automated trading."""
        prov_key = provider.lower().replace("-", "_")
        if account_id not in self._accounts or self._accounts[account_id].provider != prov_key:
            return False

        self._active_account_by_provider[prov_key] = account_id
        self._record_audit(
            action="SELECT_ACTIVE_ACCOUNT",
            account_id=account_id,
            provider=prov_key,
            actor=actor,
            details={"account_name": self._accounts[account_id].account_name},
        )
        return True

    async def test_saved_account_connection(self, account_id: str, actor: str = "Website User") -> Optional[AccountConnectionTestResponse]:
        """Decrypt in memory, run diagnostic test against provider, update record status, and destroy memory references."""
        record = self._accounts.get(account_id)
        if not record:
            return None

        # 1. Decrypt credentials in temporary memory scope
        creds = self.vault.decrypt_json(record.encrypted_credentials_payload)

        # 2. Run test
        res = await self.tester.test_connection(
            provider=record.provider,
            environment=record.environment,
            credentials=creds,
            account_id=account_id,
        )

        # 3. Update account record with diagnostic results and state machine status
        record.connection_status = res.status
        record.latency_ms = res.latency_ms
        record.last_tested_at = res.tested_at
        record.updated_at = res.tested_at
        record.api_restrictions = res.api_restrictions or {}
        record.security_warning = res.security_warning

        if res.success:
            if record.environment == "LIVE":
                if res.security_warning:
                    record.status = "CONNECTED"  # Security warning blocks automatic LIVE_READY
                else:
                    record.status = "LIVE_READY"
            else:
                record.status = "CONNECTED"
        else:
            if "unreachable" in res.message.lower() or "standby" in res.message.lower():
                record.status = "STANDBY_OFFLINE"
            else:
                record.status = "AUTHENTICATION_FAILED"

        # 4. Explicitly clear local decrypted reference
        del creds

        self._record_audit(
            action="TEST_CONNECTION",
            account_id=account_id,
            provider=record.provider,
            actor=actor,
            details={"status": record.status, "connection_status": res.status.value, "success": res.success, "latency_ms": res.latency_ms, "security_warning": res.security_warning},
        )

        return res

    def assign_agents(self, account_id: str, agent_codes: List[str], actor: str = "OPERATOR_ADMIN") -> Optional[AccountResponse]:
        """Assign authorized agent codes to this trading account."""
        record = self._accounts.get(account_id)
        if not record:
            return None
        record.assigned_agents = agent_codes
        record.updated_at = datetime.now(timezone.utc).isoformat()

        self._record_audit(
            action="ASSIGN_AGENTS",
            account_id=account_id,
            provider=record.provider,
            actor=actor,
            details={"assigned_agents_count": len(agent_codes), "agent_codes": agent_codes[:10]},
        )
        return self._to_response(record)

    def activate_live_account(self, account_id: str, actor: str = "OPERATOR_ADMIN", confirmation_phrase: str = "", mfa_token: str = "") -> Dict[str, Any]:
        """Explicit operator live activation guard."""
        record = self._accounts.get(account_id)
        if not record:
            return {"success": False, "status": "ERROR", "message": f"Account '{account_id}' not found."}
        
        if not getattr(record, "is_enabled", True):
            return {"success": False, "status": "BLOCKED", "message": "Cannot activate a disabled account. Enable the account first."}

        # Verify Master Kill Switch is not active
        from core.risk.kill_switch import MasterKillSwitch
        if MasterKillSwitch().is_active:
            return {"success": False, "status": "BLOCKED", "message": "Cannot activate live account while Master Kill Switch is ACTIVE."}

        if record.environment != "LIVE":
            return {"success": False, "status": "BLOCKED", "message": "Only accounts explicitly classified as LIVE / REAL MONEY can be activated for live execution."}

        required_phrase = "I understand this account can execute real-money orders."
        if confirmation_phrase.strip() != required_phrase:
            return {"success": False, "status": "BLOCKED", "message": f"Exact confirmation phrase required: '{required_phrase}'"}

        if record.status not in ["LIVE_READY", "CONNECTED", "READY_FOR_ACTIVATION"]:
            return {"success": False, "status": "BLOCKED", "message": f"Cannot activate account in status '{record.status}'. Diagnostic must pass first."}

        now_str = datetime.now(timezone.utc).isoformat()
        record.status = "LIVE_ACTIVE"
        record.live_activated_at = now_str
        record.live_activated_by = actor
        record.updated_at = now_str

        self._record_audit(
            action="ACTIVATE_LIVE_ACCOUNT",
            account_id=account_id,
            provider=record.provider,
            actor=actor,
            details={"confirmation_phrase": confirmation_phrase, "activated_at": now_str, "mfa_token_provided": bool(mfa_token)},
        )

        return {
            "success": True,
            "status": "LIVE_ACTIVE",
            "account_id": account_id,
            "account_name": record.account_name,
            "environment": record.environment,
            "activated_at": now_str,
            "activated_by": actor,
            "message": "Account successfully activated for real-money execution under strict Pre-Trade Risk Engine surveillance.",
        }

    def _to_response(self, record: StoredAccountRecord) -> AccountResponse:
        """Convert internal record to zero-trust frontend response with masked secrets."""
        # Decrypt temporarily to compute masks
        creds = self.vault.decrypt_json(record.encrypted_credentials_payload)
        masked_creds = {}
        for k, v in creds.items():
            if isinstance(v, str):
                if any(sec_term in k.lower() for sec_term in ["key", "secret", "token", "password", "passphrase"]):
                    masked_creds[k] = SecretVault.mask_secret(v)
                else:
                    masked_creds[k] = v
            elif isinstance(v, (int, float, bool)):
                masked_creds[k] = str(v)
            else:
                masked_creds[k] = "••••••••"
        # Derive primary masked identifier for summary displays
        masked_id = "••••••••"
        for k, v in masked_creds.items():
            if any(sec_term in k.lower() for sec_term in ["key", "token", "login", "account", "secret", "user"]):
                masked_id = v
                break

        return AccountResponse(
            id=record.account_id,
            account_name=record.account_name,
            provider=record.provider,
            category=record.category,
            environment=record.environment,
            account_type=record.account_type,
            currency=record.currency,
            server=record.server,
            execution_node_id=record.execution_node_id,
            terminal_session_id=record.terminal_session_id,
            trading_permissions=record.trading_permissions,
            live_status=record.live_status,
            masked_identifier=masked_id,
            masked_credentials=masked_creds,
            is_enabled=record.is_enabled,
            connection_status=record.connection_status,
            status=record.status,
            api_restrictions=record.api_restrictions,
            security_warning=record.security_warning,
            assigned_agents=record.assigned_agents,
            live_activated_at=record.live_activated_at,
            balance_usd=record.balance_usd,
            equity_usd=record.equity_usd,
            latency_ms=record.latency_ms,
            last_tested_at=record.last_tested_at,
            created_at=record.created_at,
            updated_at=record.updated_at,
        )

    def _record_audit(self, action: str, account_id: str, provider: str, actor: str, details: Dict[str, Any]) -> None:
        entry = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "action": action,
            "account_id": account_id,
            "provider": provider,
            "actor": actor,
            "details": details,
        }
        self._audit_log.append(entry)
        if len(self._audit_log) > 500:
            self._audit_log.pop(0)
        logger.info(f"AUDIT CREDENTIAL ACTION: {action} [{provider}/{account_id}] by {actor}")

    def get_audit_logs(self) -> List[Dict[str, Any]]:
        return list(reversed(self._audit_log))


# Global Account Manager Singleton
account_manager = AccountManager()


def get_account_manager() -> AccountManager:
    return account_manager

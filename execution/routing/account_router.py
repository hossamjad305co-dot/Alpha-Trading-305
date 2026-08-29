"""Alpha Trading 305 - Deterministic Account Router.

Guarantees the strict routing invariant:
Proposal -> Strategy -> Risk Engine -> Account Router -> Broker Router -> Execution Adapter.

Hard Rules:
1. NEVER select account by "first account", "default", "fallback", or "random".
2. LIVE proposals MUST NEVER route to DEMO accounts.
3. DEMO proposals MUST NEVER route to LIVE accounts.
4. If target account cannot be uniquely and unambiguously resolved: BLOCK EXECUTION.
5. If requesting agent is not authorized on the target account: BLOCK EXECUTION.
"""

import logging
from typing import List, Optional, Tuple
from core.schemas.credentials import AccountResponse
from core.schemas.proposals import TradeProposal
from core.security.account_manager import AccountManager, get_account_manager

logger = logging.getLogger("alpha.routing.account")


class AccountRouter:
    """Deterministic Trading Account Router."""

    def __init__(self, account_manager: Optional[AccountManager] = None):
        self.account_mgr = account_manager or get_account_manager()

    def resolve_account(self, proposal: TradeProposal) -> Tuple[bool, Optional[AccountResponse], str]:
        """Unambiguously resolve the authoritative target trading account for a proposal."""
        target_env = (proposal.environment or "DEMO").upper()
        req_agent = proposal.agent_code
        req_acc_id = proposal.account_id
        req_broker = proposal.broker_id.lower().replace("-", "_") if proposal.broker_id else None

        # Ignore placeholder default string if agent or broker is specified
        if req_acc_id in ["acc-main-default", "default", ""]:
            req_acc_id = None

        # 1. Explicit Account ID Path
        if req_acc_id:
            account = self.account_mgr.get_account(req_acc_id)
            if not account:
                msg = f"Account routing failed: explicit account_id '{req_acc_id}' not found in registry."
                logger.warning(f"🛡️ ACCOUNT ROUTER VETO: {msg}")
                return False, None, msg

            if not account.is_enabled:
                msg = f"Account routing failed: account '{req_acc_id}' is disabled."
                logger.warning(f"🛡️ ACCOUNT ROUTER VETO: {msg}")
                return False, None, msg

            # Hard Environment Isolation Check
            if target_env == "LIVE" and account.environment != "LIVE":
                msg = f"Environment violation: LIVE proposal attempted to route to DEMO/SANDBOX account '{req_acc_id}'."
                logger.error(f"🚨 ACCOUNT ROUTER VETO: {msg}")
                return False, None, msg

            if target_env != "LIVE" and account.environment == "LIVE":
                msg = f"Environment violation: DEMO proposal attempted to route to LIVE real-money account '{req_acc_id}'."
                logger.error(f"🚨 ACCOUNT ROUTER VETO: {msg}")
                return False, None, msg

            # Agent Authorization Check (if agent is specified)
            if req_agent and account.assigned_agents and req_agent not in account.assigned_agents:
                msg = f"Authorization violation: agent '{req_agent}' is not authorized on account '{req_acc_id}' (assigned: {account.assigned_agents})."
                logger.warning(f"🛡️ ACCOUNT ROUTER VETO: {msg}")
                return False, None, msg

            # Broker Match Check (if broker is specified)
            if req_broker and account.provider != req_broker:
                msg = f"Broker mismatch: requested broker '{req_broker}' does not match account broker '{account.provider}'."
                logger.warning(f"🛡️ ACCOUNT ROUTER VETO: {msg}")
                return False, None, msg

            return True, account, f"Account '{account.id}' resolved explicitly."

        # 2. Agent Assignment Resolution Path
        if req_agent:
            all_accounts = self.account_mgr.list_accounts()
            matching_accounts: List[AccountResponse] = []
            for acc in all_accounts:
                if not acc.is_enabled:
                    continue
                if acc.environment != target_env:
                    continue
                if req_broker and acc.provider != req_broker:
                    continue
                if req_agent in acc.assigned_agents:
                    matching_accounts.append(acc)

            if len(matching_accounts) == 1:
                acc = matching_accounts[0]
                return True, acc, f"Account '{acc.id}' resolved via agent assignment for '{req_agent}'."
            elif len(matching_accounts) > 1:
                msg = (
                    f"Ambiguous account routing: agent '{req_agent}' is assigned to {len(matching_accounts)} "
                    f"matching {target_env} accounts ({[a.id for a in matching_accounts]}). Explicit account_id required."
                )
                logger.warning(f"🛡️ ACCOUNT ROUTER VETO: {msg}")
                return False, None, msg
            else:
                msg = f"Account routing failed: no enabled {target_env} account found assigned to agent '{req_agent}'."
                logger.warning(f"🛡️ ACCOUNT ROUTER VETO: {msg}")
                return False, None, msg

        # 3. Broker Singleton Path
        if req_broker:
            all_accounts = self.account_mgr.list_accounts(provider=req_broker)
            matching_accounts = [acc for acc in all_accounts if acc.is_enabled and acc.environment == target_env]
            if len(matching_accounts) == 1:
                acc = matching_accounts[0]
                return True, acc, f"Account '{acc.id}' resolved via unique broker singleton for '{req_broker}'."
            elif len(matching_accounts) > 1:
                msg = (
                    f"Ambiguous account routing: {len(matching_accounts)} enabled {target_env} accounts exist for broker '{req_broker}'. "
                    "Explicit account_id or agent_code assignment required."
                )
                logger.warning(f"🛡️ ACCOUNT ROUTER VETO: {msg}")
                return False, None, msg
            else:
                msg = f"Account routing failed: no enabled {target_env} account found for broker '{req_broker}'."
                logger.warning(f"🛡️ ACCOUNT ROUTER VETO: {msg}")
                return False, None, msg

        # 4. Fallback: Ambiguous / Underspecified Routing -> FAIL CLOSED
        msg = "Ambiguous account routing: trade proposal did not specify a resolvable account_id, agent_code, or unique broker."
        logger.warning(f"🛡️ ACCOUNT ROUTER VETO: {msg}")
        return False, None, msg


_account_router: Optional[AccountRouter] = None


def get_account_router() -> AccountRouter:
    global _account_router
    if _account_router is None:
        _account_router = AccountRouter()
    return _account_router

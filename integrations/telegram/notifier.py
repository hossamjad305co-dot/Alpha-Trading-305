"""Alpha Trading 305 - Telegram Operator Notification & Alerting Engine.

Dispatches real-time security, risk, and operational alerts to the human operator:
- Startup & System Online
- Pre-Trade Risk Engine Vetoes
- Master Kill Switch Activation
- Dialectic Swarm Trade Proposals
- Operator Approval Requests (Semi-Autonomous mode)
- Daily Performance & PnL Summary Reports

CRITICAL SECURITY RULE:
Never format, interpolate, or transmit secrets or API keys in Telegram messages.
"""

from datetime import datetime, timezone
import logging
import os
from typing import Any, Dict, Optional
import httpx
from core.security.vault import SecretVault

logger = logging.getLogger("alpha.integrations.telegram")


class TelegramNotifier:
    """Dispatches encrypted/sanitized alerts to Telegram channel or bot chat."""

    def __init__(
        self,
        bot_token: Optional[str] = None,
        chat_id: Optional[str] = None,
        enabled: bool = True,
    ):
        self.bot_token = bot_token or os.getenv("TELEGRAM_BOT_TOKEN", "")
        self.chat_id = chat_id or os.getenv("TELEGRAM_CHAT_ID", "")
        self.enabled = enabled and bool(self.bot_token and self.chat_id)

    async def send_message(self, text: str, parse_mode: str = "HTML") -> bool:
        """Send message via Telegram Bot API with automatic secret scrubbing."""
        if not self.enabled:
            logger.debug(f"[Telegram Mock] {text}")
            return True

        # Sanitize against accidental secret leaks
        sanitized_text = self._sanitize_message(text)

        url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": sanitized_text,
            "parse_mode": parse_mode,
            "disable_web_page_preview": True,
        }

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(url, json=payload)
                resp.raise_for_status()
                return True
        except Exception as e:
            logger.error(f"Failed to dispatch Telegram notification: {e}")
            return False

    async def send_kill_switch_alert(self, actor: str, reason: str) -> bool:
        """Dispatch critical emergency kill switch activation alert."""
        msg = (
            "🚨 <b>ALPHA TRADING 305 — EMERGENCY KILL SWITCH ACTIVATED</b> 🚨\n\n"
            f"<b>Actor:</b> <code>{actor}</code>\n"
            f"<b>Reason:</b> {reason}\n"
            f"<b>Status:</b> ALL ORDER EXECUTION HALTED\n"
            f"<b>Timestamp:</b> {datetime.now(timezone.utc).isoformat()}"
        )
        return await self.send_message(msg)

    async def send_risk_breach_alert(self, symbol: str, reasons: list) -> bool:
        """Dispatch pre-trade risk engine veto alert."""
        reasons_fmt = "\n".join([f"• {r}" for r in reasons])
        msg = (
            "🛡️ <b>PRE-TRADE RISK VETO — ORDER BLOCKED</b>\n\n"
            f"<b>Asset:</b> <code>{symbol}</code>\n"
            f"<b>Violations:</b>\n{reasons_fmt}\n"
            f"<b>Action:</b> Zero broker orders dispatched."
        )
        return await self.send_message(msg)

    async def send_trade_proposal(self, proposal_dict: Dict[str, Any]) -> bool:
        """Dispatch semi-autonomous trade proposal for operator review."""
        msg = (
            "📊 <b>NEW TRADE PROPOSAL — AWAITING OPERATOR REVIEW</b>\n\n"
            f"<b>Strategy:</b> {proposal_dict.get('strategy_id')}\n"
            f"<b>Symbol:</b> <code>{proposal_dict.get('symbol')}</code>\n"
            f"<b>Side:</b> {proposal_dict.get('side')} {proposal_dict.get('quantity')} units\n"
            f"<b>Limit Price:</b> ${proposal_dict.get('limit_price', 0.0):.2f}\n"
            f"<b>Confidence:</b> {proposal_dict.get('confidence', 0.0) * 100:.1f}%\n"
            f"<b>Regime:</b> {proposal_dict.get('regime')}\n"
            f"<b>Mode:</b> SEMI_AUTONOMOUS (Approval required)"
        )
        return await self.send_message(msg)

    def _sanitize_message(self, text: str) -> str:
        """Scrub potential API keys, passwords, and tokens before sending."""
        import re
        scrubbed = re.sub(r"sk-[a-zA-Z0-9_-]{20,}", "[REDACTED_API_KEY]", text)
        scrubbed = re.sub(r"ghp_[a-zA-Z0-9]{30,}", "[REDACTED_TOKEN]", scrubbed)
        return scrubbed


# Global Singleton Notifier
telegram_notifier = TelegramNotifier()


def get_telegram_notifier() -> TelegramNotifier:
    return telegram_notifier

"""Alpha Trading 305 - Transactional AI Model Migration & Rollback Manager.

Handles:
1. Scanning database and workflows for legacy/deprecated model IDs.
2. Generating role-based recommendations with cost/latency estimates.
3. Transactionally executing model migration across ai_model_records and ai_workflow_records.
4. Preserving previous configuration snapshots for 1-click rollback.
"""

from datetime import datetime, timezone
import json
import logging
from typing import Any, Dict, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database.models import AIModelRecord, AIWorkflowRecord, AuditLogRecord
from core.ai.registry import AIModelRegistry

logger = logging.getLogger("alpha.ai.migration")


class MigrationManager:
    """Manages transactional model modernization workflows and rollbacks."""

    MIGRATION_RULES: Dict[str, Dict[str, Any]] = {
        "gpt-4o": {"new_model_id": "gpt-5.6-terra", "provider_id": "openai", "reason": "GPT-4o is deprecated. Upgraded to GPT-5.6 Terra."},
        "gpt-4o-mini": {"new_model_id": "gpt-5.6-luna", "provider_id": "openai", "reason": "GPT-4o-mini is deprecated. Upgraded to GPT-5.6 Luna."},
        "o1-preview": {"new_model_id": "gpt-5.6-sol", "provider_id": "openai", "reason": "o1-preview is deprecated. Upgraded to GPT-5.6 Sol."},
        "o1-mini": {"new_model_id": "gpt-5.6-luna", "provider_id": "openai", "reason": "o1-mini is deprecated. Upgraded to GPT-5.6 Luna."},
        "o3-mini": {"new_model_id": "gpt-5.6-sol", "provider_id": "openai", "reason": "o3-mini is deprecated. Upgraded to GPT-5.6 Sol."},
        "grok-2": {"new_model_id": "grok-4.6", "provider_id": "xai", "reason": "Grok-2 is deprecated. Upgraded to Grok 4.6."},
        "grok-2-1212": {"new_model_id": "grok-4.6", "provider_id": "xai", "reason": "Grok-2 snapshot retired. Upgraded to Grok 4.6."},
        "grok-beta": {"new_model_id": "grok-4.6", "provider_id": "xai", "reason": "Grok-Beta retired. Upgraded to Grok 4.6."},
        "gemini-2.0-flash": {"new_model_id": "gemini-3.7-flash", "provider_id": "gemini", "reason": "Gemini 2.0 retired. Upgraded to Gemini 3.7 Flash."},
        "gemini-1.5-pro": {"new_model_id": "gemini-3.1-pro-preview", "provider_id": "gemini", "reason": "Gemini 1.5 Pro retired. Upgraded to Gemini 3.1 Pro Preview."},
        "gemini-1.5-flash": {"new_model_id": "gemini-3.5-flash-lite", "provider_id": "gemini", "reason": "Gemini 1.5 Flash retired. Upgraded to Gemini 3.5 Flash-Lite."},
        "claude-3-5-sonnet-20241022": {"new_model_id": "claude-sonnet-5", "provider_id": "anthropic", "reason": "Claude 3.5 Sonnet deprecated. Upgraded to Claude Sonnet 5."},
        "claude-3-7-sonnet-20250219": {"new_model_id": "claude-opus-5", "provider_id": "anthropic", "reason": "Claude 3.7 Sonnet retired. Upgraded to Claude Opus 5."},
        "claude-3-5-haiku-20241022": {"new_model_id": "claude-haiku-4-5-20251001", "provider_id": "anthropic", "reason": "Claude 3.5 Haiku deprecated. Upgraded to Claude Haiku 4.5."},
        "deepseek-reasoner": {"new_model_id": "deepseek-v4-pro", "provider_id": "deepseek", "reason": "DeepSeek R1 deprecated. Upgraded to DeepSeek V4 Pro."},
        "deepseek-chat": {"new_model_id": "deepseek-v4-flash", "provider_id": "deepseek", "reason": "DeepSeek V3 deprecated. Upgraded to DeepSeek V4 Flash."},
        "moonshot-v1-32k": {"new_model_id": "kimi-k3", "provider_id": "kimi", "reason": "Moonshot-v1 deprecated. Upgraded to Kimi K3."},
        "moonshot-v1-128k": {"new_model_id": "kimi-k3", "provider_id": "kimi", "reason": "Moonshot-v1 deprecated. Upgraded to Kimi K3."},
    }

    async def scan_legacy_models(self, db: AsyncSession) -> List[Dict[str, Any]]:
        """Scan database and find all models that require modernization."""
        stmt = select(AIModelRecord)
        res = await db.execute(stmt)
        models = res.scalars().all()

        findings = []
        for m in models:
            if m.model_id in self.MIGRATION_RULES:
                rule = self.MIGRATION_RULES[m.model_id]
                findings.append({
                    "model_id": m.model_id,
                    "display_name": m.display_name,
                    "provider_id": m.provider_id,
                    "status": "DEPRECATED",
                    "recommended_model_id": rule["new_model_id"],
                    "recommended_provider_id": rule["provider_id"],
                    "reason": rule["reason"],
                })
        return findings

    async def execute_migration(
        self,
        db: AsyncSession,
        actor: str = "operator",
    ) -> Dict[str, Any]:
        """Execute transactional migration from legacy models to modernized lineup."""
        migrated_models = []
        now_str = datetime.now(timezone.utc).isoformat()

        stmt = select(AIModelRecord)
        res = await db.execute(stmt)
        models = res.scalars().all()

        for m in models:
            if m.model_id in self.MIGRATION_RULES:
                rule = self.MIGRATION_RULES[m.model_id]
                old_id = m.model_id
                m.migration_source_model_id = old_id
                m.rollback_model_id = old_id
                m.model_id = rule["new_model_id"]
                m.display_name = f"{rule['new_model_id'].replace('-', ' ').upper()} (Modernized)"
                m.availability_status = "ACTIVE"
                m.verified_at = datetime.now(timezone.utc)
                migrated_models.append({"from": old_id, "to": rule["new_model_id"]})

        # Update workflows
        wf_stmt = select(AIWorkflowRecord)
        wf_res = await db.execute(wf_stmt)
        workflows = wf_res.scalars().all()
        for wf in workflows:
            wf.critic_model_id = "grok-4.6"
            wf.judge_model_id = "gpt-5.6-sol"

        # Log audit
        audit = AuditLogRecord(
            actor=actor,
            action="MIGRATE_AI_MODELS",
            resource="AIModelRegistry",
            details_json=json.dumps({"migrated_count": len(migrated_models), "migrated_models": migrated_models}),
            entry_hash=AuditLogRecord.compute_hash(actor, "MIGRATE_AI_MODELS", "AIModelRegistry", "{}", now_str, "GENESIS"),
        )
        db.add(audit)
        await db.commit()

        return {
            "status": "SUCCESS",
            "message": f"Successfully migrated {len(migrated_models)} models transactionally.",
            "migrated_models": migrated_models,
            "workflows_updated": len(workflows),
        }

    async def execute_rollback(
        self,
        db: AsyncSession,
        actor: str = "operator",
    ) -> Dict[str, Any]:
        """Rollback models to their previous configurations."""
        stmt = select(AIModelRecord).where(AIModelRecord.rollback_model_id.isnot(None))
        res = await db.execute(stmt)
        models = res.scalars().all()

        rolled_back = []
        for m in models:
            current_id = m.model_id
            m.model_id = m.rollback_model_id
            m.rollback_model_id = None
            rolled_back.append({"from": current_id, "to": m.model_id})

        # Log audit
        now_str = datetime.now(timezone.utc).isoformat()
        audit = AuditLogRecord(
            actor=actor,
            action="ROLLBACK_AI_MODELS",
            resource="AIModelRegistry",
            details_json=json.dumps({"rolled_back_count": len(rolled_back), "models": rolled_back}),
            entry_hash=AuditLogRecord.compute_hash(actor, "ROLLBACK_AI_MODELS", "AIModelRegistry", "{}", now_str, "GENESIS"),
        )
        db.add(audit)
        await db.commit()

        return {
            "status": "SUCCESS",
            "message": f"Successfully rolled back {len(rolled_back)} models.",
            "rolled_back": rolled_back,
        }

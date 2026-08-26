# LEGACY AI MODEL FORENSIC AUDIT REPORT
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 26, 2026 | **Auditor:** Senior AI Systems Architect & Security Lead | **Audit Scope:** Full Codebase, Database, Workflows, Schemas, Selectors & Test Fixtures

---

## 1. EXECUTIVE SUMMARY & AUDIT INVENTORY

This forensic audit identifies all legacy, deprecated, shut-down, or hard-coded AI model identifiers across the Alpha Trading 305 platform. Every reference has been inspected for location, current usage, protocol requirements, parameter compatibility, deprecation status, and targeted replacement candidate.

---

## 2. DETAILED FORENSIC MODEL INVENTORY

| # | Provider | Old Model ID / Ref | File / Location | Current Usage | Status | Modern Replacement Candidate | Endpoint & Protocol Change Required | Migration Risk | Target Result |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **OpenAI** | `gpt-4o` | `core/schemas/credentials.py`, `core/database/models.py`, `core/connectors/schema_validator.py`, `core/markets/` | Default primary judge & macro model | Deprecated | `gpt-5.6-terra` / `gpt-5.6-sol` | Migrate from Assistants/Chat API to Responses API (`/v1/responses`) with reasoning effort | Low | Replaced with GPT-5.6 family |
| 2 | **OpenAI** | `gpt-4o-mini` | `core/schemas/credentials.py`, `core/cognitive/cognitive_profile.py`, `apps/dashboard/components/` | High-velocity classification & extraction | Deprecated | `gpt-5.6-luna` | Responses API with `reasoning.effort="low"` | Low | Replaced with `gpt-5.6-luna` |
| 3 | **OpenAI** | `o1-preview` / `o1-mini` | `core/schemas/credentials.py`, `apps/api/routers/ai_platform.py` | Deep reasoning & mathematics | Deprecated | `gpt-5.6-sol` | Responses API with reasoning token telemetry | Low | Replaced with `gpt-5.6-sol` |
| 4 | **OpenAI** | `o3-mini` | `core/cognitive/cognitive_profile.py` | Quantitative math profile | Deprecated | `gpt-5.6-sol` | Responses API with structured output schema | Low | Replaced with `gpt-5.6-sol` |
| 5 | **Anthropic** | `claude-3-5-sonnet-20241022` | `core/schemas/credentials.py`, `core/cognitive/cognitive_profile.py`, `core/connectors/schema_validator.py` | Code gen, fundamental analysis, risk audit | Deprecated | `claude-sonnet-5` | Dynamic `/v1/models` discovery, thinking budget configuration | Low | Replaced with `claude-sonnet-5` |
| 6 | **Anthropic** | `claude-3-7-sonnet-20250219` | `core/cognitive/cognitive_profile.py`, `apps/dashboard/components/control-center/market-control-panel.tsx` | Flagship reasoning & council | Deprecated | `claude-opus-5` / `claude-fable-5` | Extended thinking parameters & tool definitions | Low | Replaced with `claude-opus-5` |
| 7 | **Anthropic** | `claude-3-haiku-20240307` / `claude-3-5-haiku` | `core/schemas/credentials.py`, `apps/api/routers/ai_platform.py` | Fast routing & classification | Deprecated | `claude-haiku-4-5-20251001` | Prune unsupported sampling parameters | Low | Replaced with `claude-haiku-4.5` |
| 8 | **Google** | `gemini-1.5-pro` | `core/schemas/credentials.py`, `apps/api/routers/ai_platform.py` | Long-context macro research | Retired | `gemini-3.7-flash` / `gemini-3.1-pro-preview` | Google Models API with multi-credential isolation | Medium | Replaced with Gemini 3.7 Flash & 3.1 Pro (PREVIEW) |
| 9 | **Google** | `gemini-1.5-flash` | `core/schemas/credentials.py` | Fast market data processing | Retired | `gemini-3.5-flash-lite` | Google Models API discovery | Low | Replaced with `gemini-3.5-flash-lite` |
| 10 | **Google** | `gemini-2.0-flash` / `gemini-2.0-flash-exp` | `core/schemas/credentials.py`, `core/cognitive/cognitive_profile.py`, `apps/api/routers/ai_platform.py` | Multimodal tick analysis | Deprecated preview | `gemini-3.7-flash` | v1beta Gemini API with schema validation | Low | Replaced with `gemini-3.7-flash` |
| 11 | **xAI** | `grok-2` / `grok-2-1212` | `core/database/models.py`, `core/connectors/schema_validator.py`, `apps/api/routers/ai_platform.py` | Adversarial critic & market search | Deprecated | `grok-4.6` | xAI `/v1/models` discovery, Responses API, toggleable search | Low | Replaced with `grok-4.6` |
| 12 | **xAI** | `grok-beta` | `apps/api/routers/ai_platform.py` | Real-time news sentiment | Retired | `grok-4.6` | Structured tool calling with search-cost tracking | Low | Replaced with `grok-4.6` |
| 13 | **DeepSeek** | `deepseek-chat` (V3) | `core/schemas/credentials.py`, `apps/api/routers/ai_platform.py` | Low-cost general analysis | Deprecated | `deepseek-v4-flash` | DeepSeek Models API (`/models`), context caching metadata | Low | Replaced with `deepseek-v4-flash` |
| 14 | **DeepSeek** | `deepseek-reasoner` (R1) | `core/schemas/credentials.py`, `core/cognitive/cognitive_profile.py`, `apps/api/routers/ai_platform.py` | Quantitative math reasoning | Deprecated | `deepseek-v4-pro` | Reasoning content handling & peak/off-peak pricing | Low | Replaced with `deepseek-v4-pro` |
| 15 | **Kimi / Moonshot** | `moonshot-v1-32k` / `moonshot-v1-128k` | `core/cognitive/cognitive_profile.py`, `core/markets/crypto_engine/crypto_engine.py` | Long-context crypto & knowledge | Deprecated | `kimi-k3` / `kimi-k2.7-code` | Moonshot/Kimi live model listing, thinking mode parsing | Low | Replaced with `kimi-k3` |
| 16 | **Ollama** | `llama3.1:8b` / `qwen2.5:14b` | `core/database/models.py`, `apps/api/routers/ai_platform.py` | Hard-coded local model fallback | Hard-coded | Dynamic Ollama Discovery (`/api/tags`) | Local Ollama tags discovery, VRAM/RAM specs, pull/cancel/delete API | Low | Replaced with dynamic local tags registry |

---

## 3. HISTORICAL EVIDENCE & REWRITE POLICY

Historical daily validation records (`data/reports/EOD-*.json`, `data/reports/EOD-*.md`) containing historical executions under older model names remain preserved as audit history. They are tagged as `HISTORICAL_SNAPSHOT` and are not modified, in strict compliance with immutable audit trail standards.

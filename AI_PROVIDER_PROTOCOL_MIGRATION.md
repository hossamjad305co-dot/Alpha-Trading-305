# AI PROVIDER PROTOCOL MIGRATION REPORT
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 26, 2026 | **Protocol Architecture:** Responses API, Messages V1, Gemini v1beta, Ollama Tags

---

## 1. EXECUTIVE OVERVIEW

This document specifies the technical protocol modernization executed across all AI provider adapters in Alpha Trading 305. All deprecated endpoints (including legacy OpenAI Assistants API and raw unstructured completions) have been decommissioned in favor of modern structured reasoning protocols.

---

## 2. DETAILED PROTOCOL SPECIFICATIONS BY PROVIDER

### A. OpenAI GPT-5.6 Protocol Architecture
- **API Endpoint:** `/v1/responses` (Responses API)
- **Models Supported:** `gpt-5.6-sol`, `gpt-5.6-terra`, `gpt-5.6-luna`, `gpt-5.6`
- **Key Capabilities:**
  - `reasoning.effort`: `"low"`, `"medium"`, `"high"`
  - Granular Token Accounting: `usage.input_token_details.cached_tokens`, `usage.output_token_details.reasoning_tokens`
  - Strict JSON Schema: `text: { "format": { "type": "json_schema", "json_schema": { "strict": true, "schema": ... } } }`
  - Multi-Turn Continuity: `previous_response_id`
  - Privacy Identifier: SHA-256 pseudonymized user safety hash (`aifos_operator_305`)

### B. Anthropic Claude 5 Protocol Architecture
- **API Endpoint:** `/v1/messages`
- **Models Supported:** `claude-fable-5`, `claude-opus-5`, `claude-sonnet-5`, `claude-haiku-4-5-20251001`
- **Key Capabilities:**
  - Extended Thinking: `thinking: { "type": "enabled", "budget_tokens": 2048 | 4096 | 8192 }`
  - Parameter Pruning: Automatic omission of `temperature` and `top_p` when extended thinking is active to avoid 400 errors.
  - Live Discovery: `GET /v1/models`

### C. Google Gemini 3.x Protocol Architecture
- **API Endpoint:** `/v1beta/models/{model_id}:generateContent`
- **Models Supported:** `gemini-3.7-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite`, `gemini-3.1-pro-preview` (PREVIEW), `gemini-3.1-flash-lite`
- **Key Capabilities:**
  - Multi-Credential Separation: Separate API keys, project IDs, and quota tracking.
  - Modalities: Text, Vision, Audio, and 1M+ Long-Context reasoning.
  - Live Discovery: `GET /v1beta/models?key={api_key}`

### D. xAI Grok 4.6 Protocol Architecture
- **API Endpoint:** `/v1/chat/completions` & `/v1/responses`
- **Models Supported:** `grok-4.6`
- **Key Capabilities:**
  - Adversarial Critique & Real-time News: Structured tool calling.
  - Explicit Search Toggle: `search: { "mode": "live" }` with separate search query cost attribution ($0.005/query).

### E. DeepSeek V4 Protocol Architecture
- **API Endpoint:** `https://api.deepseek.com/v1/chat/completions`
- **Models Supported:** `deepseek-v4-flash`, `deepseek-v4-pro`, `deepseek-v4-flash-vision-exp`
- **Key Capabilities:**
  - Reasoning Content: Separates `<think>` reasoning block from final quantitative response.
  - Context Caching: `prompt_cache_hit_tokens` tracking with 90% cost reduction.

### F. Kimi / Moonshot K3 Protocol Architecture
- **API Endpoint:** `https://api.moonshot.cn/v1/chat/completions`
- **Models Supported:** `kimi-k3`, `kimi-k2.7-code`, `kimi-k2.7-code-highspeed`, `kimi-k2.6`
- **Key Capabilities:**
  - Long-Context Macro Synthesis: Up to 256k context window for multi-document central bank monetary policy research.

### G. Local Ollama Protocol Architecture
- **API Endpoint:** `http://localhost:11434/api/chat` & `/api/tags`
- **Key Capabilities:**
  - Zero API Cost inference.
  - Dynamic local tags discovery, RAM/VRAM footprint calculation, and speed benchmarking.

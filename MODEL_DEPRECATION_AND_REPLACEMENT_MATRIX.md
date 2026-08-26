# MODEL DEPRECATION AND REPLACEMENT MATRIX
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 26, 2026 | **Governance Status:** Deprecations Enforced

---

## 1. COMPREHENSIVE MIGRATION REPLACEMENT MATRIX

| Legacy / Deprecated ID | Provider | Status | Verified Modern Replacement | Reason for Deprecation |
| :--- | :--- | :--- | :--- | :--- |
| `gpt-4o` | OpenAI | DEPRECATED | `gpt-5.6-terra` | Legacy completions protocol; replaced by Responses API. |
| `gpt-4o-mini` | OpenAI | DEPRECATED | `gpt-5.6-luna` | Replaced by faster and cheaper Luna sub-model. |
| `gpt-4` | OpenAI | RETIRED | `gpt-5.6-sol` | High latency and deprecated pricing structure. |
| `gpt-3.5-turbo` | OpenAI | SHUT DOWN | `gpt-5.6-luna` | Official provider shutdown. |
| `o1` / `o1-preview` | OpenAI | DEPRECATED | `gpt-5.6-sol` | Consolidated into native reasoning effort parameters. |
| `o3` / `o3-mini` | OpenAI | DEPRECATED | `gpt-5.6-sol` / `gpt-5.6-terra` | Merged into GPT-5.6 reasoning stack. |
| `claude-3-5-sonnet-20241022` | Anthropic | DEPRECATED | `claude-sonnet-5` | Superseded by Claude 5 architecture. |
| `claude-3-5-haiku-20241022` | Anthropic | DEPRECATED | `claude-haiku-4-5-20251001` | Superseded by Haiku 4.5. |
| `claude-3-opus-20240229` | Anthropic | RETIRED | `claude-opus-5` | Upgraded to Claude 5 Opus with extended thinking. |
| `gemini-2.0-flash` | Google | RETIRED | `gemini-3.7-flash` | Upgraded to Gemini 3.7 Flash Hybrid reasoning. |
| `gemini-1.5-pro` | Google | RETIRED | `gemini-3.1-pro-preview` | Upgraded to Gemini 3.1 Pro 2M context. |
| `grok-2` / `grok-beta` | xAI | DEPRECATED | `grok-4.6` | Upgraded to Grok 4.6 Responses API with live search. |
| `deepseek-chat` (v3) | DeepSeek | DEPRECATED | `deepseek-v4-flash` | Superseded by DeepSeek V4 architecture. |
| `deepseek-reasoner` (r1)| DeepSeek | DEPRECATED | `deepseek-v4-pro` | Superseded by DeepSeek V4 Pro Reasoner. |
| `moonshot-v1-32k` | Kimi | DEPRECATED | `kimi-k3` | Upgraded to Kimi K3 256k synthesis model. |

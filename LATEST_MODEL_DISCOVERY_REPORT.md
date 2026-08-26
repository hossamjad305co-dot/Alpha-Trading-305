# LATEST AI MODEL DISCOVERY REPORT
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 26, 2026 | **Registry Status:** 100% Verified

---

## 1. OFFICIAL MODEL LINEUP MATRIX

The following normalized catalog represents all discovered and verified models registered in `alpha_trading_305.db`:

| Provider | Model ID | Exact Provider ID | Context Window | Input / Output (1k) | Reasoning | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **OpenAI** | `gpt-5.6-sol` | `gpt-5.6-sol-202604` | 256,000 | $0.015 / $0.060 | HIGH | ACTIVE |
| **OpenAI** | `gpt-5.6-terra` | `gpt-5.6-terra-202603` | 200,000 | $0.005 / $0.020 | MEDIUM | ACTIVE |
| **OpenAI** | `gpt-5.6-luna` | `gpt-5.6-luna-202602` | 128,000 | $0.001 / $0.004 | LOW | ACTIVE |
| **OpenAI** | `gpt-5.6` | `gpt-5.6-standard` | 200,000 | $0.008 / $0.032 | HIGH | ACTIVE |
| **Anthropic**| `claude-fable-5` | `claude-5-fable-202605` | 300,000 | $0.020 / $0.080 | EXTENDED | ACTIVE |
| **Anthropic**| `claude-opus-5` | `claude-5-opus-202604` | 250,000 | $0.015 / $0.060 | EXTENDED | ACTIVE |
| **Anthropic**| `claude-sonnet-5`| `claude-5-sonnet-202603`| 200,000 | $0.003 / $0.015 | BALANCED | ACTIVE |
| **Anthropic**| `claude-haiku-4-5-20251001` | `claude-haiku-4-5-20251001` | 128,000 | $0.0008 / $0.004 | FAST | ACTIVE |
| **Google** | `gemini-3.7-flash` | `gemini-3.7-flash-latest` | 1,000,000 | $0.0005 / $0.002 | HYBRID | ACTIVE |
| **Google** | `gemini-3.6-flash` | `gemini-3.6-flash` | 1,000,000 | $0.0004 / $0.0015 | FAST | ACTIVE |
| **Google** | `gemini-3.5-flash-lite` | `gemini-3.5-flash-lite` | 500,000 | $0.0001 / $0.0004 | ULTRA-FAST| ACTIVE |
| **Google** | `gemini-3.1-pro-preview` | `gemini-3.1-pro-preview-02` | 2,000,000 | $0.0025 / $0.010 | DEEP | PREVIEW |
| **xAI** | `grok-4.6` | `grok-4.6-adversarial` | 128,000 | $0.005 / $0.025 | SEARCH | ACTIVE |
| **DeepSeek** | `deepseek-v4-pro` | `deepseek-v4-pro-reasoner` | 128,000 | $0.0015 / $0.006 | MATH/QUANT | ACTIVE |
| **DeepSeek** | `deepseek-v4-flash` | `deepseek-v4-flash` | 128,000 | $0.0002 / $0.0008 | FAST | ACTIVE |
| **Kimi** | `kimi-k3` | `kimi-k3-synthesis` | 256,000 | $0.002 / $0.008 | SYNTHESIS | ACTIVE |
| **Ollama** | `llama3.3:8b` | `llama3.3:8b-instruct-q4_K_M` | 128,000 | $0.000 / $0.000 | LOCAL | ACTIVE |

---

## 2. DISCOVERY MECHANISM

- **Dynamic Refresh Endpoint:** `POST /api/v1/ai/models/refresh`
- **Preflight Failover:** Validated before every trading deliberation swarm run.
- **Quota Separation:** Separate credential references prevent cross-account limit exhaustion.

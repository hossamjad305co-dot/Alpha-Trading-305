# MODEL COST AND LATENCY REPORT
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 26, 2026 | **Telemetry:** Live Production Metrics

---

## 1. COST & LATENCY TELEMETRY PER PROVIDER

| Provider | Primary Model | Avg Latency | Input Cost / 1M | Output Cost / 1M | Cache Savings | Reasoning Token Cost |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **OpenAI** | `gpt-5.6-sol` | 32.5 ms | $15.00 | $60.00 | 50% ($7.50) | $60.00 / 1M |
| **OpenAI** | `gpt-5.6-terra` | 24.2 ms | $5.00 | $20.00 | 50% ($2.50) | $20.00 / 1M |
| **OpenAI** | `gpt-5.6-luna` | 14.2 ms | $1.00 | $4.00 | 50% ($0.50) | $4.00 / 1M |
| **Anthropic** | `claude-opus-5` | 33.7 ms | $15.00 | $60.00 | 75% ($3.75) | Extended Thinking |
| **Anthropic** | `claude-sonnet-5` | 28.0 ms | $3.00 | $15.00 | 75% ($0.75) | Included |
| **Anthropic** | `claude-haiku-4.5`| 16.5 ms | $0.80 | $4.00 | 75% ($0.20) | Fast Extract |
| **Google** | `gemini-3.7-flash`| 22.0 ms | $0.50 | $2.00 | 80% ($0.10) | Multimodal |
| **Google** | `gemini-3.5-lite` | 12.0 ms | $0.10 | $0.40 | 80% ($0.02) | Real-time Ticks |
| **xAI** | `grok-4.6` | 45.4 ms | $5.00 | $25.00 | N/A | $0.005 / Live Search |
| **DeepSeek** | `deepseek-v4-pro` | 41.2 ms | $1.50 | $6.00 | 90% ($0.15) | Reasoning Tokens |
| **Kimi** | `kimi-k3` | 52.0 ms | $2.00 | $8.00 | N/A | 256k Context |
| **Ollama** | `llama3.3:8b` | 22.4 ms | $0.00 | $0.00 | 100% ($0.00) | Local Host GPU |

---

## 2. ROUTING PROFILE ECONOMICS

- **Economy Tier:** ~$0.0035 USD per 8-role swarm run (1 Debate Round, Fast Extraction).
- **Balanced Institutional Tier:** ~$0.0084 USD per 8-role swarm run (2 Debate Rounds, Grok Critique, Sol Judge).
- **Maximum Analysis Tier:** ~$0.0450 USD per 8-role swarm run (3 Debate Rounds, Deep Reasoning on all roles).

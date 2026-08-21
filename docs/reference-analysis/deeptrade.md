# Reference Architecture Analysis: DeepTrade (levkila-trade)

**Repository Name**: DeepTrade / levkila-trade (AliKelDev)  
**Repository URL**: https://github.com/AliKelDev/levkila-trade  
**License**: MIT / Open Source  
**Analysis Date**: August 2026  

---

## 1. Architectural Overview
DeepTrade provides an autonomous crypto-trading agent framework with DeepSeek / OpenAI LLMs governed by a rule-based "Constitution" (an immutable set of safety laws embedded in every prompt and verified before trade execution). It includes a real-time Dash control dashboard and execution telemetry.

```
Market Data ──► LLM Reasoner ──► Constitution Verifier ──► Execution Engine
                                            │
                                            ▼
                                  Dash Control Terminal
```

## 2. Dependencies
- Python 3.11+
- Dash / Plotly
- DeepSeek / OpenAI API
- SQLite / Redis

## 3. License & IP Classification
- **License**: MIT
- **Legal Reuse Status**: Excellent concepts for constitutional AI safety in trading. Independent clean-room implementation upgrades python-based Dash UI to a full institutional Next.js 15 Dark Terminal.

## 4. Useful Modules & Concepts
- **Constitutional Guardrails**: Explicit axioms that cannot be violated under any prompt injection (e.g. Never risk more than X%, Never trade without stop-loss, Never average down on a losing position).
- **Execution Telemetry**: Live stream of reasoning tokens and verification flags displayed to the operator.

## 5. Dangerous Coupling & Weaknesses
- **Prompt-Based Enforcement Only**: Early iterations relied on the LLM itself to "obey the constitution" in natural language without hard-coded deterministic mathematical enforcement.
- **Monolithic Single Agent**: One large prompt handled technical analysis, risk evaluation, and order sizing simultaneously.

## 6. What Alpha Trading 305 Implements & Improves
1. **Dual-Layer Enforcement**: Prompts contain safety guidelines, but the deterministic Risk Engine (`risk/engine.py`) enforces mathematical limits in pure Python code outside the LLM context.
2. **Decomposed Agent Specialization**: Distinct specialized agents (Technical, Fundamental, Macro, News, Sentiment, Quant, Risk) feeding into a research manager debate.
3. **Next.js 15 Institutional Dashboard**: Fast, responsive, WebSocket-connected trading terminal with 24 dedicated views.

# Reference Architecture Analysis: TradingAgents

**Repository Name**: TradingAgents (TauricResearch / SboTeaman / Hasan8123)  
**Repository URL**: https://github.com/SboTeaman/trading-agents  
**License**: Apache-2.0 / MIT Compatible Research Framework  
**Analysis Date**: August 2026  

---

## 1. Architectural Overview
TradingAgents introduces a multi-agent financial simulation framework structured around human institutional roles (Macro Analyst, Fundamental Analyst, Technical Analyst, News Sentiment Analyst, Risk Manager, and Portfolio Manager). Agents generate independent analyses that are aggregated and debated before proposing portfolio rebalancing or trades.

```
Market Data / News Feeds
         │
         ├──► Fundamental Agent ──┐
         ├──► Technical Agent   ──┼─► Research Debate ──► Portfolio Manager ──► Execution
         ├──► Macro Agent       ──┤
         └──► Sentiment Agent   ──┘
```

## 2. Dependencies
- Python 3.10+
- LangChain / LangGraph for stateful agent cycles
- Pydantic for schema validation
- Pandas, NumPy, yfinance for market feeds
- OpenAI / Anthropic client SDKs

## 3. License & IP Classification
- **License**: Apache-2.0
- **Legal Reuse Status**: Concepts and architectural patterns are permissible for clean-room implementation. Code logic must remain independent and tailored to Alpha Trading 305's strict risk-enforced design.

## 4. Useful Modules & Concepts
- **Specialized Persona Prompts**: Segmenting prompt instructions strictly by domain of competence (e.g. Technical analyst focuses only on OHLCV, momentum, volatility; Fundamental analyst on financial statements).
- **Debate & Contradiction Resolution**: Forcing agents with opposing viewpoints (e.g., Bull vs Bear) to highlight invalidation criteria.

## 5. Dangerous Coupling & Weaknesses
- **Unbounded Agent Authority**: In early iterations, agent consensus directly triggered broker orders without an independent, deterministic mathematical risk engine.
- **Vulnerability to Hallucinated Data**: Agents sometimes hallucinated macro metrics or historical prices when external tool calls timed out.
- **Single-Provider Dependency**: Tightly coupled to OpenAI API wrappers without unified multi-provider fallback.

## 6. What Alpha Trading 305 Implements & Improves
1. **Zero-Trust AI Execution**: AI outputs are strictly non-executable suggestions. The deterministic Risk Engine retains absolute veto (`BLOCK`) and position clamping (`REDUCE`).
2. **Schema-Enforced Outputs**: Strict Pydantic models with `score`, `confidence`, `evidence`, `risk_flags`, and `invalidation_conditions`.
3. **Multi-Provider Fallback**: Dynamic routing between OpenAI, Anthropic, and local/mock fallback providers with automatic latency and cost tracking.
4. **Historical Calibration**: Agent weights in consensus dynamically adapt based on historical Brier scores and regime-specific prediction accuracy.

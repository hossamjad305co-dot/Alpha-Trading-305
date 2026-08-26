# EVENT-DRIVEN AGENT ROUTING SPECIFICATION
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 27, 2026 | **Module:** `core/ai/event_router.py`

---

## 1. 4-TIER HIERARCHICAL EXECUTION POLICY

```
Market Tick / Feed
       │
       ▼
┌────────────────────────────────────────────────────────┐
│ TIER 0: Zero-Token Deterministic Processing (Local)    │
│ - Data Freshness Watchdog (< 60s)                      │
│ - Market Schedule & Holiday Check                      │
│ - Spread Filter (<= Max Spread BPS)                    │
│ - Technical Indicators (RSI, ATR, MACD, Volume Flow)   │
│ - HMM Regime Detector (Bull, Bear, Volatility, Range)  │
└──────────────────────────┬─────────────────────────────┘
                           │
             [ Setup Criteria Met? ]
             ├── NO  ──► [ TERMINATE AT ZERO TOKEN COST ] (95%+ of ticks)
             │
             └── YES ──►
┌────────────────────────────────────────────────────────┐
│ TIER 1: Low-Cost Extraction & Sentiment                │
│ - Model: Gemini 3.5 Flash-Lite / GPT-5.6 Luna          │
│ - Structured News Relevance & Macro Classification     │
└──────────────────────────┬─────────────────────────────┘
                           │
             [ Valid Candidate? ]
             ├── NO  ──► [ TERMINATE ANALYSIS ]
             │
             └── YES ──►
┌────────────────────────────────────────────────────────┐
│ TIER 2: Specialist Analysis & Adversarial Critique     │
│ - Targeted Specialist from 166 Agent Catalog           │
│ - Adversarial Critic: xAI Grok 4.6                     │
└──────────────────────────┬─────────────────────────────┘
                           │
             [ Specialist Disagreement > 30%? ]
             ├── NO  ──► [ CONSENSUS REACHED -> NET EDGE CALCULATION ]
             │
             └── YES ──►
┌────────────────────────────────────────────────────────┐
│ TIER 3: Premium Adjudication (Disagreement Resolution) │
│ - Model: GPT-5.6 Sol / Claude Opus 5                   │
│ - Final Boundary Adjudication & Rationale Validation   │
└────────────────────────────────────────────────────────┘
```

---

## 2. COST MITIGATION METRICS

- **Zero-Token Termination Rate:** Over 95% of incoming tick evaluations terminate locally at Tier 0.
- **Budget Circuit Breaker:** When monthly AI spend reaches the configured cap ($5.00), the system automatically defaults to pure quantitative local execution without halting paper trading.

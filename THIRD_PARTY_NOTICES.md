# Third-Party Notices and Attribution

Alpha Trading 305 is an independent, clean-room software platform. It references architectural patterns and research concepts from various open-source initiatives while maintaining an independent, decoupled codebase.

Below is the formal log of reference projects studied, their licenses, and clean-room implementation notes:

---

### 1. TradingAgents
* **Repository**: `TauricResearch/TradingAgents` / `SboTeaman/trading-agents`
* **URL**: https://github.com/SboTeaman/trading-agents
* **License**: Apache License 2.0
* **Concepts Analyzed**: Multi-agent persona separation (Macro, Fundamental, Technical, Sentiment), research debate orchestration.
* **Alpha Trading 305 Implementation**: Independent clean-room architecture enforcing strict Pydantic v2 JSON schema outputs, multi-provider routing (OpenAI/Anthropic/Mock), and deterministic mathematical risk gating. No original source code copied.

---

### 2. LLM-Auto-Trader
* **Repository**: `Erfaniaa/LLM-Auto-Trader`
* **URL**: https://github.com/Erfaniaa/LLM-Auto-Trader
* **License**: MIT License
* **Concepts Analyzed**: Walk-forward cross-validation, Purged Cross-Validation (CPCV), Probability of Backtest Overfitting (PBO).
* **Alpha Trading 305 Implementation**: Reimplemented quantitative cross-validation algorithms from first mathematical principles for multi-asset markets (Stocks, ETFs, Crypto, FX).

---

### 3. OpenTraitor
* **Repository**: `liljestk/open-traitor`
* **URL**: https://github.com/liljestk/open-traitor
* **License**: MIT License
* **Concepts Analyzed**: Decoupled broker interfaces (Coinbase, IBKR), asynchronous event dispatching, human-in-the-loop approvals.
* **Alpha Trading 305 Implementation**: Built an independent `BaseBroker` abstraction layer with dedicated in-memory/database paper broker and headless event bus notifications.

---

### 4. RLAIF Trader
* **Repository**: `zd87pl/rlaif-trader`
* **URL**: https://github.com/zd87pl/rlaif-trader
* **License**: MIT License
* **Concepts Analyzed**: Post-trade AI critique loops, multi-horizon outcome evaluation (1h, 4h, 24h, 7d).
* **Alpha Trading 305 Implementation**: Engineered a mathematical learning engine pairing AI qualitative critique with deterministic Brier calibration scores and error classification taxonomies.

---

### 5. LLM Trader
* **Repository**: `qrak/LLM_trader`
* **URL**: https://github.com/qrak/LLM_trader
* **License**: MIT License
* **Concepts Analyzed**: Multimodal chart analysis, memory-augmented market analogies.
* **Alpha Trading 305 Implementation**: Developed vectorized technical indicator library and hierarchical market memory module with structured fallback logic.

---

### 6. DeepTrade (levkila-trade)
* **Repository**: `AliKelDev/levkila-trade`
* **URL**: https://github.com/AliKelDev/levkila-trade
* **License**: MIT License
* **Concepts Analyzed**: Constitutional AI guardrails, real-time telemetry streaming.
* **Alpha Trading 305 Implementation**: Developed dual-layer constitutional safety: system prompts paired with a non-bypassable, hard-coded Python risk engine (`risk/engine.py`).

---

### 7. n8n Trading Bot
* **Repository**: `jacobfranco/n8n-trading-bot`
* **URL**: https://github.com/jacobfranco/n8n-trading-bot
* **License**: MIT License
* **Concepts Analyzed**: Low-code event-driven webhook triggers for news and daily reporting.
* **Alpha Trading 305 Implementation**: Designed dedicated REST webhook endpoints (`/api/v1/webhooks/*`) and standalone workflow templates (`workflows/n8n/`).

import os
import sys
import json

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from core.agents.registry_service import get_agent_registry_service

def generate_doc():
    svc = get_agent_registry_service()
    agents = svc.list_all_agents()
    graph = svc.get_topology_graph()
    
    doc = []
    doc.append("# ALPHA TRADING 305 — 166-AGENT ARCHITECTURE SPECIFICATION\n")
    doc.append("## Authoritative Multi-Asset Swarm & Deterministic Identity System\n\n")
    doc.append("**Total Specialist Agents:** 166  \n")
    doc.append("**Departments Count:** 13 (12 Market Product Departments + 1 Portfolio Governance Council)  \n")
    doc.append("**Architectural Flow Layers:** 6  \n")
    doc.append("**Directed Topology Edges:** 328  \n")
    doc.append("**Operational Posture:** DEMO / SANDBOX ONLY (Strict Fail-Closed Protection)  \n\n")
    doc.append("---\n\n")
    
    doc.append("## 1. Deterministic Coding & Semantic Structure\n\n")
    doc.append("Every agent in the swarm is assigned a permanent, unique, and deterministic identity code:\n\n")
    doc.append("```text\n")
    doc.append("[DEPARTMENT_PREFIX]-[ROLE_MNEMONIC]-[NUMERIC_ID]\n")
    doc.append("Example: FX-MAC-001 -> FOREX | Macro Trend Specialist | Numeric ID 001\n")
    doc.append("Example: CR-ONC-011 -> CRYPTO | On-Chain Intelligence | Numeric ID 011\n")
    doc.append("Example: OPT-GRK-086 -> OPTIONS | Greeks & Volatility Specialist | Numeric ID 086\n")
    doc.append("Example: PRT-DEV-166 -> PORTFOLIO | Systemic Contagion Devil's Advocate | Numeric ID 166\n")
    doc.append("```\n\n")
    doc.append("---\n\n")
    
    doc.append("## 2. The 6 Architectural Flow Layers\n\n")
    doc.append("1. **Layer 1: DATA INGESTION & MICROSTRUCTURE** (`DATA_INGESTION`)\n")
    doc.append("   - Order book tick feeds, session overlaps, news sentiment, real-time macroeconomic calendars.\n")
    doc.append("2. **Layer 2: SPECIALIST SIGNAL ANALYSIS** (`SIGNAL_ANALYSIS`)\n")
    doc.append("   - Quantitative factor scoring, statistical momentum, valuation models, options surface pricing.\n")
    doc.append("3. **Layer 3: RISK EVALUATION & ADVERSARIAL CRITIQUE** (`RISK_EVALUATION`)\n")
    doc.append("   - Parametric VaR verification, margin constraints, daily loss lock ($6.00 / 1.5% NAV), devil's advocates.\n")
    doc.append("4. **Layer 4: STRATEGY EXECUTION & SYNTHESIS** (`STRATEGY_EXECUTION`)\n")
    doc.append("   - Asset-class engine synthesis, lot sizing, spread-aware execution routing.\n")
    doc.append("5. **Layer 5: MULTI-ASSET PORTFOLIO COORDINATION** (`PORTFOLIO_COORDINATION`)\n")
    doc.append("   - Cross-asset covariance matrix, risk parity weighting, gross/net leverage caps.\n")
    doc.append("6. **Layer 6: MASTER SUPERVISOR & CIRCUIT BREAKER** (`MASTER_SUPERVISOR`)\n")
    doc.append("   - Council consensus, emergency fail-closed circuit breaker, central execution router.\n\n")
    doc.append("---\n\n")
    
    doc.append("## 3. Department Breakdown & Specialist Inventory\n\n")
    doc.append("| # | Agent Code | Specialist Name | Department | Layer | Role | Preferred AI Model | Tier |\n")
    doc.append("| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: |\n")
    
    for a in agents:
        doc.append(f"| {a.numeric_id:03d} | `{a.agent_code}` | {a.name} | {a.asset_class} | `{a.layer}` | `{a.role}` | {a.preferred_model_id} | {a.tier_level} |\n")
        
    doc.append("\n---\n\n")
    doc.append("## 4. Directed Topology & Governance Edges\n\n")
    doc.append(f"- **Total Nodes:** {len(graph.nodes)}\n")
    doc.append(f"- **Total Directed Edges:** {len(graph.edges)}\n")
    doc.append("- **Deterministic Upstream Feeds:** Microstructure & Ingestion Layer -> Signal Specialists\n")
    doc.append("- **Adversarial Critique:** Risk Gatekeepers & Devil's Advocates evaluate all signal proposals\n")
    doc.append("- **Execution Synthesis:** Strategy Synthesizers route validated proposals to Demo Broker Gateways\n")
    doc.append("- **Emergency Veto:** Master Council retains instant fail-closed veto capability\n")
    
    out_path = os.path.join(r"C:\Users\pc\.gemini\antigravity-ide\scratch\alpha-trading-305\docs\architecture\166_AGENT_ARCHITECTURE.md")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("".join(doc))
    print(f"Generated {out_path} ({len(agents)} agents, {len(graph.edges)} edges)")

if __name__ == "__main__":
    generate_doc()

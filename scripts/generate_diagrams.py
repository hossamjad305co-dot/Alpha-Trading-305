import os
import sys
import subprocess

def create_svg_diagram(title, subtitle, width, height, elements_xml):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="100%" height="auto" style="background:#0f172a; border-radius:12px; font-family:'Segoe UI',-apple-system,BlinkMacSystemFont,Roboto,sans-serif;">
  <defs>
    <linearGradient id="primaryGlow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#3b82f6" />
      <stop offset="100%" stop-color="#1d4ed8" />
    </linearGradient>
    <linearGradient id="accentGlow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#10b981" />
      <stop offset="100%" stop-color="#047857" />
    </linearGradient>
    <linearGradient id="warnGlow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#f59e0b" />
      <stop offset="100%" stop-color="#b45309" />
    </linearGradient>
    <linearGradient id="dangerGlow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#ef4444" />
      <stop offset="100%" stop-color="#b91c1c" />
    </linearGradient>
    <linearGradient id="purpleGlow" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#8b5cf6" />
      <stop offset="100%" stop-color="#6d28d9" />
    </linearGradient>
    <filter id="dropShadow" x="-10%" y="-10%" width="120%" height="120%">
      <feDropShadow dx="0" dy="4" stdDeviation="6" flood-color="#000000" flood-opacity="0.4"/>
    </filter>
    <marker id="arrow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#64748b" />
    </marker>
    <marker id="arrowBlue" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#38bdf8" />
    </marker>
    <marker id="arrowGreen" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M 0 1 L 10 5 L 0 9 z" fill="#34d399" />
    </marker>
  </defs>

  <!-- Header -->
  <rect x="0" y="0" width="{width}" height="60" fill="#1e293b" rx="12" />
  <rect x="0" y="58" width="{width}" height="2" fill="#334155" />
  <circle cx="25" cy="30" r="7" fill="#ef4444" />
  <circle cx="45" cy="30" r="7" fill="#f59e0b" />
  <circle cx="65" cy="30" r="7" fill="#10b981" />
  <text x="95" y="36" fill="#f8fafc" font-size="16" font-weight="bold">{title}</text>
  <text x="{width - 25}" y="36" fill="#94a3b8" font-size="12" text-anchor="end">{subtitle}</text>

  <!-- Body Elements -->
  {elements_xml}
</svg>"""

def build_all_diagrams(output_dirs):
    for out_dir in output_dirs:
        os.makedirs(out_dir, exist_ok=True)

    diagrams = {}

    # Diagram 1: System Architecture
    d1 = """
    <rect x="30" y="80" width="220" height="420" rx="8" fill="#1e293b" stroke="#334155" stroke-width="1.5" />
    <text x="140" y="105" fill="#38bdf8" font-size="13" font-weight="bold" text-anchor="middle">INGESTION &amp; DATA</text>
    <rect x="45" y="125" width="190" height="50" rx="6" fill="#0f172a" stroke="#38bdf8" stroke-width="1"/>
    <text x="140" y="155" fill="#f1f5f9" font-size="12" text-anchor="middle">Market Data (L1/L2)</text>
    <rect x="45" y="190" width="190" height="50" rx="6" fill="#0f172a" stroke="#38bdf8" stroke-width="1"/>
    <text x="140" y="220" fill="#f1f5f9" font-size="12" text-anchor="middle">Financial News &amp; Sentiment</text>
    <rect x="45" y="255" width="190" height="50" rx="6" fill="#0f172a" stroke="#38bdf8" stroke-width="1"/>
    <text x="140" y="285" fill="#f1f5f9" font-size="12" text-anchor="middle">TimescaleDB / Redis</text>
    <rect x="45" y="320" width="190" height="50" rx="6" fill="#0f172a" stroke="#38bdf8" stroke-width="1"/>
    <text x="140" y="350" fill="#f1f5f9" font-size="12" text-anchor="middle">Feature Engineering</text>

    <rect x="280" y="80" width="280" height="420" rx="8" fill="#1e293b" stroke="#8b5cf6" stroke-width="1.5" />
    <text x="420" y="105" fill="#c084fc" font-size="13" font-weight="bold" text-anchor="middle">AI &amp; QUANT REASONING</text>
    <rect x="295" y="125" width="250" height="45" rx="6" fill="#0f172a" stroke="#8b5cf6" stroke-width="1"/>
    <text x="420" y="152" fill="#f1f5f9" font-size="12" text-anchor="middle">Multi-Agent Swarm (5 Roles)</text>
    <rect x="295" y="180" width="250" height="45" rx="6" fill="#0f172a" stroke="#8b5cf6" stroke-width="1"/>
    <text x="420" y="207" fill="#f1f5f9" font-size="12" text-anchor="middle">Consensus Engine (LLM Ensemble)</text>
    <rect x="295" y="235" width="250" height="45" rx="6" fill="#0f172a" stroke="#8b5cf6" stroke-width="1"/>
    <text x="420" y="262" fill="#f1f5f9" font-size="12" text-anchor="middle">Regime Detector (HMM / ATR)</text>
    <rect x="295" y="290" width="250" height="45" rx="6" fill="#0f172a" stroke="#8b5cf6" stroke-width="1"/>
    <text x="420" y="317" fill="#f1f5f9" font-size="12" text-anchor="middle">Strategy Engine (Quant Factors)</text>
    <rect x="295" y="345" width="250" height="45" rx="6" fill="#0f172a" stroke="#8b5cf6" stroke-width="1"/>
    <text x="420" y="372" fill="#f1f5f9" font-size="12" text-anchor="middle">Vector Memory (Qdrant)</text>

    <rect x="590" y="80" width="280" height="420" rx="8" fill="#1e293b" stroke="#10b981" stroke-width="1.5" />
    <text x="730" y="105" fill="#34d399" font-size="13" font-weight="bold" text-anchor="middle">RISK &amp; EXECUTION ENGINE</text>
    <rect x="605" y="125" width="250" height="55" rx="6" fill="#0f172a" stroke="#ef4444" stroke-width="1.5"/>
    <text x="730" y="148" fill="#fca5a5" font-size="12" font-weight="bold" text-anchor="middle">Deterministic Risk Gate</text>
    <text x="730" y="168" fill="#94a3b8" font-size="10" text-anchor="middle">(Drawdown, Leverage, Limits)</text>
    <rect x="605" y="195" width="250" height="45" rx="6" fill="#0f172a" stroke="#10b981" stroke-width="1"/>
    <text x="730" y="222" fill="#f1f5f9" font-size="12" text-anchor="middle">Position Sizer (Kelly / VaR)</text>
    <rect x="605" y="250" width="250" height="45" rx="6" fill="#0f172a" stroke="#10b981" stroke-width="1"/>
    <text x="730" y="277" fill="#f1f5f9" font-size="12" text-anchor="middle">Order Manager (Smart Routing)</text>
    <rect x="605" y="305" width="250" height="45" rx="6" fill="#0f172a" stroke="#10b981" stroke-width="1"/>
    <text x="730" y="332" fill="#f1f5f9" font-size="12" text-anchor="middle">Broker Adapters (IBKR, Binance, Alpaca)</text>

    <path d="M 250 200 L 280 200" stroke="#38bdf8" stroke-width="2" marker-end="url(#arrowBlue)" />
    <path d="M 560 200 L 590 200" stroke="#8b5cf6" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 730 350 L 730 440 L 420 440 L 420 400" stroke="#34d399" stroke-width="2" stroke-dasharray="4" marker-end="url(#arrowGreen)" />
    <text x="575" y="460" fill="#94a3b8" font-size="11" text-anchor="middle">Closed Trade Post-Mortem &amp; Learning Feedback</text>
    """
    diagrams['01_system_architecture'] = create_svg_diagram("01 System Architecture", "Alpha Trading 305 Core Platform", 900, 520, d1)

    # Diagram 2: Data Architecture
    d2 = """
    <rect x="30" y="100" width="180" height="340" rx="8" fill="#1e293b" stroke="#38bdf8" stroke-width="1"/>
    <text x="120" y="125" fill="#38bdf8" font-size="13" font-weight="bold" text-anchor="middle">EXTERNAL DATA</text>
    <rect x="45" y="145" width="150" height="40" rx="4" fill="#0f172a"/><text x="120" y="170" fill="#e2e8f0" font-size="11" text-anchor="middle">CCXT Exchanges</text>
    <rect x="45" y="195" width="150" height="40" rx="4" fill="#0f172a"/><text x="120" y="220" fill="#e2e8f0" font-size="11" text-anchor="middle">Polygon.io / Alpaca</text>
    <rect x="45" y="245" width="150" height="40" rx="4" fill="#0f172a"/><text x="120" y="270" fill="#e2e8f0" font-size="11" text-anchor="middle">Financial News RSS</text>
    <rect x="45" y="295" width="150" height="40" rx="4" fill="#0f172a"/><text x="120" y="320" fill="#e2e8f0" font-size="11" text-anchor="middle">Macro / Fed St. Louis</text>

    <rect x="250" y="100" width="200" height="340" rx="8" fill="#1e293b" stroke="#f59e0b" stroke-width="1"/>
    <text x="350" y="125" fill="#fbbf24" font-size="13" font-weight="bold" text-anchor="middle">INGESTION &amp; BUFFER</text>
    <rect x="265" y="145" width="170" height="50" rx="4" fill="#0f172a"/><text x="350" y="175" fill="#e2e8f0" font-size="11" text-anchor="middle">WebSocket Feeder</text>
    <rect x="265" y="210" width="170" height="50" rx="4" fill="#0f172a"/><text x="350" y="240" fill="#e2e8f0" font-size="11" text-anchor="middle">Redis Stream Queue</text>
    <rect x="265" y="275" width="170" height="50" rx="4" fill="#0f172a"/><text x="350" y="305" fill="#e2e8f0" font-size="11" text-anchor="middle">Data Sanitizer &amp; Dedup</text>

    <rect x="490" y="100" width="200" height="340" rx="8" fill="#1e293b" stroke="#10b981" stroke-width="1"/>
    <text x="590" y="125" fill="#34d399" font-size="13" font-weight="bold" text-anchor="middle">PERSISTENCE LAYER</text>
    <rect x="505" y="145" width="170" height="50" rx="4" fill="#0f172a"/><text x="590" y="175" fill="#e2e8f0" font-size="11" text-anchor="middle">TimescaleDB (Ticks/Bars)</text>
    <rect x="505" y="210" width="170" height="50" rx="4" fill="#0f172a"/><text x="590" y="240" fill="#e2e8f0" font-size="11" text-anchor="middle">PostgreSQL (Relational)</text>
    <rect x="505" y="275" width="170" height="50" rx="4" fill="#0f172a"/><text x="590" y="305" fill="#e2e8f0" font-size="11" text-anchor="middle">Qdrant (Vector Embeddings)</text>

    <rect x="730" y="100" width="140" height="340" rx="8" fill="#1e293b" stroke="#8b5cf6" stroke-width="1"/>
    <text x="800" y="125" fill="#c084fc" font-size="13" font-weight="bold" text-anchor="middle">CONSUMERS</text>
    <rect x="740" y="150" width="120" height="40" rx="4" fill="#0f172a"/><text x="800" y="175" fill="#e2e8f0" font-size="11" text-anchor="middle">Quant Engine</text>
    <rect x="740" y="210" width="120" height="40" rx="4" fill="#0f172a"/><text x="800" y="235" fill="#e2e8f0" font-size="11" text-anchor="middle">AI Agents</text>
    <rect x="740" y="270" width="120" height="40" rx="4" fill="#0f172a"/><text x="800" y="295" fill="#e2e8f0" font-size="11" text-anchor="middle">Dashboard UI</text>

    <path d="M 210 270 L 250 270" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 450 270 L 490 270" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 690 270 L 730 270" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    """
    diagrams['02_data_architecture'] = create_svg_diagram("02 Data Architecture & Pipeline", "Alpha Trading 305 Ingestion & Storage", 900, 480, d2)

    # Diagram 3: Multi-Agent AI Architecture
    d3 = """
    <rect x="330" y="80" width="240" height="60" rx="8" fill="url(#purpleGlow)" filter="url(#dropShadow)" />
    <text x="450" y="115" fill="#ffffff" font-size="14" font-weight="bold" text-anchor="middle">ORCHESTRATOR / SUPERVISOR</text>

    <rect x="40" y="190" width="150" height="110" rx="6" fill="#1e293b" stroke="#38bdf8" stroke-width="1.5" />
    <text x="115" y="215" fill="#38bdf8" font-size="12" font-weight="bold" text-anchor="middle">Macro Agent</text>
    <text x="115" y="240" fill="#94a3b8" font-size="10" text-anchor="middle">Fed, Yield Curves,</text>
    <text x="115" y="255" fill="#94a3b8" font-size="10" text-anchor="middle">CPI, Inflation</text>

    <rect x="210" y="190" width="150" height="110" rx="6" fill="#1e293b" stroke="#34d399" stroke-width="1.5" />
    <text x="285" y="215" fill="#34d399" font-size="12" font-weight="bold" text-anchor="middle">Technical Agent</text>
    <text x="285" y="240" fill="#94a3b8" font-size="10" text-anchor="middle">RSI, MACD, EMA,</text>
    <text x="285" y="255" fill="#94a3b8" font-size="10" text-anchor="middle">Order Book Imbalance</text>

    <rect x="380" y="190" width="150" height="110" rx="6" fill="#1e293b" stroke="#fbbf24" stroke-width="1.5" />
    <text x="455" y="215" fill="#fbbf24" font-size="12" font-weight="bold" text-anchor="middle">Sentiment Agent</text>
    <text x="455" y="240" fill="#94a3b8" font-size="10" text-anchor="middle">FinBERT News Score,</text>
    <text x="455" y="255" fill="#94a3b8" font-size="10" text-anchor="middle">Social Momentum</text>

    <rect x="550" y="190" width="150" height="110" rx="6" fill="#1e293b" stroke="#f472b6" stroke-width="1.5" />
    <text x="625" y="215" fill="#f472b6" font-size="12" font-weight="bold" text-anchor="middle">Fundamental Agent</text>
    <text x="625" y="240" fill="#94a3b8" font-size="10" text-anchor="middle">Earnings, P/E, DCF,</text>
    <text x="625" y="255" fill="#94a3b8" font-size="10" text-anchor="middle">Balance Sheet Health</text>

    <rect x="720" y="190" width="150" height="110" rx="6" fill="#1e293b" stroke="#ef4444" stroke-width="1.5" />
    <text x="795" y="215" fill="#f87171" font-size="12" font-weight="bold" text-anchor="middle">Devil's Advocate</text>
    <text x="795" y="240" fill="#94a3b8" font-size="10" text-anchor="middle">Contrarian Challenge,</text>
    <text x="795" y="255" fill="#94a3b8" font-size="10" text-anchor="middle">Tail Risk &amp; Flaws</text>

    <rect x="250" y="340" width="400" height="90" rx="8" fill="#1e293b" stroke="#10b981" stroke-width="2" />
    <text x="450" y="370" fill="#34d399" font-size="14" font-weight="bold" text-anchor="middle">MULTI-MODEL CONSENSUS ENGINE</text>
    <text x="450" y="395" fill="#e2e8f0" font-size="11" text-anchor="middle">LLM Ensemble: Claude 3.7 + GPT-4o + Gemini 2.0 + DeepSeek R1</text>
    <text x="450" y="415" fill="#94a3b8" font-size="10" text-anchor="middle">Confidence Score &gt;= 75% | Weighted Voting Matrix</text>

    <path d="M 450 140 L 115 190" stroke="#8b5cf6" stroke-width="1.5" marker-end="url(#arrow)" />
    <path d="M 450 140 L 285 190" stroke="#8b5cf6" stroke-width="1.5" marker-end="url(#arrow)" />
    <path d="M 450 140 L 455 190" stroke="#8b5cf6" stroke-width="1.5" marker-end="url(#arrow)" />
    <path d="M 450 140 L 625 190" stroke="#8b5cf6" stroke-width="1.5" marker-end="url(#arrow)" />
    <path d="M 450 140 L 795 190" stroke="#8b5cf6" stroke-width="1.5" marker-end="url(#arrow)" />

    <path d="M 115 300 L 350 340" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrow)" />
    <path d="M 285 300 L 400 340" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrow)" />
    <path d="M 455 300 L 450 340" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrow)" />
    <path d="M 625 300 L 500 340" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrow)" />
    <path d="M 795 300 L 550 340" stroke="#64748b" stroke-width="1.5" marker-end="url(#arrow)" />
    """
    diagrams['03_ai_agent_architecture'] = create_svg_diagram("03 AI Multi-Agent Architecture", "Debate & Consensus Swarm", 900, 460, d3)

    # Diagram 4: News Intelligence Pipeline
    d4 = """
    <rect x="40" y="100" width="160" height="280" rx="8" fill="#1e293b" stroke="#38bdf8" stroke-width="1"/>
    <text x="120" y="125" fill="#38bdf8" font-size="12" font-weight="bold" text-anchor="middle">FEED INGESTION</text>
    <rect x="50" y="145" width="140" height="35" rx="4" fill="#0f172a"/><text x="120" y="167" fill="#e2e8f0" font-size="10" text-anchor="middle">RSS Financial News</text>
    <rect x="50" y="190" width="140" height="35" rx="4" fill="#0f172a"/><text x="120" y="212" fill="#e2e8f0" font-size="10" text-anchor="middle">SEC Filings / Edgar</text>
    <rect x="50" y="235" width="140" height="35" rx="4" fill="#0f172a"/><text x="120" y="257" fill="#e2e8f0" font-size="10" text-anchor="middle">Earnings Transcripts</text>
    <rect x="50" y="280" width="140" height="35" rx="4" fill="#0f172a"/><text x="120" y="302" fill="#e2e8f0" font-size="10" text-anchor="middle">Social / X Feeds</text>

    <rect x="240" y="100" width="180" height="280" rx="8" fill="#1e293b" stroke="#fbbf24" stroke-width="1"/>
    <text x="330" y="125" fill="#fbbf24" font-size="12" font-weight="bold" text-anchor="middle">PRE-PROCESSING</text>
    <rect x="255" y="150" width="150" height="45" rx="4" fill="#0f172a"/><text x="330" y="177" fill="#e2e8f0" font-size="10" text-anchor="middle">HTML Clean &amp; Boilerplate</text>
    <rect x="255" y="210" width="150" height="45" rx="4" fill="#0f172a"/><text x="330" y="237" fill="#e2e8f0" font-size="10" text-anchor="middle">SimHash Deduplication</text>
    <rect x="255" y="270" width="150" height="45" rx="4" fill="#0f172a"/><text x="330" y="297" fill="#e2e8f0" font-size="10" text-anchor="middle">Named Entity Tagging</text>

    <rect x="460" y="100" width="200" height="280" rx="8" fill="#1e293b" stroke="#8b5cf6" stroke-width="1"/>
    <text x="560" y="125" fill="#c084fc" font-size="12" font-weight="bold" text-anchor="middle">NLP &amp; SENTIMENT</text>
    <rect x="475" y="150" width="170" height="45" rx="4" fill="#0f172a"/><text x="560" y="177" fill="#e2e8f0" font-size="10" text-anchor="middle">FinBERT Sentiment Score</text>
    <rect x="475" y="210" width="170" height="45" rx="4" fill="#0f172a"/><text x="560" y="237" fill="#e2e8f0" font-size="10" text-anchor="middle">Entity Impact Extraction</text>
    <rect x="475" y="270" width="170" height="45" rx="4" fill="#0f172a"/><text x="560" y="297" fill="#e2e8f0" font-size="10" text-anchor="middle">Urgency &amp; Novelty Score</text>

    <rect x="700" y="100" width="160" height="280" rx="8" fill="#1e293b" stroke="#10b981" stroke-width="1"/>
    <text x="780" y="125" fill="#34d399" font-size="12" font-weight="bold" text-anchor="middle">STRATEGY FEED</text>
    <rect x="710" y="160" width="140" height="60" rx="4" fill="#0f172a"/><text x="780" y="185" fill="#e2e8f0" font-size="10" text-anchor="middle">Sentiment Vector</text><text x="780" y="202" fill="#94a3b8" font-size="9" text-anchor="middle">[-1.0 to +1.0]</text>
    <rect x="710" y="240" width="140" height="60" rx="4" fill="#0f172a"/><text x="780" y="265" fill="#e2e8f0" font-size="10" text-anchor="middle">News Event Alert</text><text x="780" y="282" fill="#94a3b8" font-size="9" text-anchor="middle">(High Volatility)</text>

    <path d="M 200 240 L 240 240" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 420 240 L 460 240" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 660 240 L 700 240" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    """
    diagrams['04_news_intelligence_pipeline'] = create_svg_diagram("04 News Intelligence Pipeline", "Real-Time Financial NLP & Sentiment", 900, 420, d4)

    # Diagram 5: Signal Generation Flow
    d5 = """
    <rect x="40" y="90" width="220" height="340" rx="8" fill="#1e293b" stroke="#38bdf8" stroke-width="1.5"/>
    <text x="150" y="115" fill="#38bdf8" font-size="13" font-weight="bold" text-anchor="middle">REGIME DETECTION</text>
    <rect x="55" y="135" width="190" height="50" rx="4" fill="#0f172a"/><text x="150" y="165" fill="#f8fafc" font-size="11" text-anchor="middle">Gaussian HMM (3 Regimes)</text>
    <rect x="55" y="195" width="190" height="50" rx="4" fill="#0f172a"/><text x="150" y="225" fill="#f8fafc" font-size="11" text-anchor="middle">Trend Strength (ADX / EMA)</text>
    <rect x="55" y="255" width="190" height="50" rx="4" fill="#0f172a"/><text x="150" y="285" fill="#f8fafc" font-size="11" text-anchor="middle">Volatility Clustering (ATR/GARCH)</text>
    <rect x="55" y="315" width="190" height="50" rx="4" fill="#0f172a"/><text x="150" y="345" fill="#f8fafc" font-size="11" text-anchor="middle">Regime Classification Out</text>

    <rect x="300" y="90" width="260" height="340" rx="8" fill="#1e293b" stroke="#8b5cf6" stroke-width="1.5"/>
    <text x="430" y="115" fill="#c084fc" font-size="13" font-weight="bold" text-anchor="middle">STRATEGY MODULES</text>
    <rect x="315" y="135" width="230" height="45" rx="4" fill="#0f172a"/><text x="430" y="162" fill="#f8fafc" font-size="11" text-anchor="middle">Mean Reversion (Bollinger/Z-Score)</text>
    <rect x="315" y="190" width="230" height="45" rx="4" fill="#0f172a"/><text x="430" y="217" fill="#f8fafc" font-size="11" text-anchor="middle">Momentum Breakout (Donchian/Vol)</text>
    <rect x="315" y="245" width="230" height="45" rx="4" fill="#0f172a"/><text x="430" y="272" fill="#f8fafc" font-size="11" text-anchor="middle">Statistical Arbitrage (Cointegration)</text>
    <rect x="315" y="300" width="230" height="45" rx="4" fill="#0f172a"/><text x="430" y="327" fill="#f8fafc" font-size="11" text-anchor="middle">Order Flow Imbalance (L2 Depth)</text>

    <rect x="600" y="90" width="260" height="340" rx="8" fill="#1e293b" stroke="#10b981" stroke-width="1.5"/>
    <text x="730" y="115" fill="#34d399" font-size="13" font-weight="bold" text-anchor="middle">FACTOR COMBINATION</text>
    <rect x="615" y="145" width="230" height="60" rx="4" fill="#0f172a"/><text x="730" y="170" fill="#f8fafc" font-size="11" text-anchor="middle">Dynamic Multi-Factor Weighting</text><text x="730" y="190" fill="#94a3b8" font-size="10" text-anchor="middle">Regime-conditioned weights</text>
    <rect x="615" y="225" width="230" height="60" rx="4" fill="#0f172a"/><text x="730" y="250" fill="#f8fafc" font-size="11" text-anchor="middle">Raw Signal Generation</text><text x="730" y="270" fill="#94a3b8" font-size="10" text-anchor="middle">Direction: BUY / SELL / NEUTRAL</text>
    <rect x="615" y="305" width="230" height="60" rx="4" fill="#0f172a"/><text x="730" y="330" fill="#f8fafc" font-size="11" text-anchor="middle">Signal Confidence Matrix</text><text x="730" y="350" fill="#94a3b8" font-size="10" text-anchor="middle">Target Score: [0.0 to 1.0]</text>

    <path d="M 260 260 L 300 260" stroke="#38bdf8" stroke-width="2" marker-end="url(#arrowBlue)" />
    <path d="M 560 260 L 600 260" stroke="#8b5cf6" stroke-width="2" marker-end="url(#arrow)" />
    """
    diagrams['05_signal_generation_flow'] = create_svg_diagram("05 Signal Generation Flow", "Regime Detection & Factor Synthesis", 900, 460, d5)

    # Diagram 6: Deterministic Risk Management Flow
    d6 = """
    <rect x="40" y="170" width="160" height="70" rx="6" fill="#1e293b" stroke="#38bdf8" stroke-width="1.5" />
    <text x="120" y="200" fill="#38bdf8" font-size="12" font-weight="bold" text-anchor="middle">TRADE PROPOSAL</text>
    <text x="120" y="220" fill="#94a3b8" font-size="10" text-anchor="middle">From AI / Quant Engine</text>

    <rect x="250" y="90" width="380" height="320" rx="8" fill="#1e293b" stroke="#ef4444" stroke-width="2" />
    <text x="440" y="120" fill="#f87171" font-size="14" font-weight="bold" text-anchor="middle">DETERMINISTIC RISK ENGINE</text>

    <rect x="270" y="140" width="340" height="40" rx="4" fill="#0f172a" stroke="#334155"/>
    <text x="440" y="165" fill="#f8fafc" font-size="11" text-anchor="middle">1. Daily Drawdown Check (&lt; Max Cap)</text>

    <rect x="270" y="190" width="340" height="40" rx="4" fill="#0f172a" stroke="#334155"/>
    <text x="440" y="215" fill="#f8fafc" font-size="11" text-anchor="middle">2. Total Gross &amp; Net Exposure Caps</text>

    <rect x="270" y="240" width="340" height="40" rx="4" fill="#0f172a" stroke="#334155"/>
    <text x="440" y="265" fill="#f8fafc" font-size="11" text-anchor="middle">3. Single-Asset &amp; Sector Correlation Gate</text>

    <rect x="270" y="290" width="340" height="40" rx="4" fill="#0f172a" stroke="#334155"/>
    <text x="440" y="315" fill="#f8fafc" font-size="11" text-anchor="middle">4. Kelly / VaR Sizing &amp; Leverage Gate</text>

    <rect x="270" y="340" width="340" height="40" rx="4" fill="#0f172a" stroke="#334155"/>
    <text x="440" y="365" fill="#f8fafc" font-size="11" text-anchor="middle">5. Kill-Switch / Circuit Breaker Status</text>

    <rect x="690" y="110" width="170" height="80" rx="6" fill="#1e293b" stroke="#10b981" stroke-width="2" />
    <text x="775" y="140" fill="#34d399" font-size="13" font-weight="bold" text-anchor="middle">APPROVED</text>
    <text x="775" y="160" fill="#94a3b8" font-size="10" text-anchor="middle">Routed to Order Manager</text>
    <text x="775" y="175" fill="#94a3b8" font-size="10" text-anchor="middle">with Adjusted Size</text>

    <rect x="690" y="270" width="170" height="80" rx="6" fill="#1e293b" stroke="#ef4444" stroke-width="2" />
    <text x="775" y="300" fill="#ef4444" font-size="13" font-weight="bold" text-anchor="middle">REJECTED / BLOCKED</text>
    <text x="775" y="320" fill="#94a3b8" font-size="10" text-anchor="middle">Logged to Audit Trail</text>
    <text x="775" y="335" fill="#94a3b8" font-size="10" text-anchor="middle">Alert sent to Telegram/UI</text>

    <path d="M 200 205 L 250 205" stroke="#38bdf8" stroke-width="2" marker-end="url(#arrowBlue)" />
    <path d="M 630 150 L 690 150" stroke="#34d399" stroke-width="2" marker-end="url(#arrowGreen)" />
    <path d="M 630 310 L 690 310" stroke="#ef4444" stroke-width="2" marker-end="url(#arrow)" />
    """
    diagrams['06_risk_management_flow'] = create_svg_diagram("06 Deterministic Risk Gate Flow", "Pre-Trade Validation & Safety Rules", 900, 440, d6)

    # Diagram 7: Execution Flow
    d7 = """
    <rect x="30" y="100" width="180" height="300" rx="8" fill="#1e293b" stroke="#10b981" stroke-width="1.5"/>
    <text x="120" y="125" fill="#34d399" font-size="12" font-weight="bold" text-anchor="middle">ORDER MANAGER</text>
    <rect x="45" y="145" width="150" height="45" rx="4" fill="#0f172a"/><text x="120" y="172" fill="#f8fafc" font-size="10" text-anchor="middle">Order Validation</text>
    <rect x="45" y="200" width="150" height="45" rx="4" fill="#0f172a"/><text x="120" y="227" fill="#f8fafc" font-size="10" text-anchor="middle">Algo Slicing (TWAP/VWAP)</text>
    <rect x="45" y="255" width="150" height="45" rx="4" fill="#0f172a"/><text x="120" y="282" fill="#f8fafc" font-size="10" text-anchor="middle">Smart Router (Least Cost)</text>
    <rect x="45" y="310" width="150" height="45" rx="4" fill="#0f172a"/><text x="120" y="337" fill="#f8fafc" font-size="10" text-anchor="middle">Order State Machine</text>

    <rect x="260" y="100" width="190" height="300" rx="8" fill="#1e293b" stroke="#38bdf8" stroke-width="1.5"/>
    <text x="355" y="125" fill="#38bdf8" font-size="12" font-weight="bold" text-anchor="middle">BROKER GATEWAY</text>
    <rect x="275" y="145" width="160" height="45" rx="4" fill="#0f172a"/><text x="355" y="172" fill="#f8fafc" font-size="10" text-anchor="middle">Interactive Brokers (TWS)</text>
    <rect x="275" y="200" width="160" height="45" rx="4" fill="#0f172a"/><text x="355" y="227" fill="#f8fafc" font-size="10" text-anchor="middle">Alpaca Trading API</text>
    <rect x="275" y="255" width="160" height="45" rx="4" fill="#0f172a"/><text x="355" y="282" fill="#f8fafc" font-size="10" text-anchor="middle">Binance / CCXT Adapter</text>
    <rect x="275" y="310" width="160" height="45" rx="4" fill="#0f172a"/><text x="355" y="337" fill="#f8fafc" font-size="10" text-anchor="middle">Paper Matching Simulator</text>

    <rect x="500" y="100" width="180" height="300" rx="8" fill="#1e293b" stroke="#f59e0b" stroke-width="1.5"/>
    <text x="590" y="125" fill="#fbbf24" font-size="12" font-weight="bold" text-anchor="middle">FILL RECONCILIATION</text>
    <rect x="515" y="150" width="150" height="50" rx="4" fill="#0f172a"/><text x="590" y="175" fill="#f8fafc" font-size="10" text-anchor="middle">Partial Fill Tracking</text>
    <rect x="515" y="215" width="150" height="50" rx="4" fill="#0f172a"/><text x="590" y="240" fill="#f8fafc" font-size="10" text-anchor="middle">Slippage Calculation</text>
    <rect x="515" y="280" width="150" height="50" rx="4" fill="#0f172a"/><text x="590" y="305" fill="#f8fafc" font-size="10" text-anchor="middle">Fee &amp; Rebate Audit</text>

    <rect x="730" y="100" width="140" height="300" rx="8" fill="#1e293b" stroke="#8b5cf6" stroke-width="1.5"/>
    <text x="800" y="125" fill="#c084fc" font-size="12" font-weight="bold" text-anchor="middle">POST-TRADE</text>
    <rect x="740" y="160" width="120" height="60" rx="4" fill="#0f172a"/><text x="800" y="185" fill="#f8fafc" font-size="10" text-anchor="middle">Ledger Posting</text><text x="800" y="202" fill="#94a3b8" font-size="9" text-anchor="middle">(Postgres Audit)</text>
    <rect x="740" y="240" width="120" height="60" rx="4" fill="#0f172a"/><text x="800" y="265" fill="#f8fafc" font-size="10" text-anchor="middle">Position Update</text><text x="800" y="282" fill="#94a3b8" font-size="9" text-anchor="middle">(Real-Time Net)</text>

    <path d="M 210 250 L 260 250" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 450 250 L 500 250" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 680 250 L 730 250" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    """
    diagrams['07_execution_flow'] = create_svg_diagram("07 Order Execution & Broker Flow", "Smart Routing, Matching & Settlement", 900, 430, d7)

    # Diagram 8: n8n Automation Architecture
    d8 = """
    <rect x="40" y="100" width="180" height="320" rx="8" fill="#1e293b" stroke="#f43f5e" stroke-width="1.5"/>
    <text x="130" y="125" fill="#fb7185" font-size="13" font-weight="bold" text-anchor="middle">TRIGGERS &amp; WEBHOOKS</text>
    <rect x="55" y="145" width="150" height="45" rx="4" fill="#0f172a"/><text x="130" y="172" fill="#f8fafc" font-size="11" text-anchor="middle">Daily Cron (07:00 UTC)</text>
    <rect x="55" y="200" width="150" height="45" rx="4" fill="#0f172a"/><text x="130" y="227" fill="#f8fafc" font-size="11" text-anchor="middle">Risk Event Webhook</text>
    <rect x="55" y="255" width="150" height="45" rx="4" fill="#0f172a"/><text x="130" y="282" fill="#f8fafc" font-size="11" text-anchor="middle">Trade Fill Webhook</text>
    <rect x="55" y="310" width="150" height="45" rx="4" fill="#0f172a"/><text x="130" y="337" fill="#f8fafc" font-size="11" text-anchor="middle">LLM Anomaly Alert</text>

    <rect x="270" y="100" width="340" height="320" rx="8" fill="#1e293b" stroke="#fb923c" stroke-width="2"/>
    <text x="440" y="125" fill="#fdba74" font-size="14" font-weight="bold" text-anchor="middle">n8n WORKFLOW ENGINE</text>
    <rect x="290" y="145" width="300" height="50" rx="4" fill="#0f172a"/><text x="440" y="170" fill="#f8fafc" font-size="11" text-anchor="middle">Morning Briefing Generator</text><text x="440" y="185" fill="#94a3b8" font-size="9" text-anchor="middle">Extracts Macro + Technicals + Positions</text>
    <rect x="290" y="210" width="300" height="50" rx="4" fill="#0f172a"/><text x="440" y="235" fill="#f8fafc" font-size="11" text-anchor="middle">Risk Breach Escalation</text><text x="440" y="250" fill="#94a3b8" font-size="9" text-anchor="middle">Triggers Telegram Priority Alarm + SMS</text>
    <rect x="290" y="275" width="300" height="50" rx="4" fill="#0f172a"/><text x="440" y="300" fill="#f8fafc" font-size="11" text-anchor="middle">Daily Performance Sync</text><text x="440" y="315" fill="#94a3b8" font-size="9" text-anchor="middle">Appends PnL &amp; Sharpe to Google Sheet</text>
    <rect x="290" y="340" width="300" height="50" rx="4" fill="#0f172a"/><text x="440" y="365" fill="#f8fafc" font-size="11" text-anchor="middle">Automated Trade Debrief</text><text x="440" y="380" fill="#94a3b8" font-size="9" text-anchor="middle">Generates Google Doc Report</text>

    <rect x="660" y="100" width="200" height="320" rx="8" fill="#1e293b" stroke="#38bdf8" stroke-width="1.5"/>
    <text x="760" y="125" fill="#38bdf8" font-size="13" font-weight="bold" text-anchor="middle">CONNECTED DESTINATIONS</text>
    <rect x="675" y="145" width="170" height="45" rx="4" fill="#0f172a"/><text x="760" y="172" fill="#f8fafc" font-size="11" text-anchor="middle">Telegram / Discord Bots</text>
    <rect x="675" y="200" width="170" height="45" rx="4" fill="#0f172a"/><text x="760" y="227" fill="#f8fafc" font-size="11" text-anchor="middle">Google Sheets &amp; Drive</text>
    <rect x="675" y="255" width="170" height="45" rx="4" fill="#0f172a"/><text x="760" y="282" fill="#f8fafc" font-size="11" text-anchor="middle">FastAPI Alpha Webhooks</text>
    <rect x="675" y="310" width="170" height="45" rx="4" fill="#0f172a"/><text x="760" y="337" fill="#f8fafc" font-size="11" text-anchor="middle">PagerDuty / Twilio SMS</text>

    <path d="M 220 260 L 270 260" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 610 260 L 660 260" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    """
    diagrams['08_n8n_automation_flow'] = create_svg_diagram("08 n8n Orchestration Architecture", "Automated Workflows, Briefings & Escalations", 900, 450, d8)

    # Diagram 9: VPS Deployment Architecture
    d9 = """
    <rect x="30" y="90" width="840" height="380" rx="10" fill="#0f172a" stroke="#334155" stroke-width="2"/>
    <text x="50" y="120" fill="#94a3b8" font-size="14" font-weight="bold">HOST VPS (Ubuntu 24.04 LTS / Hardened Linux)</text>

    <rect x="60" y="150" width="220" height="120" rx="8" fill="#1e293b" stroke="#38bdf8" stroke-width="1.5"/>
    <text x="170" y="180" fill="#38bdf8" font-size="13" font-weight="bold" text-anchor="middle">REVERSE PROXY</text>
    <text x="170" y="205" fill="#f8fafc" font-size="11" text-anchor="middle">Traefik / Nginx</text>
    <text x="170" y="225" fill="#94a3b8" font-size="10" text-anchor="middle">TLS 1.3 Auto-SSL</text>
    <text x="170" y="245" fill="#94a3b8" font-size="10" text-anchor="middle">Rate Limiting &amp; WAF</text>

    <rect x="320" y="140" width="260" height="300" rx="8" fill="#1e293b" stroke="#8b5cf6" stroke-width="1.5"/>
    <text x="450" y="165" fill="#c084fc" font-size="13" font-weight="bold" text-anchor="middle">DOCKER CONTAINER STACK</text>
    <rect x="335" y="180" width="230" height="35" rx="4" fill="#0f172a"/><text x="450" y="202" fill="#f8fafc" font-size="10" text-anchor="middle">alpha-api (FastAPI / Py 3.14)</text>
    <rect x="335" y="225" width="230" height="35" rx="4" fill="#0f172a"/><text x="450" y="247" fill="#f8fafc" font-size="10" text-anchor="middle">alpha-dashboard (Next.js)</text>
    <rect x="335" y="270" width="230" height="35" rx="4" fill="#0f172a"/><text x="450" y="292" fill="#f8fafc" font-size="10" text-anchor="middle">alpha-worker (Celery / Ingestion)</text>
    <rect x="335" y="315" width="230" height="35" rx="4" fill="#0f172a"/><text x="450" y="337" fill="#f8fafc" font-size="10" text-anchor="middle">n8n-automation (n8n node)</text>
    <rect x="335" y="360" width="230" height="35" rx="4" fill="#0f172a"/><text x="450" y="382" fill="#f8fafc" font-size="10" text-anchor="middle">prometheus &amp; grafana</text>

    <rect x="620" y="140" width="220" height="300" rx="8" fill="#1e293b" stroke="#10b981" stroke-width="1.5"/>
    <text x="730" y="165" fill="#34d399" font-size="13" font-weight="bold" text-anchor="middle">PERSISTENCE STORAGE</text>
    <rect x="635" y="185" width="190" height="45" rx="4" fill="#0f172a"/><text x="730" y="212" fill="#f8fafc" font-size="10" text-anchor="middle">PostgreSQL + TimescaleDB</text>
    <rect x="635" y="240" width="190" height="45" rx="4" fill="#0f172a"/><text x="730" y="267" fill="#f8fafc" font-size="10" text-anchor="middle">Redis (Dragonfly In-Memory)</text>
    <rect x="635" y="295" width="190" height="45" rx="4" fill="#0f172a"/><text x="730" y="322" fill="#f8fafc" font-size="10" text-anchor="middle">Qdrant Vector DB</text>
    <rect x="635" y="350" width="190" height="45" rx="4" fill="#0f172a"/><text x="730" y="377" fill="#f8fafc" font-size="10" text-anchor="middle">Encrypted Backup Volume</text>

    <path d="M 280 210 L 320 210" stroke="#38bdf8" stroke-width="2" marker-end="url(#arrowBlue)" />
    <path d="M 580 290 L 620 290" stroke="#10b981" stroke-width="2" marker-end="url(#arrowGreen)" />
    """
    diagrams['09_vps_deployment_architecture'] = create_svg_diagram("09 VPS & Container Topology", "Docker Compose Multi-Service Deployment", 900, 500, d9)

    # Diagram 10: CI/CD Pipeline
    d10 = """
    <rect x="40" y="140" width="130" height="160" rx="6" fill="#1e293b" stroke="#38bdf8" stroke-width="1.5"/>
    <text x="105" y="170" fill="#38bdf8" font-size="12" font-weight="bold" text-anchor="middle">1. CODE</text>
    <text x="105" y="195" fill="#f8fafc" font-size="10" text-anchor="middle">Git Push</text>
    <text x="105" y="215" fill="#94a3b8" font-size="9" text-anchor="middle">Pull Request</text>
    <text x="105" y="235" fill="#94a3b8" font-size="9" text-anchor="middle">Pre-commit Hooks</text>
    <text x="105" y="255" fill="#94a3b8" font-size="9" text-anchor="middle">Branch Protection</text>

    <rect x="210" y="140" width="140" height="160" rx="6" fill="#1e293b" stroke="#8b5cf6" stroke-width="1.5"/>
    <text x="280" y="170" fill="#c084fc" font-size="12" font-weight="bold" text-anchor="middle">2. STATIC QA</text>
    <text x="280" y="195" fill="#f8fafc" font-size="10" text-anchor="middle">Black &amp; Ruff Format</text>
    <text x="280" y="215" fill="#94a3b8" font-size="9" text-anchor="middle">MyPy Type Checking</text>
    <text x="280" y="235" fill="#94a3b8" font-size="9" text-anchor="middle">Bandit Security Scan</text>
    <text x="280" y="255" fill="#94a3b8" font-size="9" text-anchor="middle">Trivy Container Scan</text>

    <rect x="390" y="140" width="150" height="160" rx="6" fill="#1e293b" stroke="#f59e0b" stroke-width="1.5"/>
    <text x="465" y="170" fill="#fbbf24" font-size="12" font-weight="bold" text-anchor="middle">3. AUTOMATED TEST</text>
    <text x="465" y="195" fill="#f8fafc" font-size="10" text-anchor="middle">PyTest Unit Tests</text>
    <text x="465" y="215" fill="#94a3b8" font-size="9" text-anchor="middle">Integration Tests</text>
    <text x="465" y="235" fill="#94a3b8" font-size="9" text-anchor="middle">Risk Engine Tests</text>
    <text x="465" y="255" fill="#94a3b8" font-size="9" text-anchor="middle">Deterministic Replay</text>

    <rect x="580" y="140" width="130" height="160" rx="6" fill="#1e293b" stroke="#10b981" stroke-width="1.5"/>
    <text x="645" y="170" fill="#34d399" font-size="12" font-weight="bold" text-anchor="middle">4. BUILD &amp; SMOKE</text>
    <text x="645" y="195" fill="#f8fafc" font-size="10" text-anchor="middle">Docker Image Build</text>
    <text x="645" y="215" fill="#94a3b8" font-size="9" text-anchor="middle">GHCR Registry Push</text>
    <text x="645" y="235" fill="#94a3b8" font-size="9" text-anchor="middle">Paper Trading Smoke</text>
    <text x="645" y="255" fill="#94a3b8" font-size="9" text-anchor="middle">Healthcheck Verification</text>

    <rect x="750" y="140" width="120" height="160" rx="6" fill="#1e293b" stroke="#38bdf8" stroke-width="1.5"/>
    <text x="810" y="170" fill="#38bdf8" font-size="12" font-weight="bold" text-anchor="middle">5. DEPLOY</text>
    <text x="810" y="195" fill="#f8fafc" font-size="10" text-anchor="middle">SSH / Ansible</text>
    <text x="810" y="215" fill="#94a3b8" font-size="9" text-anchor="middle">Zero-Downtime Roll</text>
    <text x="810" y="235" fill="#94a3b8" font-size="9" text-anchor="middle">Database Migration</text>
    <text x="810" y="255" fill="#94a3b8" font-size="9" text-anchor="middle">Live Telemetry</text>

    <path d="M 170 220 L 210 220" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 350 220 L 390 220" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 540 220 L 580 220" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 710 220 L 750 220" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    """
    diagrams['10_cicd_pipeline'] = create_svg_diagram("10 CI/CD & Automated Testing Pipeline", "GitHub Actions Deployment Flow", 900, 360, d10)

    # Diagram 11: Learning Feedback Loop
    d11 = """
    <rect x="50" y="120" width="170" height="180" rx="8" fill="#1e293b" stroke="#10b981" stroke-width="1.5"/>
    <text x="135" y="150" fill="#34d399" font-size="13" font-weight="bold" text-anchor="middle">1. CLOSED TRADE</text>
    <text x="135" y="180" fill="#f8fafc" font-size="11" text-anchor="middle">Realized PnL</text>
    <text x="135" y="205" fill="#94a3b8" font-size="10" text-anchor="middle">Execution Slippage</text>
    <text x="135" y="225" fill="#94a3b8" font-size="10" text-anchor="middle">Holding Duration</text>
    <text x="135" y="245" fill="#94a3b8" font-size="10" text-anchor="middle">Market Regime Match</text>

    <rect x="270" y="120" width="180" height="180" rx="8" fill="#1e293b" stroke="#8b5cf6" stroke-width="1.5"/>
    <text x="360" y="150" fill="#c084fc" font-size="13" font-weight="bold" text-anchor="middle">2. LLM AUTOPSY</text>
    <text x="360" y="180" fill="#f8fafc" font-size="11" text-anchor="middle">Trade Review Agent</text>
    <text x="360" y="205" fill="#94a3b8" font-size="10" text-anchor="middle">Thesis Verification</text>
    <text x="360" y="225" fill="#94a3b8" font-size="10" text-anchor="middle">Mistake Categorization</text>
    <text x="360" y="245" fill="#94a3b8" font-size="10" text-anchor="middle">Attribution Analysis</text>

    <rect x="490" y="120" width="180" height="180" rx="8" fill="#1e293b" stroke="#f59e0b" stroke-width="1.5"/>
    <text x="580" y="150" fill="#fbbf24" font-size="13" font-weight="bold" text-anchor="middle">3. EPISODIC MEMORY</text>
    <text x="580" y="180" fill="#f8fafc" font-size="11" text-anchor="middle">Vector Database</text>
    <text x="580" y="205" fill="#94a3b8" font-size="10" text-anchor="middle">Qdrant Embeddings</text>
    <text x="580" y="225" fill="#94a3b8" font-size="10" text-anchor="middle">Historical Failures</text>
    <text x="580" y="245" fill="#94a3b8" font-size="10" text-anchor="middle">Regime Similarity Map</text>

    <rect x="710" y="120" width="150" height="180" rx="8" fill="#1e293b" stroke="#38bdf8" stroke-width="1.5"/>
    <text x="785" y="150" fill="#38bdf8" font-size="13" font-weight="bold" text-anchor="middle">4. PROMPT INJECTION</text>
    <text x="785" y="180" fill="#f8fafc" font-size="11" text-anchor="middle">Dynamic Context</text>
    <text x="785" y="205" fill="#94a3b8" font-size="10" text-anchor="middle">"Avoid Repeating</text>
    <text x="785" y="225" fill="#94a3b8" font-size="10" text-anchor="middle">Prior Error #42"</text>
    <text x="785" y="245" fill="#94a3b8" font-size="10" text-anchor="middle">Adaptive Guardrails</text>

    <path d="M 220 210 L 270 210" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 450 210 L 490 210" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 670 210 L 710 210" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 785 300 L 785 360 L 135 360 L 135 300" stroke="#38bdf8" stroke-width="2" stroke-dasharray="4" marker-end="url(#arrowBlue)" />
    <text x="450" y="380" fill="#94a3b8" font-size="11" text-anchor="middle">Continuous Reinforcement &amp; Strategy Improvement Loop</text>
    """
    diagrams['11_learning_feedback_loop'] = create_svg_diagram("11 Post-Trade Learning Feedback Loop", "Mistake Memory & Adaptive Prompting", 900, 420, d11)

    # Diagram 12: Security Boundaries
    d12 = """
    <rect x="30" y="90" width="180" height="350" rx="8" fill="#1e293b" stroke="#64748b" stroke-width="1.5"/>
    <text x="120" y="115" fill="#94a3b8" font-size="12" font-weight="bold" text-anchor="middle">ZONE 0: PUBLIC</text>
    <rect x="45" y="140" width="150" height="40" rx="4" fill="#0f172a"/><text x="120" y="165" fill="#e2e8f0" font-size="10" text-anchor="middle">User Browser</text>
    <rect x="45" y="190" width="150" height="40" rx="4" fill="#0f172a"/><text x="120" y="215" fill="#e2e8f0" font-size="10" text-anchor="middle">Public Webhooks</text>
    <rect x="45" y="240" width="150" height="40" rx="4" fill="#0f172a"/><text x="120" y="265" fill="#e2e8f0" font-size="10" text-anchor="middle">Public LLM APIs</text>
    <rect x="45" y="290" width="150" height="40" rx="4" fill="#0f172a"/><text x="120" y="315" fill="#e2e8f0" font-size="10" text-anchor="middle">External News Feeds</text>

    <rect x="250" y="90" width="180" height="350" rx="8" fill="#1e293b" stroke="#f59e0b" stroke-width="1.5"/>
    <text x="340" y="115" fill="#fbbf24" font-size="12" font-weight="bold" text-anchor="middle">ZONE 1: DMZ &amp; AUTH</text>
    <rect x="265" y="140" width="150" height="45" rx="4" fill="#0f172a"/><text x="340" y="167" fill="#e2e8f0" font-size="10" text-anchor="middle">WAF &amp; Rate Limiter</text>
    <rect x="265" y="195" width="150" height="45" rx="4" fill="#0f172a"/><text x="340" y="222" fill="#e2e8f0" font-size="10" text-anchor="middle">JWT Authentication</text>
    <rect x="265" y="250" width="150" height="45" rx="4" fill="#0f172a"/><text x="340" y="277" fill="#e2e8f0" font-size="10" text-anchor="middle">Prompt Sanitizer / Shield</text>
    <rect x="265" y="305" width="150" height="45" rx="4" fill="#0f172a"/><text x="340" y="332" fill="#e2e8f0" font-size="10" text-anchor="middle">Non-Root Containers</text>

    <rect x="470" y="90" width="180" height="350" rx="8" fill="#1e293b" stroke="#8b5cf6" stroke-width="1.5"/>
    <text x="560" y="115" fill="#c084fc" font-size="12" font-weight="bold" text-anchor="middle">ZONE 2: APPLICATION</text>
    <rect x="485" y="140" width="150" height="45" rx="4" fill="#0f172a"/><text x="560" y="167" fill="#e2e8f0" font-size="10" text-anchor="middle">AI Agent Reasoning</text>
    <rect x="485" y="195" width="150" height="45" rx="4" fill="#0f172a"/><text x="560" y="222" fill="#e2e8f0" font-size="10" text-anchor="middle">Quant Engine &amp; Signals</text>
    <rect x="485" y="250" width="150" height="45" rx="4" fill="#0f172a"/><text x="560" y="277" fill="#e2e8f0" font-size="10" text-anchor="middle">Isolated Docker Network</text>
    <rect x="485" y="305" width="150" height="45" rx="4" fill="#0f172a"/><text x="560" y="332" fill="#e2e8f0" font-size="10" text-anchor="middle">Timescale / Redis</text>

    <rect x="690" y="90" width="180" height="350" rx="8" fill="#1e293b" stroke="#ef4444" stroke-width="2"/>
    <text x="780" y="115" fill="#f87171" font-size="12" font-weight="bold" text-anchor="middle">ZONE 3: VAULT &amp; RISK</text>
    <rect x="705" y="140" width="150" height="50" rx="4" fill="#0f172a" stroke="#ef4444"/><text x="780" y="165" fill="#fca5a5" font-size="10" font-weight="bold" text-anchor="middle">Deterministic Risk Gate</text><text x="780" y="180" fill="#94a3b8" font-size="8" text-anchor="middle">Hard Code Boundary</text>
    <rect x="705" y="200" width="150" height="50" rx="4" fill="#0f172a" stroke="#ef4444"/><text x="780" y="225" fill="#fca5a5" font-size="10" font-weight="bold" text-anchor="middle">Broker Key Vault</text><text x="780" y="240" fill="#94a3b8" font-size="8" text-anchor="middle">Withdrawals DISABLED</text>
    <rect x="705" y="260" width="150" height="50" rx="4" fill="#0f172a"/><text x="780" y="285" fill="#e2e8f0" font-size="10" text-anchor="middle">Order Execution Gateway</text><text x="780" y="300" fill="#94a3b8" font-size="8" text-anchor="middle">mTLS / Encrypted Sockets</text>
    <rect x="705" y="320" width="150" height="50" rx="4" fill="#0f172a"/><text x="780" y="345" fill="#e2e8f0" font-size="10" text-anchor="middle">Immutable Audit Ledger</text><text x="780" y="360" fill="#94a3b8" font-size="8" text-anchor="middle">SHA-256 Signatures</text>

    <path d="M 210 260 L 250 260" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 430 260 L 470 260" stroke="#64748b" stroke-width="2" marker-end="url(#arrow)" />
    <path d="M 650 260 L 690 260" stroke="#ef4444" stroke-width="2" marker-end="url(#arrow)" />
    """
    diagrams['12_security_trust_boundaries'] = create_svg_diagram("12 Security & Trust Boundaries", "Defense-in-Depth & Risk Gate Isolation", 900, 480, d12)

    chrome_path = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    if not os.path.exists(chrome_path):
        chrome_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

    for name, svg_content in diagrams.items():
        for out_dir in output_dirs:
            svg_path = os.path.join(out_dir, f"{name}.svg")
            png_path = os.path.join(out_dir, f"{name}.png")
            with open(svg_path, "w", encoding="utf-8") as f:
                f.write(svg_content)
            
            file_url = "file:///" + os.path.abspath(svg_path).replace("\\", "/")
            cmd = [
                chrome_path,
                "--headless=new",
                "--disable-gpu",
                f"--screenshot={png_path}",
                "--window-size=1200,800",
                file_url
            ]
            try:
                subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            except Exception as e:
                print(f"Error rendering PNG for {name}: {e}")

    print(f"Total {len(diagrams)} diagrams generated in SVG and PNG formats.")

if __name__ == "__main__":
    base_dir = os.path.abspath("C:/Users/pc/.gemini/antigravity-ide/scratch/alpha-trading-305")
    dirs = [
        os.path.join(base_dir, "Alpha_Trading_305_Deliverables/diagrams"),
        os.path.join(base_dir, "docs/diagrams")
    ]
    build_all_diagrams(dirs)

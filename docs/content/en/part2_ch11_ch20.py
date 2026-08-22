# Alpha Trading 305 - Part 2: Chapters 11 to 20 (English)

CHAPTERS = [
    {
        "id": "ch11",
        "num": "11",
        "title": "Market Regime Detection Engine",
        "diagram": "05_signal_generation_flow",
        "sections": [
            {
                "num": "11.1",
                "title": "Hidden Markov Models & Statistical Regime Classification",
                "content": """
<p>Financial market dynamics are non-stationary; strategies that outperform during strong trend regimes often suffer catastrophic drawdowns during choppy, range-bound mean-reverting regimes. Alpha Trading 305 deploys a 3-State Gaussian Hidden Markov Model (HMM) running on rolling daily returns and realized volatility to classify the current market environment into one of three distinct states:</p>
<ol>
    <li><strong>Regime 0 (Low Volatility, Strong Bull Trend):</strong> Characterized by positive drift ($\mu > 0$), low variance ($\sigma^2_{\text{low}}$), and high ADX (&gt; 25). Favorable for Trend Following and Momentum Breakout strategies.</li>
    <li><strong>Regime 1 (High Volatility, Bear Trend / Crash):</strong> Characterized by negative drift ($\mu < 0$), elevated variance ($\sigma^2_{\text{high}}$), and volatility clustering. Triggers risk reduction, defensive hedging, or selective short momentum.</li>
    <li><strong>Regime 2 (Mean-Reverting Choppy / Range-Bound):</strong> Characterized by near-zero drift ($\mu \approx 0$), moderate volatility, and low ADX (&lt; 20). Favorable for Statistical Arbitrage, Pairs Trading, and Bollinger Band mean-reversion.</li>
</ol>
"""
            },
            {
                "num": "11.2",
                "title": "Regime State Transition Matrix & Strategy Conditioners",
                "content": """
<p>The transition probability between regimes is computed continuously using the Baum-Welch expectation-maximization algorithm. Strategy capital weights are dynamically modulated by the active regime probability vector:</p>
$$\mathbf{W}_{\text{strategy}} = \mathbf{P}_{\text{regime}} \times \mathbf{M}_{\text{allocation}}$$
"""
            }
        ]
    },
    {
        "id": "ch12",
        "num": "12",
        "title": "Quantitative Strategy Engine",
        "sections": [
            {
                "num": "12.1",
                "title": "Core Quantitative Trading Modules",
                "content": """
<p>The strategy engine hosts a portfolio of mathematically rigorous, multi-timeframe quantitative alpha models:</p>
<table>
    <thead>
        <tr>
            <th>Strategy Family</th>
            <th>Mathematical Model</th>
            <th>Key Indicators / Inputs</th>
            <th>Optimal Market Regime</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><strong>Mean Reversion</strong></td>
            <td>Z-Score Deviation from Moving Average</td>
            <td>Bollinger Bands (20, 2), RSI (14), Keltner Channels</td>
            <td>Regime 2 (Range-Bound / Low ADX)</td>
        </tr>
        <tr>
            <td><strong>Momentum Breakout</strong></td>
            <td>Volatility Expansion &amp; Channel Break</td>
            <td>Donchian Channels (20), ATR (14), Volume Surge &gt; 2.0x</td>
            <td>Regime 0 &amp; 1 (High Trend Strength)</td>
        </tr>
        <tr>
            <td><strong>Statistical Arbitrage</strong></td>
            <td>Engle-Granger Cointegration &amp; Spread Z-Score</td>
            <td>Asset Pairs ($Y - \beta X$), Half-Life of Mean Reversion</td>
            <td>Regime 0 &amp; 2 (Liquid Cointegrated Pairs)</td>
        </tr>
        <tr>
            <td><strong>Order Flow Imbalance</strong></td>
            <td>L2 Limit Order Book Depth Delta</td>
            <td>Bid/Ask Volume Imbalance ($\frac{V_b - V_a}{V_b + V_a}$), VWAP Drift</td>
            <td>All Regimes (Intraday Scalping &amp; Execution)</td>
        </tr>
    </tbody>
</table>
"""
            }
        ]
    },
    {
        "id": "ch13",
        "num": "13",
        "title": "Deterministic Risk Management Framework",
        "diagram": "06_risk_management_flow",
        "sections": [
            {
                "num": "13.1",
                "title": "Deterministic Pre-Trade Gate Architecture",
                "content": """
<p>The central safety tenet of Alpha Trading 305 is the absolute isolation of trade execution from AI hallucinations. The Pre-Trade Risk Gate is a standalone Python/Cython engine that intercepts every trade proposal. A trade is instantly rejected if it violates any of the following deterministic checks:</p>
<ul>
    <li><strong>Daily Loss Limit Check:</strong> If cumulative realized + unrealized daily portfolio drawdown exceeds the max daily cap, all trading is halted for the session.</li>
    <li><strong>Gross &amp; Net Leverage Bounds:</strong> Total portfolio gross exposure $\sum |w_i|$ and net exposure $\sum w_i$ cannot exceed pre-configured risk mandates.</li>
    <li><strong>Single-Asset Concentration Cap:</strong> No individual instrument can exceed the designated maximum percentage of total equity.</li>
    <li><strong>Sector / Asset Class Exposure Limit:</strong> Prevents clustered risk in single industry sectors or cryptocurrency tokens.</li>
    <li><strong>Order Rate Throttling:</strong> Maximum order submission frequency (e.g., &le; 10 orders per second) to prevent runaway algorithmic loops.</li>
</ul>
""",
                "callouts": [
                    {
                        "type": "proposed",
                        "title": "RECOMMENDED EXAMPLE RISK LIMITS (PROPOSED)",
                        "text": "Proposed baseline parameters: Max Daily Loss: 2.5%, Max Portfolio Drawdown: 8.0%, Max Single Position: 5.0%, Max Gross Leverage: 1.5x, Max Sector Concentration: 20.0%. These represent hypothetical configurations subject to fund mandate customization."
                    }
                ]
            }
        ]
    },
    {
        "id": "ch14",
        "num": "14",
        "title": "Position Sizing & Capital Allocation",
        "sections": [
            {
                "num": "14.1",
                "title": "Fractional Kelly Criterion & Volatility Targeting",
                "content": """
<p>Position sizing calculates optimal trade units to maximize geometric capital growth while avoiding gambler's ruin. Alpha Trading 305 utilizes the Fractional Kelly Criterion scaled by volatility targeting:</p>
$$f^* = \kappa \cdot \left( \frac{p \cdot b - q}{b} \right)$$
<p>Where $p$ is win probability, $q = 1 - p$, $b$ is the win/loss payoff ratio, and $\kappa$ is the conservative fractional multiplier (typically $\kappa = 0.25$ for quarter-Kelly).</p>
<p>Furthermore, position weights are inversely scaled by asset historical volatility ($\sigma_i$) relative to target annualized volatility ($\sigma_{\text{target}}$):</p>
$$w_i = \min\left( f^*, \frac{\sigma_{\text{target}} / \sqrt{N}}{\sigma_i} \right)$$
"""
            }
        ]
    },
    {
        "id": "ch15",
        "num": "15",
        "title": "Backtesting Engine & Quantitative Validation",
        "sections": [
            {
                "num": "15.1",
                "title": "Event-Driven Backtesting & Microstructure Modeling",
                "content": """
<p>To eliminate lookahead bias, survivorship bias, and execution optimism, backtests are executed using an event-driven discrete simulation engine incorporating realistic market microstructure constraints:</p>
<ul>
    <li><strong>Realistic Slippage Model:</strong> Implements non-linear price impact based on the Almgren-Chriss market impact framework: $\Delta P = \gamma \cdot \text{sign}(Q) \cdot \left( \frac{|Q|}{V} \right)^\alpha$.</li>
    <li><strong>Maker / Taker Commission Schedules:</strong> Accurate modeling of exchange tier fee schedules, financing borrow rates for short positions, and overnight swap fees.</li>
    <li><strong>Walk-Forward Cross-Validation:</strong> Rolling 70% in-sample training / 30% out-of-sample testing windows to prove strategy robustness across varying market regimes.</li>
    <li><strong>Monte Carlo Permutation Testing:</strong> 1,000 randomized permutations of trade return sequences to calculate 95% confidence intervals on maximum drawdown and recovery time.</li>
</ul>
"""
            }
        ]
    },
    {
        "id": "ch16",
        "num": "16",
        "title": "Paper Trading & Simulation Environment",
        "sections": [
            {
                "num": "16.1",
                "title": "Live-Feed Paper Execution & Drift Analysis",
                "content": """
<p>Prior to live capital deployment, all strategies undergo mandatory paper trading against live streaming market feeds. The paper trading engine simulates order matching with configurable simulated execution latency (50ms - 250ms) and order book queue priority modeling.</p>
<p><strong>Execution Drift Tracking:</strong> The system continuously compares paper execution fill prices against theoretical backtest model expectations, raising an anomaly flag if slippage drift exceeds 2.0 basis points.</p>
"""
            }
        ]
    },
    {
        "id": "ch17",
        "num": "17",
        "title": "Live Execution Engine & Broker Adapters",
        "diagram": "07_execution_flow",
        "sections": [
            {
                "num": "17.1",
                "title": "Smart Order Routing & Execution Algorithms",
                "content": """
<p>The live execution gateway translates risk-approved orders into broker-specific protocols (FIX 4.4, REST, WebSocket) with intelligent execution slicing:</p>
<ul>
    <li><strong>TWAP (Time-Weighted Average Price):</strong> Slices large orders into equal time-spaced child clips over designated execution windows to minimize adverse market selection.</li>
    <li><strong>VWAP (Volume-Weighted Average Price):</strong> Dynamically scales child order quantities proportionally to historical intraday volume profile buckets.</li>
    <li><strong>Broker Connectors:</strong> Native low-latency adapters for Interactive Brokers (TWS API), Alpaca Trading v2, Binance Spot/Futures, and Bybit via unified CCXT interfaces.</li>
</ul>
"""
            }
        ]
    },
    {
        "id": "ch18",
        "num": "18",
        "title": "Learning From Mistakes & Post-Trade Autopsy",
        "diagram": "11_learning_feedback_loop",
        "sections": [
            {
                "num": "18.1",
                "title": "Automated Trade Autopsy & Error Taxonomy",
                "content": """
<p>Every closed trade automatically triggers a comprehensive quantitative and qualitative post-mortem review conducted by a specialized Trade Review Agent. The autopsy evaluates:</p>
<ol>
    <li><strong>Thesis Validation:</strong> Did the trade work or fail for the reasons hypothesized during multi-agent debate?</li>
    <li><strong>Slippage &amp; Timing Attribution:</strong> How much PnL was lost to execution slippage, adverse fill delay, or premature exit?</li>
    <li><strong>Mistake Classification:</strong> Failures are cataloged into structured categories (e.g., <em>Regime Mismatch</em>, <em>Catalyst Misjudgment</em>, <em>Chasing Overextended Momentum</em>, <em>Stop-Loss Front-Running</em>).</li>
</ol>
"""
            }
        ]
    },
    {
        "id": "ch19",
        "num": "19",
        "title": "Memory System & Vector Knowledge Base",
        "sections": [
            {
                "num": "19.1",
                "title": "Episodic Vector Memory & Context Injection",
                "content": """
<p>Trade autopsies, market conditions, and mistake logs are embedded into dense vectors using <code>text-embedding-3-large</code> and indexed in a Qdrant vector database. When AI agents evaluate a new trade setup, the system performs a semantic similarity search across historical trade memories.</p>
<p>If a similar historical setup resulted in a cataloged failure, the specific lessons learned and negative catalysts are dynamically injected into the agent prompt, preventing recurring systematic errors.</p>
"""
            }
        ]
    },
    {
        "id": "ch20",
        "num": "20",
        "title": "Prompt Engineering & Deterministic AI Output",
        "sections": [
            {
                "num": "20.1",
                "title": "Structured Prompts & Strict Pydantic JSON Schemas",
                "content": """
<p>To guarantee reliability and prevent malformed responses, all LLM prompts enforce strict Pydantic JSON output schemas with constrained sampling temperatures ($T = 0.1$ for quantitative analysis, $T = 0.3$ for Devil's Advocate debates). Prompts include few-shot financial exemplars, clear semantic delimiters, and explicit instructions forbidding fabricated financial figures.</p>
"""
            }
        ]
    }
]

# ENGINE AND AGENT FORENSIC INVENTORY
**ALPHA TRADING 305 — AIFOS-V1**
**Date:** August 27, 2026 | **Audit Scope:** Full Source Code, Registry, and Department Catalog

---

## 1. EXECUTIVE SUMMARY & PLATFORM STATUS CLASSIFICATION

In accordance with strict operational rules, the platform is classified as:
- **UI Status:** `PRODUCTION_UI_NOT_VERIFIED`
- **Paper State:** `PAPER_CONFIGURED`
- **Worker Verification:** `PAPER_WORKER_NOT_VERIFIED`
- **Live Safety State:** `LIVE_TRADING_HARD_LOCKED`
- **Execution Invariant:** `ENABLE_LIVE_EXECUTION = False`

---

## 2. 12 IMPLEMENTED MARKET ENGINES INVENTORY

| # | Market ID | Engine Name | Class Name | Location | Active Strategies | Permitted Instruments |
| :- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `FOREX` | Forex Engine | `ForexMarketEngine` | `core/markets/forex_engine/` | `strat-fx-pullback-fvg`, `strat-fx-macro-carry` | EUR/USD, GBP/USD, USD/JPY, AUD/USD, USD/CAD, EUR/JPY |
| 2 | `CRYPTO` | Crypto Engine | `CryptoMarketEngine` | `core/markets/crypto_engine/` | `strat-crypto-funding`, `strat-crypto-onchain` | BTCUSDT, ETHUSDT, SOLUSDT, AVAXUSDT |
| 3 | `EQUITIES` | Equities Engine | `EquitiesMarketEngine` | `core/markets/equities_engine/` | `strat-equity-quality`, `strat-equity-dividend` | AAPL, MSFT, NVDA, AMZN, GOOGL, META, TSLA |
| 4 | `ETF` | ETF Engine | `ETFMarketEngine` | `core/markets/etf_engine/` | `strat-etf-sector-rotation` | SPY, QQQ, IWM, XLE, XLK, XLF, TLT |
| 5 | `COMMODITIES`| Commodities Engine | `CommoditiesMarketEngine` | `core/markets/commodities_engine/`| `strat-comm-term-structure` | XAUUSD, XAGUSD, WTI_CRUDE, BRENT_CRUDE, COPPER |
| 6 | `INDICES` | Indices Engine | `IndicesMarketEngine` | `core/markets/indices_engine/` | `strat-idx-breadth-momentum` | SPX, NDX, DJI, RUT, FTSE100, DAX40, NIKKEI225 |
| 7 | `FUTURES` | Futures Engine | `FuturesMarketEngine` | `core/markets/futures_engine/` | `strat-fut-cot-reversal` | ES_FUT, NQ_FUT, CL_FUT, GC_FUT, ZB_FUT, ZN_FUT |
| 8 | `OPTIONS` | Options Engine | `OptionsMarketEngine` | `core/markets/options_engine/` | `strat-opt-iron-condor` | SPX_OPT, QQQ_OPT, AAPL_OPT, NVDA_OPT, TSLA_OPT |
| 9 | `BONDS` | Fixed Income Engine | `FixedIncomeMarketEngine` | `core/markets/fixed_income_engine/`| `strat-bonds-curve-steepener` | US_2Y_NOTE, US_10Y_NOTE, US_30Y_BOND, HYG_ETF, LQD_ETF |
| 10| `REITS` | REITs Engine | `REITsMarketEngine` | `core/markets/reits_engine/` | `strat-reits-nav-discount` | VNQ, O, PLD, EQIX, SPG, PSA, DLR |
| 11| `CARBON_MARKETS`| Carbon Engine | `CarbonMarketEngine` | `core/markets/carbon_engine/` | `strat-carbon-fuel-switching`| EUA_DEC26, UKA_DEC26, KRBN_ETF, CCA_ALLOWANCE |
| 12| `INTEREST_RATES`| Interest Rates Engine | `InterestRatesMarketEngine`| `core/markets/interest_rates_engine/`| `strat-rates-sofr-butterfly` | SOFR_3M_FUT, OIS_SWAP, FED_FUNDS_FUT, EURIBOR_3M |

---

## 3. EXACT 166 LOGICAL SPECIALIST AGENTS INVENTORY

The 166 agents are **logical specialist definitions** (prompts, schemas, role constraints, and trigger policies), not 166 continuously running OS processes.

| Department | Market Domain | Count | Specialist Agents List |
| :--- | :--- | :--- | :--- |
| **Forex** | Spot & Cross FX | **10** | `fx-macro`, `fx-technical`, `fx-session`, `fx-carry`, `fx-orderflow`, `fx-central-bank`, `fx-sentiment`, `fx-cross-correlation`, `fx-liquidity`, `fx-volatility` |
| **Crypto** | Spot & Perp DEX/CEX | **13** | `crypto-market-structure`, `crypto-technical`, `crypto-on-chain`, `crypto-derivatives`, `crypto-liquidity`, `crypto-sentiment`, `crypto-protocol`, `crypto-macro-correlation`, `crypto-funding-arbitrage`, `crypto-mempool`, `crypto-whale-tracker`, `crypto-orderbook-depth`, `crypto-volatility` |
| **Equities** | US Single Stocks | **13** | `equity-fundamental`, `equity-technical`, `equity-earnings`, `equity-analyst-revisions`, `equity-insider-flow`, `equity-short-interest`, `equity-sector-rotation`, `equity-valuation`, `equity-dividend-growth`, `equity-momentum`, `equity-esg-governance`, `equity-institutional-holdings`, `equity-event-driven` |
| **ETF** | Sector & Factor ETFs | **10** | `etf-flow`, `etf-holdings`, `etf-sector-exposure`, `etf-nav-premium-discount`, `etf-tracking-error`, `etf-factor-momentum`, `etf-liquidity-spread`, `etf-macro-theme`, `etf-leverage-decay`, `etf-creation-redemption` |
| **Commodities**| Energy, Metals, Ags | **11** | `comm-supply-demand`, `comm-inventory`, `comm-macro`, `comm-cot-positioning`, `comm-term-structure`, `comm-seasonal`, `comm-geopolitical`, `comm-shipping-freight`, `comm-weather-impact`, `comm-crack-spread`, `comm-refinery-margin` |
| **Indices** | Global Equity Indices | **11** | `idx-macro`, `idx-technical`, `idx-breadth`, `idx-valuation`, `idx-volatility-surface`, `idx-constituent-dispersion`, `idx-liquidity-flow`, `idx-earnings-yield`, `idx-sentiment-options`, `idx-rebalance-flows`, `idx-global-parity` |
| **Futures** | Financial & Commodity Futures| **14** | `fut-curve`, `fut-basis`, `fut-open-interest`, `fut-cot-positioning`, `fut-roll-cost`, `fut-term-structure`, `fut-calendar-spread`, `fut-margin-efficiency`, `fut-hedging-pressure`, `fut-implied-rate`, `fut-delivery-risk`, `fut-liquidity-depth`, `fut-tick-velocity`, `fut-cross-market-arb` |
| **Options** | Equity & Index Volatility | **17** | `opt-chain`, `opt-iv`, `opt-iv-rank`, `opt-term-structure`, `opt-skew`, `opt-greeks-delta`, `opt-greeks-gamma`, `opt-greeks-vega`, `opt-greeks-theta`, `opt-orderflow-unusual`, `opt-gamma-exposure`, `opt-vanna-charm`, `opt-iron-condor`, `opt-vertical-spread`, `opt-calendar-diagonal`, `opt-assignment-risk`, `opt-volatility-surface` |
| **Fixed Income**| Sovereign & Corporate Bonds | **14** | `fi-yield-curve`, `fi-duration`, `fi-convexity`, `fi-credit-spread`, `fi-inflation-breakeven`, `fi-macro-liquidity`, `fi-central-bank-qt`, `fi-default-risk`, `fi-repo-rate`, `fi-treasury-auction`, `fi-corporate-issuance`, `fi-rating-migration`, `fi-curve-steepener`, `fi-cross-currency-basis` |
| **REITs** | Real Estate Securities | **14** | `reit-sector`, `reit-nav`, `reit-ffo`, `reit-debt-structure`, `reit-dividend-safety`, `reit-cap-rate`, `reit-occupancy-trend`, `reit-interest-sensitivity`, `reit-geographic-risk`, `reit-lease-duration`, `reit-development-pipeline`, `reit-valuation-multiple`, `reit-tenant-credit`, `reit-macro-housing` |
| **Carbon** | EU/UK Allowances | **14** | `carbon-allowance`, `carbon-regulatory`, `carbon-emissions-policy`, `carbon-fuel-switching`, `carbon-industrial-demand`, `carbon-power-generation`, `carbon-auction-supply`, `carbon-cross-border-cbam`, `carbon-macro-energy`, `carbon-seasonal-compliance`, `carbon-offset-quality`, `carbon-market-stability-reserve`, `carbon-speculator-positioning`, `carbon-price-floor` |
| **Interest Rates**| Short Rates, Swaps & OIS | **15** | `ir-central-bank`, `ir-rate-decision`, `ir-yield-curve`, `ir-sofr-basis`, `ir-ois-spread`, `ir-inflation-expectation`, `ir-liquidity-facility`, `ir-fed-dot-plot`, `ir-interbank-funding`, `ir-term-premium`, `ir-shadow-rate`, `ir-money-market-flow`, `ir-central-bank-balance-sheet`, `ir-real-interest-rate`, `ir-forward-curve-butterfly` |
| **Portfolio** | Central Risk & Allocations | **10** | `port-risk`, `port-correlation`, `port-exposure`, `port-var-cvar`, `port-drawdown-control`, `port-liquidity-buffer`, `port-rebalance-trigger`, `port-factor-attribution`, `port-slippage-monitor`, `port-deterministic-veto` |
| **TOTAL** | **13 DEPARTMENTS** | **166**| **166 VERIFIED LOGICAL SPECIALISTS** |

---

## 4. AGENT EXECUTION POLICY

1. **Event-Driven Invocation:** No agent runs on continuous busy-waiting loops.
2. **Deterministic Pre-Filter:** 95%+ of tick events terminate at Tier 0 without invoking any specialist or LLM.
3. **Specialist Relevancy:** Only the specialist mapped to the target candidate asset class is triggered when a Tier 0 setup passes.

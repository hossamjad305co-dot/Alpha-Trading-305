# ALPHA TRADING 305 — 166-AGENT ARCHITECTURE SPECIFICATION
## Authoritative Multi-Asset Swarm & Deterministic Identity System

**Total Specialist Agents:** 166  
**Departments Count:** 13 (12 Market Product Departments + 1 Portfolio Governance Council)  
**Architectural Flow Layers:** 6  
**Directed Topology Edges:** 328  
**Operational Posture:** DEMO / SANDBOX ONLY (Strict Fail-Closed Protection)  

---

## 1. Deterministic Coding & Semantic Structure

Every agent in the swarm is assigned a permanent, unique, and deterministic identity code:

```text
[DEPARTMENT_PREFIX]-[ROLE_MNEMONIC]-[NUMERIC_ID]
Example: FX-MAC-001 -> FOREX | Macro Trend Specialist | Numeric ID 001
Example: CR-ONC-011 -> CRYPTO | On-Chain Intelligence | Numeric ID 011
Example: OPT-GRK-086 -> OPTIONS | Greeks & Volatility Specialist | Numeric ID 086
Example: PRT-DEV-166 -> PORTFOLIO | Systemic Contagion Devil's Advocate | Numeric ID 166
```

---

## 2. The 6 Architectural Flow Layers

1. **Layer 1: DATA INGESTION & MICROSTRUCTURE** (`DATA_INGESTION`)
   - Order book tick feeds, session overlaps, news sentiment, real-time macroeconomic calendars.
2. **Layer 2: SPECIALIST SIGNAL ANALYSIS** (`SIGNAL_ANALYSIS`)
   - Quantitative factor scoring, statistical momentum, valuation models, options surface pricing.
3. **Layer 3: RISK EVALUATION & ADVERSARIAL CRITIQUE** (`RISK_EVALUATION`)
   - Parametric VaR verification, margin constraints, daily loss lock ($6.00 / 1.5% NAV), devil's advocates.
4. **Layer 4: STRATEGY EXECUTION & SYNTHESIS** (`STRATEGY_EXECUTION`)
   - Asset-class engine synthesis, lot sizing, spread-aware execution routing.
5. **Layer 5: MULTI-ASSET PORTFOLIO COORDINATION** (`PORTFOLIO_COORDINATION`)
   - Cross-asset covariance matrix, risk parity weighting, gross/net leverage caps.
6. **Layer 6: MASTER SUPERVISOR & CIRCUIT BREAKER** (`MASTER_SUPERVISOR`)
   - Council consensus, emergency fail-closed circuit breaker, central execution router.

---

## 3. Department Breakdown & Specialist Inventory

| # | Agent Code | Specialist Name | Department | Layer | Role | Preferred AI Model | Tier |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- | :---: |
| 001 | `FX-MAC-001` | FX Macro Specialist | FOREX | `SIGNAL_ANALYSIS` | `MACRO` | moonshot-v1-32k | L2 |
| 002 | `FX-TEC-002` | FX Technical Specialist | FOREX | `SIGNAL_ANALYSIS` | `TECHNICAL` | claude-3-5-sonnet-20241022 | L2 |
| 003 | `FX-SES-003` | FX Session & Timing Specialist | FOREX | `DATA_INGESTION` | `SESSION` | gemini-2.0-flash | L1 |
| 004 | `FX-LIQ-004` | FX Liquidity & Spread Specialist | FOREX | `SIGNAL_ANALYSIS` | `LIQUIDITY` | gpt-4o-mini | L1 |
| 005 | `FX-NEW-005` | FX News & Economic Calendar Specialist | FOREX | `DATA_INGESTION` | `NEWS` | gemini-2.0-flash | L1 |
| 006 | `FX-CAR-006` | FX Carry & Swap Specialist | FOREX | `SIGNAL_ANALYSIS` | `CARRY` | gpt-4o-mini | L1 |
| 007 | `FX-COR-007` | FX Cross-Asset Correlation Specialist | FOREX | `SIGNAL_ANALYSIS` | `CORRELATION` | moonshot-v1-32k | L2 |
| 008 | `FX-RSK-008` | FX Risk & Leverage Gatekeeper | FOREX | `RISK_EVALUATION` | `RISK` | o3-mini | L3 |
| 009 | `FX-STR-009` | FX Master Strategy Synthesizer | FOREX | `MASTER_SUPERVISOR` | `STRATEGY` | claude-3-7-sonnet-20250219 | L3 |
| 010 | `FX-DEV-010` | FX Devil's Advocate (Adversarial Critique) | FOREX | `RISK_EVALUATION` | `DEVILS_ADVOCATE` | claude-3-5-sonnet-20241022 | L3 |
| 011 | `CR-MAR-011` | Crypto Market Structure Specialist | CRYPTO | `SIGNAL_ANALYSIS` | `MARKET_STRUCTURE` | claude-3-5-sonnet-20241022 | L2 |
| 012 | `CR-TEC-012` | Crypto Technical Specialist | CRYPTO | `SIGNAL_ANALYSIS` | `TECHNICAL` | gpt-4o | L2 |
| 013 | `CR-ONC-013` | Crypto On-Chain Analytics Specialist | CRYPTO | `SIGNAL_ANALYSIS` | `ON_CHAIN` | moonshot-v1-32k | L2 |
| 014 | `CR-LIQ-014` | Crypto Liquidity & Slippage Specialist | CRYPTO | `SIGNAL_ANALYSIS` | `LIQUIDITY` | gpt-4o-mini | L1 |
| 015 | `CR-FUN-015` | Crypto Perpetual Funding Specialist | CRYPTO | `SIGNAL_ANALYSIS` | `FUNDING` | gemini-2.0-flash | L1 |
| 016 | `CR-DER-016` | Crypto Derivatives & Open Interest Specialist | CRYPTO | `SIGNAL_ANALYSIS` | `DERIVATIVES` | deepseek-reasoner | L3 |
| 017 | `CR-SNT-017` | Crypto Sentiment & Social Velocity Specialist | CRYPTO | `SIGNAL_ANALYSIS` | `SENTIMENT` | gemini-2.0-flash | L1 |
| 018 | `CR-NEW-018` | Crypto Regulatory & Macro News Specialist | CRYPTO | `DATA_INGESTION` | `NEWS` | gemini-2.0-flash | L1 |
| 019 | `CR-VOL-019` | Crypto Volatility & ATR Specialist | CRYPTO | `SIGNAL_ANALYSIS` | `VOLATILITY` | gpt-4o-mini | L1 |
| 020 | `CR-COR-020` | Crypto Macro Correlation Specialist | CRYPTO | `SIGNAL_ANALYSIS` | `CORRELATION` | moonshot-v1-32k | L2 |
| 021 | `CR-RSK-021` | Crypto Risk & Margin Safety Gatekeeper | CRYPTO | `RISK_EVALUATION` | `RISK` | o3-mini | L3 |
| 022 | `CR-STR-022` | Crypto Strategy & Execution Synthesizer | CRYPTO | `STRATEGY_EXECUTION` | `STRATEGY` | claude-3-7-sonnet-20250219 | L3 |
| 023 | `CR-DEV-023` | Crypto Devil's Advocate (Liquidation Trap Hunter) | CRYPTO | `RISK_EVALUATION` | `DEVILS_ADVOCATE` | deepseek-reasoner | L3 |
| 024 | `EQ-FND-024` | Equity Fundamental Specialist | EQUITIES | `SIGNAL_ANALYSIS` | `FUNDAMENTAL` | gpt-4o | L2 |
| 025 | `EQ-TEC-025` | Equity Technical Specialist | EQUITIES | `SIGNAL_ANALYSIS` | `TECHNICAL` | claude-3-5-sonnet-20241022 | L2 |
| 026 | `EQ-ERN-026` | Equity Earnings & Guidance Specialist | EQUITIES | `SIGNAL_ANALYSIS` | `EARNINGS` | moonshot-v1-32k | L2 |
| 027 | `EQ-VAL-027` | Equity Valuation & Multiples Specialist | EQUITIES | `SIGNAL_ANALYSIS` | `VALUATION` | gpt-4o | L2 |
| 028 | `EQ-ROT-028` | Equity Sector Rotation Specialist | EQUITIES | `SIGNAL_ANALYSIS` | `SECTOR_ROTATION` | gemini-1.5-pro | L2 |
| 029 | `EQ-INS-029` | Equity Institutional & Dark Pool Specialist | EQUITIES | `SIGNAL_ANALYSIS` | `INSTITUTIONAL_FLOW` | deepseek-chat | L2 |
| 030 | `EQ-NEW-030` | Equity News & Corporate Actions Specialist | EQUITIES | `DATA_INGESTION` | `NEWS` | gemini-2.0-flash | L1 |
| 031 | `EQ-MAC-031` | Equity Macro & Rates Sensitivity Specialist | EQUITIES | `SIGNAL_ANALYSIS` | `MACRO` | moonshot-v1-32k | L2 |
| 032 | `EQ-VOL-032` | Equity Volatility & Options Skew Specialist | EQUITIES | `SIGNAL_ANALYSIS` | `VOLATILITY` | gpt-4o-mini | L1 |
| 033 | `EQ-RSK-033` | Equity Risk & Sizing Gatekeeper | EQUITIES | `RISK_EVALUATION` | `RISK` | o3-mini | L3 |
| 034 | `EQ-COR-034` | Equity Portfolio Correlation Specialist | EQUITIES | `SIGNAL_ANALYSIS` | `CORRELATION` | gpt-4o-mini | L1 |
| 035 | `EQ-STR-035` | Equity Strategy Synthesizer | EQUITIES | `STRATEGY_EXECUTION` | `STRATEGY` | claude-3-7-sonnet-20250219 | L3 |
| 036 | `EQ-DEV-036` | Equity Devil's Advocate (Short Thesis Hunter) | EQUITIES | `RISK_EVALUATION` | `DEVILS_ADVOCATE` | claude-3-5-sonnet-20241022 | L3 |
| 037 | `ETF-ETF-037` | ETF Flow & Creation/Redemption Specialist | ETF | `SIGNAL_ANALYSIS` | `ETF_FLOW` | gemini-2.0-flash | L1 |
| 038 | `ETF-HOL-038` | ETF Holdings & Constituent Specialist | ETF | `SIGNAL_ANALYSIS` | `HOLDINGS` | moonshot-v1-128k | L3 |
| 039 | `ETF-ROT-039` | ETF Sector & Factor Exposure Specialist | ETF | `SIGNAL_ANALYSIS` | `SECTOR_ROTATION` | gpt-4o | L2 |
| 040 | `ETF-MAC-040` | ETF Macro & Rates Specialist | ETF | `SIGNAL_ANALYSIS` | `MACRO` | moonshot-v1-32k | L2 |
| 041 | `ETF-TEC-041` | ETF Technical & NAV Spread Specialist | ETF | `SIGNAL_ANALYSIS` | `TECHNICAL` | claude-3-5-sonnet-20241022 | L2 |
| 042 | `ETF-LIQ-042` | ETF Liquidity & Basket Depth Specialist | ETF | `SIGNAL_ANALYSIS` | `LIQUIDITY` | gpt-4o-mini | L1 |
| 043 | `ETF-TRA-043` | ETF Tracking Error & Rebalancing Specialist | ETF | `SIGNAL_ANALYSIS` | `TRACKING_ERROR` | deepseek-chat | L2 |
| 044 | `ETF-RSK-044` | ETF Risk & Concentration Gatekeeper | ETF | `RISK_EVALUATION` | `RISK` | o3-mini | L3 |
| 045 | `ETF-STR-045` | ETF Asset Allocation Strategist | ETF | `STRATEGY_EXECUTION` | `STRATEGY` | claude-3-7-sonnet-20250219 | L3 |
| 046 | `ETF-DEV-046` | ETF Devil's Advocate (Liquidity Mismatch Hunter) | ETF | `RISK_EVALUATION` | `DEVILS_ADVOCATE` | claude-3-5-sonnet-20241022 | L3 |
| 047 | `COM-SND-047` | Commodity Supply/Demand Specialist | COMMODITIES | `SIGNAL_ANALYSIS` | `SUPPLY_DEMAND` | moonshot-v1-32k | L2 |
| 048 | `COM-INV-048` | Commodity Inventory & Stockpile Specialist | COMMODITIES | `SIGNAL_ANALYSIS` | `INVENTORY` | moonshot-v1-128k | L3 |
| 049 | `COM-MAC-049` | Commodity Global Macro Specialist | COMMODITIES | `SIGNAL_ANALYSIS` | `MACRO` | gpt-4o | L2 |
| 050 | `COM-COR-050` | Commodity Dollar & Real Yield Specialist | COMMODITIES | `SIGNAL_ANALYSIS` | `CORRELATION` | moonshot-v1-32k | L2 |
| 051 | `COM-GEO-051` | Commodity Geopolitical & Sanctions Specialist | COMMODITIES | `SIGNAL_ANALYSIS` | `GEOPOLITICAL` | gemini-1.5-pro | L2 |
| 052 | `COM-TEC-052` | Commodity Futures Term Structure Specialist | COMMODITIES | `SIGNAL_ANALYSIS` | `TECHNICAL` | claude-3-5-sonnet-20241022 | L2 |
| 053 | `COM-SEA-053` | Commodity Seasonality & Weather Specialist | COMMODITIES | `SIGNAL_ANALYSIS` | `SEASONALITY` | gpt-4o-mini | L1 |
| 054 | `COM-VOL-054` | Commodity Volatility (OVX/GVZ) Specialist | COMMODITIES | `SIGNAL_ANALYSIS` | `VOLATILITY` | gpt-4o-mini | L1 |
| 055 | `COM-RSK-055` | Commodity Risk & Margin Gatekeeper | COMMODITIES | `RISK_EVALUATION` | `RISK` | o3-mini | L3 |
| 056 | `COM-STR-056` | Commodity Multi-Asset Strategy Synthesizer | COMMODITIES | `STRATEGY_EXECUTION` | `STRATEGY` | claude-3-7-sonnet-20250219 | L3 |
| 057 | `COM-DEV-057` | Commodity Devil's Advocate (Demand Destruction Hunter) | COMMODITIES | `RISK_EVALUATION` | `DEVILS_ADVOCATE` | claude-3-5-sonnet-20241022 | L3 |
| 058 | `IDX-MAC-058` | Indices Global Macro Specialist | INDICES | `SIGNAL_ANALYSIS` | `MACRO` | moonshot-v1-32k | L2 |
| 059 | `IDX-TEC-059` | Indices Technical Specialist | INDICES | `SIGNAL_ANALYSIS` | `TECHNICAL` | claude-3-5-sonnet-20241022 | L2 |
| 060 | `IDX-BRD-060` | Indices Market Breadth Specialist | INDICES | `SIGNAL_ANALYSIS` | `BREADTH` | gpt-4o-mini | L1 |
| 061 | `IDX-VOL-061` | Indices Volatility (VIX/VVIX) Specialist | INDICES | `SIGNAL_ANALYSIS` | `VOLATILITY` | deepseek-reasoner | L3 |
| 062 | `IDX-RAT-062` | Indices Rates & Yield Curve Specialist | INDICES | `SIGNAL_ANALYSIS` | `RATES` | gpt-4o | L2 |
| 063 | `IDX-ERN-063` | Indices Earnings & Valuation Specialist | INDICES | `SIGNAL_ANALYSIS` | `EARNINGS` | moonshot-v1-128k | L3 |
| 064 | `IDX-ROT-064` | Indices Sector Leadership Specialist | INDICES | `SIGNAL_ANALYSIS` | `SECTOR_ROTATION` | gemini-1.5-pro | L2 |
| 065 | `IDX-SNT-065` | Indices Sentiment & Positioning Specialist | INDICES | `SIGNAL_ANALYSIS` | `SENTIMENT` | gemini-2.0-flash | L1 |
| 066 | `IDX-RSK-066` | Indices Risk & Circuit Breaker Gatekeeper | INDICES | `RISK_EVALUATION` | `RISK` | o3-mini | L3 |
| 067 | `IDX-STR-067` | Indices Strategy Synthesizer | INDICES | `STRATEGY_EXECUTION` | `STRATEGY` | claude-3-7-sonnet-20250219 | L3 |
| 068 | `IDX-DEV-068` | Indices Devil's Advocate (Liquidity Trap Hunter) | INDICES | `RISK_EVALUATION` | `DEVILS_ADVOCATE` | claude-3-5-sonnet-20241022 | L3 |
| 069 | `FUT-CUR-069` | Futures Curve Specialist | FUTURES | `SIGNAL_ANALYSIS` | `CURVE` | moonshot-v1-32k | L2 |
| 070 | `FUT-BAS-070` | Futures Basis & Arbitrage Specialist | FUTURES | `SIGNAL_ANALYSIS` | `BASIS` | gpt-4o | L2 |
| 071 | `FUT-OPE-071` | Futures Open Interest Specialist | FUTURES | `SIGNAL_ANALYSIS` | `OPEN_INTEREST` | gemini-2.0-flash | L1 |
| 072 | `FUT-VOL-072` | Futures Volume Profile Specialist | FUTURES | `SIGNAL_ANALYSIS` | `VOLUME_PROFILE` | claude-3-5-sonnet-20241022 | L2 |
| 073 | `FUT-ORD-073` | Futures Order Flow & Delta Specialist | FUTURES | `SIGNAL_ANALYSIS` | `ORDER_FLOW` | deepseek-chat | L2 |
| 074 | `FUT-COT-074` | Commitment of Traders (COT) Specialist | FUTURES | `SIGNAL_ANALYSIS` | `COT` | moonshot-v1-128k | L3 |
| 075 | `FUT-ROL-075` | Futures Contract Rollover Specialist | FUTURES | `SIGNAL_ANALYSIS` | `ROLLOVER` | gpt-4o-mini | L1 |
| 076 | `FUT-MAR-076` | Futures Margin & Leverage Specialist | FUTURES | `SIGNAL_ANALYSIS` | `MARGIN` | o3-mini | L3 |
| 077 | `FUT-VOL-077` | Futures Volatility Specialist | FUTURES | `SIGNAL_ANALYSIS` | `VOLATILITY` | gpt-4o-mini | L1 |
| 078 | `FUT-MAC-078` | Futures Macro & Fundamental Specialist | FUTURES | `SIGNAL_ANALYSIS` | `MACRO` | moonshot-v1-32k | L2 |
| 079 | `FUT-LIQ-079` | Futures Liquidity & Slippage Specialist | FUTURES | `SIGNAL_ANALYSIS` | `LIQUIDITY` | gpt-4o-mini | L1 |
| 080 | `FUT-RSK-080` | Futures Risk & Circuit Breaker Gatekeeper | FUTURES | `RISK_EVALUATION` | `RISK` | o3-mini | L3 |
| 081 | `FUT-STR-081` | Futures Multi-Contract Strategist | FUTURES | `STRATEGY_EXECUTION` | `STRATEGY` | claude-3-7-sonnet-20250219 | L3 |
| 082 | `FUT-DEV-082` | Futures Devil's Advocate (Rollover Trap Hunter) | FUTURES | `RISK_EVALUATION` | `DEVILS_ADVOCATE` | claude-3-5-sonnet-20241022 | L3 |
| 083 | `OPT-CHN-083` | Options Chain & Strike Specialist | OPTIONS | `SIGNAL_ANALYSIS` | `OPTIONS_CHAIN` | gpt-4o-mini | L1 |
| 084 | `OPT-IV-084` | Implied Volatility Specialist | OPTIONS | `SIGNAL_ANALYSIS` | `IV` | moonshot-v1-32k | L2 |
| 085 | `OPT-IV_-085` | IV Rank & Percentile Specialist | OPTIONS | `SIGNAL_ANALYSIS` | `IV_RANK` | gemini-2.0-flash | L1 |
| 086 | `OPT-GRK-086` | Master Greeks Coordinator | OPTIONS | `MASTER_SUPERVISOR` | `GREEKS` | o3-mini | L3 |
| 087 | `OPT-DEL-087` | Delta & Directional Specialist | OPTIONS | `SIGNAL_ANALYSIS` | `DELTA` | gpt-4o-mini | L1 |
| 088 | `OPT-GAM-088` | Gamma & Acceleration Specialist | OPTIONS | `SIGNAL_ANALYSIS` | `GAMMA` | deepseek-reasoner | L3 |
| 089 | `OPT-VEG-089` | Vega & Volatility Sensitivity Specialist | OPTIONS | `SIGNAL_ANALYSIS` | `VEGA` | gpt-4o | L2 |
| 090 | `OPT-THE-090` | Theta & Time Decay Specialist | OPTIONS | `SIGNAL_ANALYSIS` | `THETA` | gpt-4o-mini | L1 |
| 091 | `OPT-SKE-091` | Volatility Skew & Smile Specialist | OPTIONS | `SIGNAL_ANALYSIS` | `SKEW` | claude-3-5-sonnet-20241022 | L2 |
| 092 | `OPT-TER-092` | Options Term Structure Specialist | OPTIONS | `SIGNAL_ANALYSIS` | `TERM_STRUCTURE` | moonshot-v1-32k | L2 |
| 093 | `OPT-OPE-093` | Open Interest & Max Pain Specialist | OPTIONS | `SIGNAL_ANALYSIS` | `OPEN_INTEREST` | gemini-2.0-flash | L1 |
| 094 | `OPT-OPT-094` | Institutional Options Flow Specialist | OPTIONS | `SIGNAL_ANALYSIS` | `OPTIONS_FLOW` | deepseek-chat | L2 |
| 095 | `OPT-UNU-095` | Unusual Options Activity Specialist | OPTIONS | `SIGNAL_ANALYSIS` | `UNUSUAL_ACTIVITY` | gemini-2.0-flash | L1 |
| 096 | `OPT-VOL-096` | Volatility Surface Calibration Specialist | OPTIONS | `SIGNAL_ANALYSIS` | `VOLATILITY_SURFACE` | o3-mini | L3 |
| 097 | `OPT-STR-097` | Multi-Leg Options Strategist | OPTIONS | `STRATEGY_EXECUTION` | `STRATEGY` | claude-3-7-sonnet-20250219 | L3 |
| 098 | `OPT-RSK-098` | Options Assignment & Max Loss Gatekeeper | OPTIONS | `RISK_EVALUATION` | `RISK` | o3-mini | L3 |
| 099 | `OPT-DEV-099` | Options Devil's Advocate (IV Crush Hunter) | OPTIONS | `RISK_EVALUATION` | `DEVILS_ADVOCATE` | claude-3-5-sonnet-20241022 | L3 |
| 100 | `BND-CRV-100` | Yield Curve Dynamics Specialist | BONDS | `SIGNAL_ANALYSIS` | `YIELD_CURVE` | moonshot-v1-32k | L2 |
| 101 | `BND-DUR-101` | Duration & DV01 Specialist | BONDS | `SIGNAL_ANALYSIS` | `DURATION` | gpt-4o | L2 |
| 102 | `BND-CON-102` | Convexity & Curvature Specialist | BONDS | `SIGNAL_ANALYSIS` | `CONVEXITY` | o3-mini | L3 |
| 103 | `BND-CSD-103` | Credit Spread & OAS Specialist | BONDS | `SIGNAL_ANALYSIS` | `CREDIT_SPREAD` | claude-3-5-sonnet-20241022 | L2 |
| 104 | `BND-TRE-104` | Treasury Auction & Issuance Specialist | BONDS | `SIGNAL_ANALYSIS` | `TREASURY` | gemini-2.0-flash | L1 |
| 105 | `BND-COR-105` | Corporate Credit & Default Specialist | BONDS | `SIGNAL_ANALYSIS` | `CORPORATE_BOND` | moonshot-v1-128k | L3 |
| 106 | `BND-INF-106` | Inflation & TIPS Breakeven Specialist | BONDS | `SIGNAL_ANALYSIS` | `INFLATION` | gpt-4o | L2 |
| 107 | `BND-CEN-107` | Central Bank Policy Specialist | BONDS | `SIGNAL_ANALYSIS` | `CENTRAL_BANK` | claude-3-5-sonnet-20241022 | L2 |
| 108 | `BND-REA-108` | Real Yields & Discount Rate Specialist | BONDS | `SIGNAL_ANALYSIS` | `REAL_YIELD` | gemini-2.0-flash | L1 |
| 109 | `BND-MAC-109` | Sovereign Macro Debt Specialist | BONDS | `SIGNAL_ANALYSIS` | `MACRO` | moonshot-v1-32k | L2 |
| 110 | `BND-LIQ-110` | Fixed Income Liquidity Specialist | BONDS | `SIGNAL_ANALYSIS` | `LIQUIDITY` | gpt-4o-mini | L1 |
| 111 | `BND-RSK-111` | Fixed Income Risk & Limit Gatekeeper | BONDS | `RISK_EVALUATION` | `RISK` | o3-mini | L3 |
| 112 | `BND-STR-112` | Fixed Income Curve Strategist | BONDS | `STRATEGY_EXECUTION` | `STRATEGY` | claude-3-7-sonnet-20250219 | L3 |
| 113 | `BND-DEV-113` | Fixed Income Devil's Advocate (Liquidity Freeze Hunter) | BONDS | `RISK_EVALUATION` | `DEVILS_ADVOCATE` | claude-3-5-sonnet-20241022 | L3 |
| 114 | `RET-PRO-114` | Property Sector Specialist | REITS | `SIGNAL_ANALYSIS` | `PROPERTY_SECTOR` | gpt-4o | L2 |
| 115 | `RET-NAV-115` | NAV & Cap Rate Valuation Specialist | REITS | `SIGNAL_ANALYSIS` | `NAV_VALUATION` | moonshot-v1-32k | L2 |
| 116 | `RET-FFO-116` | FFO / AFFO Multiple Specialist | REITS | `SIGNAL_ANALYSIS` | `FFO_AFFO` | gpt-4o | L2 |
| 117 | `RET-OCC-117` | Occupancy & WALE Specialist | REITS | `SIGNAL_ANALYSIS` | `OCCUPANCY` | gemini-2.0-flash | L1 |
| 118 | `RET-REN-118` | Same-Store NOI Growth Specialist | REITS | `SIGNAL_ANALYSIS` | `RENTAL_GROWTH` | moonshot-v1-32k | L2 |
| 119 | `RET-RAT-119` | Rate Sensitivity & Cost of Capital Specialist | REITS | `SIGNAL_ANALYSIS` | `RATE_SENSITIVITY` | gpt-4o | L2 |
| 120 | `RET-DEB-120` | Debt Structure & Refinancing Specialist | REITS | `SIGNAL_ANALYSIS` | `DEBT_LEVERAGE` | o3-mini | L3 |
| 121 | `RET-DIV-121` | Dividend & AFFO Coverage Specialist | REITS | `SIGNAL_ANALYSIS` | `DIVIDEND` | gpt-4o-mini | L1 |
| 122 | `RET-MAC-122` | Real Estate Macro & Supply Specialist | REITS | `SIGNAL_ANALYSIS` | `MACRO` | moonshot-v1-32k | L2 |
| 123 | `RET-TEC-123` | REITs Technical & Momentum Specialist | REITS | `SIGNAL_ANALYSIS` | `TECHNICAL` | claude-3-5-sonnet-20241022 | L2 |
| 124 | `RET-LIQ-124` | REITs Liquidity & Trading Depth Specialist | REITS | `SIGNAL_ANALYSIS` | `LIQUIDITY` | gpt-4o-mini | L1 |
| 125 | `RET-RSK-125` | REITs Risk & Capital Allocation Gatekeeper | REITS | `RISK_EVALUATION` | `RISK` | o3-mini | L3 |
| 126 | `RET-STR-126` | REITs Sub-Sector Strategist | REITS | `STRATEGY_EXECUTION` | `STRATEGY` | claude-3-7-sonnet-20250219 | L3 |
| 127 | `RET-DEV-127` | REITs Devil's Advocate (Cap Rate Shock Hunter) | REITS | `RISK_EVALUATION` | `DEVILS_ADVOCATE` | claude-3-5-sonnet-20241022 | L3 |
| 128 | `CRB-CAR-128` | Carbon Allowance & ETS Specialist | CARBON_MARKETS | `SIGNAL_ANALYSIS` | `CARBON_ALLOWANCE` | moonshot-v1-32k | L2 |
| 129 | `CRB-REG-129` | Carbon Regulatory & CBAM Specialist | CARBON_MARKETS | `SIGNAL_ANALYSIS` | `REGULATORY` | gemini-1.5-pro | L2 |
| 130 | `CRB-EMI-130` | Emissions Cap & Allocation Specialist | CARBON_MARKETS | `SIGNAL_ANALYSIS` | `EMISSIONS_POLICY` | moonshot-v1-128k | L3 |
| 131 | `CRB-SND-131` | Carbon Supply/Demand Balance Specialist | CARBON_MARKETS | `SIGNAL_ANALYSIS` | `SUPPLY_DEMAND` | gpt-4o | L2 |
| 132 | `CRB-EUA-132` | EUA Futures Term Structure Specialist | CARBON_MARKETS | `SIGNAL_ANALYSIS` | `EUA_CONTRACT` | claude-3-5-sonnet-20241022 | L2 |
| 133 | `CRB-ENE-133` | Clean Spark/Dark Spread Specialist | CARBON_MARKETS | `SIGNAL_ANALYSIS` | `ENERGY_CORRELATION` | deepseek-chat | L2 |
| 134 | `CRB-IND-134` | Industrial Compliance Demand Specialist | CARBON_MARKETS | `SIGNAL_ANALYSIS` | `INDUSTRIAL_DEMAND` | gpt-4o | L2 |
| 135 | `CRB-WEA-135` | Weather & Renewable Dispatch Specialist | CARBON_MARKETS | `SIGNAL_ANALYSIS` | `WEATHER` | gemini-2.0-flash | L1 |
| 136 | `CRB-MAC-136` | European Industrial Macro Specialist | CARBON_MARKETS | `SIGNAL_ANALYSIS` | `MACRO` | moonshot-v1-32k | L2 |
| 137 | `CRB-TEC-137` | Carbon Technical & Chart Specialist | CARBON_MARKETS | `SIGNAL_ANALYSIS` | `TECHNICAL` | claude-3-5-sonnet-20241022 | L2 |
| 138 | `CRB-VOL-138` | Carbon Volatility & Options Specialist | CARBON_MARKETS | `SIGNAL_ANALYSIS` | `VOLATILITY` | gpt-4o-mini | L1 |
| 139 | `CRB-RSK-139` | Carbon Risk & Policy Gatekeeper | CARBON_MARKETS | `RISK_EVALUATION` | `RISK` | o3-mini | L3 |
| 140 | `CRB-STR-140` | Carbon Multi-Asset Strategist | CARBON_MARKETS | `STRATEGY_EXECUTION` | `STRATEGY` | claude-3-7-sonnet-20250219 | L3 |
| 141 | `CRB-DEV-141` | Carbon Devil's Advocate (Policy Intervention Hunter) | CARBON_MARKETS | `RISK_EVALUATION` | `DEVILS_ADVOCATE` | claude-3-5-sonnet-20241022 | L3 |
| 142 | `IRS-CEN-142` | Central Bank Policy Specialist | INTEREST_RATES | `SIGNAL_ANALYSIS` | `CENTRAL_BANK` | claude-3-5-sonnet-20241022 | L2 |
| 143 | `IRS-RAT-143` | Rate Decision Probability Specialist | INTEREST_RATES | `SIGNAL_ANALYSIS` | `RATE_DECISION` | gpt-4o | L2 |
| 144 | `IRS-CRV-144` | Money Market Term Structure Specialist | INTEREST_RATES | `SIGNAL_ANALYSIS` | `YIELD_CURVE` | moonshot-v1-32k | L2 |
| 145 | `IRS-OIS-145` | OIS & Swap Spread Specialist | INTEREST_RATES | `SIGNAL_ANALYSIS` | `OIS_SWAP` | gpt-4o | L2 |
| 146 | `IRS-SOF-146` | SOFR & Tri-Party Repo Specialist | INTEREST_RATES | `SIGNAL_ANALYSIS` | `SOFR_REPO` | gemini-2.0-flash | L1 |
| 147 | `IRS-FUT-147` | Fed Funds & SOFR Futures Specialist | INTEREST_RATES | `SIGNAL_ANALYSIS` | `FUTURES_RATE` | deepseek-chat | L2 |
| 148 | `IRS-INF-148` | Inflation Expectations Specialist | INTEREST_RATES | `SIGNAL_ANALYSIS` | `INFLATION_EXPECTATIONS` | moonshot-v1-32k | L2 |
| 149 | `IRS-REA-149` | Neutral Rate (R*) & Real Yield Specialist | INTEREST_RATES | `SIGNAL_ANALYSIS` | `REAL_YIELD` | o3-mini | L3 |
| 150 | `IRS-DUR-150` | Front-End Duration Specialist | INTEREST_RATES | `SIGNAL_ANALYSIS` | `DURATION` | gpt-4o-mini | L1 |
| 151 | `IRS-MAC-151` | High-Frequency Macro Data Specialist | INTEREST_RATES | `SIGNAL_ANALYSIS` | `MACRO` | moonshot-v1-128k | L3 |
| 152 | `IRS-ECO-152` | Economic Release & Blackout Specialist | INTEREST_RATES | `SIGNAL_ANALYSIS` | `ECONOMIC_CALENDAR` | gemini-2.0-flash | L1 |
| 153 | `IRS-VOL-153` | Rate Volatility (MOVE Index) Specialist | INTEREST_RATES | `SIGNAL_ANALYSIS` | `VOLATILITY` | gpt-4o-mini | L1 |
| 154 | `IRS-RSK-154` | Interest Rate Risk & Limit Gatekeeper | INTEREST_RATES | `RISK_EVALUATION` | `RISK` | o3-mini | L3 |
| 155 | `IRS-STR-155` | Rates Relative Value Strategist | INTEREST_RATES | `STRATEGY_EXECUTION` | `STRATEGY` | claude-3-7-sonnet-20250219 | L3 |
| 156 | `IRS-DEV-156` | Rates Devil's Advocate (Liquidity Seizure Hunter) | INTEREST_RATES | `RISK_EVALUATION` | `DEVILS_ADVOCATE` | claude-3-5-sonnet-20241022 | L3 |
| 157 | `PRT-POR-157` | Portfolio Risk & VaR Specialist | PORTFOLIO | `RISK_EVALUATION` | `PORTFOLIO_RISK` | o3-mini | L3 |
| 158 | `PRT-COR-158` | Portfolio Cross-Asset Correlation Specialist | PORTFOLIO | `PORTFOLIO_COORDINATION` | `CORRELATION` | moonshot-v1-32k | L2 |
| 159 | `PRT-EXP-159` | Portfolio Net & Gross Exposure Specialist | PORTFOLIO | `PORTFOLIO_COORDINATION` | `EXPOSURE` | gpt-4o | L2 |
| 160 | `PRT-CAP-160` | Capital Allocation & Margin Gatekeeper | PORTFOLIO | `RISK_EVALUATION` | `CAPITAL_ALLOCATION` | o3-mini | L3 |
| 161 | `PRT-DRA-161` | Portfolio Drawdown & Daily Loss Lock Guardian | PORTFOLIO | `RISK_EVALUATION` | `DRAWDOWN` | o3-mini | L3 |
| 162 | `PRT-DIV-162` | Portfolio Diversification & Entropy Specialist | PORTFOLIO | `PORTFOLIO_COORDINATION` | `DIVERSIFICATION` | gpt-4o-mini | L1 |
| 163 | `PRT-CON-163` | Portfolio Concentration & Single-Asset Specialist | PORTFOLIO | `PORTFOLIO_COORDINATION` | `CONCENTRATION` | gpt-4o-mini | L1 |
| 164 | `PRT-POR-164` | Master Portfolio Strategy Synthesizer | PORTFOLIO | `MASTER_SUPERVISOR` | `PORTFOLIO_STRATEGY` | claude-3-7-sonnet-20250219 | L3 |
| 165 | `PRT-HED-165` | Portfolio Tail Hedging & Beta Offset Specialist | PORTFOLIO | `PORTFOLIO_COORDINATION` | `HEDGING` | deepseek-reasoner | L3 |
| 166 | `PRT-DEV-166` | Portfolio Devil's Advocate (Contagion Stress Tester) | PORTFOLIO | `RISK_EVALUATION` | `DEVILS_ADVOCATE` | claude-3-5-sonnet-20241022 | L3 |

---

## 4. Directed Topology & Governance Edges

- **Total Nodes:** 166
- **Total Directed Edges:** 328
- **Deterministic Upstream Feeds:** Microstructure & Ingestion Layer -> Signal Specialists
- **Adversarial Critique:** Risk Gatekeepers & Devil's Advocates evaluate all signal proposals
- **Execution Synthesis:** Strategy Synthesizers route validated proposals to Demo Broker Gateways
- **Emergency Veto:** Master Council retains instant fail-closed veto capability

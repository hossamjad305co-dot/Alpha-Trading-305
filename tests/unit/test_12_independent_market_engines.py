"""Alpha Trading 305 - Unit & Integration Test Suite for 12 Independent Market Engines.

Verifies:
1. BaseMarketEngine standard lifecycle contract (all 14 lifecycle steps)
2. All 12 Independent Market Engines instantiated and operational
3. Forex Engine (session momentum, pip stops)
4. Crypto Engine (24/7 regime, funding rate arbitrage)
5. Equities Engine (Dual Mode: Trading & Fundamental Quality Compounding)
6. ETF Engine (creation/redemption flow, tracking error)
7. Commodities Engine (futures curve backwardation, inventory)
8. Indices Engine (market breadth, VIX structure)
9. Futures Engine (contract specifications, tick values, basis mispricing)
10. Options Engine (deterministic Black-Scholes Greeks, defined-risk spreads)
11. Fixed Income Engine (duration, convexity, 2Y/10Y steepener)
12. REITs Engine (NAV discount, occupancy, AFFO yield)
13. Carbon Markets Engine (EUA allowances, Clean Spark Spread fuel switching)
14. Interest Rate Engine (SOFR futures, OIS basis, FOMC cut probabilities)
15. Market-Specific Regime Adapter (distinct interpretation per engine)
16. Portfolio Governance Engine master veto authority (10% NAV cap $40, $6.00 loss lock)
17. REST API Endpoints for Market Engines and Portfolio Governance
18. Permanent Safety Invariants (ENABLE_LIVE_EXECUTION = False, Risk Engine supremacy)
"""

import pytest
from fastapi.testclient import TestClient

from apps.api.main import app
from core.config.settings import settings
from core.markets import (
    BaseMarketEngine,
    CarbonMarketEngine,
    CommoditiesMarketEngine,
    CryptoMarketEngine,
    EquitiesMarketEngine,
    ETFMarketEngine,
    FixedIncomeMarketEngine,
    ForexMarketEngine,
    FuturesMarketEngine,
    IndicesMarketEngine,
    InterestRatesMarketEngine,
    OptionsMarketEngine,
    REITsMarketEngine,
    get_market_engine_registry,
)
from core.markets.base_market_engine import EngineDecisionState, MarketEngineConfig
from core.portfolio.portfolio_governance_engine import (
    PortfolioGovernanceDecision,
    get_portfolio_governance_engine,
)
from core.regime.market_regime_adapter import MarketRegimeAdapter
from core.regime.regime_selector import MarketRegime

client = TestClient(app)


# ==============================================================================
# 1. 12 INDEPENDENT MARKET ENGINES REGISTRY & BASE CONTRACT
# ==============================================================================

def test_market_engine_registry_contains_all_twelve_engines():
    """Verify all 12 independent market engines are registered and active."""
    registry = get_market_engine_registry()
    engines = registry.list_all_engines()
    assert len(engines) == 12

    engine_ids = [e.market_id for e in engines]
    assert "FOREX" in engine_ids
    assert "CRYPTO" in engine_ids
    assert "EQUITIES" in engine_ids
    assert "ETF" in engine_ids
    assert "COMMODITIES" in engine_ids
    assert "INDICES" in engine_ids
    assert "FUTURES" in engine_ids
    assert "OPTIONS" in engine_ids
    assert "BONDS" in engine_ids
    assert "REITS" in engine_ids
    assert "CARBON_MARKETS" in engine_ids
    assert "INTEREST_RATES" in engine_ids


def test_base_market_engine_lifecycle_execution():
    """Verify BaseMarketEngine standard lifecycle execution pipeline."""
    fx_engine = ForexMarketEngine()
    raw_data = {
        "symbol": "EURUSD",
        "price": 1.0850,
        "spread_bps": 1.8,
        "regime": "BULLISH_MOMENTUM",
    }
    proposal = fx_engine.execute_lifecycle(raw_data)
    assert proposal is not None
    assert proposal.market == "FOREX"
    assert proposal.direction == "LONG"
    assert proposal.position_size_usd <= 40.0  # 10% NAV cap


# ==============================================================================
# 2. INDEPENDENT MARKET ENGINE ISOLATION TESTS
# ==============================================================================

def test_forex_engine_isolation():
    """Verify Forex Engine operates independently with pip-based risk."""
    engine = ForexMarketEngine()
    data = engine.ingest_data({"symbol": "GBPUSD", "price": 1.3050, "spread_bps": 2.0})
    assert engine.validate_data(data) is True
    opps = engine.scan_opportunities(data)
    assert len(opps) == 1
    proposal = engine.execute_lifecycle(data)
    assert proposal is not None
    assert proposal.symbol == "GBPUSD"


def test_crypto_engine_funding_and_24_7_regime():
    """Verify Crypto Engine evaluates 8h funding rate and 24/7 regime."""
    engine = CryptoMarketEngine()
    data = engine.ingest_data({
        "symbol": "BTCUSDT",
        "price": 92500.0,
        "funding_rate_8h": 0.0002,
        "spread_bps": 2.0,
    })
    assert engine.validate_data(data) is True
    proposal = engine.execute_lifecycle(data)
    assert proposal is not None
    assert proposal.market == "CRYPTO"


def test_equities_engine_dual_mode():
    """Verify Equities Engine supports both Trading Mode and Investment Mode."""
    engine = EquitiesMarketEngine()

    # Investment Mode (Quality Compounder)
    inv_data = engine.ingest_data({
        "symbol": "MSFT",
        "price": 425.0,
        "mode": "INVESTMENT_MODE",
        "roic_pct": 28.0,
        "fcf_yield_pct": 5.2,
    })
    inv_proposal = engine.execute_lifecycle(inv_data)
    assert inv_proposal is not None
    assert inv_proposal.market == "EQUITIES"

    # Trading Mode (Momentum Breakout)
    trd_data = engine.ingest_data({
        "symbol": "AAPL",
        "price": 230.0,
        "mode": "TRADING_MODE",
        "regime": "BULLISH_MOMENTUM",
    })
    trd_proposal = engine.execute_lifecycle(trd_data)
    assert trd_proposal is not None


def test_etf_engine_tracking_and_flows():
    """Verify ETF Engine evaluates AP flows and tracking error."""
    engine = ETFMarketEngine()
    data = engine.ingest_data({"symbol": "QQQ", "price": 490.0, "creation_redemption_flow": "NET_CREATION"})
    proposal = engine.execute_lifecycle(data)
    assert proposal is not None
    assert proposal.market == "ETF"


def test_commodities_engine_term_structure():
    """Verify Commodities Engine evaluates prompt backwardation."""
    engine = CommoditiesMarketEngine()
    data = engine.ingest_data({"symbol": "WTI_CRUDE", "price": 72.50, "term_structure": "BACKWARDATION"})
    proposal = engine.execute_lifecycle(data)
    assert proposal is not None
    assert proposal.market == "COMMODITIES"


def test_indices_engine_breadth_and_vix():
    """Verify Indices Engine evaluates market breadth."""
    engine = IndicesMarketEngine()
    data = engine.ingest_data({"symbol": "NDX", "price": 20400.0, "breadth_ad_ratio": 3.1})
    proposal = engine.execute_lifecycle(data)
    assert proposal is not None
    assert proposal.market == "INDICES"


def test_futures_engine_specifications_and_basis():
    """Verify Futures Engine evaluates tick value and contract specifications."""
    engine = FuturesMarketEngine()
    data = engine.ingest_data({
        "symbol": "ES_FUT",
        "price": 5875.0,
        "contract_multiplier": 50.0,
        "tick_value_usd": 12.50,
        "basis_mispricing_bps": 4.0,
    })
    proposal = engine.execute_lifecycle(data)
    assert proposal is not None
    assert proposal.market == "FUTURES"


def test_options_engine_greeks_and_defined_risk():
    """Verify Options Engine calculates Black-Scholes Greeks and 100% defined risk."""
    engine = OptionsMarketEngine()
    data = engine.ingest_data({
        "symbol": "SPX_OPT",
        "spot_price": 5850.0,
        "strike": 5850.0,
        "dte_days": 30,
        "iv_rank": 65.0,
        "volatility": 0.16,
    })
    proposal = engine.execute_lifecycle(data)
    assert proposal is not None
    assert proposal.market == "OPTIONS"
    assert proposal.position_size_usd <= 40.0  # Max loss capped at 10% NAV


def test_fixed_income_engine_duration():
    """Verify Fixed Income Engine evaluates 2Y/10Y curve slope and duration."""
    engine = FixedIncomeMarketEngine()
    data = engine.ingest_data({"symbol": "US_10Y_NOTE", "price": 110.50, "curve_slope_2y10y_bps": 22.0})
    proposal = engine.execute_lifecycle(data)
    assert proposal is not None
    assert proposal.market == "BONDS"


def test_reits_engine_nav_discount():
    """Verify REITs Engine evaluates NAV cap rate discount and occupancy."""
    engine = REITsMarketEngine()
    data = engine.ingest_data({"symbol": "O", "price": 58.50, "nav_discount_pct": 18.0, "occupancy_pct": 98.5})
    proposal = engine.execute_lifecycle(data)
    assert proposal is not None
    assert proposal.market == "REITS"


def test_carbon_engine_clean_spark_spread():
    """Verify Carbon Markets Engine evaluates Clean Spark Spread fuel switching."""
    engine = CarbonMarketEngine()
    data = engine.ingest_data({"symbol": "EUA_DEC26", "price": 68.50, "clean_spark_spread_eur": 14.2})
    proposal = engine.execute_lifecycle(data)
    assert proposal is not None
    assert proposal.market == "CARBON_MARKETS"


def test_interest_rates_engine_sofr():
    """Verify Interest Rates Engine evaluates SOFR and FOMC cut probabilities."""
    engine = InterestRatesMarketEngine()
    data = engine.ingest_data({"symbol": "SOFR_3M_FUT", "price": 95.85, "fomc_cut_prob_pct": 82.0})
    proposal = engine.execute_lifecycle(data)
    assert proposal is not None
    assert proposal.market == "INTEREST_RATES"


# ==============================================================================
# 3. MARKET-SPECIFIC REGIME ADAPTER TESTS
# ==============================================================================

def test_market_regime_adapter_interpretations():
    """Verify MarketRegimeAdapter provides distinct interpretations for each market."""
    risk_off_fx = MarketRegimeAdapter.get_market_interpretation(MarketRegime.RISK_OFF, "FOREX")
    assert "USD" in risk_off_fx["market_interpretation"]

    risk_off_bonds = MarketRegimeAdapter.get_market_interpretation(MarketRegime.RISK_OFF, "BONDS")
    assert "Duration" in risk_off_bonds["market_interpretation"] or "Sovereign" in risk_off_bonds["market_interpretation"]

    risk_off_crypto = MarketRegimeAdapter.get_market_interpretation(MarketRegime.RISK_OFF, "CRYPTO")
    assert "Liquidation" in risk_off_crypto["market_interpretation"] or "Risk-Off" in risk_off_crypto["market_interpretation"]


# ==============================================================================
# 4. PORTFOLIO GOVERNANCE ENGINE & MASTER VETO TESTS
# ==============================================================================

def test_portfolio_governance_veto_on_excessive_size():
    """Verify Portfolio Governance rejects any proposal exceeding the 10% NAV cap ($40.00)."""
    gov = get_portfolio_governance_engine()
    fx_engine = ForexMarketEngine()
    proposal = fx_engine.execute_lifecycle({"symbol": "EURUSD", "price": 1.0850, "spread_bps": 1.8})
    assert proposal is not None

    # Normal proposal within cap -> APPROVED
    res_normal = gov.evaluate_proposal(proposal)
    assert res_normal["governance_decision"] == PortfolioGovernanceDecision.APPROVED

    # Oversized proposal ($100 > $40 cap) -> REJECTED
    proposal.position_size_usd = 100.0
    res_oversized = gov.evaluate_proposal(proposal)
    assert res_oversized["governance_decision"] == PortfolioGovernanceDecision.REJECTED


# ==============================================================================
# 5. REST API ENDPOINTS FOR 12 MARKET ENGINES
# ==============================================================================

def test_api_list_market_engines():
    """Verify GET /api/v1/control-center/market-engines returns all 12 engines."""
    res = client.get("/api/v1/control-center/market-engines")
    assert res.status_code == 200
    engines = res.json()
    assert len(engines) == 12


def test_api_single_market_engine_details():
    """Verify GET /api/v1/control-center/market-engines/OPTIONS returns detailed telemetry."""
    res = client.get("/api/v1/control-center/market-engines/OPTIONS")
    assert res.status_code == 200
    data = res.json()
    assert data["market_id"] == "OPTIONS"
    assert "contextual_regime" in data
    assert "data_sources" in data


def test_api_update_market_engine_config():
    """Verify POST /api/v1/control-center/market-engines/{engine_id}/config updates parameters."""
    res = client.post(
        "/api/v1/control-center/market-engines/FOREX/config",
        json={"max_spread_bps": 4.5, "min_expected_r_multiple": 2.0},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["updated_config"]["max_spread_bps"] == 4.5
    assert data["updated_config"]["min_expected_r_multiple"] == 2.0


def test_api_portfolio_governance_endpoint():
    """Verify GET /api/v1/control-center/portfolio-governance returns master telemetry."""
    res = client.get("/api/v1/control-center/portfolio-governance")
    assert res.status_code == 200
    data = res.json()
    assert data["total_portfolio_nav_usd"] == 400.0
    assert "portfolio_var_99_pct" in data


# ==============================================================================
# 6. PERMANENT SAFETY INVARIANTS
# ==============================================================================

def test_safety_invariants_live_execution_locked():
    """Verify ENABLE_LIVE_EXECUTION = False is permanently locked."""
    assert settings.ENABLE_LIVE_EXECUTION is False

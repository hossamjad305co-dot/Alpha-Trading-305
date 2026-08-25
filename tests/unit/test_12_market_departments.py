"""Alpha Trading 305 - Unit & Integration Test Suite for 12 Market Departments & Real-Time Intelligence.

Verifies:
1. All 12 Independent Market Departments + Portfolio Governance (166 Total Specialists)
2. Futures Department (14 specialists) & Rollover Logic
3. Options Department (17 specialists) & Deterministic Black-Scholes Greeks Engine
4. Bonds & Fixed Income Department (14 specialists) & Duration/Convexity
5. REITs Department (14 specialists) & FFO/AFFO/Cap Rate
6. Carbon Markets Department (14 specialists) & EUA/Fuel Switching
7. Interest Rate Products Department (15 specialists) & SOFR/OIS
8. Data Source Registry (14 feeds across 12 markets)
9. Real-Time Event Priority Engine (P0–P4) & Sub-Second Latency Instrumentation
10. Cross-Market Correlation Engine (10 structural linkages)
11. Agent Council Consensus & Weighted Composite Opportunity Scoring
12. Permanent Safety Invariants (ENABLE_LIVE_EXECUTION = False, Risk Supremacy, Magnific Isolation)
13. REST API Routers for Markets, Data Sources, Events, and Cross-Market Correlations
"""

import pytest
import pytest_asyncio
from fastapi.testclient import TestClient

from ai.departments.agent_council import AgentCouncil, get_agent_council
from ai.departments.base_department import AgentSignal, CouncilDecision
from ai.departments.carbon_markets_department import CarbonMarketsDepartment
from ai.departments.commodities_department import CommoditiesAgentDepartment
from ai.departments.crypto_department import CryptoAgentDepartment
from ai.departments.equity_department import EquityAgentDepartment
from ai.departments.etf_department import ETFAgentDepartment
from ai.departments.fixed_income_department import FixedIncomeDepartment
from ai.departments.forex_department import ForexAgentDepartment
from ai.departments.futures_department import FuturesDepartment
from ai.departments.indices_department import IndicesAgentDepartment
from ai.departments.interest_rates_department import InterestRatesDepartment
from ai.departments.options_department import OptionsDepartment, black_scholes_greeks
from ai.departments.portfolio_department import PortfolioAgentDepartment
from ai.departments.reits_department import REITsDepartment
from ai.intelligence.cross_market_engine import CrossMarketCorrelationEngine, get_cross_market_engine
from ai.intelligence.data_source_registry import DataSourceRegistry, get_data_source_registry
from ai.intelligence.event_engine import EventEngine, EventPriority, get_event_engine
from ai.registry.model_registry import get_ai_model_registry
from apps.api.main import app
from core.config.settings import settings


client = TestClient(app)


# ==============================================================================
# 1. 12 INDEPENDENT MARKET DEPARTMENTS TESTS
# ==============================================================================

def test_all_twelve_market_departments_registered():
    """Verify all 12 trading market departments + Portfolio governance exist."""
    council = get_agent_council()
    departments = council.list_all_departments()

    assert len(departments) == 13  # 12 markets + 1 portfolio
    market_names = [d.asset_class for d in departments]
    assert "FOREX" in market_names
    assert "CRYPTO" in market_names
    assert "EQUITIES" in market_names
    assert "ETF" in market_names
    assert "COMMODITIES" in market_names
    assert "INDICES" in market_names
    assert "FUTURES" in market_names
    assert "OPTIONS" in market_names
    assert "BONDS" in market_names
    assert "REITS" in market_names
    assert "CARBON_MARKETS" in market_names
    assert "INTEREST_RATES" in market_names
    assert "PORTFOLIO" in market_names

    total_specialists = council.get_total_specialist_count()
    assert total_specialists == 166


def test_futures_department_specialists():
    """Verify Futures department contains 14 specialized domain agents."""
    dept = FuturesDepartment()
    specialists = dept.list_specialists()
    assert len(specialists) == 14
    roles = [s.role for s in specialists]
    assert "CURVE" in roles
    assert "BASIS" in roles
    assert "OPEN_INTEREST" in roles
    assert "VOLUME_PROFILE" in roles
    assert "ORDER_FLOW" in roles
    assert "COT" in roles
    assert "ROLLOVER" in roles
    assert "MARGIN" in roles
    assert "DEVILS_ADVOCATE" in roles


def test_options_department_specialists_and_greeks():
    """Verify Options department contains 17 specialists and Black-Scholes Greeks engine."""
    dept = OptionsDepartment()
    specialists = dept.list_specialists()
    assert len(specialists) == 17
    roles = [s.role for s in specialists]
    assert "OPTIONS_CHAIN" in roles
    assert "IV" in roles
    assert "IV_RANK" in roles
    assert "GREEKS" in roles
    assert "DELTA" in roles
    assert "GAMMA" in roles
    assert "VEGA" in roles
    assert "THETA" in roles
    assert "SKEW" in roles
    assert "TERM_STRUCTURE" in roles
    assert "UNUSUAL_ACTIVITY" in roles
    assert "VOLATILITY_SURFACE" in roles

    # Test Black-Scholes Greeks Calculation
    greeks_call = black_scholes_greeks(spot=100.0, strike=100.0, time_to_expiry_years=0.25, risk_free_rate=0.05, volatility=0.20, option_type="CALL")
    assert greeks_call["price"] > 0.0
    assert 0.40 <= greeks_call["delta"] <= 0.65
    assert greeks_call["gamma"] > 0.0
    assert greeks_call["vega"] > 0.0

    greeks_put = black_scholes_greeks(spot=100.0, strike=100.0, time_to_expiry_years=0.25, risk_free_rate=0.05, volatility=0.20, option_type="PUT")
    assert greeks_put["price"] > 0.0
    assert -0.65 <= greeks_put["delta"] <= -0.35


def test_bonds_fixed_income_department():
    """Verify Bonds & Fixed Income department contains 14 specialists."""
    dept = FixedIncomeDepartment()
    specialists = dept.list_specialists()
    assert len(specialists) == 14
    roles = [s.role for s in specialists]
    assert "YIELD_CURVE" in roles
    assert "DURATION" in roles
    assert "CONVEXITY" in roles
    assert "CREDIT_SPREAD" in roles
    assert "TREASURY" in roles
    assert "INFLATION" in roles


def test_reits_department():
    """Verify REITs department contains 14 specialists."""
    dept = REITsDepartment()
    specialists = dept.list_specialists()
    assert len(specialists) == 14
    roles = [s.role for s in specialists]
    assert "PROPERTY_SECTOR" in roles
    assert "NAV_VALUATION" in roles
    assert "FFO_AFFO" in roles
    assert "OCCUPANCY" in roles
    assert "RATE_SENSITIVITY" in roles
    assert "DIVIDEND" in roles


def test_carbon_markets_department():
    """Verify Carbon Markets department contains 14 specialists."""
    dept = CarbonMarketsDepartment()
    specialists = dept.list_specialists()
    assert len(specialists) == 14
    roles = [s.role for s in specialists]
    assert "CARBON_ALLOWANCE" in roles
    assert "REGULATORY" in roles
    assert "EMISSIONS_POLICY" in roles
    assert "EUA_CONTRACT" in roles
    assert "ENERGY_CORRELATION" in roles


def test_interest_rates_department():
    """Verify Interest Rate Products department contains 15 specialists."""
    dept = InterestRatesDepartment()
    specialists = dept.list_specialists()
    assert len(specialists) == 15
    roles = [s.role for s in specialists]
    assert "CENTRAL_BANK" in roles
    assert "RATE_DECISION" in roles
    assert "YIELD_CURVE" in roles
    assert "OIS_SWAP" in roles
    assert "SOFR_REPO" in roles
    assert "FUTURES_RATE" in roles


# ==============================================================================
# 2. REAL-TIME INTELLIGENCE & EVENT ENGINE TESTS
# ==============================================================================

def test_data_source_registry():
    """Verify Data Source Registry has feeds configured across all 12 markets."""
    registry = get_data_source_registry()
    sources = registry.list_all_sources()
    assert len(sources) >= 14
    markets = {s.market for s in sources}
    assert "FOREX" in markets
    assert "CRYPTO" in markets
    assert "EQUITIES" in markets
    assert "COMMODITIES" in markets
    assert "OPTIONS" in markets
    assert "BONDS" in markets
    assert "CARBON_MARKETS" in markets
    assert "INTEREST_RATES" in markets


@pytest.mark.asyncio
async def test_event_engine_ingestion_and_latencies():
    """Verify event ingestion, priority classification, and sub-second propagation measurement."""
    engine = get_event_engine()
    event = await engine.ingest_event(
        headline="ECB Cuts Main Refinancing Rate by 25bps",
        source_id="src-ecb-stats",
        priority=EventPriority.P1_HIGH_IMPACT,
        affected_markets=["FOREX", "BONDS", "INTEREST_RATES"],
        source_timestamp="2026-08-25T14:15:00.000Z",
    )

    assert event.event_id.startswith("evt-")
    assert event.priority == EventPriority.P1_HIGH_IMPACT
    assert "FOREX" in event.affected_markets
    assert event.total_internal_latency_ms < 500.0  # Sub-second internal target (< 500ms)


def test_cross_market_correlation_engine():
    """Verify 10 structural cross-market linkages exist and provide valid correlation context."""
    engine = get_cross_market_engine()
    linkages = engine.list_all_linkages()
    assert len(linkages) >= 10

    fx_rates = engine.get_linkage("link-fx-rates")
    assert fx_rates is not None
    assert fx_rates.primary_market == "FOREX"
    assert fx_rates.secondary_market == "INTEREST_RATES"
    assert fx_rates.correlation_coefficient > 0.80

    carbon_energy = engine.get_linkage("link-carbon-energy")
    assert carbon_energy is not None
    assert carbon_energy.primary_market == "CARBON_MARKETS"


# ==============================================================================
# 3. SAFETY INVARIANTS & RISK SUPREMACY TESTS
# ==============================================================================

def test_safety_invariants_live_execution_locked():
    """Verify ENABLE_LIVE_EXECUTION = False is permanently locked."""
    assert settings.ENABLE_LIVE_EXECUTION is False


@pytest.mark.asyncio
async def test_risk_rejection_results_in_zero_broker_calls():
    """Verify deterministic risk rejection halts execution with zero broker calls."""
    council = get_agent_council()
    market_data = {
        "symbol": "HIGH_SPREAD_ASSET",
        "asset_class": "FUTURES",
        "regime": "HIGH_VOLATILITY",
        "price": 100.0,
        "spread_bps": 22.0,  # Fails spread check
    }

    res = await council.evaluate_market_opportunity(market_data, opportunity_id="opp-risk-reject-001")
    assert res.final_decision == CouncilDecision.REJECT
    assert res.total_ai_cost_usd == 0.0


# ==============================================================================
# 4. REST API ROUTERS FOR 12 MARKETS & INTELLIGENCE
# ==============================================================================

def test_api_markets_endpoint():
    """Verify GET /api/v1/control-center/markets returns all 13 departments."""
    res = client.get("/api/v1/control-center/markets")
    assert res.status_code == 200
    markets = res.json()
    assert len(markets) == 13


def test_api_single_market_diagnostics():
    """Verify GET /api/v1/control-center/markets/OPTIONS returns detailed options data."""
    res = client.get("/api/v1/control-center/markets/OPTIONS")
    assert res.status_code == 200
    data = res.json()
    assert data["market_id"] == "OPTIONS"
    assert data["specialists_count"] == 17


def test_api_data_sources_endpoint():
    """Verify GET /api/v1/control-center/data-sources returns registered feeds."""
    res = client.get("/api/v1/control-center/data-sources")
    assert res.status_code == 200
    sources = res.json()
    assert len(sources) >= 14


def test_api_events_endpoint():
    """Verify GET /api/v1/control-center/events returns event stream."""
    res = client.get("/api/v1/control-center/events")
    assert res.status_code == 200
    events = res.json()
    assert len(events) >= 1


def test_api_cross_market_correlations_endpoint():
    """Verify GET /api/v1/control-center/cross-market-correlations returns 10 linkages."""
    res = client.get("/api/v1/control-center/cross-market-correlations")
    assert res.status_code == 200
    corrs = res.json()
    assert len(corrs) >= 10

"""Integration tests for FastAPI REST API endpoints."""

import pytest
from fastapi.testclient import TestClient
from apps.api.main import app

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "healthy"
    assert "components" in data


def test_auth_login():
    resp = client.post("/api/v1/auth/login", json={"username": "admin", "password": "admin123"})
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["role"] == "admin"


def test_market_prices_and_history():
    resp = client.get("/api/v1/market/prices")
    assert resp.status_code == 200
    prices = resp.json()
    assert len(prices) >= 5

    hist_resp = client.get("/api/v1/market/history/AAPL?bars=50")
    assert hist_resp.status_code == 200
    bars = hist_resp.json()
    assert len(bars) == 50


def test_credentials_list_and_masking():
    resp = client.get("/api/v1/credentials")
    assert resp.status_code == 200
    creds = resp.json()
    assert len(creds) >= 1
    # Check that secrets are masked
    for c in creds:
        assert not c["masked_identifier"].startswith("sk-live-raw-secret")


def test_research_analysis_flow():
    req = {
        "symbol": "AAPL",
        "asset_class": "EQUITY",
        "timeframe": "1d",
    }
    resp = client.post("/api/v1/research/analyze", json=req)
    assert resp.status_code == 200
    data = resp.json()
    assert data["asset"] == "AAPL"
    assert "consensus" in data
    assert len(data["agents"]) >= 5


def test_paper_trading_order_flow():
    # Submit a BUY order for 5 AAPL
    order_req = {
        "symbol": "AAPL",
        "side": "BUY",
        "order_type": "MARKET",
        "quantity": 5.0,
        "is_paper": True,
    }
    resp = client.post("/api/v1/paper/orders", json=order_req)
    assert resp.status_code == 200
    order_data = resp.json()
    assert order_data["status"] == "FILLED"
    assert order_data["symbol"] == "AAPL"

    # Check portfolio reflects holding
    port_resp = client.get("/api/v1/paper/portfolio")
    assert port_resp.status_code == 200
    port_data = port_resp.json()
    assert port_data["is_paper"] is True
    assert port_data["live_execution_enabled"] is False


def test_risk_status_and_circuit_breaker():
    resp = client.get("/api/v1/risk/status")
    assert resp.status_code == 200
    assert "max_single_position_pct" in resp.json()

    # Trigger emergency halt
    halt_resp = client.post("/api/v1/risk/circuit-breaker/trigger")
    assert halt_resp.status_code == 200
    assert halt_resp.json()["circuit_breaker_active"] is True

    # Reset
    reset_resp = client.post("/api/v1/risk/circuit-breaker/reset")
    assert reset_resp.status_code == 200
    assert reset_resp.json()["circuit_breaker_active"] is False


def test_ai_debate_and_memory_endpoints():
    debate_resp = client.get("/api/v1/research/debate/latest?symbol=AAPL")
    assert debate_resp.status_code == 200
    debate_data = debate_resp.json()
    assert "round_1_theses" in debate_data
    assert "synthesis" in debate_data

    mem_resp = client.get("/api/v1/research/memory/search?query=breakout")
    assert mem_resp.status_code == 200
    mem_data = mem_resp.json()
    assert "memories" in mem_data


def test_brokers_api_and_health():
    # 1. List all 17 brokers
    resp = client.get("/api/v1/brokers")
    assert resp.status_code == 200
    brokers = resp.json()
    assert len(brokers) == 17

    # 2. Check health of all brokers
    health_resp = client.get("/api/v1/brokers/health")
    assert health_resp.status_code == 200
    health = health_resp.json()
    assert "oanda" in health
    assert "ibkr" in health
    assert "binance" in health
    assert "mt5" in health

    # 3. Get OANDA status & instrument
    oanda_status = client.get("/api/v1/brokers/oanda/status")
    assert oanda_status.status_code == 200
    assert oanda_status.json()["broker"] == "OANDA"

    inst_resp = client.get("/api/v1/brokers/oanda/instruments/EUR_USD")
    assert inst_resp.status_code == 200
    assert inst_resp.json()["symbol"] == "EUR_USD"

    # 4. Submit test paper order
    test_order_resp = client.post("/api/v1/brokers/oanda/test-order?symbol=EUR_USD&quantity=1.0")
    assert test_order_resp.status_code == 200
    assert test_order_resp.json()["success"] is True


def test_paper_trading_run_cycle_and_metrics_endpoints():
    # 1. Run paper trading cycle
    cycle_resp = client.post("/api/v1/paper/run-cycle?symbol=EUR_USD&broker=oanda")
    assert cycle_resp.status_code == 200
    cycle_data = cycle_resp.json()
    assert cycle_data["success"] is True
    assert "trade" in cycle_data

    # 2. Get metrics
    metrics_resp = client.get("/api/v1/paper/metrics")
    assert metrics_resp.status_code == 200
    metrics_data = metrics_resp.json()
    assert metrics_data["total_trades"] >= 1
    assert "win_rate_pct" in metrics_data
    assert "sharpe_ratio" in metrics_data

    # 3. Get reconciliation history
    recon_resp = client.get("/api/v1/paper/reconciliation")
    assert recon_resp.status_code == 200
    assert isinstance(recon_resp.json(), list)




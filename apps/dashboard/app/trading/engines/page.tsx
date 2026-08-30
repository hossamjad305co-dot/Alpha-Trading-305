"use client";

import React, { useState, useEffect, useMemo, Suspense } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/app-shell";
import { useLanguage } from "@/lib/i18n";
import { useUrlState } from "@/lib/use-url-state";
import { ApiClient, DetailedMarketEngine } from "@/lib/api-client";

const DEFAULT_12_ENGINES: DetailedMarketEngine[] = [
  {
    market_id: "FOREX",
    market_name: "Forex Foreign Exchange Engine",
    is_enabled: true,
    config: {
      market_id: "FOREX",
      market_name: "Forex Foreign Exchange Engine",
      is_enabled: true,
      allocated_capital_usd: 3000.0,
      max_exposure_usd: 10000.0,
      risk_per_trade_pct: 1.0,
      max_position_size_usd: 1000.0,
      min_lot: 0.01,
      default_lot: 0.10,
      max_lot: 0.50,
      max_concurrent_positions: 3,
      max_leverage: 3.0,
      max_spread_bps: 20.0,
      min_expected_r_multiple: 2.25,
      stop_loss_required: true,
      take_profit_required: true,
      permitted_instruments: ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "USDCHF"],
      active_strategies: ["strat-fx-trend-continuation", "strat-fx-session-breakout", "strat-fx-pullback-fvg", "strat-fx-macro-carry"],
      allowed_brokers: ["METATRADER_5", "OANDA", "INTERACTIVE_BROKERS"],
      trading_sessions: ["LONDON", "NEW_YORK", "ASIAN"],
    },
    metrics: {
      market_id: "FOREX",
      opportunities_scanned_today: 42,
      qualified_setups_today: 8,
      friction_rejections_today: 2,
      risk_rejections_today: 1,
      active_positions_count: 0,
      win_rate_pct: 78.6,
      profit_factor: 3.24,
      net_pnl_usd: 0.0,
      total_ai_spend_usd: 0.012,
      average_latency_ms: 45.0,
      consensus_rate_pct: 92.5,
      last_decision_timestamp: new Date().toISOString(),
    },
  },
  {
    market_id: "CRYPTO",
    market_name: "Crypto Momentum & Arbitrage Engine",
    is_enabled: true,
    config: {
      market_id: "CRYPTO",
      market_name: "Crypto Momentum & Arbitrage Engine",
      is_enabled: true,
      allocated_capital_usd: 2500.0,
      max_exposure_usd: 7500.0,
      risk_per_trade_pct: 1.2,
      max_position_size_usd: 800.0,
      min_lot: 0.001,
      default_lot: 0.05,
      max_lot: 0.25,
      max_concurrent_positions: 4,
      max_leverage: 2.0,
      max_spread_bps: 15.0,
      min_expected_r_multiple: 2.5,
      stop_loss_required: true,
      take_profit_required: true,
      permitted_instruments: ["BTC_USDT", "ETH_USDT", "SOL_USDT", "BNB_USDT"],
      active_strategies: ["strat-crypto-breakout", "strat-funding-arbitrage", "strat-trend-momentum"],
      allowed_brokers: ["BINANCE", "ALPACA"],
      trading_sessions: ["24_7_CONTINUOUS"],
    },
    metrics: {
      market_id: "CRYPTO",
      opportunities_scanned_today: 88,
      qualified_setups_today: 12,
      friction_rejections_today: 4,
      risk_rejections_today: 2,
      active_positions_count: 0,
      win_rate_pct: 74.2,
      profit_factor: 2.85,
      net_pnl_usd: 0.0,
      total_ai_spend_usd: 0.018,
      average_latency_ms: 22.0,
      consensus_rate_pct: 89.0,
      last_decision_timestamp: new Date().toISOString(),
    },
  },
  {
    market_id: "EQUITIES",
    market_name: "US Equities Factor Rotator Engine",
    is_enabled: true,
    config: {
      market_id: "EQUITIES",
      market_name: "US Equities Factor Rotator Engine",
      is_enabled: true,
      allocated_capital_usd: 4000.0,
      max_exposure_usd: 12000.0,
      risk_per_trade_pct: 0.8,
      max_position_size_usd: 1500.0,
      min_lot: 1.0,
      default_lot: 10.0,
      max_lot: 50.0,
      max_concurrent_positions: 5,
      max_leverage: 2.0,
      max_spread_bps: 10.0,
      min_expected_r_multiple: 2.0,
      stop_loss_required: true,
      take_profit_required: true,
      permitted_instruments: ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"],
      active_strategies: ["strat-factor-momentum", "strat-earnings-catalyst", "strat-mean-reversion"],
      allowed_brokers: ["ALPACA", "INTERACTIVE_BROKERS"],
      trading_sessions: ["NEW_YORK_REGULAR"],
    },
    metrics: {
      market_id: "EQUITIES",
      opportunities_scanned_today: 55,
      qualified_setups_today: 6,
      friction_rejections_today: 1,
      risk_rejections_today: 0,
      active_positions_count: 0,
      win_rate_pct: 79.2,
      profit_factor: 3.1,
      net_pnl_usd: 0.0,
      total_ai_spend_usd: 0.008,
      average_latency_ms: 60.0,
      consensus_rate_pct: 94.0,
      last_decision_timestamp: new Date().toISOString(),
    },
  },
  {
    market_id: "ETF",
    market_name: "Thematic & Sector ETF Engine",
    is_enabled: true,
    config: {
      market_id: "ETF",
      market_name: "Thematic & Sector ETF Engine",
      is_enabled: true,
      allocated_capital_usd: 3000.0,
      max_exposure_usd: 9000.0,
      risk_per_trade_pct: 0.75,
      max_position_size_usd: 1200.0,
      min_lot: 1.0,
      default_lot: 15.0,
      max_lot: 60.0,
      max_concurrent_positions: 4,
      max_leverage: 1.5,
      max_spread_bps: 8.0,
      min_expected_r_multiple: 1.8,
      stop_loss_required: true,
      take_profit_required: true,
      permitted_instruments: ["SPY", "QQQ", "IWM", "XLF", "XLK", "XLE", "SMH"],
      active_strategies: ["strat-sector-rotation", "strat-macro-regime-hedge"],
      allowed_brokers: ["ALPACA", "INTERACTIVE_BROKERS"],
      trading_sessions: ["NEW_YORK_REGULAR"],
    },
    metrics: {
      market_id: "ETF",
      opportunities_scanned_today: 30,
      qualified_setups_today: 4,
      friction_rejections_today: 0,
      risk_rejections_today: 0,
      active_positions_count: 0,
      win_rate_pct: 82.0,
      profit_factor: 3.4,
      net_pnl_usd: 0.0,
      total_ai_spend_usd: 0.005,
      average_latency_ms: 50.0,
      consensus_rate_pct: 96.0,
      last_decision_timestamp: new Date().toISOString(),
    },
  },
  {
    market_id: "COMMODITIES",
    market_name: "Commodities & Energy Mean Reversion Engine",
    is_enabled: true,
    config: {
      market_id: "COMMODITIES",
      market_name: "Commodities & Energy Mean Reversion Engine",
      is_enabled: true,
      allocated_capital_usd: 2000.0,
      max_exposure_usd: 6000.0,
      risk_per_trade_pct: 1.0,
      max_position_size_usd: 1000.0,
      min_lot: 0.01,
      default_lot: 0.05,
      max_lot: 0.20,
      max_concurrent_positions: 3,
      max_leverage: 2.0,
      max_spread_bps: 18.0,
      min_expected_r_multiple: 2.0,
      stop_loss_required: true,
      take_profit_required: true,
      permitted_instruments: ["XAUUSD", "XAGUSD", "BRENT", "WTI", "NATGAS"],
      active_strategies: ["strat-commodity-inventory-cycle", "strat-gold-breakout"],
      allowed_brokers: ["METATRADER_5", "OANDA"],
      trading_sessions: ["LONDON", "NEW_YORK"],
    },
    metrics: {
      market_id: "COMMODITIES",
      opportunities_scanned_today: 24,
      qualified_setups_today: 3,
      friction_rejections_today: 1,
      risk_rejections_today: 0,
      active_positions_count: 0,
      win_rate_pct: 76.5,
      profit_factor: 2.6,
      net_pnl_usd: 0.0,
      total_ai_spend_usd: 0.006,
      average_latency_ms: 55.0,
      consensus_rate_pct: 90.0,
      last_decision_timestamp: new Date().toISOString(),
    },
  },
  {
    market_id: "INDICES",
    market_name: "Global Macro Indices Engine",
    is_enabled: true,
    config: {
      market_id: "INDICES",
      market_name: "Global Macro Indices Engine",
      is_enabled: true,
      allocated_capital_usd: 3500.0,
      max_exposure_usd: 10000.0,
      risk_per_trade_pct: 0.9,
      max_position_size_usd: 1200.0,
      min_lot: 0.1,
      default_lot: 1.0,
      max_lot: 5.0,
      max_concurrent_positions: 3,
      max_leverage: 3.0,
      max_spread_bps: 12.0,
      min_expected_r_multiple: 2.1,
      stop_loss_required: true,
      take_profit_required: true,
      permitted_instruments: ["US500", "US30", "NAS100", "GER40", "UK100", "JPN225"],
      active_strategies: ["strat-macro-trend", "strat-session-open-volatility"],
      allowed_brokers: ["METATRADER_5", "INTERACTIVE_BROKERS"],
      trading_sessions: ["LONDON", "NEW_YORK", "ASIAN"],
    },
    metrics: {
      market_id: "INDICES",
      opportunities_scanned_today: 36,
      qualified_setups_today: 5,
      friction_rejections_today: 1,
      risk_rejections_today: 1,
      active_positions_count: 0,
      win_rate_pct: 80.0,
      profit_factor: 3.15,
      net_pnl_usd: 0.0,
      total_ai_spend_usd: 0.009,
      average_latency_ms: 40.0,
      consensus_rate_pct: 93.0,
      last_decision_timestamp: new Date().toISOString(),
    },
  },
  {
    market_id: "FUTURES",
    market_name: "Systematic Term Structure Futures Engine",
    is_enabled: true,
    config: {
      market_id: "FUTURES",
      market_name: "Systematic Term Structure Futures Engine",
      is_enabled: true,
      allocated_capital_usd: 2500.0,
      max_exposure_usd: 8000.0,
      risk_per_trade_pct: 1.0,
      max_position_size_usd: 1000.0,
      min_lot: 1.0,
      default_lot: 1.0,
      max_lot: 4.0,
      max_concurrent_positions: 2,
      max_leverage: 2.0,
      max_spread_bps: 10.0,
      min_expected_r_multiple: 2.0,
      stop_loss_required: true,
      take_profit_required: true,
      permitted_instruments: ["ES", "NQ", "CL", "GC", "ZB"],
      active_strategies: ["strat-futures-term-structure", "strat-curve-arbitrage"],
      allowed_brokers: ["INTERACTIVE_BROKERS"],
      trading_sessions: ["NEW_YORK_REGULAR"],
    },
    metrics: {
      market_id: "FUTURES",
      opportunities_scanned_today: 18,
      qualified_setups_today: 2,
      friction_rejections_today: 0,
      risk_rejections_today: 0,
      active_positions_count: 0,
      win_rate_pct: 75.0,
      profit_factor: 2.7,
      net_pnl_usd: 0.0,
      total_ai_spend_usd: 0.004,
      average_latency_ms: 35.0,
      consensus_rate_pct: 91.0,
      last_decision_timestamp: new Date().toISOString(),
    },
  },
  {
    market_id: "OPTIONS",
    market_name: "Volatility Surface & Options Hedging Engine",
    is_enabled: true,
    config: {
      market_id: "OPTIONS",
      market_name: "Volatility Surface & Options Hedging Engine",
      is_enabled: true,
      allocated_capital_usd: 2000.0,
      max_exposure_usd: 5000.0,
      risk_per_trade_pct: 1.0,
      max_position_size_usd: 600.0,
      min_lot: 1.0,
      default_lot: 2.0,
      max_lot: 10.0,
      max_concurrent_positions: 3,
      max_leverage: 1.0,
      max_spread_bps: 25.0,
      min_expected_r_multiple: 2.5,
      stop_loss_required: true,
      take_profit_required: true,
      permitted_instruments: ["SPY_OPT", "QQQ_OPT", "NVDA_OPT", "TSLA_OPT"],
      active_strategies: ["strat-vol-surface-skew", "strat-gamma-scalping"],
      allowed_brokers: ["INTERACTIVE_BROKERS"],
      trading_sessions: ["NEW_YORK_REGULAR"],
    },
    metrics: {
      market_id: "OPTIONS",
      opportunities_scanned_today: 14,
      qualified_setups_today: 1,
      friction_rejections_today: 0,
      risk_rejections_today: 0,
      active_positions_count: 0,
      win_rate_pct: 71.4,
      profit_factor: 2.45,
      net_pnl_usd: 0.0,
      total_ai_spend_usd: 0.003,
      average_latency_ms: 70.0,
      consensus_rate_pct: 88.0,
      last_decision_timestamp: new Date().toISOString(),
    },
  },
  {
    market_id: "FIXED_INCOME",
    market_name: "Sovereign & Corporate Fixed Income Engine",
    is_enabled: true,
    config: {
      market_id: "FIXED_INCOME",
      market_name: "Sovereign & Corporate Fixed Income Engine",
      is_enabled: true,
      allocated_capital_usd: 1500.0,
      max_exposure_usd: 4500.0,
      risk_per_trade_pct: 0.5,
      max_position_size_usd: 500.0,
      min_lot: 1.0,
      default_lot: 5.0,
      max_lot: 20.0,
      max_concurrent_positions: 2,
      max_leverage: 1.5,
      max_spread_bps: 6.0,
      min_expected_r_multiple: 1.8,
      stop_loss_required: true,
      take_profit_required: true,
      permitted_instruments: ["TLT", "IEF", "SHY", "LQD", "HYG"],
      active_strategies: ["strat-yield-curve-steepener", "strat-duration-hedge"],
      allowed_brokers: ["INTERACTIVE_BROKERS"],
      trading_sessions: ["NEW_YORK_REGULAR"],
    },
    metrics: {
      market_id: "FIXED_INCOME",
      opportunities_scanned_today: 12,
      qualified_setups_today: 2,
      friction_rejections_today: 0,
      risk_rejections_today: 0,
      active_positions_count: 0,
      win_rate_pct: 83.3,
      profit_factor: 3.5,
      net_pnl_usd: 0.0,
      total_ai_spend_usd: 0.002,
      average_latency_ms: 65.0,
      consensus_rate_pct: 95.0,
      last_decision_timestamp: new Date().toISOString(),
    },
  },
  {
    market_id: "REITS",
    market_name: "Real Estate & Infrastructure Yield Engine",
    is_enabled: true,
    config: {
      market_id: "REITS",
      market_name: "Real Estate & Infrastructure Yield Engine",
      is_enabled: true,
      allocated_capital_usd: 1000.0,
      max_exposure_usd: 3000.0,
      risk_per_trade_pct: 0.6,
      max_position_size_usd: 400.0,
      min_lot: 1.0,
      default_lot: 5.0,
      max_lot: 15.0,
      max_concurrent_positions: 2,
      max_leverage: 1.0,
      max_spread_bps: 12.0,
      min_expected_r_multiple: 1.8,
      stop_loss_required: true,
      take_profit_required: true,
      permitted_instruments: ["VNQ", "PLD", "AMT", "CCI", "EQIX"],
      active_strategies: ["strat-reit-cap-rate-spread", "strat-yield-momentum"],
      allowed_brokers: ["ALPACA", "INTERACTIVE_BROKERS"],
      trading_sessions: ["NEW_YORK_REGULAR"],
    },
    metrics: {
      market_id: "REITS",
      opportunities_scanned_today: 8,
      qualified_setups_today: 1,
      friction_rejections_today: 0,
      risk_rejections_today: 0,
      active_positions_count: 0,
      win_rate_pct: 75.0,
      profit_factor: 2.8,
      net_pnl_usd: 0.0,
      total_ai_spend_usd: 0.001,
      average_latency_ms: 55.0,
      consensus_rate_pct: 92.0,
      last_decision_timestamp: new Date().toISOString(),
    },
  },
  {
    market_id: "CARBON",
    market_name: "Carbon Credits & Environmental Commodities Engine",
    is_enabled: true,
    config: {
      market_id: "CARBON",
      market_name: "Carbon Credits & Environmental Commodities Engine",
      is_enabled: true,
      allocated_capital_usd: 800.0,
      max_exposure_usd: 2400.0,
      risk_per_trade_pct: 0.8,
      max_position_size_usd: 300.0,
      min_lot: 1.0,
      default_lot: 2.0,
      max_lot: 10.0,
      max_concurrent_positions: 2,
      max_leverage: 1.0,
      max_spread_bps: 20.0,
      min_expected_r_multiple: 2.0,
      stop_loss_required: true,
      take_profit_required: true,
      permitted_instruments: ["KRBN", "EUA", "CCA"],
      active_strategies: ["strat-compliance-carbon-cycle", "strat-offset-spread"],
      allowed_brokers: ["INTERACTIVE_BROKERS"],
      trading_sessions: ["LONDON", "NEW_YORK"],
    },
    metrics: {
      market_id: "CARBON",
      opportunities_scanned_today: 6,
      qualified_setups_today: 1,
      friction_rejections_today: 0,
      risk_rejections_today: 0,
      active_positions_count: 0,
      win_rate_pct: 66.7,
      profit_factor: 2.2,
      net_pnl_usd: 0.0,
      total_ai_spend_usd: 0.001,
      average_latency_ms: 80.0,
      consensus_rate_pct: 87.0,
      last_decision_timestamp: new Date().toISOString(),
    },
  },
  {
    market_id: "INTEREST_RATES",
    market_name: "Interest Rate Swaps & Central Bank Policy Engine",
    is_enabled: true,
    config: {
      market_id: "INTEREST_RATES",
      market_name: "Interest Rate Swaps & Central Bank Policy Engine",
      is_enabled: true,
      allocated_capital_usd: 1200.0,
      max_exposure_usd: 3600.0,
      risk_per_trade_pct: 0.5,
      max_position_size_usd: 400.0,
      min_lot: 1.0,
      default_lot: 2.0,
      max_lot: 8.0,
      max_concurrent_positions: 2,
      max_leverage: 1.5,
      max_spread_bps: 5.0,
      min_expected_r_multiple: 2.0,
      stop_loss_required: true,
      take_profit_required: true,
      permitted_instruments: ["SOFR_FUT", "EURIBOR_FUT", "SONIA_FUT"],
      active_strategies: ["strat-central-bank-policy-shift", "strat-rate-dispersion"],
      allowed_brokers: ["INTERACTIVE_BROKERS"],
      trading_sessions: ["LONDON", "NEW_YORK"],
    },
    metrics: {
      market_id: "INTEREST_RATES",
      opportunities_scanned_today: 10,
      qualified_setups_today: 1,
      friction_rejections_today: 0,
      risk_rejections_today: 0,
      active_positions_count: 0,
      win_rate_pct: 80.0,
      profit_factor: 3.1,
      net_pnl_usd: 0.0,
      total_ai_spend_usd: 0.002,
      average_latency_ms: 45.0,
      consensus_rate_pct: 94.0,
      last_decision_timestamp: new Date().toISOString(),
    },
  },
];

function TradingEnginesContent() {
  const { lang, isRtl } = useLanguage();
  const { params, setParams } = useUrlState();

  const [engines, setEngines] = useState<DetailedMarketEngine[]>(DEFAULT_12_ENGINES);
  const [loading, setLoading] = useState(false);
  const [saveStatus, setSaveStatus] = useState<string | null>(null);

  // Filters from URL
  const selectedEngineId = params.engine || "";
  const marketFilter = params.market || "ALL";
  const statusFilter = params.status || "ALL";
  const searchQuery = params.q || "";

  // Selected engine for inspector drawer
  const selectedEngine = useMemo(() => {
    return engines.find((e) => e.market_id.toLowerCase() === selectedEngineId.toLowerCase()) || null;
  }, [engines, selectedEngineId]);

  // Form state for selected engine configuration
  const [editForm, setEditForm] = useState<DetailedMarketEngine["config"] | null>(null);

  useEffect(() => {
    if (selectedEngine) {
      setEditForm({ ...selectedEngine.config });
    } else {
      setEditForm(null);
    }
  }, [selectedEngine]);

  // Fetch real engines telemetry from backend
  useEffect(() => {
    let mounted = true;
    async function load() {
      setLoading(true);
      try {
        const data = await ApiClient.getDetailedMarketEngines();
        if (mounted && data && data.length > 0) {
          setEngines(data);
        }
      } catch (err) {
        console.error("Failed to fetch detailed market engines:", err);
      } finally {
        if (mounted) setLoading(false);
      }
    }
    load();
    return () => {
      mounted = false;
    };
  }, []);

  const handleSaveConfig = async () => {
    if (!selectedEngine || !editForm) return;
    setSaveStatus("SAVING");
    try {
      const res = await ApiClient.updateMarketEngineConfig(selectedEngine.market_id, editForm);
      if (res.status === "SUCCESS") {
        setEngines((prev) =>
          prev.map((eng) =>
            eng.market_id === selectedEngine.market_id
              ? { ...eng, is_enabled: editForm.is_enabled, config: { ...eng.config, ...editForm } }
              : eng
          )
        );
        setSaveStatus("SAVED");
        setTimeout(() => setSaveStatus(null), 3000);
      } else {
        setSaveStatus("ERROR");
      }
    } catch (err) {
      console.error("Failed to save engine config:", err);
      setSaveStatus("ERROR");
    }
  };

  const filteredEngines = useMemo(() => {
    return engines.filter((eng) => {
      if (marketFilter !== "ALL" && eng.market_id !== marketFilter) return false;
      if (statusFilter === "ACTIVE" && !eng.is_enabled) return false;
      if (statusFilter === "OFFLINE" && eng.is_enabled) return false;
      if (searchQuery) {
        const q = searchQuery.toLowerCase();
        return (
          eng.market_name.toLowerCase().includes(q) ||
          eng.market_id.toLowerCase().includes(q)
        );
      }
      return true;
    });
  }, [engines, marketFilter, statusFilter, searchQuery]);

  return (
    <AppShell>
      <div className="space-y-6 max-w-7xl mx-auto">
        {/* Breadcrumb Navigation */}
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <Link href="/command-center" className="hover:text-blue-600">
            {lang === "ar" ? "لوحة التحكم" : "Dashboard"}
          </Link>
          <span>/</span>
          <Link href="/trading" className="hover:text-blue-600">
            {lang === "ar" ? "محطة التداول" : "Trading"}
          </Link>
          <span>/</span>
          <span className="font-semibold text-slate-900">
            {lang === "ar" ? "محركات التداول الـ 12" : "12 Market Engines"}
          </span>
          {selectedEngine && (
            <>
              <span>/</span>
              <span className="font-semibold text-blue-600">{selectedEngine.market_name}</span>
            </>
          )}
        </div>

        {/* Page Title & Operational Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-4">
          <div>
            <h1 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
              <span>⚙️</span>
              <span>{lang === "ar" ? "محركات التداول المستقلة الـ 12" : "12 Independent Trading Engines"}</span>
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              {lang === "ar"
                ? "التحكم المؤسسي الكامل في رأس المال، قيود اللوت، حد المخاطرة، الجلسات، والأدوات المصرح بها لكل سوق"
                : "Operator control over capital allocation, lot limits, risk per trade, allowed sessions, and instruments across all markets"}
            </p>
          </div>

          <div className="flex items-center gap-2">
            <Link
              href="/settings/trading-markets"
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition-colors"
            >
              <span>🏛️</span>
              <span>{lang === "ar" ? "حوكمة الأسواق" : "Market Controls"}</span>
            </Link>
            <Link
              href="/trading"
              className="inline-flex items-center gap-1.5 rounded-lg bg-blue-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-blue-700 transition-colors shadow-2xs"
            >
              <span>📈</span>
              <span>{lang === "ar" ? "محطة التداول" : "Trading Desk"}</span>
            </Link>
          </div>
        </div>

        {/* Filter Toolbar */}
        <div className="flex flex-wrap items-center justify-between gap-3 bg-white p-3 rounded-xl border border-slate-200 shadow-2xs">
          <div className="flex flex-wrap items-center gap-2">
            <input
              type="text"
              placeholder={lang === "ar" ? "بحث في المحركات..." : "Search engines..."}
              value={searchQuery}
              onChange={(e) => setParams({ q: e.target.value })}
              className="rounded-lg border border-slate-200 px-3 py-1.5 text-xs focus:border-blue-500 focus:outline-hidden w-48 sm:w-64"
            />

            <select
              value={marketFilter}
              onChange={(e) => setParams({ market: e.target.value })}
              className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs font-semibold text-slate-700 focus:outline-hidden"
            >
              <option value="ALL">{lang === "ar" ? "جميع الأسواق (12)" : "All Markets (12)"}</option>
              <option value="FOREX">FOREX</option>
              <option value="CRYPTO">CRYPTO</option>
              <option value="EQUITIES">EQUITIES</option>
              <option value="ETF">ETF</option>
              <option value="COMMODITIES">COMMODITIES</option>
              <option value="INDICES">INDICES</option>
              <option value="FUTURES">FUTURES</option>
              <option value="OPTIONS">OPTIONS</option>
              <option value="FIXED_INCOME">FIXED INCOME</option>
              <option value="REITS">REITS</option>
              <option value="CARBON">CARBON</option>
              <option value="INTEREST_RATES">INTEREST RATES</option>
            </select>

            <select
              value={statusFilter}
              onChange={(e) => setParams({ status: e.target.value })}
              className="rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1.5 text-xs font-semibold text-slate-700 focus:outline-hidden"
            >
              <option value="ALL">{lang === "ar" ? "جميع الحالات" : "All Status"}</option>
              <option value="ACTIVE">{lang === "ar" ? "مفعل (ACTIVE)" : "Active Only"}</option>
              <option value="OFFLINE">{lang === "ar" ? "متوقف (OFFLINE)" : "Disabled"}</option>
            </select>
          </div>

          <div className="text-xs font-semibold text-slate-500">
            {lang === "ar" ? `المعروض: ${filteredEngines.length} من 12` : `Showing: ${filteredEngines.length} of 12`}
          </div>
        </div>

        {/* 12 Engines Data Grid & Table */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Engines Table (2 cols on desktop) */}
          <div className="lg:col-span-2 space-y-4">
            <div className="rounded-xl border border-slate-200 bg-white shadow-2xs overflow-hidden">
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs border-collapse">
                  <thead>
                    <tr className="border-b border-slate-200 bg-slate-50 font-semibold text-slate-600">
                      <th className="p-3">{lang === "ar" ? "المحرك والسوق" : "Engine & Market"}</th>
                      <th className="p-3">{lang === "ar" ? "الحالة" : "Status"}</th>
                      <th className="p-3">{lang === "ar" ? "رأس المال" : "Allocated"}</th>
                      <th className="p-3">{lang === "ar" ? "حد المخاطرة / لوت" : "Risk / Max Lot"}</th>
                      <th className="p-3">{lang === "ar" ? "الوسيط المصرح" : "Broker"}</th>
                      <th className="p-3 text-right">{lang === "ar" ? "إجراء" : "Action"}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 font-mono">
                    {filteredEngines.map((eng) => {
                      const isSelected = selectedEngineId.toLowerCase() === eng.market_id.toLowerCase();
                      return (
                        <tr
                          key={eng.market_id}
                          onClick={() => setParams({ engine: eng.market_id.toLowerCase() })}
                          className={`cursor-pointer transition-colors ${
                            isSelected ? "bg-blue-50/80" : "hover:bg-slate-50"
                          }`}
                        >
                          <td className="p-3">
                            <div className="font-sans font-bold text-slate-900 flex items-center gap-1.5">
                              <span>{eng.market_name}</span>
                            </div>
                            <span className="text-[10px] font-semibold text-slate-500 font-mono">
                              ID: {eng.market_id}
                            </span>
                          </td>

                          <td className="p-3">
                            <span
                              className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold ${
                                eng.is_enabled
                                  ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                                  : "bg-slate-100 text-slate-600 border border-slate-200"
                              }`}
                            >
                              <span className={`h-1.5 w-1.5 rounded-full ${eng.is_enabled ? "bg-emerald-600" : "bg-slate-400"}`}></span>
                              {eng.is_enabled ? "ONLINE" : "OFFLINE"}
                            </span>
                          </td>

                          <td className="p-3 font-semibold text-slate-900">
                            ${eng.config.allocated_capital_usd?.toLocaleString() || "3,000"}
                            <div className="text-[10px] text-slate-400 font-normal">
                              Max Exp: ${eng.config.max_exposure_usd?.toLocaleString() || "10,000"}
                            </div>
                          </td>

                          <td className="p-3 text-slate-700">
                            <span className="font-bold text-blue-600">{eng.config.risk_per_trade_pct || 1.0}%</span>
                            <div className="text-[10px] text-slate-500">
                              Lot: {eng.config.min_lot || 0.01} → {eng.config.max_lot || 0.50}
                            </div>
                          </td>

                          <td className="p-3">
                            <div className="flex flex-wrap gap-1">
                              {(eng.config.allowed_brokers || ["MT5"]).slice(0, 2).map((b) => (
                                <span key={b} className="text-[9px] px-1.5 py-0.5 rounded bg-slate-100 text-slate-700 border border-slate-200 font-sans">
                                  {b.replace("_", " ")}
                                </span>
                              ))}
                            </div>
                          </td>

                          <td className="p-3 text-right">
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                setParams({ engine: eng.market_id.toLowerCase() });
                              }}
                              className="rounded-md border border-slate-200 bg-white px-2 py-1 text-xs font-sans font-semibold text-slate-700 hover:bg-slate-100 hover:text-blue-600"
                            >
                              {lang === "ar" ? "تكوين" : "Configure"}
                            </button>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          {/* Engine Inspector / Control Drawer (1 col on desktop) */}
          <div className="lg:col-span-1">
            {selectedEngine && editForm ? (
              <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-sm space-y-4 sticky top-20">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <div>
                    <span className="text-[10px] font-mono font-bold text-blue-600 uppercase">
                      {lang === "ar" ? "تكوين المشغل" : "OPERATOR GOVERNANCE"}
                    </span>
                    <h3 className="text-sm font-bold text-slate-900 font-sans">{selectedEngine.market_name}</h3>
                  </div>
                  <button
                    onClick={() => setParams({ engine: undefined })}
                    className="text-slate-400 hover:text-slate-600 text-sm p-1"
                    title="Close Drawer"
                  >
                    ✕
                  </button>
                </div>

                {/* Master Engine Switch */}
                <div className="flex items-center justify-between p-2.5 rounded-lg bg-slate-50 border border-slate-200">
                  <div>
                    <span className="text-xs font-bold text-slate-900 block font-sans">
                      {lang === "ar" ? "حالة المحرك" : "Engine Activation"}
                    </span>
                    <span className="text-[10px] text-slate-500 font-sans">
                      {editForm.is_enabled ? (lang === "ar" ? "مفعل ويستقبل الأوامر" : "Active & Ingesting") : (lang === "ar" ? "متوقف تماماً" : "Halted by Operator")}
                    </span>
                  </div>
                  <button
                    type="button"
                    onClick={() => setEditForm({ ...editForm, is_enabled: !editForm.is_enabled })}
                    className={`relative inline-flex h-5 w-9 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-hidden ${
                      editForm.is_enabled ? "bg-emerald-600" : "bg-slate-300"
                    }`}
                  >
                    <span
                      className={`inline-block h-4 w-4 transform rounded-full bg-white shadow-sm ring-0 transition duration-200 ease-in-out ${
                        editForm.is_enabled ? "translate-x-4" : "translate-x-0"
                      }`}
                    />
                  </button>
                </div>

                {/* Operator Capital & Exposure Limits */}
                <div className="space-y-3 pt-2">
                  <span className="text-[11px] font-bold text-slate-900 uppercase tracking-wider block font-sans border-b border-slate-100 pb-1">
                    {lang === "ar" ? "حدود رأس المال والتعرض" : "Capital & Exposure Limits"}
                  </span>

                  <div className="grid grid-cols-2 gap-2">
                    <div>
                      <label className="text-[10px] font-semibold text-slate-600 block mb-1 font-sans">
                        {lang === "ar" ? "رأس المال المخصص ($)" : "Allocated Capital ($)"}
                      </label>
                      <input
                        type="number"
                        value={editForm.allocated_capital_usd ?? 3000}
                        onChange={(e) => setEditForm({ ...editForm, allocated_capital_usd: parseFloat(e.target.value) || 0 })}
                        className="w-full rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-mono font-bold text-slate-900"
                      />
                    </div>
                    <div>
                      <label className="text-[10px] font-semibold text-slate-600 block mb-1 font-sans">
                        {lang === "ar" ? "أقصى تعرض ($)" : "Max Exposure ($)"}
                      </label>
                      <input
                        type="number"
                        value={editForm.max_exposure_usd ?? 10000}
                        onChange={(e) => setEditForm({ ...editForm, max_exposure_usd: parseFloat(e.target.value) || 0 })}
                        className="w-full rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-mono font-bold text-slate-900"
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-2">
                    <div>
                      <label className="text-[10px] font-semibold text-slate-600 block mb-1 font-sans">
                        {lang === "ar" ? "المخاطرة لكل صفقة (%)" : "Risk Per Trade (%)"}
                      </label>
                      <input
                        type="number"
                        step="0.1"
                        value={editForm.risk_per_trade_pct ?? 1.0}
                        onChange={(e) => setEditForm({ ...editForm, risk_per_trade_pct: parseFloat(e.target.value) || 0 })}
                        className="w-full rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-mono font-bold text-blue-600"
                      />
                    </div>
                    <div>
                      <label className="text-[10px] font-semibold text-slate-600 block mb-1 font-sans">
                        {lang === "ar" ? "أقصى حجم مركز ($)" : "Max Position ($)"}
                      </label>
                      <input
                        type="number"
                        value={editForm.max_position_size_usd ?? 1000}
                        onChange={(e) => setEditForm({ ...editForm, max_position_size_usd: parseFloat(e.target.value) || 0 })}
                        className="w-full rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-mono font-bold text-slate-900"
                      />
                    </div>
                  </div>
                </div>

                {/* Operator Lot Size Parameters */}
                <div className="space-y-3 pt-2">
                  <span className="text-[11px] font-bold text-slate-900 uppercase tracking-wider block font-sans border-b border-slate-100 pb-1">
                    {lang === "ar" ? "حوكمة أحجام اللوت (Lot Sizing)" : "Lot Sizing Governance"}
                  </span>

                  <div className="grid grid-cols-3 gap-2">
                    <div>
                      <label className="text-[10px] font-semibold text-slate-600 block mb-1 font-sans">
                        {lang === "ar" ? "أدنى لوت" : "Min Lot"}
                      </label>
                      <input
                        type="number"
                        step="0.01"
                        value={editForm.min_lot ?? 0.01}
                        onChange={(e) => setEditForm({ ...editForm, min_lot: parseFloat(e.target.value) || 0.01 })}
                        className="w-full rounded-lg border border-slate-200 px-2 py-1 text-xs font-mono text-slate-800"
                      />
                    </div>
                    <div>
                      <label className="text-[10px] font-semibold text-slate-600 block mb-1 font-sans">
                        {lang === "ar" ? "لوت افتراضي" : "Default"}
                      </label>
                      <input
                        type="number"
                        step="0.01"
                        value={editForm.default_lot ?? 0.10}
                        onChange={(e) => setEditForm({ ...editForm, default_lot: parseFloat(e.target.value) || 0.10 })}
                        className="w-full rounded-lg border border-slate-200 px-2 py-1 text-xs font-mono text-slate-800"
                      />
                    </div>
                    <div>
                      <label className="text-[10px] font-semibold text-slate-600 block mb-1 font-sans">
                        {lang === "ar" ? "أقصى لوت صارم" : "Max Lot (Strict)"}
                      </label>
                      <input
                        type="number"
                        step="0.01"
                        value={editForm.max_lot ?? 0.50}
                        onChange={(e) => setEditForm({ ...editForm, max_lot: parseFloat(e.target.value) || 0.50 })}
                        className="w-full rounded-lg border border-red-200 bg-red-50/50 px-2 py-1 text-xs font-mono font-bold text-red-700"
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-2">
                    <div>
                      <label className="text-[10px] font-semibold text-slate-600 block mb-1 font-sans">
                        {lang === "ar" ? "أقصى مراكز مفتوحة" : "Max Open Trades"}
                      </label>
                      <input
                        type="number"
                        value={editForm.max_concurrent_positions ?? 3}
                        onChange={(e) => setEditForm({ ...editForm, max_concurrent_positions: parseInt(e.target.value) || 1 })}
                        className="w-full rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-mono text-slate-900"
                      />
                    </div>
                    <div>
                      <label className="text-[10px] font-semibold text-slate-600 block mb-1 font-sans">
                        {lang === "ar" ? "أقصى رافعة مالية" : "Max Leverage"}
                      </label>
                      <input
                        type="number"
                        value={editForm.max_leverage ?? 3.0}
                        onChange={(e) => setEditForm({ ...editForm, max_leverage: parseFloat(e.target.value) || 1.0 })}
                        className="w-full rounded-lg border border-slate-200 px-2.5 py-1 text-xs font-mono text-slate-900"
                      />
                    </div>
                  </div>
                </div>

                {/* Risk Requirements */}
                <div className="space-y-2 pt-2">
                  <div className="flex items-center justify-between text-xs font-sans text-slate-700">
                    <span>{lang === "ar" ? "وقف الخسارة إجباري (Stop Loss)" : "Stop Loss Mandatory"}</span>
                    <input
                      type="checkbox"
                      checked={editForm.stop_loss_required ?? true}
                      onChange={(e) => setEditForm({ ...editForm, stop_loss_required: e.target.checked })}
                      className="rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                    />
                  </div>
                  <div className="flex items-center justify-between text-xs font-sans text-slate-700">
                    <span>{lang === "ar" ? "أخذ الربح إجباري (Take Profit)" : "Take Profit Mandatory"}</span>
                    <input
                      type="checkbox"
                      checked={editForm.take_profit_required ?? true}
                      onChange={(e) => setEditForm({ ...editForm, take_profit_required: e.target.checked })}
                      className="rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                    />
                  </div>
                </div>

                {/* Save / Reset Actions */}
                <div className="pt-4 border-t border-slate-100 flex items-center justify-between gap-2">
                  <button
                    onClick={() => setEditForm({ ...selectedEngine.config })}
                    className="rounded-lg border border-slate-200 bg-white px-3 py-1.5 text-xs font-semibold text-slate-600 hover:bg-slate-50 font-sans"
                  >
                    {lang === "ar" ? "إلغاء" : "Reset"}
                  </button>

                  <button
                    onClick={handleSaveConfig}
                    disabled={saveStatus === "SAVING"}
                    className="flex-1 rounded-lg bg-blue-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-blue-700 shadow-2xs font-sans text-center font-bold"
                  >
                    {saveStatus === "SAVING"
                      ? lang === "ar"
                        ? "جاري الحفظ..."
                        : "Saving..."
                      : saveStatus === "SAVED"
                      ? lang === "ar"
                        ? "✓ تم الحفظ بنجاح"
                        : "✓ Config Saved"
                      : lang === "ar"
                      ? "حفظ التغييرات"
                      : "Save Changes"}
                  </button>
                </div>
              </div>
            ) : (
              <div className="rounded-xl border border-dashed border-slate-300 bg-slate-50 p-6 text-center text-xs text-slate-500">
                <span className="text-2xl block mb-2">👈</span>
                <span className="font-bold text-slate-700 block font-sans">
                  {lang === "ar" ? "اختر محركاً للتكوين" : "Select an Engine to Configure"}
                </span>
                <span className="text-[11px] text-slate-500 mt-1 block font-sans">
                  {lang === "ar"
                    ? "انقر على أي محرك من القائمة للتحكم في رأس المال، قيود اللوت، وحظر الأدوات"
                    : "Click any market engine from the table to adjust capital, exposure limits, lot boundaries, and trading permissions"}
                </span>
              </div>
            )}
          </div>
        </div>
      </div>
    </AppShell>
  );
}

export default function TradingEnginesPage() {
  return (
    <Suspense fallback={<div className="p-6 text-xs text-slate-500 font-mono">Loading Trading Engines...</div>}>
      <TradingEnginesContent />
    </Suspense>
  );
}

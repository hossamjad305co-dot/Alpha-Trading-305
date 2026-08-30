"use client";

import React, { useState, useMemo, Suspense } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/app-shell";
import { useLanguage } from "@/lib/i18n";
import { useUrlState } from "@/lib/use-url-state";
import { ApiClient } from "@/lib/api-client";

interface MarketPolicy {
  market_id: string;
  market_name_en: string;
  market_name_ar: string;
  is_enabled: boolean;
  allocated_capital_usd: number;
  max_exposure_usd: number;
  risk_per_trade_pct: number;
  max_position_size_usd: number;
  max_concurrent_positions: number;
  max_leverage: number;
  allowed_instruments: string[];
  allowed_strategies: string[];
  allowed_brokers: string[];
}

const DEFAULT_MARKET_POLICIES: Record<string, MarketPolicy> = {
  FOREX: {
    market_id: "FOREX",
    market_name_en: "Foreign Exchange (Forex)",
    market_name_ar: "سوق العملات الأجنبية (فوركس)",
    is_enabled: true,
    allocated_capital_usd: 3000.0,
    max_exposure_usd: 10000.0,
    risk_per_trade_pct: 1.0,
    max_position_size_usd: 1000.0,
    max_concurrent_positions: 3,
    max_leverage: 3.0,
    allowed_instruments: ["EURUSD", "GBPUSD", "USDJPY", "AUDUSD", "USDCAD", "USDCHF"],
    allowed_strategies: ["strat-fx-trend-continuation", "strat-fx-session-breakout", "strat-fx-pullback-fvg"],
    allowed_brokers: ["METATRADER_5", "OANDA"],
  },
  CRYPTO: {
    market_id: "CRYPTO",
    market_name_en: "Cryptocurrencies & Digital Assets",
    market_name_ar: "العملات الرقمية والأصول المشفرة",
    is_enabled: true,
    allocated_capital_usd: 2500.0,
    max_exposure_usd: 7500.0,
    risk_per_trade_pct: 1.2,
    max_position_size_usd: 800.0,
    max_concurrent_positions: 4,
    max_leverage: 2.0,
    allowed_instruments: ["BTC_USDT", "ETH_USDT", "SOL_USDT", "BNB_USDT"],
    allowed_strategies: ["strat-crypto-breakout", "strat-funding-arbitrage"],
    allowed_brokers: ["BINANCE", "ALPACA"],
  },
  EQUITIES: {
    market_id: "EQUITIES",
    market_name_en: "US Equities & Stocks",
    market_name_ar: "الأسهم الأمريكية",
    is_enabled: true,
    allocated_capital_usd: 4000.0,
    max_exposure_usd: 12000.0,
    risk_per_trade_pct: 0.8,
    max_position_size_usd: 1500.0,
    max_concurrent_positions: 5,
    max_leverage: 2.0,
    allowed_instruments: ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"],
    allowed_strategies: ["strat-factor-momentum", "strat-earnings-catalyst"],
    allowed_brokers: ["ALPACA", "INTERACTIVE_BROKERS"],
  },
  ETF: {
    market_id: "ETF",
    market_name_en: "Thematic & Sector ETFs",
    market_name_ar: "صناديق المؤشرات المتداولة (ETFs)",
    is_enabled: true,
    allocated_capital_usd: 3000.0,
    max_exposure_usd: 9000.0,
    risk_per_trade_pct: 0.75,
    max_position_size_usd: 1200.0,
    max_concurrent_positions: 4,
    max_leverage: 1.5,
    allowed_instruments: ["SPY", "QQQ", "IWM", "XLF", "XLK", "XLE", "SMH"],
    allowed_strategies: ["strat-sector-rotation", "strat-macro-regime-hedge"],
    allowed_brokers: ["ALPACA", "INTERACTIVE_BROKERS"],
  },
  COMMODITIES: {
    market_id: "COMMODITIES",
    market_name_en: "Commodities & Energy",
    market_name_ar: "السلع الأساسية والطاقة",
    is_enabled: true,
    allocated_capital_usd: 2000.0,
    max_exposure_usd: 6000.0,
    risk_per_trade_pct: 1.0,
    max_position_size_usd: 1000.0,
    max_concurrent_positions: 3,
    max_leverage: 2.0,
    allowed_instruments: ["XAUUSD", "XAGUSD", "BRENT", "WTI", "NATGAS"],
    allowed_strategies: ["strat-commodity-inventory-cycle", "strat-gold-breakout"],
    allowed_brokers: ["METATRADER_5", "OANDA"],
  },
};

function TradingMarketsContent() {
  const { lang, isRtl } = useLanguage();
  const { params, setParams } = useUrlState();

  const activeMarketKey = (params.market || "FOREX").toUpperCase();
  const [policies, setPolicies] = useState<Record<string, MarketPolicy>>(DEFAULT_MARKET_POLICIES);
  const [saveStatus, setSaveStatus] = useState<string | null>(null);

  const currentPolicy = useMemo(() => {
    return policies[activeMarketKey] || policies["FOREX"];
  }, [policies, activeMarketKey]);

  const handleUpdateCurrent = (field: keyof MarketPolicy, value: any) => {
    setPolicies((prev) => ({
      ...prev,
      [currentPolicy.market_id]: {
        ...prev[currentPolicy.market_id],
        [field]: value,
      },
    }));
  };

  const handleSave = async () => {
    setSaveStatus("SAVING");
    try {
      // Sync with backend market engine
      await ApiClient.updateMarketEngineConfig(currentPolicy.market_id, {
        is_enabled: currentPolicy.is_enabled,
        allocated_capital_usd: currentPolicy.allocated_capital_usd,
        max_exposure_usd: currentPolicy.max_exposure_usd,
        risk_per_trade_pct: currentPolicy.risk_per_trade_pct,
        max_position_size_usd: currentPolicy.max_position_size_usd,
        max_concurrent_positions: currentPolicy.max_concurrent_positions,
        max_leverage: currentPolicy.max_leverage,
        permitted_instruments: currentPolicy.allowed_instruments,
        active_strategies: currentPolicy.allowed_strategies,
        allowed_brokers: currentPolicy.allowed_brokers,
      });
      setSaveStatus("SAVED");
      setTimeout(() => setSaveStatus(null), 3000);
    } catch (err) {
      console.error("Failed to save market policy:", err);
      setSaveStatus("ERROR");
    }
  };

  return (
    <AppShell>
      <div className="space-y-6 max-w-7xl mx-auto">
        {/* Breadcrumbs */}
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <Link href="/command-center" className="hover:text-blue-600">
            {lang === "ar" ? "لوحة التحكم" : "Dashboard"}
          </Link>
          <span>/</span>
          <Link href="/settings" className="hover:text-blue-600">
            {lang === "ar" ? "الإعدادات" : "Settings"}
          </Link>
          <span>/</span>
          <span className="font-semibold text-slate-900">
            {lang === "ar" ? "حوكمة الأسواق" : "Trading Markets Governance"}
          </span>
          <span>/</span>
          <span className="font-semibold text-blue-600">
            {lang === "ar" ? currentPolicy.market_name_ar : currentPolicy.market_name_en}
          </span>
        </div>

        {/* Page Title */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-4">
          <div>
            <h1 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
              <span>🏛️</span>
              <span>{lang === "ar" ? "إدارة وتصاريح الأسواق المالية" : "Trading Markets Governance & Permissions"}</span>
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              {lang === "ar"
                ? "تحديد الأسواق المصرح بالتداول فيها، وتوزيع رأس المال والحدود الصارمة للمخاطر بشكل مستقل لكل سوق"
                : "Configure permitted markets, capital allocations, and strict independent risk boundaries per market"}
            </p>
          </div>

          <div className="flex items-center gap-2">
            <Link
              href="/trading/engines"
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition-colors"
            >
              <span>⚙️</span>
              <span>{lang === "ar" ? "محركات التداول (12)" : "12 Market Engines"}</span>
            </Link>
            <button
              onClick={handleSave}
              disabled={saveStatus === "SAVING"}
              className="inline-flex items-center gap-1.5 rounded-lg bg-blue-600 px-4 py-1.5 text-xs font-bold text-white hover:bg-blue-700 shadow-2xs transition-colors"
            >
              <span>💾</span>
              <span>
                {saveStatus === "SAVING"
                  ? lang === "ar"
                    ? "جاري الحفظ..."
                    : "Saving..."
                  : saveStatus === "SAVED"
                  ? lang === "ar"
                    ? "✓ تم الحفظ"
                    : "✓ Saved"
                  : lang === "ar"
                  ? "حفظ السياسة"
                  : "Save Market Policy"}
              </span>
            </button>
          </div>
        </div>

        {/* Market Selection Tabs */}
        <div className="flex flex-wrap items-center gap-2 border-b border-slate-200 pb-2">
          {Object.keys(DEFAULT_MARKET_POLICIES).map((mKey) => {
            const pol = policies[mKey] || DEFAULT_MARKET_POLICIES[mKey];
            const isActive = activeMarketKey === mKey;
            return (
              <button
                key={mKey}
                onClick={() => setParams({ market: mKey.toLowerCase() })}
                className={`flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-semibold transition-all cursor-pointer ${
                  isActive
                    ? "bg-blue-600 text-white shadow-xs"
                    : "bg-white text-slate-700 border border-slate-200 hover:bg-slate-50"
                }`}
              >
                <span>{mKey}</span>
                <span
                  className={`h-1.5 w-1.5 rounded-full ${
                    pol.is_enabled ? (isActive ? "bg-emerald-300" : "bg-emerald-600") : "bg-slate-400"
                  }`}
                />
              </button>
            );
          })}
        </div>

        {/* Policy Configuration Form */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Parameters (2 cols) */}
          <div className="lg:col-span-2 space-y-6">
            {/* Master Switch & Capital Card */}
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <div>
                  <h3 className="text-sm font-bold text-slate-900">
                    {lang === "ar" ? currentPolicy.market_name_ar : currentPolicy.market_name_en}
                  </h3>
                  <span className="text-[11px] font-mono text-slate-500">ID: {currentPolicy.market_id}</span>
                </div>

                <div className="flex items-center gap-2">
                  <span className="text-xs font-semibold text-slate-700">
                    {currentPolicy.is_enabled ? (lang === "ar" ? "مفعل للتداول" : "Trading Enabled") : (lang === "ar" ? "معطل" : "Disabled")}
                  </span>
                  <button
                    type="button"
                    onClick={() => handleUpdateCurrent("is_enabled", !currentPolicy.is_enabled)}
                    className={`relative inline-flex h-5 w-9 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-hidden ${
                      currentPolicy.is_enabled ? "bg-emerald-600" : "bg-slate-300"
                    }`}
                  >
                    <span
                      className={`inline-block h-4 w-4 transform rounded-full bg-white shadow-sm ring-0 transition duration-200 ease-in-out ${
                        currentPolicy.is_enabled ? "translate-x-4" : "translate-x-0"
                      }`}
                    />
                  </button>
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
                <div>
                  <label className="text-xs font-semibold text-slate-700 block mb-1">
                    {lang === "ar" ? "رأس المال المخصص ($)" : "Allocated Capital ($)"}
                  </label>
                  <input
                    type="number"
                    value={currentPolicy.allocated_capital_usd}
                    onChange={(e) => handleUpdateCurrent("allocated_capital_usd", parseFloat(e.target.value) || 0)}
                    className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono font-bold text-slate-900"
                  />
                  <span className="text-[10px] text-slate-400 block mt-0.5">
                    {lang === "ar" ? "الحد الأقصى للسيولة المتاحة لهذا السوق" : "Max liquidity allocated for this market"}
                  </span>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700 block mb-1">
                    {lang === "ar" ? "أقصى تعرض إجمالي ($)" : "Max Gross Exposure ($)"}
                  </label>
                  <input
                    type="number"
                    value={currentPolicy.max_exposure_usd}
                    onChange={(e) => handleUpdateCurrent("max_exposure_usd", parseFloat(e.target.value) || 0)}
                    className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono font-bold text-slate-900"
                  />
                  <span className="text-[10px] text-slate-400 block mt-0.5">
                    {lang === "ar" ? "سقف التعرض المجمع للمراكز المفتوحة" : "Combined exposure cap for active positions"}
                  </span>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700 block mb-1">
                    {lang === "ar" ? "المخاطرة لكل صفقة (%)" : "Risk Per Trade (%)"}
                  </label>
                  <input
                    type="number"
                    step="0.1"
                    value={currentPolicy.risk_per_trade_pct}
                    onChange={(e) => handleUpdateCurrent("risk_per_trade_pct", parseFloat(e.target.value) || 0)}
                    className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono font-bold text-blue-600"
                  />
                  <span className="text-[10px] text-slate-400 block mt-0.5">
                    {lang === "ar" ? "نسبة المخاطرة القصوى للصفقة الواحدة" : "Max account percentage at risk per setup"}
                  </span>
                </div>

                <div>
                  <label className="text-xs font-semibold text-slate-700 block mb-1">
                    {lang === "ar" ? "أقصى حجم مركز ($)" : "Max Single Position ($)"}
                  </label>
                  <input
                    type="number"
                    value={currentPolicy.max_position_size_usd}
                    onChange={(e) => handleUpdateCurrent("max_position_size_usd", parseFloat(e.target.value) || 0)}
                    className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono font-bold text-slate-900"
                  />
                </div>
              </div>
            </div>

            {/* Allowed Instruments Checkboxes */}
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-3">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                {lang === "ar" ? "الأدوات والأزواج المصرح بها" : "Permitted Tradable Instruments"}
              </h4>
              <div className="flex flex-wrap gap-2 pt-1">
                {currentPolicy.allowed_instruments.map((inst) => (
                  <span
                    key={inst}
                    className="inline-flex items-center gap-1.5 rounded-lg border border-slate-200 bg-slate-50 px-2.5 py-1 text-xs font-mono font-bold text-slate-800"
                  >
                    <span>✓</span>
                    <span>{inst}</span>
                  </span>
                ))}
              </div>
            </div>
          </div>

          {/* Operational Policy Sidebar (1 col) */}
          <div className="space-y-4">
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-4">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider border-b border-slate-100 pb-2">
                {lang === "ar" ? "قواعد التنفيذ والوساطة" : "Execution & Broker Routing"}
              </h4>

              <div>
                <span className="text-[11px] font-semibold text-slate-600 block mb-1">
                  {lang === "ar" ? "الوسطاء المسموح بهم:" : "Allowed Execution Gateways:"}
                </span>
                <div className="space-y-1.5">
                  {currentPolicy.allowed_brokers.map((b) => (
                    <div key={b} className="flex items-center justify-between p-2 rounded-lg bg-slate-50 border border-slate-200 text-xs">
                      <span className="font-bold text-slate-800">{b.replace("_", " ")}</span>
                      <span className="text-[10px] text-emerald-700 font-semibold">AUTHORIZED</span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="pt-2 border-t border-slate-100">
                <span className="text-[11px] font-semibold text-slate-600 block mb-1">
                  {lang === "ar" ? "الاستراتيجيات المصرحة:" : "Permitted Strategies:"}
                </span>
                <div className="space-y-1">
                  {currentPolicy.allowed_strategies.map((s) => (
                    <div key={s} className="text-[11px] font-mono text-slate-600 bg-slate-50 p-1.5 rounded border border-slate-100">
                      {s}
                    </div>
                  ))}
                </div>
              </div>
            </div>

            <div className="rounded-xl border border-blue-200 bg-blue-50/50 p-4 text-xs text-blue-950 space-y-2">
              <span className="font-bold block">🔒 {lang === "ar" ? "مبدأ سيادة المشغل" : "Operator Sovereignty"}</span>
              <p className="text-[11px] leading-relaxed text-blue-900">
                {lang === "ar"
                  ? "لن يتمكن أي وكيل ذكاء اصطناعي أو محرك تداول من تجاوز الحدود المحددة أعلاه. إذا أوصى الوكيل بصفقة تتجاوز هذه المعايير، سيتم رفضها فوراً عبر محرك المخاطر الحتمي."
                  : "No AI agent or market engine can override the boundaries set above. Any setup exceeding these parameters is rejected deterministically before reaching broker routers."}
              </p>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}

export default function TradingMarketsPage() {
  return (
    <Suspense fallback={<div className="p-6 text-xs text-slate-500 font-mono">Loading Market Controls...</div>}>
      <TradingMarketsContent />
    </Suspense>
  );
}

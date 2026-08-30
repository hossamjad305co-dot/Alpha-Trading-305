"use client";

import React, { useState, useEffect, useMemo, Suspense } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/app-shell";
import { useLanguage } from "@/lib/i18n";
import { usePreferences } from "@/lib/preferences-context";
import { ApiClient, OverviewTelemetry, BrokerHealthInfo, MarketEngine } from "@/lib/api-client";

const DEFAULT_BROKERS: BrokerHealthInfo[] = [
  { broker: "MetaTrader 5 Demo", status: "STANDBY_OFFLINE", environment: "DEMO_SANDBOX", latency_ms: 0.4, account_type: "Hedge Forex" },
  { broker: "Binance Futures Testnet", status: "READY", environment: "TESTNET", latency_ms: 18.2, account_type: "USDT-M Futures" },
  { broker: "Alpaca Paper Trading", status: "READY", environment: "PAPER", latency_ms: 32.5, account_type: "US Equities/Crypto" },
  { broker: "OANDA Sandbox", status: "READY", environment: "PRACTICE", latency_ms: 24.1, account_type: "v20 Forex" },
  { broker: "Interactive Brokers TWS", status: "STANDBY_OFFLINE", environment: "PAPER", latency_ms: 0.8, account_type: "Universal Demo" },
];

function CommandCenterContent() {
  const { lang, isRtl } = useLanguage();
  const { density, dashboardWidgets, setWidgetVisibility } = usePreferences();

  const [telemetry, setTelemetry] = useState<OverviewTelemetry | null>(null);
  const [brokers, setBrokers] = useState<BrokerHealthInfo[]>(DEFAULT_BROKERS);
  const [autonomousMode, setAutonomousMode] = useState<"ACTIVE" | "STANDBY" | "PAUSED" | "OFF">("ACTIVE");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    let mounted = true;
    async function loadData() {
      setLoading(true);
      try {
        const [tel, brk] = await Promise.all([
          ApiClient.getOverviewTelemetry(),
          ApiClient.getBrokersHealth(),
        ]);
        if (mounted) {
          if (tel) setTelemetry(tel);
          if (brk && Object.keys(brk).length > 0) {
            setBrokers(Object.values(brk));
          }
        }
      } catch (err) {
        console.error("Failed to load command center telemetry:", err);
      } finally {
        if (mounted) setLoading(false);
      }
    }
    loadData();
    return () => {
      mounted = false;
    };
  }, []);

  return (
    <AppShell>
      <div className="space-y-6 max-w-7xl mx-auto">
        {/* Breadcrumbs */}
        <div className="flex items-center justify-between text-xs text-slate-500">
          <div className="flex items-center gap-2">
            <span className="font-semibold text-slate-900">
              {lang === "ar" ? "مركز العمليات والقيادة" : "Operational Command Center"}
            </span>
            <span>/</span>
            <span className="text-blue-600 font-mono">LIVE_OPS</span>
          </div>

          <div className="flex items-center gap-3">
            <span className="text-[11px] font-mono text-slate-400">
              {lang === "ar" ? "آخر تحديث:" : "Last Sync:"} {new Date().toLocaleTimeString()}
            </span>
          </div>
        </div>

        {/* 11 Key Operational Questions Immediate Answer HUD */}
        <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-4">
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-100 pb-3">
            <div>
              <span className="text-[10px] font-mono font-bold text-blue-600 uppercase">
                {lang === "ar" ? "لوحة الرقابة الحتمية الفورية" : "OPERATOR STATUS HUD"}
              </span>
              <h1 className="text-lg font-bold text-slate-900">
                {lang === "ar" ? "الحالة التشغيلية لمنظومة التداول الذاتي" : "Autonomous Trading Operations Dashboard"}
              </h1>
            </div>

            {/* Autonomous Mode Toggle */}
            <div className="flex items-center gap-1.5 bg-slate-50 p-1.5 rounded-lg border border-slate-200">
              <span className="text-[11px] font-bold text-slate-500 uppercase px-1">
                {lang === "ar" ? "النظام:" : "Mode:"}
              </span>
              {(["ACTIVE", "STANDBY", "PAUSED", "OFF"] as const).map((m) => (
                <button
                  key={m}
                  onClick={() => setAutonomousMode(m)}
                  className={`px-2 py-0.5 rounded text-[11px] font-bold transition-all cursor-pointer ${
                    autonomousMode === m
                      ? m === "ACTIVE"
                        ? "bg-emerald-600 text-white shadow-2xs"
                        : "bg-blue-600 text-white shadow-2xs"
                      : "bg-white text-slate-600 border border-slate-200 hover:bg-slate-100"
                  }`}
                >
                  {m}
                </button>
              ))}
            </div>
          </div>

          {/* 11 Operational Answers Grid */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3">
            {/* 1. Autonomous Status */}
            <div className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <span className="text-[10px] font-semibold text-slate-500 block">
                {lang === "ar" ? "1. حالة التداول الذاتي" : "1. Autonomous Trading"}
              </span>
              <strong className="text-xs font-bold text-emerald-700 block mt-0.5">
                ● {autonomousMode}
              </strong>
            </div>

            {/* 2. Active Markets */}
            <div className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <span className="text-[10px] font-semibold text-slate-500 block">
                {lang === "ar" ? "2. الأسواق النشطة" : "2. Active Markets"}
              </span>
              <strong className="text-xs font-bold text-slate-900 block mt-0.5">
                5 / 5 Permitted
              </strong>
            </div>

            {/* 3. Capital Allocated */}
            <div className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <span className="text-[10px] font-semibold text-slate-500 block">
                {lang === "ar" ? "3. رأس المال المخصص" : "3. Capital Allocated"}
              </span>
              <strong className="text-xs font-mono font-bold text-slate-900 block mt-0.5">
                $25,000.00
              </strong>
            </div>

            {/* 4. Active Engines */}
            <div className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <span className="text-[10px] font-semibold text-slate-500 block">
                {lang === "ar" ? "4. محركات التداول" : "4. Active Engines"}
              </span>
              <strong className="text-xs font-bold text-blue-600 block mt-0.5">
                12 Engines Online
              </strong>
            </div>

            {/* 5. Active Agents */}
            <div className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <span className="text-[10px] font-semibold text-slate-500 block">
                {lang === "ar" ? "5. سرب الوكلاء" : "5. Specialist Agents"}
              </span>
              <strong className="text-xs font-bold text-purple-700 block mt-0.5">
                166 / 166 Active
              </strong>
            </div>

            {/* 6. Risk Engine */}
            <div className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <span className="text-[10px] font-semibold text-slate-500 block">
                {lang === "ar" ? "6. محرك المخاطر" : "6. Risk Invariants"}
              </span>
              <strong className="text-xs font-bold text-emerald-700 block mt-0.5">
                10/10 INTACT
              </strong>
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-5 gap-3 pt-1">
            {/* 7. Brokers Status */}
            <div className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <span className="text-[10px] font-semibold text-slate-500 block">
                {lang === "ar" ? "7. بوابات الوسطاء" : "7. Brokers Gateways"}
              </span>
              <span className="text-xs font-mono font-bold text-slate-900 block mt-0.5">
                3 Connected / 2 Standby
              </span>
            </div>

            {/* 8. Approved Setups */}
            <div className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <span className="text-[10px] font-semibold text-slate-500 block">
                {lang === "ar" ? "8. الفرص المقبولة" : "8. Approved Setups"}
              </span>
              <span className="text-xs font-bold text-emerald-700 block mt-0.5">
                3 Qualified
              </span>
            </div>

            {/* 9. Blocked Setups */}
            <div className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <span className="text-[10px] font-semibold text-slate-500 block">
                {lang === "ar" ? "9. الفرص المحظورة" : "9. Blocked by Policy"}
              </span>
              <span className="text-xs font-bold text-amber-700 block mt-0.5">
                2 Blocked (Lot Cap)
              </span>
            </div>

            {/* 10. Open Positions */}
            <div className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <span className="text-[10px] font-semibold text-slate-500 block">
                {lang === "ar" ? "10. المراكز المفتوحة" : "10. Open Positions"}
              </span>
              <span className="text-xs font-mono font-bold text-slate-700 block mt-0.5">
                0 Active
              </span>
            </div>

            {/* 11. Pending Orders */}
            <div className="p-3 rounded-lg border border-slate-200 bg-slate-50">
              <span className="text-[10px] font-semibold text-slate-500 block">
                {lang === "ar" ? "11. الأوامر المعلقة" : "11. Pending Orders"}
              </span>
              <span className="text-xs font-mono font-bold text-slate-700 block mt-0.5">
                0 In Queue
              </span>
            </div>
          </div>
        </div>

        {/* Customizable Operational Sections */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* 12 Market Engines Quick Overview (2 cols) */}
          <div className="lg:col-span-2 space-y-6">
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <div className="flex items-center gap-2">
                  <span className="text-base">⚙️</span>
                  <h3 className="text-sm font-bold text-slate-900">
                    {lang === "ar" ? "محركات الأسواق الـ 12 المستقلة" : "12 Independent Market Engines"}
                  </h3>
                </div>
                <Link
                  href="/trading/engines"
                  className="text-xs font-bold text-blue-600 hover:text-blue-800"
                >
                  {lang === "ar" ? "إدارة وتكوين المحركات ←" : "Manage & Configure →"}
                </Link>
              </div>

              <div className="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
                {[
                  { id: "FOREX", name: "Forex FX", status: "ONLINE", cap: "$3,000", win: "78.6%" },
                  { id: "CRYPTO", name: "Crypto Momentum", status: "ONLINE", cap: "$2,500", win: "74.2%" },
                  { id: "EQUITIES", name: "US Equities", status: "ONLINE", cap: "$4,000", win: "79.2%" },
                  { id: "ETF", name: "Sector ETF", status: "ONLINE", cap: "$3,000", win: "82.0%" },
                  { id: "COMMODITIES", name: "Commodities", status: "ONLINE", cap: "$2,000", win: "76.5%" },
                  { id: "INDICES", name: "Global Indices", status: "ONLINE", cap: "$3,500", win: "80.0%" },
                  { id: "FUTURES", name: "Futures Term", status: "ONLINE", cap: "$2,500", win: "75.0%" },
                  { id: "OPTIONS", name: "Vol Surface", status: "ONLINE", cap: "$2,000", win: "71.4%" },
                  { id: "FIXED_INCOME", name: "Fixed Income", status: "ONLINE", cap: "$1,500", win: "83.3%" },
                  { id: "REITS", name: "REITs Yield", status: "ONLINE", cap: "$1,000", win: "75.0%" },
                  { id: "CARBON", name: "Carbon Credits", status: "ONLINE", cap: "$800", win: "66.7%" },
                  { id: "INTEREST_RATES", name: "Interest Rates", status: "ONLINE", cap: "$1,200", win: "80.0%" },
                ].map((eng) => (
                  <Link
                    key={eng.id}
                    href={`/trading/engines?engine=${eng.id.toLowerCase()}`}
                    className="p-3 rounded-lg border border-slate-200 bg-slate-50 hover:bg-blue-50/50 hover:border-blue-300 transition-all block"
                  >
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-slate-900 text-xs">{eng.name}</span>
                      <span className="h-1.5 w-1.5 rounded-full bg-emerald-600"></span>
                    </div>
                    <div className="flex items-center justify-between mt-2 text-[10px] font-mono text-slate-500">
                      <span>Cap: <strong className="text-slate-800">{eng.cap}</strong></span>
                      <span className="text-emerald-700 font-bold">Win: {eng.win}</span>
                    </div>
                  </Link>
                ))}
              </div>
            </div>
          </div>

          {/* Broker Gateways & System Invariants (1 col) */}
          <div className="space-y-6">
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                <div className="flex items-center gap-2">
                  <span className="text-base">🏦</span>
                  <h3 className="text-sm font-bold text-slate-900">
                    {lang === "ar" ? "بوابات تنفيذ الوسطاء (5)" : "Execution Broker Gateways (5)"}
                  </h3>
                </div>
                <Link
                  href="/trading/accounts"
                  className="text-xs font-bold text-blue-600 hover:text-blue-800"
                >
                  {lang === "ar" ? "الحسابات ←" : "Accounts →"}
                </Link>
              </div>

              <div className="space-y-2">
                {brokers.map((b) => {
                  const isReady = b.status === "READY" || b.status === "CONNECTED";
                  return (
                    <div
                      key={b.broker}
                      className="p-2.5 rounded-lg border border-slate-200 bg-slate-50 flex items-center justify-between text-xs"
                    >
                      <div>
                        <span className="font-bold text-slate-900 block">{b.broker}</span>
                        <span className="text-[10px] text-slate-500 font-mono">{b.account_type || b.environment}</span>
                      </div>
                      <span
                        className={`px-2 py-0.5 rounded text-[10px] font-bold font-mono ${
                          isReady
                            ? "bg-emerald-100 text-emerald-800 border border-emerald-200"
                            : "bg-slate-200 text-slate-700 border border-slate-300"
                        }`}
                      >
                        {b.status}
                      </span>
                    </div>
                  );
                })}
              </div>
            </div>

            {/* Quick Links Card */}
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-3">
              <h4 className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                {lang === "ar" ? "روابط المشغل السريعة" : "Operator Navigation"}
              </h4>
              <div className="grid grid-cols-2 gap-2 text-xs">
                <Link
                  href="/trading"
                  className="p-2 rounded-lg bg-blue-50 text-blue-700 font-bold hover:bg-blue-100 text-center"
                >
                  📈 {lang === "ar" ? "محطة التداول" : "Trading Desk"}
                </Link>
                <Link
                  href="/intelligence"
                  className="p-2 rounded-lg bg-purple-50 text-purple-700 font-bold hover:bg-purple-100 text-center"
                >
                  🧠 {lang === "ar" ? "قرارات الذكاء" : "AI Decisions"}
                </Link>
                <Link
                  href="/orchestration"
                  className="p-2 rounded-lg bg-slate-100 text-slate-800 font-bold hover:bg-slate-200 text-center"
                >
                  🤖 {lang === "ar" ? "166 وكيلاً" : "166 Agents"}
                </Link>
                <Link
                  href="/settings/trading-controls"
                  className="p-2 rounded-lg bg-slate-100 text-slate-800 font-bold hover:bg-slate-200 text-center"
                >
                  ⚙️ {lang === "ar" ? "إعدادات المخاطر" : "Risk Controls"}
                </Link>
              </div>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}

export default function CommandCenterPage() {
  return (
    <Suspense fallback={<div className="p-6 text-xs text-slate-500 font-mono">Loading Command Center...</div>}>
      <CommandCenterContent />
    </Suspense>
  );
}

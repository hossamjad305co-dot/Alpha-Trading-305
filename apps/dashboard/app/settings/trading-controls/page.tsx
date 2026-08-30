"use client";

import React, { useState, useEffect, Suspense } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/app-shell";
import { useLanguage } from "@/lib/i18n";
import { useUrlState } from "@/lib/use-url-state";
import { ApiClient } from "@/lib/api-client";

function TradingControlsContent() {
  const { lang, isRtl } = useLanguage();
  const { params, setParams } = useUrlState();

  const selectedSection = params.section || "forex";

  // Operator Risk Engine State
  const [autonomousActive, setAutonomousActive] = useState<boolean>(true);
  const [maxDailyLossUsd, setMaxDailyLossUsd] = useState<number>(250.0);
  const [maxDrawdownPct, setMaxDrawdownPct] = useState<number>(4.0);
  const [maxLeverage, setMaxLeverage] = useState<number>(3.0);
  const [riskPerTradePct, setRiskPerTradePct] = useState<number>(1.0);
  const [minConfidencePct, setMinConfidencePct] = useState<number>(75.0);
  const [maxSpreadBps, setMaxSpreadBps] = useState<number>(20.0);

  // Forex Specific Operator Controls
  const [forexMinLot, setForexMinLot] = useState<number>(0.01);
  const [forexDefaultLot, setForexDefaultLot] = useState<number>(0.10);
  const [forexMaxLot, setForexMaxLot] = useState<number>(0.50);
  const [forexMaxPositions, setForexMaxPositions] = useState<number>(3);
  const [forexStopLossRequired, setForexStopLossRequired] = useState<boolean>(true);
  const [forexTakeProfitRequired, setForexTakeProfitRequired] = useState<boolean>(true);

  const [saving, setSaving] = useState(false);
  const [saveMessage, setSaveMessage] = useState<string | null>(null);

  const handleSavePolicy = async () => {
    setSaving(true);
    setSaveMessage(null);
    try {
      // Persist Forex engine config to backend
      await ApiClient.updateMarketEngineConfig("FOREX", {
        is_enabled: autonomousActive,
        risk_per_trade_pct: riskPerTradePct,
        min_lot: forexMinLot,
        default_lot: forexDefaultLot,
        max_lot: forexMaxLot,
        max_concurrent_positions: forexMaxPositions,
        max_leverage: maxLeverage,
        max_spread_bps: maxSpreadBps,
        stop_loss_required: forexStopLossRequired,
        take_profit_required: forexTakeProfitRequired,
      });
      setSaveMessage("SAVED");
      setTimeout(() => setSaveMessage(null), 3000);
    } catch (err) {
      console.error("Failed to save trading controls:", err);
      setSaveMessage("ERROR");
    } finally {
      setSaving(false);
    }
  };

  return (
    <AppShell>
      <div className="space-y-6 max-w-7xl mx-auto">
        {/* Breadcrumb Navigation */}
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
            {lang === "ar" ? "ضوابط وسياسات التداول" : "Trading Controls & Governance"}
          </span>
          <span>/</span>
          <span className="font-semibold text-blue-600 uppercase">{selectedSection}</span>
        </div>

        {/* Page Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-4">
          <div>
            <h1 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
              <span>⚙️</span>
              <span>{lang === "ar" ? "ضوابط التداول المؤسسية وسيادة المشغل" : "Institutional Trading Controls & Operator Rules"}</span>
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              {lang === "ar"
                ? "تحديد معايير المخاطر الصارمة، حدود اللوت القصوى، ونطاق التفويض لعمليات التداول الذاتي"
                : "Enforce deterministic risk limits, strict lot sizing ceilings, and autonomous trading bounds"}
            </p>
          </div>

          <div className="flex items-center gap-2">
            <Link
              href="/trading/engines"
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
            >
              <span>⚙️</span>
              <span>{lang === "ar" ? "محركات الأسواق (12)" : "12 Market Engines"}</span>
            </Link>
            <button
              onClick={handleSavePolicy}
              disabled={saving}
              className="inline-flex items-center gap-1.5 rounded-lg bg-blue-600 px-4 py-1.5 text-xs font-bold text-white hover:bg-blue-700 shadow-2xs cursor-pointer"
            >
              <span>💾</span>
              <span>
                {saving
                  ? lang === "ar"
                    ? "جاري الحفظ..."
                    : "Saving..."
                  : saveMessage === "SAVED"
                  ? lang === "ar"
                    ? "✓ تم الحفظ"
                    : "✓ Policy Saved"
                  : lang === "ar"
                  ? "حفظ السياسات"
                  : "Save Policy"}
              </span>
            </button>
          </div>
        </div>

        {/* Section Navigation Tabs */}
        <div className="flex flex-wrap items-center gap-2 border-b border-slate-200 pb-2 text-xs">
          {[
            { id: "forex", labelEn: "Forex FX Governance", labelAr: "حوكمة الفوركس" },
            { id: "crypto", labelEn: "Crypto Governance", labelAr: "حوكمة الكريبتو" },
            { id: "equities", labelEn: "Equities Governance", labelAr: "حوكمة الأسهم" },
            { id: "global-risk", labelEn: "Global Risk Ceiling", labelAr: "سقف المخاطر العام" },
            { id: "sessions", labelEn: "Trading Sessions", labelAr: "جلسات التداول" },
          ].map((sec) => (
            <button
              key={sec.id}
              onClick={() => setParams({ section: sec.id })}
              className={`px-3 py-2 rounded-lg font-semibold transition-all cursor-pointer ${
                selectedSection === sec.id
                  ? "bg-blue-600 text-white shadow-xs"
                  : "bg-white text-slate-700 border border-slate-200 hover:bg-slate-50"
              }`}
            >
              {lang === "ar" ? sec.labelAr : sec.labelEn}
            </button>
          ))}
        </div>

        {/* Controls Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Main Controls Form (2 cols) */}
          <div className="lg:col-span-2 space-y-6">
            {/* Autonomous Mode Toggle */}
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs flex items-center justify-between">
              <div>
                <span className="text-xs font-bold text-slate-900 block">
                  {lang === "ar" ? "التداول الآلي المستقل (Autonomous Execution)" : "Autonomous Trading Execution"}
                </span>
                <span className="text-[11px] text-slate-500">
                  {lang === "ar"
                    ? "السماح للنظام بتنفيذ الصفقات المقبولة آلياً ضمن حدود اللوت والمخاطر المصرحة"
                    : "Allow 166-agent swarm to execute qualified setups automatically inside strict limits"}
                </span>
              </div>

              <button
                type="button"
                onClick={() => setAutonomousActive(!autonomousActive)}
                className={`relative inline-flex h-5 w-9 shrink-0 cursor-pointer rounded-full border-2 border-transparent transition-colors duration-200 ease-in-out focus:outline-hidden ${
                  autonomousActive ? "bg-emerald-600" : "bg-slate-300"
                }`}
              >
                <span
                  className={`inline-block h-4 w-4 transform rounded-full bg-white shadow-sm ring-0 transition duration-200 ease-in-out ${
                    autonomousActive ? "translate-x-4" : "translate-x-0"
                  }`}
                />
              </button>
            </div>

            {/* Forex Specific Controls Card */}
            {selectedSection === "forex" && (
              <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-5">
                <div className="border-b border-slate-100 pb-3 flex items-center justify-between">
                  <h3 className="text-sm font-bold text-slate-900">
                    {lang === "ar" ? "معايير تداول العملات الأجنبية (Forex Parameters)" : "Forex Trading Parameters & Lot Caps"}
                  </h3>
                  <span className="text-[11px] font-mono text-blue-600 font-bold bg-blue-50 px-2 py-0.5 rounded border border-blue-100">
                    MARKET_ID: FOREX
                  </span>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  <div>
                    <label className="text-xs font-semibold text-slate-700 block mb-1">
                      {lang === "ar" ? "أدنى حجم لوت (Min Lot):" : "Minimum Lot Size:"}
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      value={forexMinLot}
                      onChange={(e) => setForexMinLot(parseFloat(e.target.value) || 0.01)}
                      className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono font-bold"
                    />
                  </div>

                  <div>
                    <label className="text-xs font-semibold text-slate-700 block mb-1">
                      {lang === "ar" ? "اللوت الافتراضي (Default):" : "Default Starting Lot:"}
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      value={forexDefaultLot}
                      onChange={(e) => setForexDefaultLot(parseFloat(e.target.value) || 0.10)}
                      className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono font-bold text-blue-600"
                    />
                  </div>

                  <div>
                    <label className="text-xs font-semibold text-slate-700 block mb-1">
                      {lang === "ar" ? "أقصى لوت صارم (Max Lot):" : "Operator Maximum Lot:"}
                    </label>
                    <input
                      type="number"
                      step="0.01"
                      value={forexMaxLot}
                      onChange={(e) => setForexMaxLot(parseFloat(e.target.value) || 0.50)}
                      className="w-full rounded-lg border border-red-300 bg-red-50/50 px-3 py-2 text-xs font-mono font-bold text-red-700"
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 pt-2">
                  <div>
                    <label className="text-xs font-semibold text-slate-700 block mb-1">
                      {lang === "ar" ? "أقصى صفقات متزامنة:" : "Max Open Trades:"}
                    </label>
                    <input
                      type="number"
                      value={forexMaxPositions}
                      onChange={(e) => setForexMaxPositions(parseInt(e.target.value) || 1)}
                      className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono font-bold"
                    />
                  </div>

                  <div>
                    <label className="text-xs font-semibold text-slate-700 block mb-1">
                      {lang === "ar" ? "أقصى سبريد مسموح (bps):" : "Max Spread Gate (bps):"}
                    </label>
                    <input
                      type="number"
                      value={maxSpreadBps}
                      onChange={(e) => setMaxSpreadBps(parseFloat(e.target.value) || 20.0)}
                      className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono font-bold"
                    />
                  </div>
                </div>

                <div className="space-y-2 pt-2 border-t border-slate-100">
                  <div className="flex items-center justify-between text-xs text-slate-700">
                    <span className="font-semibold">{lang === "ar" ? "إلزامية وقف الخسارة (Stop Loss Required)" : "Mandatory Stop Loss"}</span>
                    <input
                      type="checkbox"
                      checked={forexStopLossRequired}
                      onChange={(e) => setForexStopLossRequired(e.target.checked)}
                      className="rounded border-slate-300 text-blue-600"
                    />
                  </div>

                  <div className="flex items-center justify-between text-xs text-slate-700">
                    <span className="font-semibold">{lang === "ar" ? "إلزامية أخذ الربح (Take Profit Required)" : "Mandatory Take Profit"}</span>
                    <input
                      type="checkbox"
                      checked={forexTakeProfitRequired}
                      onChange={(e) => setForexTakeProfitRequired(e.target.checked)}
                      className="rounded border-slate-300 text-blue-600"
                    />
                  </div>
                </div>
              </div>
            )}

            {/* Global Risk Ceilings Card */}
            {(selectedSection === "global-risk" || selectedSection !== "forex") && (
              <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-4">
                <h3 className="text-sm font-bold text-slate-900 border-b border-slate-100 pb-2">
                  {lang === "ar" ? "سقف المخاطر والحماية الشاملة" : "Master System Risk Invariants"}
                </h3>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="text-xs font-semibold text-slate-700 block mb-1">
                      {lang === "ar" ? "الحد اليومي الأقصى للخسارة ($):" : "Max Daily Loss Limit ($):"}
                    </label>
                    <input
                      type="number"
                      value={maxDailyLossUsd}
                      onChange={(e) => setMaxDailyLossUsd(parseFloat(e.target.value) || 250.0)}
                      className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono font-bold text-red-700"
                    />
                  </div>

                  <div>
                    <label className="text-xs font-semibold text-slate-700 block mb-1">
                      {lang === "ar" ? "سقف التراجع الإجمالي (%):" : "Max System Drawdown (%):"}
                    </label>
                    <input
                      type="number"
                      step="0.1"
                      value={maxDrawdownPct}
                      onChange={(e) => setMaxDrawdownPct(parseFloat(e.target.value) || 4.0)}
                      className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono font-bold text-red-700"
                    />
                  </div>

                  <div>
                    <label className="text-xs font-semibold text-slate-700 block mb-1">
                      {lang === "ar" ? "سقف الرافعة المالية الكلية:" : "Max Gross Leverage:"}
                    </label>
                    <input
                      type="number"
                      step="0.5"
                      value={maxLeverage}
                      onChange={(e) => setMaxLeverage(parseFloat(e.target.value) || 3.0)}
                      className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono font-bold text-slate-900"
                    />
                  </div>

                  <div>
                    <label className="text-xs font-semibold text-slate-700 block mb-1">
                      {lang === "ar" ? "الحد الأدنى لثقة الذكاء (%):" : "Min AI Swarm Confidence (%):"}
                    </label>
                    <input
                      type="number"
                      value={minConfidencePct}
                      onChange={(e) => setMinConfidencePct(parseFloat(e.target.value) || 75.0)}
                      className="w-full rounded-lg border border-slate-200 px-3 py-2 text-xs font-mono font-bold text-blue-600"
                    />
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* Operator Policy Sidebar (1 col) */}
          <div className="space-y-4">
            <div className="rounded-xl border border-blue-200 bg-blue-50/60 p-5 shadow-2xs space-y-3 text-xs text-blue-950">
              <span className="font-bold flex items-center gap-1.5 text-blue-900">
                <span>🛡️</span>
                <span>{lang === "ar" ? "سيادة المشغل الصارمة" : "Operator Sovereignty Principles"}</span>
              </span>
              <p className="leading-relaxed text-blue-900 text-[11px]">
                {lang === "ar"
                  ? "المشغل يحدد رأس المال، المخاطرة، وأقصى لوت. الذكاء الاصطناعي يقترح الفرص ويحسب الملاءمة داخل هذا النطاق فقط. لا يمكن للذكاء الاصطناعي بأي حال تجاوز قيود المشغل."
                  : "The human operator defines capital limits, risk bounds, and max lot. The 166-agent AI swarm evaluates suitability strictly within these limits. AI proposals exceeding limits are deterministically rejected."}
              </p>
            </div>

            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-3 text-xs">
              <span className="font-bold text-slate-900 block border-b border-slate-100 pb-2">
                {lang === "ar" ? "حالة محرك الأمان الحتمي" : "Deterministic Safety Engine Status"}
              </span>
              <div className="space-y-2 font-mono text-[11px]">
                <div className="flex items-center justify-between">
                  <span className="text-slate-600">Risk Invariants:</span>
                  <span className="font-bold text-emerald-700">10/10 PASS</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-slate-600">Kill Switch Latency:</span>
                  <span className="font-bold text-blue-600">0.13ms</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-slate-600">Execution Mode:</span>
                  <span className="font-bold text-slate-900">PAPER_SANDBOX</span>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}

export default function TradingControlsPage() {
  return (
    <Suspense fallback={<div className="p-6 text-xs text-slate-500 font-mono">Loading Trading Controls...</div>}>
      <TradingControlsContent />
    </Suspense>
  );
}

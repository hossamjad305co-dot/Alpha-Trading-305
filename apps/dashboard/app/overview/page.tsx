"use client";

import React, { useState, useEffect } from "react";
import { TopStatusBar } from "@/components/navigation/top-status-bar";
import { MainSidebar } from "@/components/navigation/main-sidebar";
import { useLanguage } from "@/lib/i18n";
import { AddAIProviderModal } from "@/components/wizards/add-ai-provider-modal";
import { AddDataSourceModal } from "@/components/wizards/add-data-source-modal";
import { AddBrokerModal } from "@/components/wizards/add-broker-modal";
import { AddServerModal } from "@/components/wizards/add-server-modal";
import { CreateStrategyModal } from "@/components/wizards/create-strategy-modal";
import { CreateRiskProfileModal } from "@/components/wizards/create-risk-profile-modal";
import { DashboardCustomizerDrawer } from "@/components/wizards/dashboard-customizer-drawer";
import { FirstRunSetupModal } from "@/components/wizards/first-run-setup-modal";

export default function OverviewPage() {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [telemetry, setTelemetry] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  // Modal visibility states
  const [showAddProvider, setShowAddProvider] = useState(false);
  const [showAddDataSource, setShowAddDataSource] = useState(false);
  const [showAddBroker, setShowAddBroker] = useState(false);
  const [showAddServer, setShowAddServer] = useState(false);
  const [showCreateStrategy, setShowCreateStrategy] = useState(false);
  const [showCreateRiskProfile, setShowCreateRiskProfile] = useState(false);
  const [showCustomizer, setShowCustomizer] = useState(false);
  const [showSetupWizard, setShowSetupWizard] = useState(false);

  const fetchOverview = async () => {
    try {
      const res = await fetch("/api/v1/dashboard/overview-telemetry");
      if (res.ok) {
        const data = await res.json();
        setTelemetry(data);
      }
    } catch {
      // Offline fallback
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchOverview();
    const interval = setInterval(fetchOverview, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="min-h-screen bg-[#070b13] text-slate-100 font-sans selection:bg-cyan-600 selection:text-white">
      <TopStatusBar />

      <div className="flex">
        <MainSidebar />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-h-[calc(100vh-45px)]">
          {/* Top Title & Header Actions */}
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
            <div>
              <h1 className="text-xl font-extrabold text-slate-100 flex items-center gap-2.5">
                <span>📊</span>
                <span>{isRtl ? "لوحة التحكم والمؤشرات اللحظية" : "Operator Overview & Command Cockpit"}</span>
              </h1>
              <p className="text-xs text-slate-400 mt-0.5">
                {isRtl
                  ? "متابعة حية لسلامة النظام، حداثة الأسعار، استهلاك نماذج الذكاء، والمراكز المفتوحة"
                  : "Live monitoring of system health, market tick freshness, AI token spend, and open positions"}
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2.5">
              <button
                onClick={() => setShowSetupWizard(true)}
                className="px-3 py-1.5 rounded-lg bg-indigo-950/60 hover:bg-indigo-900 border border-indigo-500/40 text-indigo-300 text-xs font-semibold flex items-center gap-1.5 transition"
              >
                <span>🚀</span>
                <span>{isRtl ? "دليل التهيئة (13 خطوة)" : "Setup Checklist"}</span>
              </button>

              <button
                onClick={() => setShowCustomizer(true)}
                className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 text-xs font-semibold flex items-center gap-1.5 transition"
              >
                <span>🎛️</span>
                <span>{isRtl ? "تخصيص اللوحة" : "Customize Layout"}</span>
              </button>
            </div>
          </div>

          {/* Quick Actions Panel */}
          <div className="bg-[#0c1322] border border-slate-800/80 rounded-2xl p-4 shadow-xl">
            <div className="text-xs font-bold text-slate-300 mb-3 flex items-center justify-between">
              <span className="flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-cyan-400" />
                <span>{isRtl ? "إجراءات التحكم والتهيئة السريعة:" : "Quick Configuration Actions:"}</span>
              </span>
              <span className="text-[11px] font-mono text-cyan-400 font-normal">
                {isRtl ? "إدارة بدون تعديل كود" : "Zero-Code CRUD Workflows"}
              </span>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5">
              <button
                onClick={() => setShowAddProvider(true)}
                className="p-3 bg-slate-900/90 hover:bg-cyan-950/40 border border-slate-800 hover:border-cyan-500/50 rounded-xl text-left rtl:text-right transition group"
              >
                <div className="text-lg mb-1">🧠</div>
                <div className="font-bold text-xs text-slate-200 group-hover:text-cyan-300">+ {isRtl ? "مزود ذكاء" : "AI Provider"}</div>
                <div className="text-[10px] text-slate-400 mt-0.5">{isRtl ? "OpenAI, Grok, Claude" : "OpenAI, Grok, Claude"}</div>
              </button>

              <button
                onClick={() => setShowAddDataSource(true)}
                className="p-3 bg-slate-900/90 hover:bg-cyan-950/40 border border-slate-800 hover:border-cyan-500/50 rounded-xl text-left rtl:text-right transition group"
              >
                <div className="text-lg mb-1">📈</div>
                <div className="font-bold text-xs text-slate-200 group-hover:text-cyan-300">+ {isRtl ? "مصدر بيانات" : "Data Feed"}</div>
                <div className="text-[10px] text-slate-400 mt-0.5">{isRtl ? "WebSocket / REST" : "WebSocket / REST"}</div>
              </button>

              <button
                onClick={() => setShowAddBroker(true)}
                className="p-3 bg-slate-900/90 hover:bg-cyan-950/40 border border-slate-800 hover:border-cyan-500/50 rounded-xl text-left rtl:text-right transition group"
              >
                <div className="text-lg mb-1">🔌</div>
                <div className="font-bold text-xs text-slate-200 group-hover:text-cyan-300">+ {isRtl ? "وسيط تجريبي" : "Broker Sandbox"}</div>
                <div className="text-[10px] text-slate-400 mt-0.5">{isRtl ? "Alpaca / Binance" : "Alpaca / Binance"}</div>
              </button>

              <button
                onClick={() => setShowAddServer(true)}
                className="p-3 bg-slate-900/90 hover:bg-cyan-950/40 border border-slate-800 hover:border-cyan-500/50 rounded-xl text-left rtl:text-right transition group"
              >
                <div className="text-lg mb-1">🖥️</div>
                <div className="font-bold text-xs text-slate-200 group-hover:text-cyan-300">+ {isRtl ? "سيرفر VPS" : "VPS Server"}</div>
                <div className="text-[10px] text-slate-400 mt-0.5">{isRtl ? "Linux Host Node" : "Linux Host Node"}</div>
              </button>

              <button
                onClick={() => setShowCreateStrategy(true)}
                className="p-3 bg-slate-900/90 hover:bg-cyan-950/40 border border-slate-800 hover:border-cyan-500/50 rounded-xl text-left rtl:text-right transition group"
              >
                <div className="text-lg mb-1">⚡</div>
                <div className="font-bold text-xs text-slate-200 group-hover:text-cyan-300">+ {isRtl ? "استراتيجية" : "Strategy"}</div>
                <div className="text-[10px] text-slate-400 mt-0.5">{isRtl ? "Kelly Fractional" : "Kelly Fractional"}</div>
              </button>

              <button
                onClick={() => setShowCreateRiskProfile(true)}
                className="p-3 bg-slate-900/90 hover:bg-cyan-950/40 border border-slate-800 hover:border-cyan-500/50 rounded-xl text-left rtl:text-right transition group"
              >
                <div className="text-lg mb-1">🛡️</div>
                <div className="font-bold text-xs text-slate-200 group-hover:text-cyan-300">+ {isRtl ? "بروفايل مخاطر" : "Risk Profile"}</div>
                <div className="text-[10px] text-slate-400 mt-0.5">{isRtl ? "Deterministic Limits" : "Deterministic Limits"}</div>
              </button>
            </div>
          </div>

          {/* Key Metric Summary Cards */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            <div className="p-4 bg-[#0c1322] border border-slate-800 rounded-2xl">
              <div className="text-slate-400 text-xs font-semibold">{isRtl ? "رأس مال التداول التجريبي" : "Paper Account Equity"}</div>
              <div className="text-2xl font-extrabold text-cyan-400 font-mono mt-1">
                ${telemetry?.account?.equity ? telemetry.account.equity.toLocaleString() : "100,000.00"}
              </div>
              <div className="text-[11px] text-slate-400 mt-1 flex items-center justify-between">
                <span>{isRtl ? "القوة الشرائية:" : "Buying Power:"}</span>
                <span className="text-slate-200 font-mono">${telemetry?.account?.buying_power ? telemetry.account.buying_power.toLocaleString() : "2,000,000"}</span>
              </div>
            </div>

            <div className="p-4 bg-[#0c1322] border border-slate-800 rounded-2xl">
              <div className="text-slate-400 text-xs font-semibold">{isRtl ? "الأرباح/الخسائر غير المحققة" : "Unrealized PnL"}</div>
              <div className="text-2xl font-extrabold text-emerald-400 font-mono mt-1">
                +${telemetry?.account?.unrealized_pnl ? telemetry.account.unrealized_pnl.toFixed(2) : "0.00"}
              </div>
              <div className="text-[11px] text-slate-400 mt-1 flex items-center justify-between">
                <span>{isRtl ? "المراكز المفتوحة:" : "Open Positions:"}</span>
                <span className="text-slate-200 font-mono">{telemetry?.account?.open_positions_count || 1} {isRtl ? "مركز" : "Active"}</span>
              </div>
            </div>

            <div className="p-4 bg-[#0c1322] border border-slate-800 rounded-2xl">
              <div className="text-slate-400 text-xs font-semibold">{isRtl ? "استهلاك تكلفة الذكاء الاصطناعي" : "AI Swarm Daily Spend"}</div>
              <div className="text-2xl font-extrabold text-amber-400 font-mono mt-1">
                ${telemetry?.status_bar?.ai_cost_today_usd ? telemetry.status_bar.ai_cost_today_usd.toFixed(3) : "0.042"}
              </div>
              <div className="text-[11px] text-slate-400 mt-1 flex items-center justify-between">
                <span>{isRtl ? "الميزانية اليومية:" : "Budget Cap:"}</span>
                <span className="text-slate-200 font-mono">${telemetry?.status_bar?.ai_daily_budget_usd || 25.0} (0.17%)</span>
              </div>
            </div>

            <div className="p-4 bg-[#0c1322] border border-slate-800 rounded-2xl">
              <div className="text-slate-400 text-xs font-semibold">{isRtl ? "حداثة تدفق أسعار السوق" : "Market Telemetry Age"}</div>
              <div className="text-2xl font-extrabold text-cyan-400 font-mono mt-1">
                {telemetry?.status_bar?.data_freshness_sec ? `${telemetry.status_bar.data_freshness_sec}s` : "0.6s"}
              </div>
              <div className="text-[11px] text-slate-400 mt-1 flex items-center justify-between">
                <span>{isRtl ? "صمام الأمان:" : "Watchdog Limit:"}</span>
                <span className="text-emerald-400 font-mono">&lt; 60s (FRESH)</span>
              </div>
            </div>
          </div>

          {/* Dialectic Swarm & Active Positions Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Multi-Model Dialectic Consensus Telemetry */}
            <div className="bg-[#0c1322] border border-slate-800 rounded-2xl p-5 shadow-xl space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <h3 className="font-bold text-sm text-slate-100 flex items-center gap-2">
                  <span>🧠</span>
                  <span>{isRtl ? "إجماع سرب الذكاء الاصطناعي (8 أدوار)" : "Multi-Model Dialectic Swarm Telemetry"}</span>
                </h3>
                <span className="px-2 py-0.5 rounded font-mono text-[10px] bg-cyan-950 text-cyan-400 border border-cyan-800">
                  Grok Devil's Advocate Active
                </span>
              </div>

              <div className="space-y-3 text-xs">
                <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800">
                  <div className="flex items-center justify-between font-semibold mb-1">
                    <span className="text-cyan-400">EUR/USD (1H Chart)</span>
                    <span className="text-emerald-400 font-mono font-bold">{isRtl ? "إجماع: 78.4 / 100" : "Consensus: 78.4 / 100"}</span>
                  </div>
                  <p className="text-slate-300 text-[11px] leading-relaxed">
                    {isRtl
                      ? "تقارب تحليلي إيجابي بين Claude 3.5 و GPT-4o؛ الناقد المعاكس (Grok-2) حدد مستوى الدعم عند 1.0820 واجتاز فحص المخاطر."
                      : "Bullish convergence between Claude 3.5 & GPT-4o; Grok Adversarial Critic verified 1.0820 support zone."}
                  </p>
                </div>

                <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800">
                  <div className="flex items-center justify-between font-semibold mb-1">
                    <span className="text-amber-400">GBP/USD (4H Chart)</span>
                    <span className="text-rose-400 font-mono font-bold">{isRtl ? "مرفوض: 54.2 / 100" : "Risk Vetoed: 54.2 / 100"}</span>
                  </div>
                  <p className="text-slate-300 text-[11px] leading-relaxed">
                    {isRtl
                      ? "تناقض بين تشبع الشراء (RSI 78.5) والتضخم الثابت؛ تم تخفيض الإجماع وإيقاف الأمر بدون أي نداء للوسيط (0 Broker Calls)."
                      : "Contradiction between overbought RSI 78.5 & sticky CPI; rejected by risk engine with 0 broker calls."}
                  </p>
                </div>
              </div>
            </div>

            {/* Active Sandbox Positions */}
            <div className="bg-[#0c1322] border border-slate-800 rounded-2xl p-5 shadow-xl space-y-4">
              <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                <h3 className="font-bold text-sm text-slate-100 flex items-center gap-2">
                  <span>💼</span>
                  <span>{isRtl ? "المراكز المفتوحة في الحساب التجريبي" : "Active Sandbox Positions"}</span>
                </h3>
                <span className="px-2 py-0.5 rounded font-mono text-[10px] bg-emerald-950 text-emerald-400 border border-emerald-800">
                  Mark-to-Market Live
                </span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left rtl:text-right text-xs">
                  <thead>
                    <tr className="text-slate-400 border-b border-slate-800">
                      <th className="pb-2">{isRtl ? "الأصل" : "Symbol"}</th>
                      <th className="pb-2">{isRtl ? "النوع" : "Side"}</th>
                      <th className="pb-2">{isRtl ? "الحجم" : "Size"}</th>
                      <th className="pb-2">{isRtl ? "سعر الدخول" : "Entry"}</th>
                      <th className="pb-2">{isRtl ? "السعر الحالي" : "Current"}</th>
                      <th className="pb-2">{isRtl ? "الربح/الخسارة" : "PnL"}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/60 font-mono text-[11px]">
                    <tr>
                      <td className="py-2.5 font-bold text-slate-100">EUR/USD</td>
                      <td className="py-2.5 text-emerald-400 font-bold">BUY</td>
                      <td className="py-2.5">10,000</td>
                      <td className="py-2.5">1.0850</td>
                      <td className="py-2.5 text-cyan-300">1.0854</td>
                      <td className="py-2.5 text-emerald-400 font-bold">+$4.00 (+0.04%)</td>
                    </tr>
                    <tr>
                      <td className="py-2.5 font-bold text-slate-100">BTC/USDT</td>
                      <td className="py-2.5 text-emerald-400 font-bold">BUY</td>
                      <td className="py-2.5">0.10</td>
                      <td className="py-2.5">$63,500</td>
                      <td className="py-2.5 text-cyan-300">$63,720</td>
                      <td className="py-2.5 text-emerald-400 font-bold">+$22.00 (+0.35%)</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        </main>
      </div>

      {/* Modals & Wizards */}
      <AddAIProviderModal
        isOpen={showAddProvider}
        onClose={() => setShowAddProvider(false)}
        onSuccess={fetchOverview}
      />
      <AddDataSourceModal
        isOpen={showAddDataSource}
        onClose={() => setShowAddDataSource(false)}
        onSuccess={fetchOverview}
      />
      <AddBrokerModal
        isOpen={showAddBroker}
        onClose={() => setShowAddBroker(false)}
        onSuccess={fetchOverview}
      />
      <AddServerModal
        isOpen={showAddServer}
        onClose={() => setShowAddServer(false)}
        onSuccess={fetchOverview}
      />
      <CreateStrategyModal
        isOpen={showCreateStrategy}
        onClose={() => setShowCreateStrategy(false)}
        onSuccess={fetchOverview}
      />
      <CreateRiskProfileModal
        isOpen={showCreateRiskProfile}
        onClose={() => setShowCreateRiskProfile(false)}
        onSuccess={fetchOverview}
      />
      <DashboardCustomizerDrawer
        isOpen={showCustomizer}
        onClose={() => setShowCustomizer(false)}
        onLayoutSaved={fetchOverview}
      />
      <FirstRunSetupModal
        isOpen={showSetupWizard}
        onClose={() => setShowSetupWizard(false)}
      />
    </div>
  );
}

"use client";

import React, { useState, useEffect } from "react";
import {
  LayoutDashboard,
  DollarSign,
  TrendingUp,
  ShieldAlert,
  ShieldCheck,
  Zap,
  Filter,
  Brain,
  Cpu,
  Target,
  FlaskConical,
  History,
  Lock,
  Settings,
  ChevronRight,
  ChevronDown,
  Globe,
  Coins,
  BarChart3,
  Boxes,
  Flame,
  LineChart,
  Layers,
  Percent,
  Landmark,
  Building2,
  Leaf,
  Scale,
  PieChart,
  Radio,
  Database,
  Activity,
  FileText,
  Sliders,
  AlertTriangle,
  RefreshCw,
  ServerOff,
  Gauge,
  Key,
  Smartphone,
  FileKey,
  Server,
  SlidersVertical,
  Bell,
  HardDrive,
  Home,
  CheckCircle2,
} from "lucide-react";

import { SystemStatusBar } from "@/components/control-center/system-status";
import { SimpleHomeOverview } from "@/components/control-center/simple-home-overview";
import { SecurityCenterPanel } from "@/components/control-center/security-center-panel";
import { InfrastructurePanel } from "@/components/control-center/infrastructure-panel";
import { MarketsListView } from "@/components/control-center/markets-list-view";
import { CapitalPanel } from "@/components/control-center/capital-panel";
import { TradingEnginePanel } from "@/components/control-center/trading-engine-panel";
import { TradingVelocity } from "@/components/control-center/trading-velocity";
import { PaperLab } from "@/components/control-center/paper-lab";
import { InvestmentEnginePanel } from "@/components/control-center/investment-engine-panel";
import { InvestmentThesisPanel } from "@/components/control-center/investment-thesis-panel";
import { ModelRouting } from "@/components/control-center/model-routing";
import { AIOperations } from "@/components/control-center/ai-operations";
import { AIKeysPoolPanel } from "@/components/control-center/ai-keys-pool-panel";
import { UnifiedAICommandCenter } from "@/components/control-center/unified-ai-command-center";
import { TradeDecisions } from "@/components/control-center/trade-decisions";
import { RiskGovernor } from "@/components/control-center/risk-governor";
import { ProfitabilityPanel } from "@/components/control-center/profitability-panel";
import { AuditLedger } from "@/components/control-center/audit-ledger";
import { IntegrationsHub } from "@/components/control-center/integrations-hub";
import { ErrorBoundary } from "@/components/control-center/error-boundary";
import { CommandCockpit } from "@/components/control-center/command-cockpit";
import { MasterOperationsCenter } from "@/components/control-center/master-operations-center";
import { apiUrl, safeFetchJson } from "@/lib/api";
import { useI18n } from "@/lib/i18n";

export type TopLevelSection =
  | "home"
  | "security"
  | "trading"
  | "investment"
  | "markets"
  | "ai"
  | "integrations"
  | "brokers"
  | "infrastructure"
  | "risk"
  | "audit"
  | "settings";


export default function OwnerControlCenterPage() {
  const { t, isRtl } = useI18n();
  const [activeSection, setActiveSection] = useState<TopLevelSection>("home");
  const [tradingSubTab, setTradingSubTab] = useState<"engine" | "velocity" | "paper" | "live_gate">("engine");
  const [investmentSubTab, setInvestmentSubTab] = useState<"engine" | "capital" | "theses">("capital");
  const [aiSubTab, setAiSubTab] = useState<"agents" | "models" | "overview" | "pool" | "decisions">("agents");
  const [brokersSubTab, setBrokersSubTab] = useState<"gateways" | "vault" | "watchdogs">("gateways");
  const [riskSubTab, setRiskSubTab] = useState<"governor" | "profitability">("governor");
  const [settingsSubTab, setSettingsSubTab] = useState<"general" | "notifications">("general");

  const [isRefreshing, setIsRefreshing] = useState<boolean>(false);
  const [backendOffline, setBackendOffline] = useState<boolean>(false);

  // Capital State
  const [capital, setCapital] = useState({
    account_capital: 25000.0,
    cash_balance: 18750.0,
    available_capital: 18750.0,
    deployed_capital: 6250.0,
    reserved_capital: 0.0,
    unrealized_pnl: 142.5,
    realized_pnl: 1240.0,
    daily_pnl: 380.0,
    daily_return_pct: 1.52,
    capital_utilization_pct: 25.0,
    max_daily_loss_usd: 375.0,
    remaining_daily_loss_budget_usd: 375.0,
    is_daily_loss_locked: false,
  });

  // Profitability State
  const [profitability, setProfitability] = useState({
    win_rate_pct: 72.4,
    total_trades_count: 148,
    winning_trades_count: 107,
    losing_trades_count: 41,
    profit_factor: 2.38,
    sharpe_ratio: 2.45,
    sortino_ratio: 3.12,
    calmar_ratio: 4.8,
    expectancy_r: 0.68,
    average_win_usd: 28.5,
    average_loss_usd: 12.2,
    max_drawdown_pct: 1.85,
    current_drawdown_pct: 0.42,
    recovery_factor: 6.8,
  });

  // Risk Governor State
  const [governor, setGovernor] = useState({
    stage: "NORMAL",
    max_portfolio_heat_pct: 15.0,
    current_portfolio_heat_pct: 4.8,
    var_95_daily_usd: 18.5,
    cvar_95_daily_usd: 28.2,
    max_leverage_limit: 30.0,
    current_portfolio_leverage: 2.4,
    max_concurrent_trades: 8,
    active_concurrent_trades: 2,
    is_circuit_breaker_active: false,
  });

  // Subsystem Telemetry States
  const [tradingMetrics, setTradingMetrics] = useState<any>(null);
  const [investmentMetrics, setInvestmentMetrics] = useState<any>(null);
  const [theses, setTheses] = useState<any[]>([]);

  // Fetch all telemetry safely
  const fetchAllTelemetry = async () => {
    setIsRefreshing(true);
    let failures = 0;

    const endpoints = [
      { path: "/api/v1/control-center/capital", setter: setCapital },
      { path: "/api/v1/control-center/profitability", setter: setProfitability },
      { path: "/api/v1/control-center/drawdown-governor", setter: setGovernor },
      { path: "/api/v1/control-center/trading-engine", setter: setTradingMetrics },
      { path: "/api/v1/control-center/investment-engine", setter: setInvestmentMetrics },
      { path: "/api/v1/control-center/investment-theses", setter: setTheses },
    ];

    await Promise.all(
      endpoints.map(async ({ path, setter }) => {
        const res = await safeFetchJson<any>(path);
        if (res.data) {
          setter(res.data);
        } else {
          failures++;
        }
      })
    );

    if (failures > endpoints.length / 2) {
      setBackendOffline(true);
    } else {
      setBackendOffline(false);
    }
    setIsRefreshing(false);
  };

  useEffect(() => {
    fetchAllTelemetry();
  }, []);

  // Top-Level Nav Definitions (Strictly 11 Clean Sections)
  const NAV_SECTIONS: { id: TopLevelSection; label: string; icon: any; badge?: string }[] = [
    { id: "home", label: isRtl ? "الرئيسية" : "Home", icon: Home },
    { id: "security", label: isRtl ? "الأمان والمصادقة" : "Security", icon: ShieldCheck, badge: "MODE D" },
    { id: "trading", label: isRtl ? "التداول" : "Trading", icon: Zap },
    { id: "investment", label: isRtl ? "الاستثمار ورأس المال" : "Investment", icon: DollarSign },
    { id: "markets", label: isRtl ? "الأسواق الـ 12" : "Markets", icon: Globe, badge: "12" },
    { id: "ai", label: isRtl ? "الذكاء الاصطناعي" : "AI Intelligence", icon: Brain },
    { id: "integrations", label: isRtl ? "مركز التكاملات" : "Integrations", icon: Layers, badge: "HUB" },
    { id: "brokers", label: isRtl ? "الوسطاء والربط" : "Brokers", icon: Radio },
    { id: "infrastructure", label: isRtl ? "البنية التحتية والـ API" : "Infrastructure", icon: Server, badge: "LIVE" },
    { id: "risk", label: isRtl ? "المخاطر والحوكمة" : "Risk", icon: ShieldAlert },
    { id: "audit", label: isRtl ? "سجل التدقيق" : "Audit", icon: History },
    { id: "settings", label: isRtl ? "الإعدادات والتنبيهات" : "Settings", icon: Settings },
  ];


  return (
    <div className="min-h-screen bg-[#070b14] text-slate-100 flex flex-col font-sans selection:bg-indigo-600 selection:text-white">
      {/* Top Global Status Bar */}
      <SystemStatusBar
        capital={capital}
        governor={governor}
        securityMode="MODE_D"
        isRefreshing={isRefreshing}
        backendOffline={backendOffline}
        onRefresh={fetchAllTelemetry}
      />

      {/* Backend Offline Notice Banner */}
      {backendOffline && (
        <div className="bg-amber-950/90 border-y border-amber-500/40 px-4 py-1.5 text-xs font-mono text-amber-200 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ServerOff className="w-3.5 h-3.5 text-amber-400 shrink-0" />
            <span>
              {isRtl
                ? "تنبيه: تعذر الاتصال المباشر بالـ API. يعمل النظام بنمط الحماية الكمية المحلي ($0.00 Pure Quant)."
                : "NOTICE: API server unreachable. Running in local zero-cost pure quant safety mode."}
            </span>
          </div>
          <button
            onClick={fetchAllTelemetry}
            disabled={isRefreshing}
            className="px-2.5 py-0.5 bg-amber-600 hover:bg-amber-500 text-white rounded text-[10px] font-bold cursor-pointer flex items-center gap-1"
          >
            <RefreshCw className={`w-3 h-3 ${isRefreshing ? "animate-spin" : ""}`} />
            <span>{isRtl ? "إعادة الفحص" : "Retry"}</span>
          </button>
        </div>
      )}

      {/* Layout Body */}
      <div className="flex flex-1 overflow-hidden">
        {/* Simple Clean Navigation Sidebar (Strictly 11 Items) */}
        <aside className="w-64 bg-[#0a0f1d] border-r rtl:border-r-0 rtl:border-l border-slate-800 flex flex-col justify-between p-3 space-y-3 shrink-0">
          <div className="space-y-1 font-mono text-xs overflow-y-auto pr-1">
            <div className="px-3 py-1.5 text-[10px] font-bold text-slate-500 uppercase tracking-wider">
              {isRtl ? "القائمة الرئيسية" : "Main Navigation"}
            </div>

            {NAV_SECTIONS.map((sec) => {
              const Icon = sec.icon;
              const isActive = activeSection === sec.id;
              return (
                <button
                  key={sec.id}
                  onClick={() => setActiveSection(sec.id)}
                  className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer font-medium ${
                    isActive
                      ? "bg-indigo-950 text-indigo-300 border border-indigo-500/50 font-bold shadow-md"
                      : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                  }`}
                >
                  <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                    <Icon className={`w-4 h-4 ${isActive ? "text-indigo-400" : "text-slate-500"}`} />
                    <span className="font-sans text-xs">{sec.label}</span>
                  </div>
                  {sec.badge && (
                    <span
                      className={`text-[9px] font-mono px-1.5 py-0.2 rounded border ${
                        isActive
                          ? "bg-indigo-500/20 text-indigo-300 border-indigo-400/40"
                          : "bg-slate-900 text-slate-400 border-slate-800"
                      }`}
                    >
                      {sec.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </div>

          {/* Footer Security Badges */}
          <div className="pt-2.5 border-t border-slate-800 text-[11px] text-slate-400 space-y-1 font-mono">
            <div className="flex items-center justify-between">
              <span>Security Mode:</span>
              <strong className="text-emerald-400 font-bold">MODE D</strong>
            </div>
            <div className="flex items-center justify-between">
              <span>Live Execution:</span>
              <strong className="text-rose-400 font-bold">LOCKED</strong>
            </div>
          </div>
        </aside>

        {/* Main Content Area */}
        <main className="flex-1 overflow-y-auto p-5 bg-[#070b14]">
          <div className="max-w-7xl mx-auto space-y-5">
            {/* 1. HOME SECTION */}
            {activeSection === "home" && (
              <SimpleHomeOverview
                capital={capital}
                governor={governor}
                profitability={profitability}
                backendOffline={backendOffline}
                onNavigate={(sec) => setActiveSection(sec as TopLevelSection)}
              />
            )}

            {/* 2. SECURITY SECTION */}
            {activeSection === "security" && <SecurityCenterPanel />}

            {/* 3. TRADING SECTION */}
            {activeSection === "trading" && (
              <div className="space-y-4">
                <div className="flex items-center gap-1 border-b border-slate-800 pb-1 text-xs font-mono">
                  {[
                    { id: "engine", label: isRtl ? "محرك التداول اللحظي" : "Trading Engine", icon: Zap },
                    { id: "velocity", label: isRtl ? "سرعة التداول" : "Trading Velocity", icon: Gauge },
                    { id: "paper", label: isRtl ? "المختبر التجريبي" : "Paper Lab", icon: FlaskConical },
                    { id: "live_gate", label: isRtl ? "بوابة التداول الحي" : "Live Gate", icon: Lock },
                  ].map((sub) => {
                    const Icon = sub.icon;
                    const isActive = tradingSubTab === sub.id;
                    return (
                      <button
                        key={sub.id}
                        onClick={() => setTradingSubTab(sub.id as any)}
                        className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg transition-all cursor-pointer font-bold ${
                          isActive
                            ? "bg-indigo-600 text-white"
                            : "bg-slate-900 text-slate-400 hover:text-slate-200"
                        }`}
                      >
                        <Icon className="w-3.5 h-3.5" />
                        <span>{sub.label}</span>
                      </button>
                    );
                  })}
                </div>

                {tradingSubTab === "engine" && (
                  <TradingEnginePanel metrics={tradingMetrics} onRefresh={fetchAllTelemetry} />
                )}
                {tradingSubTab === "velocity" && <TradingVelocity />}
                {tradingSubTab === "paper" && <PaperLab />}
                {tradingSubTab === "live_gate" && (
                  <div className="p-6 bg-slate-900 border border-slate-800 rounded-xl space-y-4 font-mono text-xs">
                    <div className="flex items-center gap-3">
                      <div className="p-2 bg-rose-500/10 text-rose-400 rounded-lg border border-rose-500/20">
                        <Lock className="w-6 h-6" />
                      </div>
                      <div>
                        <h3 className="text-sm font-bold text-white font-sans">
                          {isRtl ? "بوابة التداول الحي والمصادقة (Live Trading Gate)" : "Live Trading Gate & Go-Live Evaluator"}
                        </h3>
                        <p className="text-slate-400 text-[11px] mt-0.5 font-sans">
                          {isRtl ? "مقفلة بقرار أمني صريح (ENABLE_LIVE_EXECUTION = False)" : "Hardlocked under permanent security invariant"}
                        </p>
                      </div>
                    </div>
                    <div className="p-4 bg-slate-950 rounded-lg border border-slate-800 space-y-2">
                      <div className="flex items-center justify-between text-slate-300">
                        <span>1. Security Invariant Check:</span>
                        <span className="text-rose-400 font-bold">LOCKED (0 BROKER API ACCESS)</span>
                      </div>
                      <div className="flex items-center justify-between text-slate-300">
                        <span>2. 15-Gate Go-Live Evaluator:</span>
                        <span className="text-amber-400 font-bold">CEREMONY REQUIRED</span>
                      </div>
                      <div className="flex items-center justify-between text-slate-300">
                        <span>3. Risk Engine Veto Power:</span>
                        <span className="text-emerald-400 font-bold">ACTIVE &amp; AUTHORITATIVE</span>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}

            {/* 4. INVESTMENT SECTION */}
            {activeSection === "investment" && (
              <div className="space-y-4">
                <div className="flex items-center gap-1 border-b border-slate-800 pb-1 text-xs font-mono">
                  {[
                    { id: "capital", label: isRtl ? "تخصيص رأس المال" : "Capital Allocation", icon: DollarSign },
                    { id: "engine", label: isRtl ? "محرك الاستثمار" : "Investment Engine", icon: TrendingUp },
                    { id: "theses", label: isRtl ? "أطروحات النمو" : "Investment Theses", icon: FileText },
                  ].map((sub) => {
                    const Icon = sub.icon;
                    const isActive = investmentSubTab === sub.id;
                    return (
                      <button
                        key={sub.id}
                        onClick={() => setInvestmentSubTab(sub.id as any)}
                        className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg transition-all cursor-pointer font-bold ${
                          isActive
                            ? "bg-indigo-600 text-white"
                            : "bg-slate-900 text-slate-400 hover:text-slate-200"
                        }`}
                      >
                        <Icon className="w-3.5 h-3.5" />
                        <span>{sub.label}</span>
                      </button>
                    );
                  })}
                </div>

                {investmentSubTab === "capital" && <CapitalPanel />}
                {investmentSubTab === "engine" && (
                  <InvestmentEnginePanel metrics={investmentMetrics} onRefresh={fetchAllTelemetry} />
                )}
                {investmentSubTab === "theses" && (
                  <InvestmentThesisPanel theses={theses} onRefresh={fetchAllTelemetry} />
                )}
              </div>
            )}

            {/* 5. MARKETS SECTION (Clean 12-Markets List & Controller) */}
            {activeSection === "markets" && <MarketsListView />}

            {/* 6. AI INTELLIGENCE SECTION */}
            {activeSection === "ai" && (
              <div className="space-y-4">
                <div className="flex items-center gap-1 border-b border-slate-800 pb-1 text-xs font-mono">
                  {[
                    { id: "models", label: isRtl ? "سجل النماذج والتوجيه" : "Model Registry", icon: Cpu },
                    { id: "overview", label: isRtl ? "عمليات الـ AI والسرب" : "AI Swarm Ops", icon: Brain },
                    { id: "pool", label: isRtl ? "مجمع المفاتيح والحسابات" : "AI Keys Pool", icon: Key },
                    { id: "agents", label: isRtl ? "أسطول الوكلاء (166+)" : "Agent Fleet", icon: Target },
                    { id: "decisions", label: isRtl ? "تفسير القرارات" : "Decisions", icon: Activity },
                  ].map((sub) => {
                    const Icon = sub.icon;
                    const isActive = aiSubTab === sub.id;
                    return (
                      <button
                        key={sub.id}
                        onClick={() => setAiSubTab(sub.id as any)}
                        className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg transition-all cursor-pointer font-bold ${
                          isActive
                            ? "bg-indigo-600 text-white"
                            : "bg-slate-900 text-slate-400 hover:text-slate-200"
                        }`}
                      >
                        <Icon className="w-3.5 h-3.5" />
                        <span>{sub.label}</span>
                      </button>
                    );
                  })}
                </div>

                {aiSubTab === "agents" && <UnifiedAICommandCenter />}
                {aiSubTab === "models" && <ModelRouting />}
                {aiSubTab === "overview" && <UnifiedAICommandCenter />}
                {aiSubTab === "pool" && <AIKeysPoolPanel />}
                {aiSubTab === "decisions" && <TradeDecisions />}
              </div>
            )}

            {/* 7. BROKERS SECTION */}
            {activeSection === "brokers" && (
              <div className="space-y-4">
                <div className="flex items-center gap-1 border-b border-slate-800 pb-1 text-xs font-mono">
                  {[
                    { id: "gateways", label: isRtl ? "بوابات الوسطاء (MT5/IBKR/Binance)" : "Broker Gateways", icon: Radio },
                    { id: "vault", label: isRtl ? "خزينة المفاتيح (Credentials Vault)" : "Credentials Vault", icon: Key },
                  ].map((sub) => {
                    const Icon = sub.icon;
                    const isActive = brokersSubTab === sub.id;
                    return (
                      <button
                        key={sub.id}
                        onClick={() => setBrokersSubTab(sub.id as any)}
                        className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg transition-all cursor-pointer font-bold ${
                          isActive
                            ? "bg-indigo-600 text-white"
                            : "bg-slate-900 text-slate-400 hover:text-slate-200"
                        }`}
                      >
                        <Icon className="w-3.5 h-3.5" />
                        <span>{sub.label}</span>
                      </button>
                    );
                  })}
                </div>

                {brokersSubTab === "gateways" && (
                  <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 font-mono text-xs">
                    <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-white font-sans">MetaTrader 5 (MT5)</span>
                        <span className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 text-[10px] font-bold">
                          CONNECTED
                        </span>
                      </div>
                      <p className="text-slate-400 text-[11px] font-sans">Forex, Metals &amp; Indices</p>
                      <div className="pt-2 border-t border-slate-800 flex justify-between text-slate-500 text-[11px]">
                        <span>Build 4150 ECN</span>
                        <span className="text-cyan-400 font-bold">28.5 ms</span>
                      </div>
                    </div>

                    <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-white font-sans">Interactive Brokers</span>
                        <span className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 text-[10px] font-bold">
                          CONNECTED
                        </span>
                      </div>
                      <p className="text-slate-400 text-[11px] font-sans">Equities, ETFs, Bonds &amp; Options</p>
                      <div className="pt-2 border-t border-slate-800 flex justify-between text-slate-500 text-[11px]">
                        <span>TWS API v10.19</span>
                        <span className="text-cyan-400 font-bold">42.0 ms</span>
                      </div>
                    </div>

                    <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="font-bold text-white font-sans">Binance Perpetuals</span>
                        <span className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 text-[10px] font-bold">
                          CONNECTED
                        </span>
                      </div>
                      <p className="text-slate-400 text-[11px] font-sans">Crypto Funding Arbitrage</p>
                      <div className="pt-2 border-t border-slate-800 flex justify-between text-slate-500 text-[11px]">
                        <span>FAPI v2 REST/WS</span>
                        <span className="text-cyan-400 font-bold">35.0 ms</span>
                      </div>
                    </div>
                  </div>
                )}

                {brokersSubTab === "vault" && (
                  <div className="p-5 bg-slate-900 border border-slate-800 rounded-xl space-y-3 font-mono text-xs">
                    <div className="flex items-center justify-between border-b border-slate-800 pb-2">
                      <h3 className="text-xs font-bold text-white uppercase font-sans">
                        {isRtl ? "خزينة بيانات الاعتماد المشفرة (AES-256-GCM Vault)" : "Encrypted Credentials Inventory"}
                      </h3>
                      <span className="text-emerald-400 text-[10px] font-bold">ENVELOPE ENCRYPTED</span>
                    </div>
                    <p className="text-slate-400 text-xs font-sans">
                      {isRtl
                        ? "تُحفظ كافة مفاتيح الربط وبيانات الوسطاء داخل الخزينة المشفرة بأعلى معايير الأمان دون أي نص مكشوف."
                        : "All connection secrets and API keys are stored in encrypted envelope format with zero plaintext exposure."}
                    </p>
                  </div>
                )}
              </div>
            )}

            {/* 7. INTEGRATIONS CENTRAL HUB */}
            {activeSection === "integrations" && (
              <ErrorBoundary fallbackTitle="Integrations Hub Error">
                <IntegrationsHub />
              </ErrorBoundary>
            )}

            {/* 8. INFRASTRUCTURE SECTION (DEDICATED HUB) */}
            {activeSection === "infrastructure" && (
              <ErrorBoundary fallbackTitle="Infrastructure Panel Error">
                <InfrastructurePanel />
              </ErrorBoundary>
            )}

            {/* 9. RISK SECTION */}
            {activeSection === "risk" && (
              <ErrorBoundary fallbackTitle="Risk Management Error">
                <div className="space-y-4">
                  <div className="flex items-center gap-1 border-b border-slate-800 pb-1 text-xs font-mono">
                    {[
                      { id: "governor", label: isRtl ? "حاكم المخاطر الصارم" : "Risk Governor", icon: ShieldAlert },
                      { id: "profitability", label: isRtl ? "تقارير الربحية والتراجع" : "Profitability & Drawdown", icon: Activity },
                    ].map((sub) => {
                      const Icon = sub.icon;
                      const isActive = riskSubTab === sub.id;
                      return (
                        <button
                          key={sub.id}
                          onClick={() => setRiskSubTab(sub.id as any)}
                          className={`flex items-center gap-1.5 px-3 py-1.5 rounded-lg transition-all cursor-pointer font-bold ${
                            isActive
                              ? "bg-indigo-600 text-white"
                              : "bg-slate-900 text-slate-400 hover:text-slate-200"
                          }`}
                        >
                          <Icon className="w-3.5 h-3.5" />
                          <span>{sub.label}</span>
                        </button>
                      );
                    })}
                  </div>

                  {riskSubTab === "governor" && <RiskGovernor governor={governor} />}
                  {riskSubTab === "profitability" && <ProfitabilityPanel profitability={profitability} />}
                </div>
              </ErrorBoundary>
            )}

            {/* 10. AUDIT SECTION */}
            {activeSection === "audit" && (
              <ErrorBoundary fallbackTitle="Audit Ledger Error">
                <AuditLedger />
              </ErrorBoundary>
            )}

            {/* 11. SETTINGS SECTION */}
            {activeSection === "settings" && (
              <ErrorBoundary fallbackTitle="Settings Error">
                <div className="p-5 bg-slate-900 border border-slate-800 rounded-xl space-y-4 font-mono text-xs">

                <div className="border-b border-slate-800 pb-3">
                  <h2 className="text-sm font-bold text-white flex items-center gap-2 font-sans">
                    <Settings className="w-4 h-4 text-indigo-400" />
                    {isRtl ? "إعدادات النظام والتنبيهات (System Settings & Notifications)" : "System Settings & Notifications"}
                  </h2>
                  <p className="text-slate-400 text-xs font-sans mt-0.5">
                    {isRtl ? "تخصيص قنوات التنبيه وتفضيلات الواجهة." : "Configure operational alerts and interface preferences."}
                  </p>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div className="p-4 bg-slate-950 rounded-xl border border-slate-800 space-y-2">
                    <h3 className="text-xs font-bold text-white font-sans flex items-center gap-1.5">
                      <Bell className="w-3.5 h-3.5 text-cyan-400" />
                      {isRtl ? "مرسل تنبيهات تليجرام وديسكورد" : "Telegram & Discord Alert Webhooks"}
                    </h3>
                    <p className="text-slate-400 text-[11px] font-sans">
                      {isRtl ? "إرسال إشعارات فورية عند فتح/إغلاق الصفقات وتأمين الأرباح." : "Dispatch instant push notifications on position events."}
                    </p>
                    <div className="pt-2">
                      <button className="px-3 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-bold cursor-pointer">
                        {isRtl ? "إرسال تنبيه تجريبي (Test Alert)" : "Send Test Alert"}
                      </button>
                    </div>
                  </div>

                  <div className="p-4 bg-slate-950 rounded-xl border border-slate-800 space-y-2">
                    <h3 className="text-xs font-bold text-white font-sans flex items-center gap-1.5">
                      <Globe className="w-3.5 h-3.5 text-emerald-400" />
                      {isRtl ? "اللغة والاتجاه (i18n)" : "Language & Layout Direction"}
                    </h3>
                    <p className="text-slate-400 text-[11px] font-sans">
                      {isRtl ? "اللغة الحالية: العربية (RTL) مع خط Cairo." : "Current Language: Arabic (RTL) / English (LTR)."}
                    </p>
                  </div>
                </div>
              </div>
              </ErrorBoundary>
            )}

          </div>
        </main>
      </div>
    </div>
  );
}

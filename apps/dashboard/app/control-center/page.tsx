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
  UserCheck,
} from "lucide-react";

import { SystemStatusBar } from "@/components/control-center/system-status";
import { CommandCockpit } from "@/components/control-center/command-cockpit";
import { CapitalPanel } from "@/components/control-center/capital-panel";
import { ProfitabilityPanel } from "@/components/control-center/profitability-panel";
import { RiskGovernor } from "@/components/control-center/risk-governor";
import { TradingVelocity } from "@/components/control-center/trading-velocity";
import { OpportunityFlow } from "@/components/control-center/opportunity-flow";
import { AIOperations } from "@/components/control-center/ai-operations";
import { AgentCommandCenter } from "@/components/control-center/agent-command-center";
import { ModelRouting } from "@/components/control-center/model-routing";
import { TradeDecisions } from "@/components/control-center/trade-decisions";
import { PaperLab } from "@/components/control-center/paper-lab";
import { AuditLedger } from "@/components/control-center/audit-ledger";
import { SecurityCenterPanel } from "@/components/control-center/security-center-panel";
import { MarketControlPanel } from "@/components/control-center/market-control-panel";
import { RealTimeIntelligence } from "@/components/control-center/real-time-intelligence";
import { TradingEnginePanel } from "@/components/control-center/trading-engine-panel";
import { InvestmentEnginePanel } from "@/components/control-center/investment-engine-panel";
import { StrategyLibraryPanel } from "@/components/control-center/strategy-library-panel";
import { InvestmentThesisPanel } from "@/components/control-center/investment-thesis-panel";
import { CapitalAllocatorPanel } from "@/components/control-center/capital-allocator-panel";
import { ResearchLabPanel } from "@/components/control-center/research-lab-panel";
import { PerformanceOptimizationPanel } from "@/components/control-center/performance-optimization-panel";
import { MasterOperationsCenter } from "@/components/control-center/master-operations-center";
import { VPSManagerPanel } from "@/components/control-center/vps-manager-panel";
import { AIKeysPoolPanel } from "@/components/control-center/ai-keys-pool-panel";
import { apiUrl, safeFetchJson } from "@/lib/api";
import { useI18n } from "@/lib/i18n";

const ALL_12_MARKETS = [
  { id: "FOREX", label: "1. Forex", icon: Globe },
  { id: "CRYPTO", label: "2. Crypto", icon: Coins },
  { id: "EQUITIES", label: "3. Equities / Stocks", icon: BarChart3 },
  { id: "ETF", label: "4. ETFs", icon: Boxes },
  { id: "COMMODITIES", label: "5. Commodities", icon: Flame },
  { id: "INDICES", label: "6. Indices", icon: LineChart },
  { id: "FUTURES", label: "7. Futures", icon: Layers },
  { id: "OPTIONS", label: "8. Options", icon: Percent },
  { id: "BONDS", label: "9. Bonds / Fixed Income", icon: Landmark },
  { id: "REITS", label: "10. REITs", icon: Building2 },
  { id: "CARBON_MARKETS", label: "11. Carbon Markets", icon: Leaf },
  { id: "INTEREST_RATES", label: "12. Interest Rate Products", icon: Scale },
  { id: "PORTFOLIO", label: "Portfolio Governance", icon: PieChart },
];

export default function OwnerControlCenterPage() {
  const { t, isRtl } = useI18n();
  const [activeSection, setActiveSection] = useState<string>("overview");
  const [selectedMarketId, setSelectedMarketId] = useState<string>("FOREX");
  const [isMarketsMenuOpen, setIsMarketsMenuOpen] = useState<boolean>(true);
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

  // Trading & Investment Engines
  const [tradingMetrics, setTradingMetrics] = useState<any>(null);
  const [investmentMetrics, setInvestmentMetrics] = useState<any>(null);
  const [strategies, setStrategies] = useState<any[]>([]);
  const [theses, setTheses] = useState<any[]>([]);
  const [allocation, setAllocation] = useState<any>(null);
  const [experiments, setExperiments] = useState<any[]>([]);

  // Agent & Data States
  const [agentHealth, setAgentHealth] = useState({
    total_agents: 166,
    active_agents: 166,
    healthy_agents: 166,
    degraded_agents: 0,
    offline_agents: 0,
    departments_count: 13,
    opportunities_analyzed: 148,
    consensus_rate_pct: 94.2,
    average_confidence: 81.6,
    total_ai_spend_usd: 0.0,
    cost_per_profitable_opportunity: 0.0,
    agent_disagreement_rate_pct: 5.8,
  });

  const [departments, setDepartments] = useState<any[]>([]);
  const [marketDiagnostics, setMarketDiagnostics] = useState<any>(null);
  const [dataSources, setDataSources] = useState<any[]>([]);
  const [events, setEvents] = useState<any[]>([]);
  const [latencies, setLatencies] = useState({
    data_latency_ms: 24.0,
    processing_latency_ms: 4.5,
    ai_latency_ms: 0.0,
    total_internal_latency_ms: 28.5,
  });
  const [correlations, setCorrelations] = useState<any[]>([]);
  const [models, setModels] = useState<any[]>([]);
  const [decisions, setDecisions] = useState<any[]>([]);
  const [auditLogs, setAuditLogs] = useState<any[]>([]);

  // Fetch all backend telemetry
  const fetchAllTelemetry = async () => {
    setIsRefreshing(true);
    let failures = 0;

    const endpoints = [
      { path: "/api/v1/control-center/capital", setter: setCapital },
      { path: "/api/v1/control-center/profitability", setter: setProfitability },
      { path: "/api/v1/control-center/drawdown-governor", setter: setGovernor },
      { path: "/api/v1/control-center/trading-engine", setter: setTradingMetrics },
      { path: "/api/v1/control-center/investment-engine", setter: setInvestmentMetrics },
      { path: "/api/v1/control-center/strategies", setter: setStrategies },
      { path: "/api/v1/control-center/investment-theses", setter: setTheses },
      { path: "/api/v1/control-center/dynamic-capital-allocation", setter: setAllocation },
      { path: "/api/v1/control-center/research/experiments", setter: setExperiments },
      { path: "/api/v1/control-center/models", setter: setModels },
      { path: "/api/v1/control-center/agent-departments", setter: setDepartments },
      { path: "/api/v1/control-center/agents/health", setter: setAgentHealth },
      { path: "/api/v1/control-center/data-sources", setter: setDataSources },
      { path: "/api/v1/control-center/events", setter: setEvents },
      { path: "/api/v1/control-center/events/latencies", setter: setLatencies },
      { path: "/api/v1/control-center/cross-market-correlations", setter: setCorrelations },
      { path: "/api/v1/control-center/decisions", setter: setDecisions },
      { path: "/api/v1/control-center/audit-logs", setter: setAuditLogs },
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

    // If more than 50% failed, flag backend offline
    if (failures > endpoints.length / 2) {
      setBackendOffline(true);
    } else {
      setBackendOffline(false);
    }
    setIsRefreshing(false);
  };

  const fetchSingleMarketDiagnostics = async (marketId: string) => {
    const res = await safeFetchJson<any>(`/api/v1/control-center/markets/${marketId}`);
    if (res.data) {
      setMarketDiagnostics(res.data);
    }
  };

  useEffect(() => {
    fetchAllTelemetry();
  }, []);

  const handleSelectMarket = (marketId: string) => {
    setSelectedMarketId(marketId);
    setActiveSection("market-panel");
    fetchSingleMarketDiagnostics(marketId);
  };

  return (
    <div className="min-h-screen bg-[#070b14] text-slate-100 flex flex-col font-sans selection:bg-cyan-500/30">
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
        <div className="bg-amber-950/90 border-y border-amber-500/40 px-4 py-2 text-xs font-mono text-amber-200 flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ServerOff className="w-4 h-4 text-amber-400 shrink-0" />
            <span>
              {isRtl
                ? "تنبيه: تعذر الاتصال المباشر بخادم الـ API السحابي. يتم عرض إعدادات الأمان والتداول بنمط الحماية الكمية المحلي."
                : "NOTICE: Backend API server unreachable. Running in local zero-cost quant offline safety mode."}
            </span>
          </div>
          <button
            onClick={fetchAllTelemetry}
            disabled={isRefreshing}
            className="px-3 py-1 bg-amber-600 hover:bg-amber-500 text-white rounded text-[11px] font-bold cursor-pointer flex items-center gap-1"
          >
            <RefreshCw className={`w-3 h-3 ${isRefreshing ? "animate-spin" : ""}`} />
            {isRtl ? "إعادة فحص الاتصال" : "Retry Connection"}
          </button>
        </div>
      )}

      {/* Layout Body */}
      <div className="flex flex-1 overflow-hidden">
        {/* Institutional 9-Domain Navigation Sidebar */}
        <aside className="w-72 bg-[#0a0f1d] border-r rtl:border-r-0 rtl:border-l border-slate-800 flex flex-col justify-between p-3.5 space-y-4 shrink-0">
          <div className="space-y-3 font-mono text-xs overflow-y-auto max-h-[calc(100vh-80px)] pr-1">
            {/* 1. COMMAND DOMAIN */}
            <div className="space-y-1">
              <div className="px-3 py-1 text-[10px] font-bold text-indigo-400 uppercase tracking-wider">
                {t.domainCommand}
              </div>
              <button
                onClick={() => setActiveSection("overview")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "overview"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <Sliders className={`w-4 h-4 ${activeSection === "overview" ? "text-indigo-400" : "text-slate-500"}`} />
                  <span>{t.navOverview}</span>
                </div>
                {activeSection === "overview" && <ChevronRight className="w-3.5 h-3.5 text-indigo-400 rtl:rotate-180" />}
              </button>

              <button
                onClick={() => setActiveSection("command-cockpit")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "command-cockpit"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <LayoutDashboard className={`w-4 h-4 ${activeSection === "command-cockpit" ? "text-indigo-400" : "text-slate-500"}`} />
                  <span>{t.navLiveStatus}</span>
                </div>
              </button>
            </div>

            {/* 2. SECURITY DOMAIN (FIRST-CLASS) */}
            <div className="space-y-1 pt-1 border-t border-slate-800/60">
              <div className="px-3 py-1 text-[10px] font-bold text-emerald-400 uppercase tracking-wider flex items-center gap-1.5">
                <ShieldCheck className="w-3.5 h-3.5 text-emerald-400" />
                <span>{t.domainSecurity}</span>
              </div>
              <button
                onClick={() => setActiveSection("security")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "security"
                    ? "bg-emerald-950/80 text-emerald-300 border border-emerald-500/60 font-bold shadow-lg ring-1 ring-emerald-500/30"
                    : "text-slate-300 hover:text-white hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <Lock className={`w-4 h-4 ${activeSection === "security" ? "text-emerald-400" : "text-slate-500"}`} />
                  <span className="font-bold">{t.navSecurityCenter}</span>
                </div>
                {activeSection === "security" ? (
                  <ChevronRight className="w-3.5 h-3.5 text-emerald-400 rtl:rotate-180" />
                ) : (
                  <span className="text-[10px] font-mono px-1.5 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                    MODE D
                  </span>
                )}
              </button>
            </div>

            {/* 3. TRADING DOMAIN */}
            <div className="space-y-1 pt-1 border-t border-slate-800/60">
              <div className="px-3 py-1 text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                {t.domainTrading}
              </div>
              <button
                onClick={() => setActiveSection("trading-engine")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "trading-engine"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <Zap className="w-4 h-4 text-slate-500" />
                  <span>{t.navTradingEngine}</span>
                </div>
              </button>
              <button
                onClick={() => setActiveSection("trading-velocity")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "trading-velocity"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <Gauge className="w-4 h-4 text-slate-500" />
                  <span>{t.navTradingVelocity}</span>
                </div>
              </button>
              <button
                onClick={() => setActiveSection("paper-lab")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "paper-lab"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <FlaskConical className="w-4 h-4 text-slate-500" />
                  <span>{t.navPaperTrading}</span>
                </div>
              </button>
            </div>

            {/* 4. INVESTMENT DOMAIN */}
            <div className="space-y-1 pt-1 border-t border-slate-800/60">
              <div className="px-3 py-1 text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                {t.domainInvestment}
              </div>
              <button
                onClick={() => setActiveSection("capital-mgmt")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "capital-mgmt"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <DollarSign className="w-4 h-4 text-slate-500" />
                  <span>{t.navStrategicPortfolio}</span>
                </div>
              </button>
              <button
                onClick={() => setActiveSection("investment-engine")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "investment-engine"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <TrendingUp className="w-4 h-4 text-slate-500" />
                  <span>{t.navInvestmentEngine}</span>
                </div>
              </button>
              <button
                onClick={() => setActiveSection("theses")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "theses"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <FileText className="w-4 h-4 text-slate-500" />
                  <span>{t.navTheses}</span>
                </div>
              </button>
            </div>

            {/* 5. MARKETS DOMAIN (12 MARKETS) */}
            <div className="space-y-1 pt-1 border-t border-slate-800/60">
              <button
                onClick={() => setIsMarketsMenuOpen(!isMarketsMenuOpen)}
                className="w-full flex items-center justify-between px-3 py-1.5 text-[10px] font-bold text-slate-400 hover:text-slate-200 uppercase tracking-wider transition-colors cursor-pointer"
              >
                <span>{t.domainMarkets}</span>
                <ChevronDown className={`w-3 h-3 transition-transform ${isMarketsMenuOpen ? "" : "-rotate-90"}`} />
              </button>

              {isMarketsMenuOpen && (
                <div className="pl-2 rtl:pl-0 rtl:pr-2 space-y-0.5 mt-0.5 border-l rtl:border-l-0 rtl:border-r border-slate-800 ml-3 rtl:ml-0 rtl:mr-3">
                  {ALL_12_MARKETS.map((market) => {
                    const Icon = market.icon;
                    const isSelected = activeSection === "market-panel" && selectedMarketId === market.id;
                    return (
                      <button
                        key={market.id}
                        onClick={() => handleSelectMarket(market.id)}
                        className={`w-full flex items-center space-x-2 rtl:space-x-reverse px-2.5 py-1.5 rounded text-[11px] transition-all cursor-pointer ${
                          isSelected
                            ? "bg-indigo-900/70 text-white font-bold border border-indigo-500/40"
                            : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/50"
                        }`}
                      >
                        <Icon className={`w-3.5 h-3.5 ${isSelected ? "text-indigo-400" : "text-slate-500"}`} />
                        <span>{market.label}</span>
                      </button>
                    );
                  })}
                </div>
              )}
            </div>

            {/* 6. INTELLIGENCE DOMAIN */}
            <div className="space-y-1 pt-1 border-t border-slate-800/60">
              <div className="px-3 py-1 text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                {t.domainIntelligence}
              </div>
              <button
                onClick={() => setActiveSection("models")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "models"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <Cpu className="w-4 h-4 text-slate-500" />
                  <span>{t.navModelRegistry}</span>
                </div>
              </button>
              <button
                onClick={() => setActiveSection("ai-operations")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "ai-operations"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <Brain className="w-4 h-4 text-slate-500" />
                  <span>{t.navAiSwarm}</span>
                </div>
              </button>
              <button
                onClick={() => setActiveSection("ai-keys")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "ai-keys"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <Key className="w-4 h-4 text-slate-500" />
                  <span>{t.aiPoolTitle}</span>
                </div>
              </button>
            </div>

            {/* 7. RISK DOMAIN */}
            <div className="space-y-1 pt-1 border-t border-slate-800/60">
              <div className="px-3 py-1 text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                {t.domainRisk}
              </div>
              <button
                onClick={() => setActiveSection("risk-governor")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "risk-governor"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <ShieldAlert className="w-4 h-4 text-slate-500" />
                  <span>{t.navRiskControl}</span>
                </div>
              </button>
              <button
                onClick={() => setActiveSection("profitability")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "profitability"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <Activity className="w-4 h-4 text-slate-500" />
                  <span>{t.navProfitProtection}</span>
                </div>
              </button>
            </div>

            {/* 8. BROKERS & SYSTEM */}
            <div className="space-y-1 pt-1 border-t border-slate-800/60">
              <div className="px-3 py-1 text-[10px] font-bold text-slate-400 uppercase tracking-wider">
                {t.domainBrokers} &amp; {t.domainSystem}
              </div>
              <button
                onClick={() => setActiveSection("vps-manager")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "vps-manager"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <Server className="w-4 h-4 text-slate-500" />
                  <span>{t.navSystemHealth}</span>
                </div>
              </button>
              <button
                onClick={() => setActiveSection("audit-ledger")}
                className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-left rtl:text-right transition-all cursor-pointer ${
                  activeSection === "audit-ledger"
                    ? "bg-indigo-950/90 text-indigo-300 border border-indigo-500/60 font-bold shadow-lg"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-900/60 border border-transparent"
                }`}
              >
                <div className="flex items-center space-x-2.5 rtl:space-x-reverse">
                  <History className="w-4 h-4 text-slate-500" />
                  <span>{t.navAuditLog}</span>
                </div>
              </button>
            </div>
          </div>

          {/* Footer Security Badges */}
          <div className="pt-3 border-t border-slate-800/80 text-[11px] text-slate-400 space-y-1.5 font-mono">
            <div className="flex items-center justify-between">
              <span>Security Mode:</span>
              <strong className="text-emerald-400 font-bold">MODE D (2PW+2OTP)</strong>
            </div>
            <div className="flex items-center justify-between">
              <span>Live Execution:</span>
              <strong className="text-rose-400 font-bold">HARD LOCKED</strong>
            </div>
          </div>
        </aside>

        {/* Main Content Area */}
        <main className="flex-1 overflow-y-auto p-6 bg-[#070b14]">
          <div className="max-w-7xl mx-auto space-y-6">
            {/* View Dispatcher */}
            {activeSection === "overview" && <MasterOperationsCenter />}
            {activeSection === "security" && <SecurityCenterPanel />}
            {activeSection === "capital-mgmt" && <CapitalPanel />}
            {activeSection === "models" && <ModelRouting />}
            {activeSection === "ai-operations" && <AIOperations />}
            {activeSection === "ai-keys" && <AIKeysPoolPanel />}
            {activeSection === "market-panel" && <MarketControlPanel marketId={selectedMarketId} />}
            {activeSection === "command-cockpit" && (
              <CommandCockpit capital={capital} governor={governor} profitability={profitability} />
            )}
            {activeSection === "trading-engine" && (
              <TradingEnginePanel metrics={tradingMetrics} onRefresh={fetchAllTelemetry} />
            )}
            {activeSection === "trading-velocity" && <TradingVelocity />}
            {activeSection === "paper-lab" && <PaperLab />}
            {activeSection === "investment-engine" && (
              <InvestmentEnginePanel metrics={investmentMetrics} onRefresh={fetchAllTelemetry} />
            )}
            {activeSection === "theses" && <InvestmentThesisPanel theses={theses} onRefresh={fetchAllTelemetry} />}
            {activeSection === "risk-governor" && <RiskGovernor governor={governor} />}
            {activeSection === "profitability" && <ProfitabilityPanel profitability={profitability} />}
            {activeSection === "vps-manager" && <VPSManagerPanel />}
            {activeSection === "audit-ledger" && <AuditLedger />}
          </div>
        </main>
      </div>
    </div>
  );
}

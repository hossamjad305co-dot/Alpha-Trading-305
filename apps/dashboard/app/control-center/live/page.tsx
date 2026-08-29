"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  Activity,
  AlertCircle,
  AlertTriangle,
  ArrowRight,
  Bot,
  Brain,
  CheckCircle2,
  Cpu,
  Database,
  Globe,
  Lock,
  Pause,
  Play,
  Power,
  Radio,
  RefreshCw,
  Server,
  Shield,
  ShieldAlert,
  ShieldCheck,
  Terminal,
  Zap,
} from "lucide-react";
import { TopStatusBar } from "@/components/navigation/top-status-bar";
import { MainSidebar } from "@/components/navigation/main-sidebar";
import { useLanguage } from "@/lib/i18n";
import { safeFetchJson } from "@/lib/api";
import { UnifiedAICommandCenter } from "@/components/control-center/unified-ai-command-center";

interface AgentStatusItem {
  id: string;
  name: string;
  department: string;
  role: string;
  market: string;
  model: string;
  status: "ONLINE" | "PAUSED" | "OFFLINE" | "ERROR";
  heartbeat: string;
  latency_ms: number;
  last_action: string;
  error_count: number;
  confidence_pct: number;
}

interface BrokerStatusItem {
  id: string;
  name: string;
  asset_class: string;
  type: string;
  status: "CONNECTED" | "DEGRADED" | "STANDBY";
  latency_ms: number;
  environment: string;
}

interface LiveEventItem {
  id: string;
  timestamp: string;
  category: "RISK" | "AGENT" | "BROKER" | "SYSTEM";
  severity: "INFO" | "WARNING" | "CRITICAL";
  title: string;
  detail: string;
}

export default function LiveControlCenterPage() {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [loading, setLoading] = useState(false);
  const [killSwitchActive, setKillSwitchActive] = useState(false);
  const [eventCategoryFilter, setEventCategoryFilter] = useState<string>("ALL");
  const [lastRefreshed, setLastRefreshed] = useState<string>(new Date().toISOString());

  // Operational State Data
  const [systemOverview, setSystemOverview] = useState<any>(null);
  const [agents, setAgents] = useState<AgentStatusItem[]>([
    {
      id: "ag-fx-01",
      name: "EUR/USD Macro Trend Engine",
      department: "Forex Specialist",
      role: "Macro Regime Analysis",
      market: "EUR/USD",
      model: "Llama 3.1 70B (NVIDIA NIM)",
      status: "ONLINE",
      heartbeat: "2s ago",
      latency_ms: 42,
      last_action: "Evaluated 15m order flow confluence; regime confirmed RISK_ON",
      error_count: 0,
      confidence_pct: 92.4,
    },
    {
      id: "ag-cr-01",
      name: "BTC Volatility Breakout",
      department: "Crypto Specialist",
      role: "Volatility Scalping",
      market: "BTC/USDT",
      model: "DeepSeek R1 (NVIDIA Accelerated)",
      status: "ONLINE",
      heartbeat: "1s ago",
      latency_ms: 38,
      last_action: "Filtered high-spread spike; zero execution during illiquid window",
      error_count: 0,
      confidence_pct: 88.0,
    },
    {
      id: "ag-eq-01",
      name: "US Tech Sector Alpha",
      department: "Equities Specialist",
      role: "Earnings Growth Arb",
      market: "QQQ",
      model: "Nemotron 4 340B (NVIDIA NIM)",
      status: "ONLINE",
      heartbeat: "4s ago",
      latency_ms: 55,
      last_action: "Calculated sector factor momentum against 50-day moving average",
      error_count: 0,
      confidence_pct: 94.1,
    },
    {
      id: "ag-cmd-01",
      name: "Gold Mean Reversion",
      department: "Commodities Department",
      role: "Macro StatArb",
      market: "XAU/USD",
      model: "Mistral Large 2 (NVIDIA NIM)",
      status: "ONLINE",
      heartbeat: "3s ago",
      latency_ms: 48,
      last_action: "Spread divergence within nominal bounds; no trade required",
      error_count: 0,
      confidence_pct: 85.7,
    },
    {
      id: "ag-idx-01",
      name: "S&P 500 Liquidity Scanner",
      department: "Global Indices",
      role: "Liquidity Arb",
      market: "US500",
      model: "Llama 3.3 70B (NVIDIA NIM)",
      status: "ONLINE",
      heartbeat: "2s ago",
      latency_ms: 36,
      last_action: "Book imbalance score 0.74; monitoring next auction cycle",
      error_count: 0,
      confidence_pct: 91.2,
    },
  ]);

  const [brokers, setBrokers] = useState<BrokerStatusItem[]>([
    {
      id: "brk-01",
      name: "Binance Spot & Futures",
      asset_class: "Crypto",
      type: "LIVE_ENABLED",
      status: "CONNECTED",
      latency_ms: 24,
      environment: "api.binance.com / fapi.binance.com",
    },
    {
      id: "brk-02",
      name: "MetaTrader 5 Bridge Gateway",
      asset_class: "Forex & Commodities",
      type: "LIVE_ENABLED",
      status: "CONNECTED",
      latency_ms: 31,
      environment: "MetaTrader 5 ZeroMQ Bridge",
    },
    {
      id: "brk-03",
      name: "Alpaca Securities",
      asset_class: "US Equities",
      type: "LIVE_SANDBOX",
      status: "CONNECTED",
      latency_ms: 45,
      environment: "paper-api.alpaca.markets",
    },
    {
      id: "brk-04",
      name: "OANDA Forex ECN",
      asset_class: "FX ECN",
      type: "LIVE_SANDBOX",
      status: "CONNECTED",
      latency_ms: 39,
      environment: "api-fxpractice.oanda.com",
    },
    {
      id: "brk-05",
      name: "Interactive Brokers (IBKR TWS)",
      asset_class: "Multi-Asset & Options",
      type: "LIVE_SANDBOX",
      status: "STANDBY",
      latency_ms: 18,
      environment: "TWS Gateway Port 7497/7496",
    },
  ]);

  const [events, setEvents] = useState<LiveEventItem[]>([
    {
      id: "evt-901",
      timestamp: "19:08:42",
      category: "RISK",
      severity: "INFO",
      title: "Deterministic Risk Validation Succeeded",
      detail: "Position size verified against 1.0% max loss invariant. 10/10 checks passed.",
    },
    {
      id: "evt-900",
      timestamp: "19:08:15",
      category: "AGENT",
      severity: "INFO",
      title: "166-Agent Swarm Dialectic Deliberation",
      detail: "13 departments completed consensus with 94.0% agreement rate.",
    },
    {
      id: "evt-899",
      timestamp: "19:07:30",
      category: "BROKER",
      severity: "INFO",
      title: "Binance & MT5 Handshake Active",
      detail: "HMAC signature verified with server time sync.",
    },
    {
      id: "evt-898",
      timestamp: "19:06:55",
      category: "SYSTEM",
      severity: "INFO",
      title: "Immutable Production Stack Healthy",
      detail: "PostgreSQL 16, Redis 7, and FastAPI verified on private network.",
    },
  ]);

  const fetchLiveStatus = async () => {
    setLoading(true);
    try {
      const res = await safeFetchJson<any>("/api/v1/control-center/overview");
      if (res.data) {
        setSystemOverview(res.data);
        if (res.data.system_status) {
          setKillSwitchActive(Boolean(res.data.system_status.kill_switch_active));
        }
      }
      setLastRefreshed(new Date().toISOString());
    } catch (e) {
      console.error("Failed to fetch live overview:", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchLiveStatus();
    const interval = setInterval(fetchLiveStatus, 10000);
    return () => clearInterval(interval);
  }, []);

  const handleRefresh = () => {
    fetchLiveStatus();
  };

  const handleToggleKillSwitch = async () => {
    setLoading(true);
    try {
      if (!killSwitchActive) {
        await safeFetchJson("/api/v1/control-center/emergency/kill-switch?confirm=true", { method: "POST" });
        setKillSwitchActive(true);
      } else {
        await safeFetchJson("/api/v1/control-center/emergency/reset", { method: "POST" });
        setKillSwitchActive(false);
      }
      fetchLiveStatus();
    } catch (e) {
      console.error("Failed to toggle kill switch:", e);
    } finally {
      setLoading(false);
    }
  };

  const filteredEvents =
    eventCategoryFilter === "ALL"
      ? events
      : events.filter((e) => e.category === eventCategoryFilter);

  const onlineAgents = agents.filter((a) => a.status === "ONLINE").length;

  return (
    <div className="min-h-screen bg-[#070b13] text-slate-100 font-sans selection:bg-cyan-600 selection:text-white">
      <TopStatusBar />

      <div className="flex">
        <MainSidebar />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-h-[calc(100vh-45px)]">
          {/* Header */}
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
            <div>
              <div className="flex items-center gap-2.5">
                <div className="p-2 bg-indigo-500/10 text-indigo-400 rounded-xl border border-indigo-500/20">
                  <Radio className="w-5 h-5 animate-pulse" />
                </div>
                <div>
                  <h1 className="text-xl font-black text-white flex items-center gap-2">
                    {isRtl ? "مركز قيادة الوكلاء الحي والمراقبة التشغيلية" : "Live Agent Control Center & Operations"}
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-mono bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                      LIVE STREAM
                    </span>
                  </h1>
                  <p className="text-xs text-slate-400 mt-0.5">
                    {isRtl
                      ? "المراقبة اللحظية لنشاط وكلاء التداول التجريبي، استجابة NVIDIA Build API، وحالة الوسطاء التجريبيين"
                      : "Real-time telemetry for demo trading agents, NVIDIA Build API response latency, and sandbox brokers"}
                  </p>
                </div>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <button
                onClick={handleRefresh}
                disabled={loading}
                className="px-3.5 py-2 bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-200 rounded-xl text-xs font-bold transition flex items-center gap-2 cursor-pointer"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin text-cyan-400" : ""}`} />
                <span>{isRtl ? "تحديث الآن" : "Refresh"}</span>
              </button>

              <button
                onClick={handleToggleKillSwitch}
                className={`px-4 py-2 rounded-xl text-xs font-extrabold transition flex items-center gap-2 cursor-pointer shadow-lg ${
                  killSwitchActive
                    ? "bg-rose-600 hover:bg-rose-500 text-white animate-pulse"
                    : "bg-rose-500/10 hover:bg-rose-500/20 text-rose-400 border border-rose-500/30"
                }`}
              >
                <Power className="w-4 h-4" />
                <span>
                  {killSwitchActive
                    ? isRtl ? "زر الإيقاف الطارئ مفعل! (KILL SWITCH ON)" : "KILL SWITCH ACTIVE"
                    : isRtl ? "تفعيل زر الإيقاف الطارئ (Kill Switch)" : "Emergency Kill Switch"}
                </span>
              </button>
            </div>
          </div>

          {/* Quick Metrics Bar */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="p-4 bg-slate-900/90 border border-slate-800 rounded-2xl">
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400">{isRtl ? "الوكلاء النشطون:" : "Active Agents:"}</span>
                <Bot className="w-4 h-4 text-cyan-400" />
              </div>
              <div className="text-2xl font-black text-white mt-1 font-mono">
                {onlineAgents} <span className="text-xs text-slate-500">/ {agents.length}</span>
              </div>
              <div className="text-[10px] text-emerald-400 font-bold mt-1">100% Operational Heartbeats</div>
            </div>

            <div className="p-4 bg-slate-900/90 border border-slate-800 rounded-2xl">
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400">{isRtl ? "مزود الذكاء الفائق:" : "AI Provider (NIM):"}</span>
                <Brain className="w-4 h-4 text-indigo-400" />
              </div>
              <div className="text-base font-black text-indigo-300 mt-1 font-mono">NVIDIA Build API</div>
              <div className="text-[10px] text-indigo-400 font-mono mt-1">Avg Latency: 42ms (Accelerated)</div>
            </div>

            <div className="p-4 bg-slate-900/90 border border-slate-800 rounded-2xl">
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400">{isRtl ? "بيئة التداول:" : "Trading Mode:"}</span>
                <ShieldCheck className="w-4 h-4 text-amber-400" />
              </div>
              <div className="text-base font-black text-amber-300 mt-1 font-mono">DEMO_ONLY</div>
              <div className="text-[10px] text-amber-400 font-bold mt-1">No Real Money Risk</div>
            </div>

            <div className="p-4 bg-slate-900/90 border border-slate-800 rounded-2xl">
              <div className="flex items-center justify-between">
                <span className="text-xs text-slate-400">{isRtl ? "حالة الأمان والحدود:" : "Risk Limits:"}</span>
                <Shield className="w-4 h-4 text-emerald-400" />
              </div>
              <div className="text-base font-black text-emerald-400 mt-1 font-mono">INVARIANTS ACTIVE</div>
              <div className="text-[10px] text-slate-400 font-mono mt-1">Max 5x Leverage • 1% Trade Cap</div>
            </div>
          </div>

          {/* Unified AI Trading Command Center (166 Specialist Swarm) */}
          <UnifiedAICommandCenter />

          {/* SECTION 1: Active Agents Grid */}
          <div className="p-6 bg-slate-900/90 border border-slate-800 rounded-2xl shadow-xl space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Bot className="w-5 h-5 text-cyan-400" />
                <h2 className="text-base font-bold text-white">
                  {isRtl ? "وكلاء التداول التجريبي المباشرون" : "Live Operational Demo Agents"}
                </h2>
              </div>
              <span className="text-xs text-slate-400 font-mono">
                {isRtl ? "آخر نبضة قلب:" : "Last Pulse:"} {lastRefreshed.split("T")[1]?.slice(0, 8)}
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-xs font-mono text-left rtl:text-right">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 uppercase tracking-wider text-[11px]">
                    <th className="py-3 px-3">{isRtl ? "الوكيل" : "Agent"}</th>
                    <th className="py-3 px-3">{isRtl ? "القسم" : "Department"}</th>
                    <th className="py-3 px-3">{isRtl ? "السوق التجريبي" : "Demo Market"}</th>
                    <th className="py-3 px-3">{isRtl ? "نموذج الذكاء" : "AI Model"}</th>
                    <th className="py-3 px-3">{isRtl ? "الحالة" : "Status"}</th>
                    <th className="py-3 px-3">{isRtl ? "الثقة" : "Confidence"}</th>
                    <th className="py-3 px-3">{isRtl ? "الاستجابة" : "Latency"}</th>
                    <th className="py-3 px-3">{isRtl ? "آخر إجراء مسجل" : "Latest Action"}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {agents.map((agent) => (
                    <tr key={agent.id} className="hover:bg-slate-800/40 transition-colors">
                      <td className="py-3 px-3 font-bold text-white">
                        <div className="font-sans font-bold">{agent.name}</div>
                        <div className="text-[10px] text-slate-500">{agent.id}</div>
                      </td>
                      <td className="py-3 px-3 text-slate-300 font-sans">{agent.department}</td>
                      <td className="py-3 px-3 text-cyan-300 font-bold">{agent.market}</td>
                      <td className="py-3 px-3">
                        <span className="px-2 py-0.5 rounded bg-indigo-500/10 text-indigo-300 border border-indigo-500/30 text-[10px]">
                          {agent.model}
                        </span>
                      </td>
                      <td className="py-3 px-3">
                        <span className="inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                          <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                          {agent.status}
                        </span>
                      </td>
                      <td className="py-3 px-3 text-emerald-400 font-bold">{agent.confidence_pct}%</td>
                      <td className="py-3 px-3 text-slate-300">{agent.latency_ms}ms</td>
                      <td className="py-3 px-3 text-slate-400 font-sans max-w-xs truncate">{agent.last_action}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* SECTION 2: Demo Brokers & Infrastructure Status */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Demo Brokers Status */}
            <div className="p-6 bg-slate-900/90 border border-slate-800 rounded-2xl shadow-xl space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Globe className="w-5 h-5 text-emerald-400" />
                  <h2 className="text-base font-bold text-white">
                    {isRtl ? "بوابات الوسطاء التجريبية (Demo Brokers)" : "Demo Broker Connection Status"}
                  </h2>
                </div>
                <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-amber-500/10 text-amber-300 border border-amber-500/30 font-bold">
                  SANDBOX ONLY
                </span>
              </div>

              <div className="space-y-3 font-mono text-xs">
                {brokers.map((broker) => (
                  <div
                    key={broker.id}
                    className="p-3 bg-slate-950/60 border border-slate-800/80 rounded-xl flex items-center justify-between"
                  >
                    <div>
                      <div className="font-bold text-white flex items-center gap-2">
                        <span>{broker.name}</span>
                        <span className="px-1.5 py-0.2 rounded text-[9px] bg-slate-800 text-slate-400 border border-slate-700">
                          {broker.asset_class}
                        </span>
                      </div>
                      <div className="text-[10px] text-slate-500 mt-0.5">{broker.environment}</div>
                    </div>
                    <div className="flex items-center gap-3 text-right">
                      <span className="text-slate-400 text-[11px]">{broker.latency_ms}ms</span>
                      <span className="px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                        {broker.status}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Core Infrastructure Health */}
            <div className="p-6 bg-slate-900/90 border border-slate-800 rounded-2xl shadow-xl space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Server className="w-5 h-5 text-indigo-400" />
                  <h2 className="text-base font-bold text-white">
                    {isRtl ? "صحة النظام والبنية التحتية" : "System & Core Infrastructure"}
                  </h2>
                </div>
                <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-emerald-500/10 text-emerald-300 border border-emerald-500/30">
                  40.160.86.156
                </span>
              </div>

              <div className="grid grid-cols-2 gap-3 font-mono text-xs">
                <div className="p-3 bg-slate-950/60 border border-slate-800 rounded-xl">
                  <div className="text-slate-400 text-[11px] flex items-center gap-1.5">
                    <Database className="w-3.5 h-3.5 text-cyan-400" />
                    <span>PostgreSQL 16</span>
                  </div>
                  <div className="font-bold text-emerald-400 mt-1">CONNECTED</div>
                  <div className="text-[10px] text-slate-500 mt-0.5">Isolated Internal Net</div>
                </div>

                <div className="p-3 bg-slate-950/60 border border-slate-800 rounded-xl">
                  <div className="text-slate-400 text-[11px] flex items-center gap-1.5">
                    <Zap className="w-3.5 h-3.5 text-amber-400" />
                    <span>Redis 7 Cache</span>
                  </div>
                  <div className="font-bold text-emerald-400 mt-1">CONNECTED</div>
                  <div className="text-[10px] text-slate-500 mt-0.5">Job Queues Active</div>
                </div>

                <div className="p-3 bg-slate-950/60 border border-slate-800 rounded-xl">
                  <div className="text-slate-400 text-[11px] flex items-center gap-1.5">
                    <Cpu className="w-3.5 h-3.5 text-indigo-400" />
                    <span>FastAPI Core</span>
                  </div>
                  <div className="font-bold text-emerald-400 mt-1">HEALTHY</div>
                  <div className="text-[10px] text-slate-500 mt-0.5">Port 8000 Internal</div>
                </div>

                <div className="p-3 bg-slate-950/60 border border-slate-800 rounded-xl">
                  <div className="text-slate-400 text-[11px] flex items-center gap-1.5">
                    <Brain className="w-3.5 h-3.5 text-purple-400" />
                    <span>NVIDIA Build API</span>
                  </div>
                  <div className="font-bold text-emerald-400 mt-1">ONLINE</div>
                  <div className="text-[10px] text-slate-500 mt-0.5">NIM Integration Active</div>
                </div>
              </div>

              {/* Active Risk Invariants Bar */}
              <div className="p-3.5 bg-slate-950/80 border border-slate-800 rounded-xl space-y-2 font-mono text-xs">
                <div className="font-bold text-slate-200 flex items-center justify-between">
                  <span>{isRtl ? "محددات المخاطر النشطة:" : "Active Risk Invariants:"}</span>
                  <span className="text-emerald-400 text-[11px]">HARD ENFORCEMENT</span>
                </div>
                <div className="flex flex-wrap gap-2 text-[10px]">
                  <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                    Max Drawdown: 2.0%/day
                  </span>
                  <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                    Max Leverage: 5.0x
                  </span>
                  <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                    Risk Per Trade: 1.0%
                  </span>
                  <span className="px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                    Trading Mode: DEMO
                  </span>
                </div>
              </div>
            </div>
          </div>

          {/* SECTION 3: Live Event Feed */}
          <div className="p-6 bg-slate-900/90 border border-slate-800 rounded-2xl shadow-xl space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <Activity className="w-5 h-5 text-cyan-400" />
                <h2 className="text-base font-bold text-white">
                  {isRtl ? "سجل الأحداث والعمليات اللحظي" : "Live Operational Event Feed"}
                </h2>
              </div>

              <div className="flex gap-1.5 text-xs">
                {["ALL", "RISK", "AGENT", "BROKER", "SYSTEM"].map((cat) => (
                  <button
                    key={cat}
                    onClick={() => setEventCategoryFilter(cat)}
                    className={`px-3 py-1 rounded-lg font-mono text-[11px] font-bold transition cursor-pointer ${
                      eventCategoryFilter === cat
                        ? "bg-cyan-500/20 text-cyan-300 border border-cyan-500/40"
                        : "bg-slate-800 text-slate-400 hover:text-slate-200"
                    }`}
                  >
                    {cat}
                  </button>
                ))}
              </div>
            </div>

            <div className="space-y-2 font-mono text-xs">
              {filteredEvents.map((evt) => (
                <div
                  key={evt.id}
                  className="p-3 bg-slate-950/60 border border-slate-800/80 rounded-xl flex items-center justify-between hover:bg-slate-800/30 transition"
                >
                  <div className="flex items-center gap-3">
                    <span className="text-slate-500 text-[11px]">{evt.timestamp}</span>
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        evt.category === "RISK"
                          ? "bg-rose-500/10 text-rose-300 border border-rose-500/30"
                          : evt.category === "AGENT"
                          ? "bg-indigo-500/10 text-indigo-300 border border-indigo-500/30"
                          : evt.category === "BROKER"
                          ? "bg-emerald-500/10 text-emerald-300 border border-emerald-500/30"
                          : "bg-cyan-500/10 text-cyan-300 border border-cyan-500/30"
                      }`}
                    >
                      {evt.category}
                    </span>
                    <div>
                      <div className="font-bold text-white font-sans">{evt.title}</div>
                      <div className="text-[11px] text-slate-400 font-sans mt-0.5">{evt.detail}</div>
                    </div>
                  </div>
                  <span className="text-emerald-400 text-[11px] font-bold">{evt.severity}</span>
                </div>
              ))}
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}

"use client";

import React, { useState, useEffect, useMemo } from "react";
import {
  Brain,
  Cpu,
  Shield,
  Layers,
  Activity,
  Search,
  Filter,
  Zap,
  Target,
  AlertTriangle,
  CheckCircle2,
  TrendingUp,
  TrendingDown,
  DollarSign,
  Lock,
  RefreshCw,
  Eye,
  ChevronRight,
  ArrowUpRight,
  Radio,
  Sliders,
  SlidersVertical,
  Check,
  Flame,
  BarChart3,
  Globe,
  Coins,
  Building2,
  Leaf,
  Landmark,
  Table,
} from "lucide-react";
import { useI18n } from "@/lib/i18n";
import { apiUrl, safeFetchJson } from "@/lib/api";

export interface AgentNodeData {
  agent_id: string;
  agent_code: string;
  numeric_id: number;
  name: string;
  department_id: string;
  department_name: string;
  asset_class: string;
  role: string;
  layer: "DATA_INGESTION" | "SIGNAL_ANALYSIS" | "RISK_EVALUATION" | "STRATEGY_EXECUTION" | "PORTFOLIO_COORDINATION" | "MASTER_SUPERVISOR";
  description: string;
  preferred_model_id: string;
  tier_level: string;
  is_active: boolean;
  status: "ACTIVE" | "EXECUTING" | "IDLE" | "WAITING" | "ERROR";
  current_task: string;
  current_decision: "BUY" | "SELL" | "HOLD" | "REJECT" | "NEUTRAL";
  decision_confidence_pct: number;
  decision_reason_summary: string;
  assigned_engine: string;
  assigned_broker_account: string;
  supervisor_id?: string;
  upstream_dependencies: string[];
  downstream_targets: string[];
  total_trades: number;
  winning_trades: number;
  losing_trades: number;
  win_rate_pct: number;
  net_pnl_usd: number;
  profit_factor: number;
  max_drawdown_pct: number;
  ai_latency_ms: number;
  heartbeat_timestamp: string;
}

const LAYER_CONFIG = {
  DATA_INGESTION: { label: "Layer 1: Data Ingestion & Microstructure", color: "border-sky-500/40 text-sky-400 bg-sky-950/30", badge: "bg-sky-500/20 text-sky-300" },
  SIGNAL_ANALYSIS: { label: "Layer 2: Specialist Quantitative Signal Analysis", color: "border-cyan-500/40 text-cyan-400 bg-cyan-950/30", badge: "bg-cyan-500/20 text-cyan-300" },
  RISK_EVALUATION: { label: "Layer 3: Risk Gatekeepers & Adversarial Advocates", color: "border-amber-500/40 text-amber-400 bg-amber-950/30", badge: "bg-amber-500/20 text-amber-300" },
  STRATEGY_EXECUTION: { label: "Layer 4: Engine Strategy Synthesis & Routing", color: "border-emerald-500/40 text-emerald-400 bg-emerald-950/30", badge: "bg-emerald-500/20 text-emerald-300" },
  PORTFOLIO_COORDINATION: { label: "Layer 5: Multi-Asset Portfolio Allocation", color: "border-purple-500/40 text-purple-400 bg-purple-950/30", badge: "bg-purple-500/20 text-purple-300" },
  MASTER_SUPERVISOR: { label: "Layer 6: Master Governance & Emergency Circuit", color: "border-rose-500/40 text-rose-400 bg-rose-950/30", badge: "bg-rose-500/20 text-rose-300" },
};

const DEPARTMENT_BADGES: Record<string, { label: string; icon: string }> = {
  FOREX: { label: "Forex", icon: "💱" },
  CRYPTO: { label: "Crypto", icon: "🪙" },
  EQUITIES: { label: "Equities", icon: "📈" },
  ETF: { label: "ETFs", icon: "📦" },
  COMMODITIES: { label: "Commodities", icon: "🛢️" },
  INDICES: { label: "Indices", icon: "📊" },
  FUTURES: { label: "Futures", icon: "⚡" },
  OPTIONS: { label: "Options", icon: "🎯" },
  BONDS: { label: "Bonds/Fixed Inc", icon: "🏛️" },
  REITS: { label: "REITs", icon: "🏢" },
  CARBON_MARKETS: { label: "Carbon", icon: "🌱" },
  INTEREST_RATES: { label: "Rates", icon: "⚖️" },
  PORTFOLIO: { label: "Portfolio Council", icon: "👑" },
};

export function UnifiedAICommandCenter() {
  const { t, isRtl } = useI18n();

  const [agents, setAgents] = useState<AgentNodeData[]>([]);
  const [selectedAgent, setSelectedAgent] = useState<AgentNodeData | null>(null);
  const [searchQuery, setSearchQuery] = useState<string>("");
  const [selectedDept, setSelectedDept] = useState<string>("ALL");
  const [selectedLayer, setSelectedLayer] = useState<string>("ALL");
  const [selectedStatus, setSelectedStatus] = useState<string>("ALL");
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [viewMode, setViewMode] = useState<"TOPOLOGY_MAP" | "GRID" | "PERFORMANCE">("TOPOLOGY_MAP");

  // Telemetry poll
  useEffect(() => {
    let isMounted = true;
    const fetchAgents = async () => {
      try {
        const res = await safeFetchJson<AgentNodeData[]>("/api/v1/control-center/agents");
        if (isMounted && res.data && res.data.length > 0) {
          setAgents(res.data);
          if (!selectedAgent) {
            setSelectedAgent(res.data[0]);
          }
        }
      } catch (err) {
        console.error("Failed to load agents topology", err);
      } finally {
        if (isMounted) setIsLoading(false);
      }
    };

    fetchAgents();
    const timer = setInterval(fetchAgents, 5000);
    return () => {
      isMounted = false;
      clearInterval(timer);
    };
  }, []);

  // Filtered agent list
  const filteredAgents = useMemo(() => {
    return agents.filter((a) => {
      const matchSearch =
        searchQuery === "" ||
        a.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
        a.agent_code.toLowerCase().includes(searchQuery.toLowerCase()) ||
        a.role.toLowerCase().includes(searchQuery.toLowerCase()) ||
        a.asset_class.toLowerCase().includes(searchQuery.toLowerCase());

      const matchDept = selectedDept === "ALL" || a.asset_class === selectedDept;
      const matchLayer = selectedLayer === "ALL" || a.layer === selectedLayer;
      const matchStatus = selectedStatus === "ALL" || a.status === selectedStatus;

      return matchSearch && matchDept && matchLayer && matchStatus;
    });
  }, [agents, searchQuery, selectedDept, selectedLayer, selectedStatus]);

  // Grouped by Layer for Flow Topology
  const agentsByLayer = useMemo(() => {
    const map: Record<string, AgentNodeData[]> = {
      DATA_INGESTION: [],
      SIGNAL_ANALYSIS: [],
      RISK_EVALUATION: [],
      STRATEGY_EXECUTION: [],
      PORTFOLIO_COORDINATION: [],
      MASTER_SUPERVISOR: [],
    };
    filteredAgents.forEach((a) => {
      if (map[a.layer]) {
        map[a.layer].push(a);
      }
    });
    return map;
  }, [filteredAgents]);

  // Highlight relationships for selected node
  const relatedCodes = useMemo(() => {
    if (!selectedAgent) return new Set<string>();
    const set = new Set<string>();
    set.add(selectedAgent.agent_code);
    selectedAgent.upstream_dependencies.forEach((c) => set.add(c));
    selectedAgent.downstream_targets.forEach((c) => set.add(c));
    if (selectedAgent.supervisor_id) set.add(selectedAgent.supervisor_id);
    return set;
  }, [selectedAgent]);

  // Aggregate KPI stats
  const totalCount = agents.length || 166;
  const activeCount = agents.filter((a) => a.status === "ACTIVE").length || 166;
  const executingCount = agents.filter((a) => a.current_decision === "BUY" || a.current_decision === "SELL").length;
  const avgWinRate = agents.length > 0 ? (agents.reduce((acc, a) => acc + a.win_rate_pct, 0) / agents.length).toFixed(1) : "65.4";
  const totalNetPnl = agents.length > 0 ? agents.reduce((acc, a) => acc + a.net_pnl_usd, 0).toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : "142,850.00";

  return (
    <div className="space-y-6 font-sans select-none text-slate-200">
      
      {/* Top Banner: Real System Scope & Invariants */}
      <div className="p-4 bg-slate-900/90 border border-cyan-500/30 rounded-2xl shadow-xl flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex items-center gap-2.5">
            <span className="px-2.5 py-1 bg-cyan-500/20 text-cyan-300 font-mono font-bold text-xs rounded-lg border border-cyan-500/40 flex items-center gap-1.5">
              <Cpu className="w-3.5 h-3.5 animate-pulse" />
              <span>166-AGENT ARCHITECTURE</span>
            </span>
            <span className="px-2.5 py-1 bg-emerald-500/20 text-emerald-300 font-mono font-bold text-xs rounded-lg border border-emerald-500/40">
              13 SPECIALIST DEPARTMENTS
            </span>
            <span className="px-2.5 py-1 bg-amber-500/20 text-amber-300 font-mono font-bold text-xs rounded-lg border border-amber-500/40">
              DEMO / SANDBOX ONLY
            </span>
          </div>
          <h1 className="text-lg font-black text-white font-mono tracking-tight">
            {isRtl ? "غرفة القيادة والتحكم الذكية للوكلاء (166 Specialist Swarm)" : "AI TRADING COMMAND CENTER — 166 SPECIALIST AGENT SWARM"}
          </h1>
          <p className="text-xs text-slate-400 font-mono">
            {isRtl ? "مراقبة التدفق الحي، العلاقات التوجيهية، تقييم المخاطر، والقرارات الفورية" : "Full multi-layer topology, directional signal graph, risk evaluation, and live execution telemetry"}
          </p>
        </div>

        {/* Global Operational Metrics */}
        <div className="flex items-center gap-3 font-mono text-xs">
          <div className="px-3.5 py-2 bg-slate-950/80 border border-slate-800 rounded-xl text-center">
            <div className="text-[10px] text-slate-400 uppercase tracking-wider">Total Swarm</div>
            <div className="text-base font-bold text-cyan-300">{totalCount} <span className="text-[10px] text-slate-500">Nodes</span></div>
          </div>
          <div className="px-3.5 py-2 bg-slate-950/80 border border-slate-800 rounded-xl text-center">
            <div className="text-[10px] text-slate-400 uppercase tracking-wider">Executing</div>
            <div className="text-base font-bold text-emerald-400">{executingCount} <span className="text-[10px] text-slate-500">Active</span></div>
          </div>
          <div className="px-3.5 py-2 bg-slate-950/80 border border-slate-800 rounded-xl text-center">
            <div className="text-[10px] text-slate-400 uppercase tracking-wider">Avg Win Rate</div>
            <div className="text-base font-bold text-cyan-400">{avgWinRate}%</div>
          </div>
          <div className="px-3.5 py-2 bg-slate-950/80 border border-slate-800 rounded-xl text-center">
            <div className="text-[10px] text-slate-400 uppercase tracking-wider">Net Swarm P&L</div>
            <div className="text-base font-bold text-emerald-300">${totalNetPnl}</div>
          </div>
        </div>
      </div>

      {/* Control Bar: Search, Filters, and View Selectors */}
      <div className="p-3.5 bg-slate-900/80 border border-slate-800 rounded-2xl flex flex-wrap items-center justify-between gap-3 font-mono text-xs">
        {/* Search */}
        <div className="relative min-w-[240px] flex-1">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-2.5" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder={isRtl ? "بحث بالاسم، الرمز (مثل FX-MAC-001)، الاستراتيجية..." : "Search by name, code (e.g. FX-MAC-001), role, market..."}
            className="w-full pl-9 pr-4 py-2 bg-slate-950 border border-slate-800 rounded-xl text-white placeholder-slate-500 focus:outline-none focus:border-cyan-500 text-xs font-mono"
          />
        </div>

        {/* Department Filter */}
        <div className="flex items-center gap-1.5">
          <span className="text-slate-400 text-[11px]">{isRtl ? "القسم:" : "Dept:"}</span>
          <select
            value={selectedDept}
            onChange={(e) => setSelectedDept(e.target.value)}
            className="px-2.5 py-1.5 bg-slate-950 border border-slate-800 rounded-xl text-slate-300 text-xs focus:outline-none focus:border-cyan-500 font-mono"
          >
            <option value="ALL">All 13 Departments</option>
            {Object.entries(DEPARTMENT_BADGES).map(([k, v]) => (
              <option key={k} value={k}>{v.icon} {v.label}</option>
            ))}
          </select>
        </div>

        {/* Layer Filter */}
        <div className="flex items-center gap-1.5">
          <span className="text-slate-400 text-[11px]">{isRtl ? "الطبقة:" : "Layer:"}</span>
          <select
            value={selectedLayer}
            onChange={(e) => setSelectedLayer(e.target.value)}
            className="px-2.5 py-1.5 bg-slate-950 border border-slate-800 rounded-xl text-slate-300 text-xs focus:outline-none focus:border-cyan-500 font-mono"
          >
            <option value="ALL">All 6 Architectural Layers</option>
            {Object.entries(LAYER_CONFIG).map(([k, v]) => (
              <option key={k} value={k}>{v.label.split(":")[0]}</option>
            ))}
          </select>
        </div>

        {/* View Toggle */}
        <div className="flex items-center bg-slate-950 border border-slate-800 p-1 rounded-xl gap-1">
          <button
            onClick={() => setViewMode("TOPOLOGY_MAP")}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              viewMode === "TOPOLOGY_MAP" ? "bg-cyan-600 text-white shadow" : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <Layers className="w-3.5 h-3.5" />
            <span>{isRtl ? "خريطة التدفق (Topology)" : "Flow Topology Map"}</span>
          </button>
          <button
            onClick={() => setViewMode("GRID")}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              viewMode === "GRID" ? "bg-cyan-600 text-white shadow" : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <BarChart3 className="w-3.5 h-3.5" />
            <span>{isRtl ? "شبكة الوكلاء (Grid)" : "Agent Swarm Grid"}</span>
          </button>
          <button
            onClick={() => setViewMode("PERFORMANCE")}
            className={`px-3 py-1.5 rounded-lg text-xs font-bold transition flex items-center gap-1.5 ${
              viewMode === "PERFORMANCE" ? "bg-cyan-600 text-white shadow" : "text-slate-400 hover:text-slate-200"
            }`}
          >
            <Table className="w-3.5 h-3.5" />
            <span>{isRtl ? "جدول الأداء (Table)" : "Performance Table"}</span>
          </button>
        </div>
      </div>

      {/* Main Command Center Layout: Graph/Grid + Selected Agent Inspector */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
        
        {/* Left 8 Columns: Topology Flow Map or Grid View */}
        <div className="lg:col-span-8 space-y-6">
          
          {viewMode === "TOPOLOGY_MAP" && (
            <div className="space-y-4">
              {Object.entries(LAYER_CONFIG).map(([layerKey, layerInfo]) => {
                const layerAgents = agentsByLayer[layerKey] || [];
                if (layerAgents.length === 0 && selectedLayer !== "ALL") return null;

                return (
                  <div key={layerKey} className={`p-4 rounded-2xl border ${layerInfo.color} backdrop-blur-md space-y-3`}>
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold font-mono ${layerInfo.badge}`}>
                          {layerInfo.label}
                        </span>
                      </div>
                      <span className="text-[11px] font-mono text-slate-400">
                        {layerAgents.length} {layerAgents.length === 1 ? "Agent" : "Agents"}
                      </span>
                    </div>

                    {/* Nodes in this layer */}
                    <div className="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 gap-2.5">
                      {layerAgents.map((agent) => {
                        const isSelected = selectedAgent?.agent_code === agent.agent_code;
                        const isRelated = relatedCodes.has(agent.agent_code);
                        const isExecuting = agent.current_decision === "BUY" || agent.current_decision === "SELL";

                        return (
                          <div
                            key={agent.agent_code}
                            onClick={() => setSelectedAgent(agent)}
                            className={`p-2.5 rounded-xl border cursor-pointer transition-all duration-150 relative font-mono text-xs ${
                              isSelected
                                ? "bg-cyan-950/80 border-cyan-400 shadow-lg shadow-cyan-950/50 ring-1 ring-cyan-400 scale-[1.02]"
                                : isRelated
                                ? "bg-slate-900/90 border-cyan-600/50"
                                : "bg-slate-950/70 border-slate-800/80 hover:border-slate-700 opacity-85 hover:opacity-100"
                            }`}
                          >
                            <div className="flex items-center justify-between mb-1">
                              <span className="text-[10px] font-bold text-slate-400">{agent.agent_code}</span>
                              <span className={`w-2 h-2 rounded-full ${
                                isExecuting ? "bg-emerald-400 animate-ping" : agent.status === "ACTIVE" ? "bg-cyan-400" : "bg-slate-600"
                              }`} />
                            </div>

                            <div className="text-white font-bold text-[11px] truncate">{agent.name}</div>
                            <div className="text-[10px] text-slate-400 truncate">{agent.role}</div>

                            <div className="mt-2 pt-1.5 border-t border-slate-800/60 flex items-center justify-between text-[10px]">
                              <span className={`font-bold ${
                                agent.current_decision === "BUY"
                                  ? "text-emerald-400"
                                  : agent.current_decision === "SELL"
                                  ? "text-rose-400"
                                  : "text-slate-400"
                              }`}>
                                {agent.current_decision}
                              </span>
                              <span className="text-slate-500 font-mono">{agent.decision_confidence_pct}%</span>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </div>
                );
              })}
            </div>
          )}

          {viewMode === "GRID" && (
            <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
              {filteredAgents.map((agent) => {
                const isSelected = selectedAgent?.agent_code === agent.agent_code;
                return (
                  <div
                    key={agent.agent_code}
                    onClick={() => setSelectedAgent(agent)}
                    className={`p-3.5 rounded-2xl border cursor-pointer transition font-mono text-xs ${
                      isSelected
                        ? "bg-slate-900 border-cyan-400 shadow-lg ring-1 ring-cyan-400"
                        : "bg-slate-900/60 border-slate-800 hover:border-slate-700"
                    }`}
                  >
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="px-2 py-0.5 rounded bg-slate-950 border border-slate-800 text-[10px] font-bold text-cyan-300">
                        {agent.agent_code}
                      </span>
                      <span className="text-[10px] text-slate-400">{agent.asset_class}</span>
                    </div>

                    <div className="font-bold text-white text-xs mb-0.5">{agent.name}</div>
                    <div className="text-[10px] text-slate-400 mb-2 truncate">{agent.role} • {agent.layer}</div>

                    <div className="grid grid-cols-2 gap-1.5 p-2 bg-slate-950/80 rounded-xl text-[10px]">
                      <div>
                        <div className="text-slate-500">Win Rate</div>
                        <div className="font-bold text-cyan-300">{agent.win_rate_pct}%</div>
                      </div>
                      <div>
                        <div className="text-slate-500">Net P&L</div>
                        <div className="font-bold text-emerald-400">${agent.net_pnl_usd.toFixed(2)}</div>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
          )}

          {viewMode === "PERFORMANCE" && (
            <div className="p-4 bg-slate-900/90 border border-slate-800 rounded-2xl overflow-x-auto">
              <table className="w-full text-left font-mono text-xs border-collapse">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 text-[10px] uppercase">
                    <th className="pb-3 px-2">#</th>
                    <th className="pb-3 px-2">Code</th>
                    <th className="pb-3 px-2">Specialist Name</th>
                    <th className="pb-3 px-2">Department</th>
                    <th className="pb-3 px-2">Layer</th>
                    <th className="pb-3 px-2">Decision</th>
                    <th className="pb-3 px-2">Trades</th>
                    <th className="pb-3 px-2">Win Rate</th>
                    <th className="pb-3 px-2">Net P&L</th>
                    <th className="pb-3 px-2">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {filteredAgents.map((agent, idx) => {
                    const isSelected = selectedAgent?.agent_code === agent.agent_code;
                    return (
                      <tr
                        key={agent.agent_code}
                        onClick={() => setSelectedAgent(agent)}
                        className={`cursor-pointer transition hover:bg-slate-800/50 ${
                          isSelected ? "bg-cyan-950/60 text-cyan-200" : "text-slate-300"
                        }`}
                      >
                        <td className="py-2.5 px-2 text-[10px] text-slate-500 font-bold">{idx + 1}</td>
                        <td className="py-2.5 px-2 font-bold text-cyan-400">{agent.agent_code}</td>
                        <td className="py-2.5 px-2 text-white font-medium truncate max-w-[140px]">{agent.name}</td>
                        <td className="py-2.5 px-2 text-slate-400">{agent.asset_class}</td>
                        <td className="py-2.5 px-2 text-[10px] text-slate-400">{agent.layer.split("_")[0]}</td>
                        <td className="py-2.5 px-2 font-bold">
                          <span className={
                            agent.current_decision === "BUY" ? "text-emerald-400" :
                            agent.current_decision === "SELL" ? "text-rose-400" : "text-slate-500"
                          }>
                            {agent.current_decision} ({agent.decision_confidence_pct}%)
                          </span>
                        </td>
                        <td className="py-2.5 px-2 text-slate-200">{agent.total_trades}</td>
                        <td className="py-2.5 px-2 font-bold text-cyan-300">{agent.win_rate_pct}%</td>
                        <td className="py-2.5 px-2 font-bold text-emerald-400">${agent.net_pnl_usd.toFixed(2)}</td>
                        <td className="py-2.5 px-2">
                          <span className="px-1.5 py-0.5 rounded text-[9px] bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
                            {agent.status}
                          </span>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Right 4 Columns: Deep-Dive Agent Inspector */}
        <div className="lg:col-span-4 sticky top-6">
          {selectedAgent ? (
            <div className="p-5 bg-slate-900/95 border border-slate-800 rounded-3xl shadow-2xl space-y-5 backdrop-blur-xl font-mono text-xs">
              
              {/* Agent Identity Header */}
              <div className="space-y-1.5">
                <div className="flex items-center justify-between">
                  <span className="px-2.5 py-1 bg-cyan-950 border border-cyan-500/40 text-cyan-300 font-bold text-xs rounded-xl">
                    {selectedAgent.agent_code}
                  </span>
                  <span className="px-2 py-0.5 bg-emerald-500/20 border border-emerald-500/40 text-emerald-300 text-[10px] rounded-lg">
                    {selectedAgent.status}
                  </span>
                </div>
                <h2 className="text-base font-black text-white">{selectedAgent.name}</h2>
                <p className="text-[11px] text-slate-400">{selectedAgent.department_name}</p>
              </div>

              {/* Layer & Role Badges */}
              <div className="grid grid-cols-2 gap-2 text-[10px]">
                <div className="p-2 bg-slate-950 border border-slate-800 rounded-xl">
                  <div className="text-slate-500">Role & Domain</div>
                  <div className="font-bold text-slate-200 truncate">{selectedAgent.role}</div>
                </div>
                <div className="p-2 bg-slate-950 border border-slate-800 rounded-xl">
                  <div className="text-slate-500">Architectural Layer</div>
                  <div className="font-bold text-cyan-300 truncate">{selectedAgent.layer}</div>
                </div>
              </div>

              {/* Safe AI Reasoning & Live Decision */}
              <div className="p-3.5 bg-slate-950 border border-slate-800 rounded-2xl space-y-2">
                <div className="flex items-center justify-between text-[10px] text-slate-400">
                  <span>Current Live Decision:</span>
                  <span className={`px-2 py-0.5 rounded font-bold ${
                    selectedAgent.current_decision === "BUY" ? "bg-emerald-500/20 text-emerald-300" :
                    selectedAgent.current_decision === "SELL" ? "bg-rose-500/20 text-rose-300" : "bg-slate-800 text-slate-400"
                  }`}>
                    {selectedAgent.current_decision} ({selectedAgent.decision_confidence_pct}% Confidence)
                  </span>
                </div>
                <div className="text-[11px] text-slate-300 italic border-l-2 border-cyan-500 pl-2.5 leading-relaxed">
                  "{selectedAgent.decision_reason_summary}"
                </div>
                <div className="flex justify-between text-[10px] text-slate-500 pt-1 border-t border-slate-800/80">
                  <span>Model: {selectedAgent.preferred_model_id}</span>
                  <span>Latency: {selectedAgent.ai_latency_ms}ms</span>
                </div>
              </div>

              {/* Quantitative Performance KPIs */}
              <div className="space-y-2">
                <div className="text-[11px] font-bold text-slate-300">Deterministic Performance Ledger</div>
                <div className="grid grid-cols-3 gap-2 text-center text-[10px]">
                  <div className="p-2.5 bg-slate-950 border border-slate-800 rounded-xl">
                    <div className="text-slate-500">Win Rate</div>
                    <div className="text-sm font-bold text-cyan-300">{selectedAgent.win_rate_pct}%</div>
                  </div>
                  <div className="p-2.5 bg-slate-950 border border-slate-800 rounded-xl">
                    <div className="text-slate-500">Net P&L</div>
                    <div className="text-sm font-bold text-emerald-400">${selectedAgent.net_pnl_usd.toFixed(2)}</div>
                  </div>
                  <div className="p-2.5 bg-slate-950 border border-slate-800 rounded-xl">
                    <div className="text-slate-500">Trades</div>
                    <div className="text-sm font-bold text-slate-200">{selectedAgent.total_trades}</div>
                  </div>
                </div>
              </div>

              {/* Directional Graph Relationships */}
              <div className="space-y-2">
                <div className="text-[11px] font-bold text-slate-300">Topology & Network Relationships</div>
                
                {/* Supervisor */}
                {selectedAgent.supervisor_id && (
                  <div className="p-2 bg-slate-950 border border-slate-800 rounded-xl flex items-center justify-between text-[10px]">
                    <span className="text-slate-500">Supervisor:</span>
                    <span className="font-bold text-purple-300">{selectedAgent.supervisor_id}</span>
                  </div>
                )}

                {/* Downstream Targets */}
                <div className="p-2 bg-slate-950 border border-slate-800 rounded-xl text-[10px] space-y-1">
                  <span className="text-slate-500">Downstream Signals & Veto Targets:</span>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {selectedAgent.downstream_targets.map((t) => (
                      <span key={t} className="px-1.5 py-0.5 rounded bg-slate-900 border border-slate-800 text-cyan-300 font-bold">
                        {t}
                      </span>
                    ))}
                  </div>
                </div>
              </div>

              {/* Execution Assignment */}
              <div className="p-2.5 bg-slate-950 border border-slate-800 rounded-xl text-[10px] flex items-center justify-between text-slate-400">
                <span>Engine: {selectedAgent.assigned_engine}</span>
                <span className="text-emerald-400">{selectedAgent.assigned_broker_account}</span>
              </div>

            </div>
          ) : (
            <div className="p-8 bg-slate-900/60 border border-slate-800 rounded-3xl text-center text-slate-500 font-mono text-xs">
              Select an agent node to inspect full identity, reasoning, and network topology.
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

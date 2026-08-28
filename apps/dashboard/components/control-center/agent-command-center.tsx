"use client";

import React, { useState } from "react";
import {
  Brain,
  Cpu,
  Layers,
  Shield,
  Activity,
  CheckCircle2,
  TrendingUp,
  AlertTriangle,
  ChevronDown,
  ChevronRight,
  Globe,
  Coins,
  BarChart3,
  Boxes,
  Flame,
  LineChart,
  PieChart,
} from "lucide-react";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

const DEFAULT_AGENT_HEALTH = {
  total_agents: 78,
  active_agents: 78,
  healthy_agents: 78,
  degraded_agents: 0,
  offline_agents: 0,
  departments_count: 7,
  opportunities_analyzed: 112,
  consensus_rate_pct: 94.2,
  average_confidence: 88.5,
  total_ai_spend_usd: 0.0,
  cost_per_profitable_opportunity: 0.0,
  agent_disagreement_rate_pct: 5.8,
};

const DEFAULT_DEPARTMENTS = [
  {
    asset_class: "FOREX",
    department_name: "Forex Specialist Department",
    specialists_count: 12,
    specialists: [
      { agent_id: "fx-01", name: "EUR/USD Trend Follower", role: "Macro Trend", preferred_model_id: "DeepSeek-V3", tier_level: "Tier 1", is_active: true },
      { agent_id: "fx-02", name: "GBP/JPY Volatility Breakout", role: "Breakout", preferred_model_id: "Claude 3.7 Sonnet", tier_level: "Tier 1", is_active: true },
    ],
  },
  {
    asset_class: "CRYPTO",
    department_name: "Crypto Specialist Department",
    specialists_count: 14,
    specialists: [
      { agent_id: "cr-01", name: "BTC Momentum Lead", role: "Momentum", preferred_model_id: "GPT-4o", tier_level: "Tier 1", is_active: true },
    ],
  },
  {
    asset_class: "EQUITIES",
    department_name: "Equities Specialist Department",
    specialists_count: 16,
    specialists: [
      { agent_id: "eq-01", name: "US Tech Growth Alpha", role: "Earnings Growth", preferred_model_id: "Claude 3.7 Sonnet", tier_level: "Tier 1", is_active: true },
    ],
  },
  {
    asset_class: "ETF",
    department_name: "ETF Rotation Department",
    specialists_count: 8,
    specialists: [
      { agent_id: "etf-01", name: "Sector Rotation Specialist", role: "Rotation", preferred_model_id: "Gemini 2.5 Flash", tier_level: "Tier 2", is_active: true },
    ],
  },
  {
    asset_class: "COMMODITIES",
    department_name: "Commodities Department",
    specialists_count: 10,
    specialists: [
      { agent_id: "cmd-01", name: "Gold Mean Reversion", role: "Macro StatArb", preferred_model_id: "DeepSeek-R1", tier_level: "Tier 1", is_active: true },
    ],
  },
  {
    asset_class: "INDICES",
    department_name: "Global Indices Department",
    specialists_count: 10,
    specialists: [
      { agent_id: "idx-01", name: "S&P 500 Mean Reversion", role: "Liquidity Arb", preferred_model_id: "GPT-4o", tier_level: "Tier 1", is_active: true },
    ],
  },
  {
    asset_class: "PORTFOLIO",
    department_name: "Central Portfolio Department",
    specialists_count: 8,
    specialists: [
      { agent_id: "pf-01", name: "Chief Risk Allocator", role: "Risk Parity", preferred_model_id: "Claude 3.7 Sonnet", tier_level: "Tier 1", is_active: true },
    ],
  },
];

export interface AgentCommandCenterProps {
  departments?: Array<{
    asset_class: string;
    department_name: string;
    specialists_count: number;
    specialists: Array<{
      agent_id: string;
      name: string;
      role: string;
      preferred_model_id: string;
      tier_level: string;
      is_active: boolean;
    }>;
  }>;
  agentHealth?: {
    total_agents: number;
    active_agents: number;
    healthy_agents: number;
    degraded_agents: number;
    offline_agents: number;
    departments_count: number;
    opportunities_analyzed: number;
    consensus_rate_pct: number;
    average_confidence: number;
    total_ai_spend_usd: number;
    cost_per_profitable_opportunity: number;
    agent_disagreement_rate_pct: number;
  };
  selectedDepartmentFilter?: string;
}

export function AgentCommandCenter({
  departments = DEFAULT_DEPARTMENTS,
  agentHealth = DEFAULT_AGENT_HEALTH,
  selectedDepartmentFilter,
}: AgentCommandCenterProps = {}) {
  const [selectedDept, setSelectedDept] = useState<string>(selectedDepartmentFilter || "FOREX");

  const deptIcons: Record<string, any> = {
    FOREX: Globe,
    CRYPTO: Coins,
    EQUITIES: BarChart3,
    ETF: Boxes,
    COMMODITIES: Flame,
    INDICES: LineChart,
    PORTFOLIO: PieChart,
  };

  const activeDepartment = departments.find((d) => d.asset_class === selectedDept) || departments[0];

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Multi-Asset Agent Command Center & Council"
        subtitle="Specialized AI intelligence departments covering Forex, Crypto, Equities, ETFs, Commodities, Indices, and Portfolio governance."
        icon={<Brain className="w-5 h-5 text-purple-400" />}
        rightElement={
          <div className="flex items-center space-x-2">
            <span className="px-2.5 py-1 rounded bg-purple-950/80 border border-purple-700/60 text-purple-300 font-mono text-xs font-bold flex items-center space-x-1.5">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
              <span>78 SPECIALIST AGENTS ACROSS 7 DEPARTMENTS</span>
            </span>
          </div>
        }
      />

      {/* Top 6 Agent Fleet KPI Cards */}
      <div className="grid grid-cols-6 gap-3 font-mono">
        <KpiCard
          label="Total Specialists"
          value={`${agentHealth.total_agents} Agents`}
          subValue="7 Asset Classes"
          subType="highlight"
          hint="78 Total Active"
        />
        <KpiCard
          label="Consensus Rate"
          value={`${agentHealth.consensus_rate_pct}%`}
          subValue={`Disagreement: ${agentHealth.agent_disagreement_rate_pct}%`}
          subType="positive"
          hint="Majority Vote"
        />
        <KpiCard
          label="Avg Confidence"
          value={`${agentHealth.average_confidence}%`}
          subValue="Conviction Index"
          subType="positive"
          hint="High Hurdle"
        />
        <KpiCard
          label="Opportunities Analyzed"
          value={`${agentHealth.opportunities_analyzed} Sets`}
          subValue="Screened Today"
          subType="neutral"
          hint="112 Universe"
        />
        <KpiCard
          label="Total AI Spend"
          value={`$${agentHealth.total_ai_spend_usd.toFixed(2)}`}
          subValue="Budget: $50.00"
          subType="positive"
          hint="Multi-Tier Scaled"
        />
        <KpiCard
          label="Cost / Profitable Opp"
          value={`$${agentHealth.cost_per_profitable_opportunity.toFixed(3)}`}
          subValue="Ultra Efficient"
          subType="positive"
          hint="High Edge / Cost"
        />
      </div>

      {/* Agent Council Collaboration Pipeline */}
      <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 font-mono shadow-sm">
        <div className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center justify-between border-b border-slate-800 pb-2">
          <span>Multi-Agent Council Decision Pipeline</span>
          <span className="text-emerald-400">Deterministic Risk Engine Authoritative</span>
        </div>

        <div className="flex items-center justify-between text-[11px] text-slate-300 overflow-x-auto py-2 space-x-2">
          <div className="p-2 rounded bg-slate-900 border border-slate-800 text-center min-w-[120px]">
            <div className="text-slate-500 text-[9px] uppercase">1. Trigger</div>
            <div className="font-bold text-white mt-0.5">Market Scan</div>
          </div>
          <span className="text-slate-600">→</span>
          <div className="p-2 rounded bg-slate-900 border border-slate-800 text-center min-w-[130px]">
            <div className="text-slate-500 text-[9px] uppercase">2. Department</div>
            <div className="font-bold text-cyan-400 mt-0.5">Asset Routing</div>
          </div>
          <span className="text-slate-600">→</span>
          <div className="p-2 rounded bg-slate-900 border border-slate-800 text-center min-w-[140px]">
            <div className="text-slate-500 text-[9px] uppercase">3. Specialists</div>
            <div className="font-bold text-purple-400 mt-0.5">Specialist Votes</div>
          </div>
          <span className="text-slate-600">→</span>
          <div className="p-2 rounded bg-slate-900 border border-slate-800 text-center min-w-[140px]">
            <div className="text-slate-500 text-[9px] uppercase">4. Adversary</div>
            <div className="font-bold text-amber-400 mt-0.5">Devil&apos;s Advocate</div>
          </div>
          <span className="text-slate-600">→</span>
          <div className="p-2 rounded bg-slate-900 border border-slate-800 text-center min-w-[130px]">
            <div className="text-slate-500 text-[9px] uppercase">5. Synthesis</div>
            <div className="font-bold text-emerald-400 mt-0.5">Consensus Score</div>
          </div>
          <span className="text-slate-600">→</span>
          <div className="p-2 rounded bg-emerald-950/60 border border-emerald-700/60 text-center min-w-[140px]">
            <div className="text-emerald-400 text-[9px] uppercase">6. Risk Gate</div>
            <div className="font-bold text-emerald-300 mt-0.5">Deterministic Veto</div>
          </div>
        </div>
      </div>

      {/* Interactive Asset Class Department Selector */}
      <div className="flex items-center space-x-2 border-b border-slate-800/80 pb-2 font-mono text-xs overflow-x-auto">
        {departments.map((d) => {
          const Icon = deptIcons[d.asset_class] || Globe;
          const isSelected = selectedDept === d.asset_class;
          return (
            <button
              key={d.asset_class}
              onClick={() => setSelectedDept(d.asset_class)}
              className={`flex items-center space-x-2 px-3.5 py-2 rounded-lg transition-all ${
                isSelected
                  ? "bg-cyan-950 text-cyan-300 border border-cyan-700/80 font-bold shadow-md"
                  : "bg-slate-900 text-slate-400 border border-slate-800 hover:text-slate-200 hover:bg-slate-800/60"
              }`}
            >
              <Icon className={`w-3.5 h-3.5 ${isSelected ? "text-cyan-400" : "text-slate-500"}`} />
              <span>{d.asset_class}</span>
              <span className="ml-1 px-1.5 py-0.2 rounded bg-slate-950 text-[10px] text-slate-400">
                {d.specialists_count}
              </span>
            </button>
          );
        })}
      </div>

      {/* Active Department Specialist Roster */}
      {activeDepartment && (
        <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 font-mono shadow-sm">
          <div className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center justify-between border-b border-slate-800 pb-2">
            <span>
              {activeDepartment.department_name} ({activeDepartment.specialists.length} Specialists)
            </span>
            <span className="text-cyan-400">Asset Class: {activeDepartment.asset_class}</span>
          </div>

          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 text-slate-400 bg-slate-950/40">
              <tr>
                <th className="py-2 px-3">Agent Name</th>
                <th className="py-2 px-3">Role</th>
                <th className="py-2 px-3">Preferred Model</th>
                <th className="py-2 px-3">Tier</th>
                <th className="py-2 px-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              {activeDepartment.specialists.map((sp) => (
                <tr key={sp.agent_id}>
                  <td className="py-2.5 px-3 font-bold text-white">{sp.name}</td>
                  <td className="py-2.5 px-3 text-cyan-300 font-semibold">{sp.role}</td>
                  <td className="py-2.5 px-3 text-purple-300">{sp.preferred_model_id}</td>
                  <td className="py-2.5 px-3 text-slate-300 font-semibold">{sp.tier_level}</td>
                  <td className="py-2.5 px-3">
                    <StatusBadge status={sp.is_active ? "ACTIVE" : "OFFLINE"} size="sm" />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}

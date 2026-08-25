"use client";

import React from "react";
import { FlaskConical, AlertTriangle, ShieldCheck, CheckCircle2, TrendingUp, DollarSign } from "lucide-react";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

export function PaperLab() {
  const simulationProfiles = [
    {
      profile: "Conservative (Capital Preservation)",
      trades: 62,
      winRate: 72.5,
      grossPnl: 18.50,
      friction: 2.10,
      aiCost: 1.20,
      netPnl: 15.20,
      maxDd: 0.45,
      pf: 2.85,
      expectancy: 0.245,
      active: false,
    },
    {
      profile: "Balanced (Current Operational Baseline)",
      trades: 94,
      winRate: 68.0,
      grossPnl: 28.40,
      friction: 3.80,
      aiCost: 2.85,
      netPnl: 21.75,
      maxDd: 0.85,
      pf: 2.35,
      expectancy: 0.231,
      active: true,
    },
    {
      profile: "Aggressive (High Frequency Edge)",
      trades: 138,
      winRate: 61.5,
      grossPnl: 34.20,
      friction: 6.90,
      aiCost: 4.10,
      netPnl: 23.20,
      maxDd: 1.35,
      pf: 1.85,
      expectancy: 0.168,
      active: false,
    },
    {
      profile: "Cost-Minimized (Friction Optimization)",
      trades: 58,
      winRate: 70.5,
      grossPnl: 19.80,
      friction: 1.80,
      aiCost: 0.65,
      netPnl: 17.35,
      maxDd: 0.55,
      pf: 2.60,
      expectancy: 0.299,
      active: false,
    },
    {
      profile: "AI-Cost-Minimized (L0/L1 Fast Screening)",
      trades: 78,
      winRate: 65.0,
      grossPnl: 22.10,
      friction: 2.90,
      aiCost: 0.35,
      netPnl: 18.85,
      maxDd: 0.75,
      pf: 2.15,
      expectancy: 0.241,
      active: false,
    },
  ];

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Paper Simulation Laboratory & Policy Comparison"
        subtitle="Zero-risk sandbox comparing operational profiles, friction dynamics, and AI cost optimization against benchmark $400 capital."
        icon={<FlaskConical className="w-5 h-5 text-purple-400" />}
      />

      {/* Prominent Safety Banner */}
      <div className="p-3.5 rounded-lg border border-purple-700/60 bg-purple-950/30 flex items-center justify-between font-mono text-xs shadow-md">
        <div className="flex items-center space-x-3">
          <div className="p-1.5 rounded-full bg-purple-500/20 text-purple-300">
            <FlaskConical className="w-4 h-4" />
          </div>
          <div>
            <div className="font-bold text-purple-200 uppercase tracking-wide">
              PAPER SIMULATION ONLY — STRICTLY ISOLATED FROM BROKER ROUTING
            </div>
            <div className="text-[11px] text-purple-300/80 mt-0.5">
              Simulated policies generate zero broker traffic. Live execution lock remains permanent.
            </div>
          </div>
        </div>
        <div className="px-2.5 py-1 rounded bg-purple-950 border border-purple-800 text-purple-300 font-bold">
          SANDBOX ISOLATED
        </div>
      </div>

      {/* Comparison Table */}
      <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 font-mono shadow-sm">
        <div className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center justify-between border-b border-slate-800 pb-2">
          <span>Multi-Strategy Policy Simulation Benchmark Matrix ($400 Capital)</span>
          <span className="text-emerald-400">Baseline: Balanced Profile</span>
        </div>

        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-800 text-slate-400 bg-slate-950/40">
            <tr>
              <th className="py-2 px-3">Policy Profile</th>
              <th className="py-2 px-3">Trades</th>
              <th className="py-2 px-3">Win Rate</th>
              <th className="py-2 px-3">Gross P&L</th>
              <th className="py-2 px-3">Friction</th>
              <th className="py-2 px-3">AI Spend</th>
              <th className="py-2 px-3">True Net P&L</th>
              <th className="py-2 px-3">Max DD</th>
              <th className="py-2 px-3">Expectancy</th>
              <th className="py-2 px-3">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-slate-300">
            {simulationProfiles.map((p) => (
              <tr key={p.profile} className={p.active ? "bg-cyan-950/20 font-bold border-l-2 border-cyan-400" : ""}>
                <td className="py-2.5 px-3 text-white">{p.profile}</td>
                <td className="py-2.5 px-3 text-slate-300">{p.trades}</td>
                <td className="py-2.5 px-3 text-cyan-400">{p.winRate}%</td>
                <td className="py-2.5 px-3 text-slate-300">${p.grossPnl.toFixed(2)}</td>
                <td className="py-2.5 px-3 text-rose-400">-${p.friction.toFixed(2)}</td>
                <td className="py-2.5 px-3 text-slate-400">${p.aiCost.toFixed(2)}</td>
                <td className="py-2.5 px-3 text-emerald-400">+${p.netPnl.toFixed(2)}</td>
                <td className="py-2.5 px-3 text-amber-400">{p.maxDd}%</td>
                <td className="py-2.5 px-3 text-cyan-300">+${p.expectancy.toFixed(3)}</td>
                <td className="py-2.5 px-3">
                  {p.active ? (
                    <span className="px-2 py-0.5 rounded bg-cyan-950 text-cyan-300 border border-cyan-800 text-[10px] font-bold">
                      ACTIVE BASELINE
                    </span>
                  ) : (
                    <span className="px-2 py-0.5 rounded bg-slate-900 text-slate-400 border border-slate-800 text-[10px]">
                      SIMULATED
                    </span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

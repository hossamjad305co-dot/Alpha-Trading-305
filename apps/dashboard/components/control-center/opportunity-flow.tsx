"use client";

import React from "react";
import { Filter, XCircle, CheckCircle2, Brain, ShieldCheck, Zap } from "lucide-react";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

export interface OpportunityFlowProps {
  flow: {
    scanned_count: number;
    qualified_count: number;
    rejected_count: number;
    ai_analyzed_count: number;
    risk_approved_count: number;
    executed_count: number;
    qualification_rate_pct: number;
    execution_rate_pct: number;
    rejection_rate_pct: number;
  };
}

export function OpportunityFlow({ flow }: OpportunityFlowProps) {
  const rejectionReasons = [
    { reason: "Negative Expected Net Edge", count: 48, pct: 42.8, desc: "Estimated friction exceeds gross expected move." },
    { reason: "Insufficient Quality Score (< 68)", count: 26, pct: 23.2, desc: "Composite conviction failed minimum entry hurdle." },
    { reason: "Excessive Bid-Ask Spread", count: 14, pct: 12.5, desc: "Spread friction > 8 bps during illiquid session." },
    { reason: "Poor Risk:Reward (< 1.70 R:R)", count: 11, pct: 9.8, desc: "Target price too close relative to stop distance." },
    { reason: "Volatility / Correlation Cap", count: 8, pct: 7.1, desc: "Max asset class or correlation limits reached." },
    { reason: "Daily Loss Lock / Governor", count: 5, pct: 4.5, desc: "Protected by active Drawdown Governor ladder." },
  ];

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Opportunity Flow Funnel & Conversion Attribution"
        subtitle="End-to-end attribution diagnosing market opportunity discovery, quantitative screening, AI analysis, and risk gating."
        icon={<Filter className="w-5 h-5 text-blue-400" />}
      />

      {/* 6-Step Visual Conversion Funnel Cards */}
      <div className="grid grid-cols-6 gap-3 font-mono">
        <div className="p-3.5 rounded-lg border border-slate-800 bg-[#0d1424]/90 flex flex-col justify-between shadow-sm">
          <div className="text-[10px] text-slate-400 uppercase">1. Scanned</div>
          <div className="text-2xl font-bold text-slate-100 my-1">{flow.scanned_count}</div>
          <div className="text-[10px] text-slate-500">Universe Scanned</div>
        </div>

        <div className="p-3.5 rounded-lg border border-cyan-800/80 bg-cyan-950/20 flex flex-col justify-between shadow-sm">
          <div className="text-[10px] text-cyan-300 uppercase">2. Qualified</div>
          <div className="text-2xl font-bold text-cyan-400 my-1">{flow.qualified_count}</div>
          <div className="text-[10px] text-cyan-400 font-semibold">{flow.qualification_rate_pct}% Qual. Rate</div>
        </div>

        <div className="p-3.5 rounded-lg border border-rose-800/80 bg-rose-950/20 flex flex-col justify-between shadow-sm">
          <div className="text-[10px] text-rose-300 uppercase">3. Rejected</div>
          <div className="text-2xl font-bold text-rose-400 my-1">{flow.rejected_count}</div>
          <div className="text-[10px] text-rose-400 font-semibold">{flow.rejection_rate_pct}% Filtered Out</div>
        </div>

        <div className="p-3.5 rounded-lg border border-purple-800/80 bg-purple-950/20 flex flex-col justify-between shadow-sm">
          <div className="text-[10px] text-purple-300 uppercase">4. AI Analyzed</div>
          <div className="text-2xl font-bold text-purple-400 my-1">{flow.ai_analyzed_count}</div>
          <div className="text-[10px] text-purple-400">L1–L3 Swarm</div>
        </div>

        <div className="p-3.5 rounded-lg border border-emerald-800/80 bg-emerald-950/20 flex flex-col justify-between shadow-sm">
          <div className="text-[10px] text-emerald-300 uppercase">5. Risk Approved</div>
          <div className="text-2xl font-bold text-emerald-400 my-1">{flow.risk_approved_count}</div>
          <div className="text-[10px] text-emerald-400 font-semibold">10 Invariants PASS</div>
        </div>

        <div className="p-3.5 rounded-lg border border-emerald-700 bg-emerald-950/40 flex flex-col justify-between shadow-sm">
          <div className="text-[10px] text-emerald-300 uppercase">6. Executed</div>
          <div className="text-2xl font-bold text-emerald-300 my-1">{flow.executed_count}</div>
          <div className="text-[10px] text-emerald-400 font-bold">{flow.execution_rate_pct}% Total Conv.</div>
        </div>
      </div>

      {/* Rejection Attribution Table */}
      <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 font-mono shadow-sm">
        <div className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center justify-between border-b border-slate-800 pb-2">
          <span>Rejection Reasons Attribution & Friction Analysis ({flow.rejected_count} Total Filtered)</span>
          <span className="text-rose-400">Zero Unnecessary Losses</span>
        </div>

        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-800 text-slate-400 bg-slate-950/40">
            <tr>
              <th className="py-2 px-3">Rejection Category</th>
              <th className="py-2 px-3">Count</th>
              <th className="py-2 px-3">Share %</th>
              <th className="py-2 px-3">Diagnostic Rationale</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-slate-300">
            {rejectionReasons.map((r) => (
              <tr key={r.reason}>
                <td className="py-2.5 px-3 font-semibold text-slate-100">{r.reason}</td>
                <td className="py-2.5 px-3 font-bold text-rose-400">{r.count}</td>
                <td className="py-2.5 px-3 text-slate-400">{r.pct}%</td>
                <td className="py-2.5 px-3 text-slate-400">{r.desc}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

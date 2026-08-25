"use client";

import React from "react";
import {
  Landmark,
  Layers,
  TrendingUp,
  Percent,
  ShieldCheck,
  Building2,
  PieChart,
  CheckCircle2,
  Calendar,
} from "lucide-react";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

export interface InvestmentEnginePanelProps {
  metrics: {
    active_mode: string;
    assets_under_coverage: number;
    active_strategic_theses: number;
    healthy_theses_count: number;
    watch_theses_count: number;
    broken_theses_count: number;
    average_thesis_health_score: number;
    portfolio_dividend_yield_pct: number;
    weighted_payout_ratio_pct: number;
    target_annual_return_pct: number;
    rebalancing_cadence: string;
  };
}

export function InvestmentEnginePanel({ metrics }: InvestmentEnginePanelProps) {
  return (
    <div className="space-y-6">
      <SectionHeader
        title="Strategic Investment & Compounding Engine"
        subtitle="Medium- and long-horizon capital compounding (Months to Multi-Year) with deep valuation, business quality, and dividend sustainability."
        icon={<Landmark className="w-5 h-5 text-emerald-400" />}
        rightElement={
          <div className="flex items-center space-x-2 font-mono">
            <span className="px-2.5 py-1 rounded bg-emerald-950/80 border border-emerald-700/60 text-emerald-300 text-xs font-bold flex items-center space-x-1.5">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
              <span>{metrics.active_mode}</span>
            </span>
          </div>
        }
      />

      {/* Top 4 Strategic Compounding KPIs */}
      <div className="grid grid-cols-4 gap-3.5 font-mono">
        <KpiCard
          label="Coverage Universe"
          value={metrics.assets_under_coverage.toString()}
          subValue={`Active Theses: ${metrics.active_strategic_theses}`}
          subType="neutral"
          hint="Equities/REITs/Bonds"
        />
        <KpiCard
          label="Avg Thesis Health"
          value={`${metrics.average_thesis_health_score}/100`}
          subValue={`Healthy: ${metrics.healthy_theses_count} | Watch: ${metrics.watch_theses_count}`}
          subType="positive"
          hint="Score >= 70 Required"
        />
        <KpiCard
          label="Portfolio Dividend Yield"
          value={`${metrics.portfolio_dividend_yield_pct}%`}
          subValue={`Payout: ${metrics.weighted_payout_ratio_pct}% FCF`}
          subType="positive"
          hint="Sustainable Cash"
        />
        <KpiCard
          label="Target Annual Compound"
          value={`${metrics.target_annual_return_pct}%`}
          subValue={`Cadence: ${metrics.rebalancing_cadence}`}
          subType="positive"
          hint="Multi-Year Target"
        />
      </div>

      {/* Strategic Framework Breakdown */}
      <div className="grid grid-cols-2 gap-4 font-mono">
        <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3">
          <div className="text-xs font-bold text-slate-300 uppercase tracking-wider border-b border-slate-800 pb-2 flex items-center justify-between">
            <span>Investment Engine Quality Standards</span>
            <span className="text-emerald-400 text-[10px]">Compounding Mandate</span>
          </div>

          <div className="space-y-2 text-xs text-slate-300">
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Supported Horizons:</span>
              <span className="font-bold text-white">Medium-Term, Long-Term, Strategic (Months to 5+ Yrs)</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Information Decay Model:</span>
              <span className="font-bold text-emerald-400">SLOW / NEGLIGIBLE (Secular Moats)</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Quality Hurdle:</span>
              <span className="font-bold text-cyan-300">ROIC &gt; 15%, Positive 5Y FCF Trend</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Dividend Safety Screen:</span>
              <span className="font-bold text-emerald-300">Payout &lt; 70% FCF, Zero Yield Traps</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Rebalancing Schedule:</span>
              <span className="font-bold text-purple-300">Monthly / Quarterly Review</span>
            </div>
          </div>
        </div>

        <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3">
          <div className="text-xs font-bold text-slate-300 uppercase tracking-wider border-b border-slate-800 pb-2 flex items-center justify-between">
            <span>Primary Strategic Asset Classes</span>
            <span className="text-purple-400 text-[10px]">Capital Preservation</span>
          </div>

          <div className="space-y-2 text-xs">
            <div className="p-2 rounded bg-slate-950/60 border border-slate-800 flex justify-between items-center">
              <div>
                <span className="font-bold text-white">Quality Equities & Compounders</span>
                <div className="text-[10px] text-slate-400">Wide-moat enterprise software & industrial leaders</div>
              </div>
              <span className="text-emerald-400 font-bold">ACCUMULATE</span>
            </div>
            <div className="p-2 rounded bg-slate-950/60 border border-slate-800 flex justify-between items-center">
              <div>
                <span className="font-bold text-white">Triple-Net & Industrial REITs</span>
                <div className="text-[10px] text-slate-400">Accretive commercial real estate & monthly cash yield</div>
              </div>
              <span className="text-cyan-400 font-bold">ACCUMULATE</span>
            </div>
            <div className="p-2 rounded bg-slate-950/60 border border-slate-800 flex justify-between items-center">
              <div>
                <span className="font-bold text-white">Sovereign & IG Fixed Income</span>
                <div className="text-[10px] text-slate-400">Duration management, yield curve carry & tail buffer</div>
              </div>
              <span className="text-purple-300 font-bold">ALLOCATE</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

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
import { KpiCard, SectionHeader } from "./ui-elements";

export interface InvestmentEnginePanelProps {
  metrics?: {
    active_mode?: string;
    assets_under_coverage?: number;
    active_strategic_theses?: number;
    healthy_theses_count?: number;
    watch_theses_count?: number;
    broken_theses_count?: number;
    average_thesis_health_score?: number;
    portfolio_dividend_yield_pct?: number;
    weighted_payout_ratio_pct?: number;
    target_annual_return_pct?: number;
    rebalancing_cadence?: string;
  };
  onRefresh?: () => void;
}

export function InvestmentEnginePanel({ metrics = {} }: InvestmentEnginePanelProps) {
  const activeMode = metrics?.active_mode || "MONTHLY_REBALANCED";
  const assetsCoverage = metrics?.assets_under_coverage ?? 450;
  const activeTheses = metrics?.active_strategic_theses ?? 12;
  const healthyTheses = metrics?.healthy_theses_count ?? 10;
  const watchTheses = metrics?.watch_theses_count ?? 2;
  const brokenTheses = metrics?.broken_theses_count ?? 0;
  const avgHealth = metrics?.average_thesis_health_score ?? 88.5;
  const divYield = metrics?.portfolio_dividend_yield_pct ?? 4.85;
  const payoutRatio = metrics?.weighted_payout_ratio_pct ?? 52.0;
  const targetReturn = metrics?.target_annual_return_pct ?? 18.5;
  const cadence = metrics?.rebalancing_cadence || "MONTHLY_DYNAMIC";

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
              <span>{activeMode}</span>
            </span>
          </div>
        }
      />

      {/* Top 4 Strategic Compounding KPIs */}
      <div className="grid grid-cols-4 gap-3.5 font-mono">
        <KpiCard
          label="Coverage Universe"
          value={assetsCoverage.toString()}
          subValue={`Active Theses: ${activeTheses}`}
          subType="neutral"
          hint="Equities/REITs/Bonds"
        />
        <KpiCard
          label="Avg Thesis Health"
          value={`${avgHealth}/100`}
          subValue={`Healthy: ${healthyTheses} | Watch: ${watchTheses}`}
          subType="positive"
          hint="Business Score"
        />
        <KpiCard
          label="Portfolio Dividend Yield"
          value={`${divYield}%`}
          subValue={`Payout: ${payoutRatio}%`}
          subType="positive"
          hint="Cash Flow Engine"
        />
        <KpiCard
          label="Target Compounding"
          value={`${targetReturn}%`}
          subValue={`Cadence: ${cadence}`}
          subType="positive"
          hint="Annual Hurdle"
        />
      </div>

      {/* Philosophy & Allocation Rules */}
      <div className="grid grid-cols-2 gap-4 font-mono">
        <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3">
          <div className="text-xs font-bold text-slate-300 uppercase tracking-wider border-b border-slate-800 pb-2 flex items-center justify-between">
            <span>Investment Engine Philosophy</span>
            <span className="text-emerald-400 text-[10px]">Long Horizon Mode</span>
          </div>

          <div className="space-y-2 text-xs text-slate-300">
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Supported Horizons:</span>
              <span className="font-bold text-white">Medium to Multi-Year (Months to Decades)</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Core Engine Goals:</span>
              <span className="font-bold text-emerald-400">Moat Compounding, Free Cash Flow, Growth</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Valuation Discipline:</span>
              <span className="font-bold text-cyan-300">DCF &amp; Owner Earnings Yield Floor</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Rebalancing Mode:</span>
              <span className="font-bold text-amber-300">{cadence}</span>
            </div>
          </div>
        </div>

        <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3">
          <div className="text-xs font-bold text-slate-300 uppercase tracking-wider border-b border-slate-800 pb-2 flex items-center justify-between">
            <span>Theses Health Distribution</span>
            <span className="text-cyan-400 text-[10px]">{activeTheses} Active Theses</span>
          </div>

          <div className="grid grid-cols-3 gap-2 text-center text-xs">
            <div className="p-3 rounded bg-emerald-950/40 border border-emerald-800/60">
              <span className="text-[10px] text-emerald-400 font-bold block">HEALTHY</span>
              <span className="text-lg font-bold text-white">{healthyTheses}</span>
              <span className="text-[9px] text-slate-400 block mt-1">Thesis Intact</span>
            </div>

            <div className="p-3 rounded bg-amber-950/40 border border-amber-800/60">
              <span className="text-[10px] text-amber-400 font-bold block">WATCH</span>
              <span className="text-lg font-bold text-white">{watchTheses}</span>
              <span className="text-[9px] text-slate-400 block mt-1">Minor Headwinds</span>
            </div>

            <div className="p-3 rounded bg-rose-950/40 border border-rose-800/60">
              <span className="text-[10px] text-rose-400 font-bold block">BROKEN</span>
              <span className="text-lg font-bold text-white">{brokenTheses}</span>
              <span className="text-[9px] text-slate-400 block mt-1">Exit Candidate</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

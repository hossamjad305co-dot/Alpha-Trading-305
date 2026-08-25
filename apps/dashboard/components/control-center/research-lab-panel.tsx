"use client";

import React, { useState } from "react";
import {
  FlaskConical,
  Play,
  CheckCircle2,
  TrendingUp,
  Percent,
  Activity,
  Layers,
} from "lucide-react";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

export interface ResearchLabPanelProps {
  experiments: Array<{
    experiment_id: string;
    config: {
      market: string;
      symbol: string;
      horizon: string;
      strategy_id: string;
      date_range: string;
      initial_capital_usd: number;
    };
    cagr_pct: number;
    net_return_pct: number;
    sharpe_ratio: number;
    sortino_ratio: number;
    max_drawdown_pct: number;
    profit_factor: number;
    win_rate_pct: number;
    expectancy_usd: number;
    ai_cost_usd: number;
    walk_forward_stages_passed: string[];
    status: string;
  }>;
}

export function ResearchLabPanel({ experiments }: ResearchLabPanelProps) {
  const [activeExpId, setActiveExpId] = useState<string>(experiments[0]?.experiment_id || "");

  const activeExp = experiments.find((e) => e.experiment_id === activeExpId) || experiments[0];

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Quantitative Research Lab & 7-Stage Walk-Forward Engine"
        subtitle="Simulation testing, Monte Carlo permutations, cost stress testing, and out-of-sample statistical validation."
        icon={<FlaskConical className="w-5 h-5 text-cyan-400" />}
        rightElement={
          <div className="flex items-center space-x-2 font-mono">
            <span className="text-xs text-slate-400">Select Experiment:</span>
            <select
              value={activeExpId}
              onChange={(e) => setActiveExpId(e.target.value)}
              className="bg-slate-950 border border-slate-800 rounded px-2 py-1 text-xs text-cyan-300 focus:outline-none"
            >
              {experiments.map((e) => (
                <option key={e.experiment_id} value={e.experiment_id}>
                  {e.experiment_id} — {e.config.market} ({e.config.strategy_id})
                </option>
              ))}
            </select>
          </div>
        }
      />

      {activeExp && (
        <div className="space-y-4 font-mono">
          {/* Top 4 Performance KPIs */}
          <div className="grid grid-cols-4 gap-3.5 font-mono">
            <KpiCard
              label="Simulated CAGR"
              value={`+${activeExp.cagr_pct}%`}
              subValue={`Net Return: +${activeExp.net_return_pct}%`}
              subType="positive"
              hint="Annualized"
            />
            <KpiCard
              label="Sharpe / Sortino"
              value={`${activeExp.sharpe_ratio}`}
              subValue={`Sortino: ${activeExp.sortino_ratio}`}
              subType="positive"
              hint="Risk-Adjusted"
            />
            <KpiCard
              label="Max Drawdown"
              value={`${activeExp.max_drawdown_pct}%`}
              subValue="Stress Tested"
              subType="neutral"
              hint="Downside Bound"
            />
            <KpiCard
              label="Win Rate / PF"
              value={`${activeExp.win_rate_pct}%`}
              subValue={`PF: ${activeExp.profit_factor} | Exp: $${activeExp.expectancy_usd}`}
              subType="positive"
              hint="Out-of-Sample"
            />
          </div>

          {/* 7-Stage Walk-Forward Pipeline Progress */}
          <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 shadow-sm">
            <div className="text-xs font-bold text-slate-300 uppercase tracking-wider border-b border-slate-800 pb-2 flex items-center justify-between">
              <span>7-Stage Walk-Forward Validation Progression</span>
              <span className="text-emerald-400 font-bold text-[10px]">STATUS: {activeExp.status}</span>
            </div>

            <div className="grid grid-cols-7 gap-2 text-center text-xs">
              {[
                { stage: "TRAIN", desc: "In-Sample Fitting" },
                { stage: "VALIDATE", desc: "Cross Validation" },
                { stage: "OUT_OF_SAMPLE", desc: "Unseen Testing" },
                { stage: "WALK_FORWARD", desc: "Rolling Windows" },
                { stage: "COST_STRESS", desc: "2x Spread Stress" },
                { stage: "MONTE_CARLO", desc: "10k Permutations" },
                { stage: "PAPER", desc: "Paper Deployment" },
              ].map((stg) => {
                const isPassed = activeExp.walk_forward_stages_passed.includes(stg.stage);
                return (
                  <div
                    key={stg.stage}
                    className={`p-2 rounded border ${
                      isPassed
                        ? "bg-emerald-950/60 border-emerald-800 text-emerald-300"
                        : "bg-slate-950 border-slate-800 text-slate-500"
                    }`}
                  >
                    <div className="font-bold flex items-center justify-center space-x-1">
                      {isPassed && <CheckCircle2 className="w-3 h-3 text-emerald-400" />}
                      <span>{stg.stage}</span>
                    </div>
                    <div className="text-[10px] text-slate-400 mt-1">{stg.desc}</div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

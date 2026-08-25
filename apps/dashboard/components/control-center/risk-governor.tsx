"use client";

import React from "react";
import { ShieldAlert, Shield, AlertTriangle, Lock, ShieldCheck, Flame, Scale } from "lucide-react";
import { KpiCard, StatusBadge, SectionHeader } from "./ui-elements";

export interface RiskGovernorProps {
  governor?: {
    stage?: string;
    profit_protection_mode?: string;
    consecutive_losses?: number;
    peak_daily_profit_usd?: number;
    position_size_multiplier?: number;
    min_trade_quality_score?: number;
    min_expected_risk_reward?: number;
    max_daily_loss_usd?: number;
    remaining_loss_budget_usd?: number;
    is_daily_loss_locked?: boolean;
  };
  capital?: {
    account_capital?: number;
    current_drawdown_pct?: number;
    daily_pnl?: number;
  };
  onRefresh?: () => void;
}

export function RiskGovernor({ governor = {}, capital = {} }: RiskGovernorProps) {
  const govStage = governor?.stage || "NORMAL";
  const consecutiveLosses = governor?.consecutive_losses ?? 0;
  const peakDailyProfit = governor?.peak_daily_profit_usd ?? 380.0;
  const posSizeMultiplier = governor?.position_size_multiplier ?? 1.0;
  const minQuality = governor?.min_trade_quality_score ?? 68.0;
  const minRR = governor?.min_expected_risk_reward ?? 1.7;
  const maxDailyLoss = governor?.max_daily_loss_usd ?? 375.0;
  const remainingLoss = governor?.remaining_loss_budget_usd ?? 375.0;
  const isLossLocked = governor?.is_daily_loss_locked ?? false;
  const profitProtectionMode = governor?.profit_protection_mode || "ACTIVE (Lock 50% Peak)";

  const accountCap = capital?.account_capital ?? 25000.0;
  const currentDd = capital?.current_drawdown_pct ?? 0.42;
  const dailyPnl = capital?.daily_pnl ?? 380.0;

  const stages = [
    {
      stage: "NORMAL",
      range: "0.00% – 0.50% DD ($0 – $125)",
      multiplier: "1.00x (100%)",
      minQuality: 68.0,
      minRR: 1.70,
      desc: "Standard operational capacity across authorized strategies.",
      active: govStage === "NORMAL",
      color: "emerald",
    },
    {
      stage: "REDUCED_RISK",
      range: "0.50% – 1.00% DD ($125 – $250)",
      multiplier: "0.75x (75%)",
      minQuality: 74.0,
      minRR: 1.90,
      desc: "Position size throttled by 25%; quality threshold tightened.",
      active: govStage === "REDUCED_RISK",
      color: "cyan",
    },
    {
      stage: "DEFENSIVE",
      range: "1.00% – 1.25% DD ($250 – $312.50)",
      multiplier: "0.50x (50%)",
      minQuality: 80.0,
      minRR: 2.10,
      desc: "Defensive half-sizing; only highest conviction opportunities admitted.",
      active: govStage === "DEFENSIVE",
      color: "amber",
    },
    {
      stage: "EMERGENCY",
      range: "1.25% – 1.50% DD ($312.50 – $375)",
      multiplier: "0.25x (25%)",
      minQuality: 86.0,
      minRR: 2.40,
      desc: "Emergency quarter-sizing; extreme risk containment.",
      active: govStage === "EMERGENCY",
      color: "rose",
    },
    {
      stage: "DAILY_LOSS_LOCK",
      range: ">= 1.50% DD (>= $375)",
      multiplier: "0.00x (0%)",
      minQuality: 100.0,
      minRR: 99.0,
      desc: "Trading locked until 00:00 UTC. Zero exceptions permitted.",
      active: govStage === "DAILY_LOSS_LOCK" || isLossLocked,
      color: "purple",
    },
  ];

  const usedLoss = Math.max(0, -dailyPnl);
  const usedLossPct = Math.min(100, (usedLoss / maxDailyLoss) * 100.0);

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Deterministic Drawdown Governor & Loss Containment"
        subtitle={`Automated, unemotional risk ladder and $${maxDailyLoss.toFixed(2)} (1.5%) Daily Loss Lock on $${accountCap.toLocaleString()} capital.`}
        icon={<ShieldAlert className="w-5 h-5 text-rose-400" />}
        rightElement={
          <div className="flex items-center space-x-2">
            <span className="text-xs font-mono px-2.5 py-1 rounded border border-rose-800 bg-rose-950/40 text-rose-300 font-bold">
              Hard Limit: ${maxDailyLoss.toFixed(2)} / Day
            </span>
          </div>
        }
      />

      {/* Top 4 Risk KPI Cards */}
      <div className="grid grid-cols-4 gap-3.5">
        <KpiCard
          label="Governor Risk Stage"
          value={govStage}
          subValue={`Sizing: ${(posSizeMultiplier * 100).toFixed(0)}%`}
          subType={govStage === "NORMAL" ? "positive" : "warning"}
          icon={<Shield className="w-4 h-4" />}
          hint={`Min Quality: ${minQuality}`}
        />
        <KpiCard
          label="Daily Loss Budget Used"
          value={`$${usedLoss.toFixed(2)} / $${maxDailyLoss.toFixed(2)}`}
          subValue={`Remaining: $${remainingLoss.toFixed(2)}`}
          subType={usedLossPct > 50 ? "warning" : "positive"}
          icon={<AlertTriangle className="w-4 h-4" />}
          hint={`${usedLossPct.toFixed(1)}% Consumed`}
        />
        <KpiCard
          label="Profit Protection"
          value={profitProtectionMode}
          subValue={`Peak Profit: +$${peakDailyProfit.toFixed(2)}`}
          subType={profitProtectionMode.includes("ACTIVE") ? "positive" : "neutral"}
          icon={<ShieldCheck className="w-4 h-4" />}
          hint="+1.5% Protect / +3.0% Lock"
        />
        <KpiCard
          label="Anti-Revenge Loss Streak"
          value={`${consecutiveLosses} Consecutive Losses`}
          subValue={consecutiveLosses >= 3 ? "Cooldown Active" : "Streak Normal"}
          subType={consecutiveLosses >= 3 ? "negative" : "positive"}
          icon={<Flame className="w-4 h-4" />}
          hint="3-loss (70%) / 5-loss (40%)"
        />
      </div>

      {/* Daily Loss Budget Progress Meter */}
      <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-2 font-mono shadow-sm">
        <div className="flex items-center justify-between text-xs font-bold text-slate-300 uppercase">
          <span>Daily Loss Lock Capacity Meter (${accountCap.toLocaleString()} Capital)</span>
          <span className="text-amber-400">
            ${usedLoss.toFixed(2)} / ${maxDailyLoss.toFixed(2)} Used ({usedLossPct.toFixed(1)}%)
          </span>
        </div>
        <div className="h-3 w-full bg-slate-950 rounded-full overflow-hidden border border-slate-800">
          <div
            style={{ width: `${usedLossPct}%` }}
            className={`h-full transition-all duration-500 ${
              usedLossPct >= 80 ? "bg-rose-500" : usedLossPct >= 40 ? "bg-amber-500" : "bg-emerald-500"
            }`}
          />
        </div>
        <div className="flex justify-between text-[11px] text-slate-500">
          <span>$0.00 (Safe)</span>
          <span>$3.00 (Reduced Risk)</span>
          <span>$4.50 (Defensive)</span>
          <span className="text-rose-400 font-bold">$6.00 (DAILY LOSS LOCK)</span>
        </div>
      </div>

      {/* Visual Risk Ladder */}
      <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 font-mono shadow-sm">
        <div className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center justify-between border-b border-slate-800 pb-2">
          <span>Deterministic Risk Ladder Specifications</span>
          <span className="text-cyan-400">Active: {governor.stage}</span>
        </div>

        <div className="space-y-2.5">
          {stages.map((s) => (
            <div
              key={s.stage}
              className={`p-3 rounded-lg border transition-all flex items-center justify-between ${
                s.active
                  ? "bg-slate-900 border-cyan-500 ring-1 ring-cyan-500 shadow-md"
                  : "bg-slate-950/40 border-slate-800/80 text-slate-400"
              }`}
            >
              <div className="flex items-center space-x-3">
                <StatusBadge status={s.stage} size="md" />
                <div>
                  <div className="text-xs font-bold text-slate-200">{s.range}</div>
                  <div className="text-[11px] text-slate-400 mt-0.5">{s.desc}</div>
                </div>
              </div>

              <div className="flex items-center space-x-6 text-xs text-right">
                <div>
                  <div className="text-[10px] text-slate-500 uppercase">Position Sizing</div>
                  <div className="font-bold text-cyan-400">{s.multiplier}</div>
                </div>
                <div>
                  <div className="text-[10px] text-slate-500 uppercase">Min Quality</div>
                  <div className="font-bold text-slate-200">{s.minQuality} / 100</div>
                </div>
                <div>
                  <div className="text-[10px] text-slate-500 uppercase">Min R:R</div>
                  <div className="font-bold text-slate-200">{s.minRR.toFixed(2)} R</div>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

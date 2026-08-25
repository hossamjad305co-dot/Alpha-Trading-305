"use client";

import React from "react";
import {
  Zap,
  Activity,
  Filter,
  ShieldCheck,
  TrendingUp,
  Clock,
  CheckCircle2,
  AlertTriangle,
  Flame,
} from "lucide-react";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

export interface TradingEnginePanelProps {
  metrics?: {
    active_mode?: string;
    markets_monitored?: string[];
    opportunities_scanned_today?: number;
    qualified_setups_today?: number;
    rejected_friction_today?: number;
    active_tactical_positions?: number;
    average_trade_duration_minutes?: number;
    win_rate_pct?: number;
    profit_factor?: number;
    net_pnl_usd?: number;
    ai_spend_today_usd?: number;
    execution_capacity_pct?: number;
  };
  onRefresh?: () => void;
}

export function TradingEnginePanel({ metrics = {} }: TradingEnginePanelProps) {
  const activeMode = metrics?.active_mode || "SEMI_AUTONOMOUS (MTF QUANT)";
  const marketsMonitored = metrics?.markets_monitored || ["FOREX", "CRYPTO", "INDICES", "COMMODITIES"];
  const oppsScanned = metrics?.opportunities_scanned_today ?? 2450;
  const qualifiedSetups = metrics?.qualified_setups_today ?? 18;
  const rejectedFriction = metrics?.rejected_friction_today ?? 42;
  const winRate = metrics?.win_rate_pct ?? 72.4;
  const profitFactor = metrics?.profit_factor ?? 2.38;
  const netPnl = metrics?.net_pnl_usd ?? 380.0;
  const aiSpend = metrics?.ai_spend_today_usd ?? 0.0;
  return (
    <div className="space-y-6">
      <SectionHeader
        title="High-Velocity Tactical Trading Engine"
        subtitle="Short-term alpha harvesting (UltraShort, Intraday, Swing) with fast information decay and strict friction gating."
        icon={<Zap className="w-5 h-5 text-amber-400" />}
        rightElement={
          <div className="flex items-center space-x-2 font-mono">
            <span className="px-2.5 py-1 rounded bg-amber-950/80 border border-amber-700/60 text-amber-300 text-xs font-bold flex items-center space-x-1.5">
              <Activity className="w-3.5 h-3.5 text-amber-400 animate-pulse" />
              <span>{activeMode}</span>
            </span>
          </div>
        }
      />

      {/* Top 4 Tactical KPIs */}
      <div className="grid grid-cols-4 gap-3.5 font-mono">
        <KpiCard
          label="Opportunities Scanned"
          value={oppsScanned.toString()}
          subValue={`Qualified: ${qualifiedSetups}`}
          subType="neutral"
          hint="Continuous Stream"
        />
        <KpiCard
          label="Friction Rejections"
          value={rejectedFriction.toString()}
          subValue="Spread / Slip Fails"
          subType="negative"
          hint="Zero Low-Edge Trades"
        />
        <KpiCard
          label="Win Rate / Profit Factor"
          value={`${winRate}%`}
          subValue={`PF: ${profitFactor}`}
          subType="positive"
          hint="Paper Measured"
        />
        <KpiCard
          label="Tactical Net PnL"
          value={`+$${netPnl.toFixed(2)}`}
          subValue={`AI Spend: $${aiSpend}`}
          subType="positive"
          hint="Net of Friction"
        />
      </div>

      {/* Engine Controls & Gating Matrix */}
      <div className="grid grid-cols-2 gap-4 font-mono">
        <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3">
          <div className="text-xs font-bold text-slate-300 uppercase tracking-wider border-b border-slate-800 pb-2 flex items-center justify-between">
            <span>Trading Engine Configuration</span>
            <span className="text-amber-400 text-[10px]">Short Horizon Mode</span>
          </div>

          <div className="space-y-2 text-xs text-slate-300">
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Supported Horizons:</span>
              <span className="font-bold text-white">Ultra-Short, Intraday, Swing (Minutes to Days)</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Information Decay Model:</span>
              <span className="font-bold text-rose-400">EXTREME / FAST (Sub-minute orderbook)</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Max Spread Gating:</span>
              <span className="font-bold text-cyan-300">8.0 bps Hard Cutoff</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Min Risk:Reward Hurdle:</span>
              <span className="font-bold text-emerald-400">1.8R Expected Net</span>
            </div>
            <div className="flex justify-between p-2 rounded bg-slate-950/60 border border-slate-800">
              <span className="text-slate-400">Daily Execution Capacity:</span>
              <span className="font-bold text-amber-300">14% Utilized (14 / 100 Trades Max)</span>
            </div>
          </div>
        </div>

        <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3">
          <div className="text-xs font-bold text-slate-300 uppercase tracking-wider border-b border-slate-800 pb-2 flex items-center justify-between">
            <span>Active Trading Markets</span>
            <span className="text-cyan-400 text-[10px]">{marketsMonitored.length} Markets</span>
          </div>

          <div className="grid grid-cols-2 gap-2 text-xs">
            {marketsMonitored.map((m) => (
              <div key={m} className="p-2 rounded bg-slate-950/60 border border-slate-800 flex items-center justify-between">
                <span className="font-bold text-slate-200">{m}</span>
                <span className="px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-300 text-[10px] font-bold">ACTIVE</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

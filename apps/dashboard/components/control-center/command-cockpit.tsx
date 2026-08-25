"use client";

import React from "react";
import {
  Activity,
  AlertOctagon,
  ArrowUpRight,
  CheckCircle2,
  DollarSign,
  Flame,
  Gauge,
  Layers,
  LayoutDashboard,
  Lock,
  Percent,
  Shield,
  ShieldAlert,
  Target,
  TrendingUp,
  Zap,
} from "lucide-react";
import { KpiCard, StatusBadge, SectionHeader } from "./ui-elements";

export interface CommandCockpitProps {
  capital: {
    account_capital: number;
    available_capital: number;
    deployed_capital: number;
    daily_pnl: number;
    daily_return_pct: number;
    current_drawdown_pct: number;
    max_daily_loss_usd: number;
    remaining_daily_loss_budget_usd: number;
    is_daily_loss_locked: boolean;
  };
  profitability: {
    gross_pnl_usd: number;
    fees_usd: number;
    spread_usd: number;
    slippage_usd: number;
    ai_cost_usd: number;
    net_pnl_usd: number;
    win_rate_pct: number;
    profit_factor: number;
    expectancy_usd: number;
    sharpe_ratio: number;
    sortino_ratio: number;
  };
  governor: {
    stage: string;
    profit_protection_mode: string;
    consecutive_losses: number;
  };
  trading: {
    trades_today: number;
    max_trades_per_day: number;
    active_positions_count: number;
  };
}

export function CommandCockpit({ capital, profitability, governor, trading }: CommandCockpitProps) {
  const totalFriction = profitability.fees_usd + profitability.spread_usd + profitability.slippage_usd + profitability.ai_cost_usd;

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Command Center Overview"
        subtitle="Real-time institutional executive summary of capital, deterministic risk, net profitability, and execution safety."
        icon={<LayoutDashboard className="w-5 h-5 text-cyan-400" />}
        rightElement={
          <div className="flex items-center space-x-2">
            <span className="text-xs font-mono px-2 py-1 rounded bg-slate-900 border border-slate-800 text-slate-300">
              Benchmark: <strong className="text-emerald-400">Day 18 / 30 (+4.25% NAV)</strong>
            </span>
          </div>
        }
      />

      {/* Prominent System State Banner */}
      <div className="p-3.5 rounded-lg border border-emerald-700/60 bg-emerald-950/30 flex items-center justify-between font-mono text-xs shadow-md">
        <div className="flex items-center space-x-3">
          <div className="p-1.5 rounded-full bg-emerald-500/20 text-emerald-400">
            <CheckCircle2 className="w-4 h-4" />
          </div>
          <div>
            <div className="font-bold text-emerald-200">PAPER TRADING ACTIVE — NO REAL MONEY AT RISK</div>
            <div className="text-[11px] text-emerald-400/80 mt-0.5">
              Deterministic pre-trade risk engine authoritative. Broker API calls disabled.
            </div>
          </div>
        </div>
        <div className="flex items-center space-x-2">
          <span className="px-2 py-1 rounded bg-slate-950/80 border border-slate-800 text-slate-300">
            ENABLE_LIVE_EXECUTION = <strong className="text-rose-400">FALSE</strong>
          </span>
          <span className="px-2 py-1 rounded bg-emerald-950 border border-emerald-800 text-emerald-300 font-bold">
            SAFE
          </span>
        </div>
      </div>

      {/* Top 8 KPI Grid */}
      <div className="grid grid-cols-4 gap-3.5">
        <KpiCard
          label="Account Capital"
          value={`$${capital.account_capital.toFixed(2)}`}
          subValue={`Available: $${capital.available_capital.toFixed(2)}`}
          subType="neutral"
          icon={<DollarSign className="w-4 h-4" />}
          hint="$400.00 Base"
        />
        <KpiCard
          label="Daily Net P&L"
          value={`+$${capital.daily_pnl.toFixed(2)}`}
          subValue={`+${capital.daily_return_pct}% on capital`}
          subType="positive"
          icon={<TrendingUp className="w-4 h-4" />}
          hint="Today Realized"
        />
        <KpiCard
          label="Drawdown Governor"
          value={governor.stage}
          subValue={`DD: ${capital.current_drawdown_pct}% (Max: 1.5%)`}
          subType={governor.stage === "NORMAL" ? "positive" : "warning"}
          icon={<Shield className="w-4 h-4" />}
          hint={governor.profit_protection_mode}
        />
        <KpiCard
          label="Trades / Day Ceiling"
          value={`${trading.trades_today} / ${trading.max_trades_per_day}`}
          subValue="HARD CEILING (NO QUOTA)"
          subType="highlight"
          icon={<Zap className="w-4 h-4" />}
          hint="100 Max Capacity"
        />
        <KpiCard
          label="Remaining Loss Budget"
          value={`$${capital.remaining_daily_loss_budget_usd.toFixed(2)}`}
          subValue={`Limit: $${capital.max_daily_loss_usd.toFixed(2)} (1.5%)`}
          subType="positive"
          icon={<ShieldAlert className="w-4 h-4" />}
          hint="Daily Loss Lock"
        />
        <KpiCard
          label="AI Inference Cost"
          value={`$${profitability.ai_cost_usd.toFixed(2)}`}
          subValue="~$0.02 / trade"
          subType="neutral"
          icon={<Gauge className="w-4 h-4" />}
          hint="Budget: $50/day"
        />
        <KpiCard
          label="Active Positions"
          value={`${trading.active_positions_count} / 20 Max`}
          subValue={`Deployed: $${capital.deployed_capital.toFixed(2)} (10%)`}
          subType="highlight"
          icon={<Layers className="w-4 h-4" />}
          hint="Max 10% NAV Cap"
        />
        <KpiCard
          label="Expectancy & Sharpe"
          value={`+$${profitability.expectancy_usd.toFixed(2)}`}
          subValue={`Sharpe: ${profitability.sharpe_ratio} (PF: ${profitability.profit_factor})`}
          subType="positive"
          icon={<Target className="w-4 h-4" />}
          hint="Sortino: 3.12"
        />
      </div>

      {/* Profitability Snapshot & Friction Accounting */}
      <div className="grid grid-cols-2 gap-4 font-mono">
        <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 shadow-sm">
          <div className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center justify-between border-b border-slate-800 pb-2">
            <span>Realized Profitability Snapshot</span>
            <span className="text-emerald-400">Net Return: +{capital.daily_return_pct}%</span>
          </div>
          <div className="space-y-2 text-xs">
            <div className="flex justify-between text-slate-400">
              <span>Gross Trade P&L:</span>
              <span className="font-bold text-slate-100">${profitability.gross_pnl_usd.toFixed(2)}</span>
            </div>
            <div className="flex justify-between text-slate-400">
              <span>Total Transaction Friction:</span>
              <span className="font-bold text-rose-400">-${totalFriction.toFixed(2)}</span>
            </div>
            <div className="flex justify-between text-slate-400">
              <span>Amortized AI Cost:</span>
              <span className="font-bold text-slate-300">-${profitability.ai_cost_usd.toFixed(2)}</span>
            </div>
            <div className="flex justify-between text-slate-200 border-t border-slate-800 pt-2 text-sm font-bold">
              <span>True Net P&L:</span>
              <span className="text-emerald-400">+${profitability.net_pnl_usd.toFixed(2)}</span>
            </div>
          </div>
        </div>

        <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 shadow-sm">
          <div className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center justify-between border-b border-slate-800 pb-2">
            <span>Mathematical Edge & Strategy Metrics</span>
            <span className="text-cyan-400">Win Rate: {profitability.win_rate_pct}%</span>
          </div>
          <div className="space-y-2 text-xs">
            <div className="flex justify-between text-slate-400">
              <span>Profit Factor (PF):</span>
              <span className="font-bold text-slate-100">{profitability.profit_factor}</span>
            </div>
            <div className="flex justify-between text-slate-400">
              <span>Mathematical Expectancy:</span>
              <span className="font-bold text-emerald-400">+${profitability.expectancy_usd.toFixed(2)} / trade</span>
            </div>
            <div className="flex justify-between text-slate-400">
              <span>Sharpe / Sortino:</span>
              <span className="font-bold text-cyan-400">{profitability.sharpe_ratio} / {profitability.sortino_ratio}</span>
            </div>
            <div className="flex justify-between text-slate-400 border-t border-slate-800 pt-2">
              <span>Average R-Multiple:</span>
              <span className="font-bold text-slate-100">2.10 R</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

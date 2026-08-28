"use client";

import React from "react";
import { Zap, Clock, ShieldCheck, Layers, TrendingUp, AlertCircle, Percent } from "lucide-react";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

const DEFAULT_TRADING = {
  trades_today: 14,
  max_trades_per_day: 100,
  active_positions_count: 2,
  max_concurrent_positions: 8,
  winning_trades_count: 11,
  losing_trades_count: 3,
  win_rate_pct: 78.5,
  avg_trade_duration_min: 42,
  avg_r_multiple: 2.15,
  avg_net_pnl_per_trade_usd: 34.5,
};

const DEFAULT_CAPITAL = {
  deployed_capital: 6250.0,
  account_capital: 25000.0,
};

export interface TradingVelocityProps {
  trading?: {
    trades_today: number;
    max_trades_per_day: number;
    active_positions_count: number;
    max_concurrent_positions: number;
    winning_trades_count: number;
    losing_trades_count: number;
    win_rate_pct: number;
    avg_trade_duration_min: number;
    avg_r_multiple: number;
    avg_net_pnl_per_trade_usd: number;
  };
  capital?: {
    deployed_capital: number;
    account_capital: number;
  };
}

export function TradingVelocity({ trading = DEFAULT_TRADING, capital = DEFAULT_CAPITAL }: TradingVelocityProps = {}) {
  const exposurePct = (capital.deployed_capital / capital.account_capital) * 100.0;

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Trading Velocity & Execution Limits"
        subtitle="Capacity ceiling management enforcing 100 trades/day max limit without artificial quotas."
        icon={<Zap className="w-5 h-5 text-amber-400" />}
      />

      {/* Prominent Hard Ceiling Non-Quota Banner */}
      <div className="p-3.5 rounded-lg border border-purple-700/60 bg-purple-950/30 flex items-center justify-between font-mono text-xs shadow-md">
        <div className="flex items-center space-x-3">
          <div className="p-1.5 rounded-full bg-purple-500/20 text-purple-300">
            <AlertCircle className="w-4 h-4" />
          </div>
          <div>
            <div className="font-bold text-purple-200 uppercase tracking-wide">
              100 TRADES/DAY = HARD MAXIMUM CEILING — NOT A TRADE QUOTA
            </div>
            <div className="text-[11px] text-purple-300/80 mt-0.5">
              The engine NEVER forces artificial trades to fill capacity. Trades are created solely on verified edge.
            </div>
          </div>
        </div>
        <div className="px-2.5 py-1 rounded bg-purple-950 border border-purple-800 text-purple-300 font-bold">
          {trading.trades_today} / 100 Executed
        </div>
      </div>

      {/* Top 4 Trading KPI Cards */}
      <div className="grid grid-cols-4 gap-3.5">
        <KpiCard
          label="Trades Today"
          value={`${trading.trades_today} / ${trading.max_trades_per_day}`}
          subValue="Zero Forced Quotas"
          subType="highlight"
          icon={<Zap className="w-4 h-4" />}
          hint="100 Max Cap"
        />
        <KpiCard
          label="Open Position Exposure"
          value={`$${capital.deployed_capital.toFixed(2)} (${exposurePct.toFixed(1)}%)`}
          subValue={`${trading.active_positions_count} / ${trading.max_concurrent_positions} Positions`}
          subType="neutral"
          icon={<Layers className="w-4 h-4" />}
          hint="10% NAV Max Cap"
        />
        <KpiCard
          label="Win / Loss Record"
          value={`${trading.winning_trades_count}W - ${trading.losing_trades_count}L`}
          subValue={`${trading.win_rate_pct}% Win Rate`}
          subType="positive"
          icon={<TrendingUp className="w-4 h-4" />}
          hint="Today Realized"
        />
        <KpiCard
          label="Avg R & Trade Duration"
          value={`${trading.avg_r_multiple.toFixed(2)} R`}
          subValue={`Duration: ${trading.avg_trade_duration_min} min`}
          subType="highlight"
          icon={<Clock className="w-4 h-4" />}
          hint={`+$${trading.avg_net_pnl_per_trade_usd.toFixed(2)} / Trade`}
        />
      </div>

      {/* Active Portfolio Positions Table */}
      <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 font-mono shadow-sm">
        <div className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center justify-between border-b border-slate-800 pb-2">
          <span>Active Paper Portfolio Positions</span>
          <span className="text-cyan-400">Total Deployed: ${capital.deployed_capital.toFixed(2)}</span>
        </div>

        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-800 text-slate-400 bg-slate-950/40">
            <tr>
              <th className="py-2 px-3">Symbol</th>
              <th className="py-2 px-3">Side</th>
              <th className="py-2 px-3">Size USD</th>
              <th className="py-2 px-3">Entry Price</th>
              <th className="py-2 px-3">Current Price</th>
              <th className="py-2 px-3">Unrealized P&L</th>
              <th className="py-2 px-3">Strategy</th>
              <th className="py-2 px-3">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-slate-300">
            <tr>
              <td className="py-2.5 px-3 font-bold text-white">EURUSD</td>
              <td className="py-2.5 px-3 text-emerald-400 font-bold">BUY</td>
              <td className="py-2.5 px-3">$40.00</td>
              <td className="py-2.5 px-3">1.08450</td>
              <td className="py-2.5 px-3">1.08580</td>
              <td className="py-2.5 px-3 text-emerald-400 font-bold">+$1.85 (+4.6%)</td>
              <td className="py-2.5 px-3 text-slate-400">STRAT-BREAKOUT-01</td>
              <td className="py-2.5 px-3"><StatusBadge status="ACTIVE" size="sm" /></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  );
}

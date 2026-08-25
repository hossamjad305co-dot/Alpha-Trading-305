"use client";

import React, { useState } from "react";
import {
  Layers,
  Filter,
  CheckCircle2,
  Clock,
  Play,
  RotateCcw,
  Sparkles,
  TrendingUp,
} from "lucide-react";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

export interface StrategyLibraryPanelProps {
  strategies: Array<{
    strategy_id: string;
    name: string;
    market: string;
    asset_class: string;
    horizon: string;
    regime_compatibility: string[];
    entry_conditions: string[];
    exit_conditions: string[];
    risk_model: string;
    expected_gross_edge_pct: number;
    expected_net_edge_pct: number;
    transaction_cost_pct: number;
    lifecycle_status: string;
    is_enabled: boolean;
    historical_stats: {
      gross_return_pct: number;
      net_return_pct: number;
      sharpe_ratio: number;
      win_rate_pct: number;
      profit_factor: number;
      rating: string;
    };
  }>;
}

export function StrategyLibraryPanel({ strategies }: StrategyLibraryPanelProps) {
  const [selectedMarketFilter, setSelectedMarketFilter] = useState<string>("ALL");

  const filteredStrategies = selectedMarketFilter === "ALL"
    ? strategies
    : strategies.filter((s) => s.market === selectedMarketFilter);

  const getLifecycleBadge = (status: string) => {
    switch (status) {
      case "ACTIVE":
        return <span className="px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800 text-[10px] font-bold">ACTIVE (PAPER)</span>;
      case "VALIDATED":
        return <span className="px-2 py-0.5 rounded bg-cyan-950 text-cyan-300 border border-cyan-800 text-[10px] font-bold">VALIDATED</span>;
      case "UNDER_REVIEW":
        return <span className="px-2 py-0.5 rounded bg-amber-950 text-amber-300 border border-amber-800 text-[10px] font-bold">UNDER REVIEW</span>;
      case "RETIRED":
        return <span className="px-2 py-0.5 rounded bg-rose-950 text-rose-300 border border-rose-800 text-[10px]">RETIRED</span>;
      default:
        return <span className="px-2 py-0.5 rounded bg-slate-900 text-slate-300 border border-slate-800 text-[10px]">{status}</span>;
    }
  };

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Central Strategy Library & 10-Stage Lifecycle Registry"
        subtitle="Repository of all short-term tactical strategies and long-term investment compounders with performance ratings."
        icon={<Layers className="w-5 h-5 text-cyan-400" />}
        rightElement={
          <div className="flex items-center space-x-2 font-mono">
            <span className="text-xs text-slate-400">Market Filter:</span>
            <select
              value={selectedMarketFilter}
              onChange={(e) => setSelectedMarketFilter(e.target.value)}
              className="bg-slate-950 border border-slate-800 rounded px-2 py-1 text-xs text-cyan-300 focus:outline-none"
            >
              <option value="ALL">All Markets ({strategies.length})</option>
              <option value="FOREX">Forex</option>
              <option value="CRYPTO">Crypto</option>
              <option value="EQUITIES">Equities</option>
              <option value="ETF">ETFs</option>
              <option value="COMMODITIES">Commodities</option>
              <option value="INDICES">Indices</option>
              <option value="FUTURES">Futures</option>
              <option value="OPTIONS">Options</option>
              <option value="BONDS">Bonds</option>
              <option value="REITS">REITs</option>
              <option value="CARBON_MARKETS">Carbon</option>
              <option value="INTEREST_RATES">Rates</option>
            </select>
          </div>
        }
      />

      {/* Strategy Table */}
      <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 font-mono shadow-sm">
        <div className="text-xs font-bold text-slate-300 uppercase tracking-wider border-b border-slate-800 pb-2 flex items-center justify-between">
          <span>Registered Strategies & Performance Metrics</span>
          <span className="text-cyan-400 text-[10px]">10-Stage Governance</span>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 text-slate-400 bg-slate-950/40">
              <tr>
                <th className="py-2 px-3">Strategy</th>
                <th className="py-2 px-3">Market / Horizon</th>
                <th className="py-2 px-3">Lifecycle Status</th>
                <th className="py-2 px-3">Net Edge</th>
                <th className="py-2 px-3">Win Rate / PF</th>
                <th className="py-2 px-3">Sharpe</th>
                <th className="py-2 px-3">Regime Compatibility</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              {filteredStrategies.map((s) => (
                <tr key={s.strategy_id} className="hover:bg-slate-900/40 transition-colors">
                  <td className="py-2.5 px-3">
                    <div className="font-bold text-white">{s.name}</div>
                    <div className="text-slate-500 text-[10px]">{s.strategy_id}</div>
                  </td>
                  <td className="py-2.5 px-3">
                    <span className="text-cyan-300 font-bold">{s.market}</span>
                    <div className="text-[10px] text-slate-400">{s.horizon}</div>
                  </td>
                  <td className="py-2.5 px-3">{getLifecycleBadge(s.lifecycle_status)}</td>
                  <td className="py-2.5 px-3 text-emerald-400 font-bold">
                    +{s.expected_net_edge_pct}%
                  </td>
                  <td className="py-2.5 px-3 text-slate-300">
                    {s.historical_stats.win_rate_pct}% / {s.historical_stats.profit_factor}
                  </td>
                  <td className="py-2.5 px-3 text-purple-300 font-bold">{s.historical_stats.sharpe_ratio}</td>
                  <td className="py-2.5 px-3 text-slate-400 text-[10px]">
                    {s.regime_compatibility.join(", ")}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

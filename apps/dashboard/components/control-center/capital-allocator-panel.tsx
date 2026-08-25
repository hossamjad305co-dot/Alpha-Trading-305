"use client";

import React, { useState } from "react";
import {
  DollarSign,
  PieChart,
  ShieldCheck,
  CheckCircle2,
  TrendingUp,
  Percent,
  Lock,
} from "lucide-react";
import { apiUrl } from "@/lib/api";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

export interface CapitalAllocatorPanelProps {
  allocation: {
    total_capital_usd: number;
    cash_reserve_usd: number;
    emergency_buffer_usd: number;
    max_single_position_cap_usd: number;
    max_daily_loss_limit_usd: number;
    regime_context: string;
    owner_decision: string;
    buckets: Array<{
      bucket_id: string;
      name: string;
      current_pct: number;
      current_usd: number;
      recommended_pct: number;
      recommended_usd: number;
      expected_annual_return_pct: number;
      expected_max_drawdown_pct: number;
      sharpe_ratio: number;
      liquidity_rating: string;
      correlation_to_sp500: number;
    }>;
  };
}

export function CapitalAllocatorPanel({ allocation }: CapitalAllocatorPanelProps) {
  const [ownerDecision, setOwnerDecision] = useState<string>(allocation.owner_decision || "PENDING");

  const handleDecision = async (dec: string) => {
    setOwnerDecision(dec);
    try {
      await fetch(apiUrl("/api/v1/control-center/dynamic-capital-allocation/decision"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ decision: dec }),
      });
    } catch {
      // Retain state
    }
  };

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Dynamic Capital Allocator & Portfolio Parity"
        subtitle="AI-assisted portfolio optimization across tactical trading, strategic equities, income, crypto, and emergency cash buffers."
        icon={<PieChart className="w-5 h-5 text-emerald-400" />}
        rightElement={
          <div className="flex items-center space-x-2 font-mono">
            <span className="text-xs text-slate-400">Owner Action:</span>
            <div className="flex space-x-1.5 bg-slate-950 p-1 rounded border border-slate-800">
              {["ACCEPT", "MODIFY", "REJECT"].map((dec) => (
                <button
                  key={dec}
                  onClick={() => handleDecision(dec)}
                  className={`px-2.5 py-1 rounded text-xs font-bold transition-all ${
                    ownerDecision === dec
                      ? "bg-emerald-950 text-emerald-300 border border-emerald-800"
                      : "text-slate-400 hover:text-white"
                  }`}
                >
                  {dec}
                </button>
              ))}
            </div>
          </div>
        }
      />

      {/* Top Capital Preservation KPIs */}
      <div className="grid grid-cols-4 gap-3.5 font-mono">
        <KpiCard
          label="Total Account Capital"
          value={`$${allocation.total_capital_usd.toFixed(2)}`}
          subValue="Verified Base NAV"
          subType="neutral"
          hint="Paper Engine"
        />
        <KpiCard
          label="Cash & Emergency Buffer"
          value={`$${(allocation.cash_reserve_usd + allocation.emergency_buffer_usd).toFixed(2)}`}
          subValue="35.0% Guaranteed Liquidity"
          subType="positive"
          hint="Preservation Hurdle"
        />
        <KpiCard
          label="Max Position Cap (10%)"
          value={`$${allocation.max_single_position_cap_usd.toFixed(2)}`}
          subValue="Per Single Instrument"
          subType="neutral"
          hint="Strict Risk Rule"
        />
        <KpiCard
          label="Daily Loss Lock (1.5%)"
          value={`$${allocation.max_daily_loss_limit_usd.toFixed(2)}`}
          subValue="Permanent Hard Lock"
          subType="negative"
          hint="Kill Switch Guard"
        />
      </div>

      {/* Allocation Buckets Table */}
      <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 font-mono shadow-sm">
        <div className="text-xs font-bold text-slate-300 uppercase tracking-wider border-b border-slate-800 pb-2 flex items-center justify-between">
          <span>Capital Allocation Matrix & Expected Portfolio Parity</span>
          <span className="text-emerald-400 text-[10px]">Regime Context: {allocation.regime_context}</span>
        </div>

        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-800 text-slate-400 bg-slate-950/40">
            <tr>
              <th className="py-2 px-3">Capital Bucket</th>
              <th className="py-2 px-3">Current % ($)</th>
              <th className="py-2 px-3">Recommended % ($)</th>
              <th className="py-2 px-3">Expected Return</th>
              <th className="py-2 px-3">Max Drawdown</th>
              <th className="py-2 px-3">Sharpe</th>
              <th className="py-2 px-3">Liquidity</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-slate-300">
            {allocation.buckets.map((b) => (
              <tr key={b.bucket_id} className="hover:bg-slate-900/40">
                <td className="py-2.5 px-3 font-bold text-white">{b.name}</td>
                <td className="py-2.5 px-3 text-slate-400">
                  {b.current_pct}% (${b.current_usd.toFixed(2)})
                </td>
                <td className="py-2.5 px-3 text-emerald-400 font-bold">
                  {b.recommended_pct}% (${b.recommended_usd.toFixed(2)})
                </td>
                <td className="py-2.5 px-3 text-cyan-300 font-bold">+{b.expected_annual_return_pct}%</td>
                <td className="py-2.5 px-3 text-rose-400">{b.expected_max_drawdown_pct}%</td>
                <td className="py-2.5 px-3 text-purple-300 font-bold">{b.sharpe_ratio}</td>
                <td className="py-2.5 px-3 text-slate-300 font-semibold">{b.liquidity_rating}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

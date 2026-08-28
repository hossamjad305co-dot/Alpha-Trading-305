"use client";

import React from "react";
import { CheckCircle2, XCircle, ArrowUpRight, ArrowDownRight, ShieldCheck, Target, Layers } from "lucide-react";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

export interface TradeDecisionsProps {
  decisions?: Array<{
    trade_id: string;
    symbol: string;
    direction: string;
    entry_price: number;
    stop_loss: number;
    take_profit: number;
    expected_risk_reward: number;
    expected_gross_edge_pct: number;
    fees_pct: number;
    spread_pct: number;
    slippage_pct: number;
    ai_cost_usd: number;
    adverse_selection_pct: number;
    expected_net_edge_pct: number;
    trade_quality_score: number;
    ai_confidence_pct: number;
    regime: string;
    governor_stage: string;
    position_size_usd: number;
    final_status: string;
    rejection_reason?: string;
    selected_model: string;
    routing_tier: string;
    rationale_summary: string;
    timestamp: string;
  }>;
  onRefresh?: () => void;
}

type TradeDecisionItem = NonNullable<TradeDecisionsProps["decisions"]>[number];

const DEFAULT_DECISIONS: TradeDecisionItem[] = [
  {
    trade_id: "TRD-EURUSD-01",
    symbol: "EURUSD",
    direction: "BUY",
    entry_price: 1.0845,
    stop_loss: 1.0815,
    take_profit: 1.0915,
    expected_risk_reward: 2.33,
    expected_gross_edge_pct: 0.65,
    fees_pct: 0.02,
    spread_pct: 0.04,
    slippage_pct: 0.02,
    ai_cost_usd: 0.0,
    adverse_selection_pct: 0.01,
    expected_net_edge_pct: 0.56,
    trade_quality_score: 86,
    ai_confidence_pct: 88.5,
    regime: "LOW_VOLATILITY_TREND",
    governor_stage: "NORMAL",
    position_size_usd: 1250.0,
    final_status: "EXECUTED",
    selected_model: "4-Tier MTF Quant",
    routing_tier: "LOCAL_QUANT_FREE",
    rationale_summary: "H4/H1 trend alignment with M15 breakout confirmation. Spread within 0.4 pip hurdle.",
    timestamp: new Date().toLocaleTimeString(),
  },
  {
    trade_id: "TRD-BTCUSDT-02",
    symbol: "BTCUSDT",
    direction: "BUY",
    entry_price: 64250.0,
    stop_loss: 63400.0,
    take_profit: 66500.0,
    expected_risk_reward: 2.65,
    expected_gross_edge_pct: 1.45,
    fees_pct: 0.05,
    spread_pct: 0.03,
    slippage_pct: 0.04,
    ai_cost_usd: 0.0,
    adverse_selection_pct: 0.02,
    expected_net_edge_pct: 1.31,
    trade_quality_score: 91,
    ai_confidence_pct: 92.0,
    regime: "MOMENTUM_EXPANSION",
    governor_stage: "NORMAL",
    position_size_usd: 750.0,
    final_status: "EXECUTED",
    selected_model: "Delta-Neutral Engine",
    routing_tier: "LOCAL_QUANT_FREE",
    rationale_summary: "Liquidity grab at 63.8k support followed by aggressive volume absorption.",
    timestamp: new Date().toLocaleTimeString(),
  },
];

export function TradeDecisions({ decisions = DEFAULT_DECISIONS }: TradeDecisionsProps) {
  const decisionsList = decisions && decisions.length > 0 ? decisions : DEFAULT_DECISIONS;
  return (
    <div className="space-y-6">
      <SectionHeader
        title="Structured Trade Decision Ledger"
        subtitle="Transparent institutional decision cards displaying Expected Net Edge, Trade Quality Score, and risk gating without exposing internal raw chain-of-thought."
        icon={<Target className="w-5 h-5 text-emerald-400" />}
      />

      <div className="space-y-4 font-mono">
        {decisionsList.map((d) => {
          const isBuy = d.direction.toUpperCase() === "BUY";
          const isExecuted = d.final_status === "EXECUTED" || d.final_status === "RISK_APPROVED";

          return (
            <div
              key={d.trade_id}
              className={`p-4 rounded-lg border transition-all ${
                isExecuted
                  ? "bg-[#0d1424]/90 border-slate-800 shadow-sm"
                  : "bg-slate-950/50 border-rose-900/40 opacity-80"
              }`}
            >
              {/* Header */}
              <div className="flex items-center justify-between border-b border-slate-800/80 pb-2.5 mb-3">
                <div className="flex items-center space-x-3">
                  <span className="text-base font-bold text-white tracking-wide">{d.symbol}</span>
                  <span
                    className={`px-2 py-0.5 rounded text-xs font-bold ${
                      isBuy ? "bg-emerald-950 text-emerald-400 border border-emerald-800" : "bg-rose-950 text-rose-400 border border-rose-800"
                    }`}
                  >
                    {d.direction}
                  </span>
                  <span className="text-xs text-slate-400">Regime: <strong className="text-slate-200">{d.regime}</strong></span>
                  <span className="text-xs text-slate-400">Governor: <strong className="text-cyan-400">{d.governor_stage}</strong></span>
                </div>

                <div className="flex items-center space-x-3">
                  <span className="text-xs text-slate-400 font-normal">Model: <strong className="text-purple-300">{d.selected_model} ({d.routing_tier})</strong></span>
                  <StatusBadge status={d.final_status} size="md" />
                </div>
              </div>

              {/* Price & Conviction Grid */}
              <div className="grid grid-cols-4 gap-3 text-xs mb-3">
                <div className="p-2.5 rounded bg-slate-950/60 border border-slate-800/60">
                  <div className="text-[10px] text-slate-400 uppercase">Entry / Target / Stop</div>
                  <div className="font-bold text-slate-100 mt-1">{d.entry_price} → {d.take_profit}</div>
                  <div className="text-[10px] text-rose-400">Stop: {d.stop_loss} ({d.expected_risk_reward.toFixed(2)} R:R)</div>
                </div>

                <div className="p-2.5 rounded bg-slate-950/60 border border-slate-800/60">
                  <div className="text-[10px] text-slate-400 uppercase">Trade Quality Score</div>
                  <div className={`text-base font-bold mt-0.5 ${d.trade_quality_score >= 75 ? "text-emerald-400" : d.trade_quality_score >= 68 ? "text-cyan-400" : "text-rose-400"}`}>
                    {d.trade_quality_score.toFixed(1)} / 100
                  </div>
                  <div className="text-[10px] text-slate-400">AI Confidence: {d.ai_confidence_pct}%</div>
                </div>

                <div className="p-2.5 rounded bg-slate-950/60 border border-slate-800/60">
                  <div className="text-[10px] text-slate-400 uppercase">Expected Net Edge</div>
                  <div className="text-base font-bold text-emerald-400 mt-0.5">
                    +{d.expected_net_edge_pct.toFixed(2)}%
                  </div>
                  <div className="text-[10px] text-slate-400">Gross: +{d.expected_gross_edge_pct.toFixed(2)}%</div>
                </div>

                <div className="p-2.5 rounded bg-slate-950/60 border border-slate-800/60">
                  <div className="text-[10px] text-slate-400 uppercase">Position Sizing</div>
                  <div className="text-base font-bold text-cyan-400 mt-0.5">
                    ${d.position_size_usd.toFixed(2)}
                  </div>
                  <div className="text-[10px] text-slate-400">10% Portfolio Max</div>
                </div>
              </div>

              {/* Rationale & Decision Summary (No Raw Chain of Thought) */}
              <div className="p-2.5 rounded bg-slate-950/40 border border-slate-800/80 text-xs text-slate-300 flex items-start justify-between">
                <div>
                  <span className="font-bold text-slate-400 mr-2">Structured Rationale:</span>
                  <span>{d.rationale_summary}</span>
                  {d.rejection_reason && (
                    <div className="text-rose-400 font-bold mt-1">Rejection Reason: {d.rejection_reason}</div>
                  )}
                </div>
                <span className="text-[10px] text-slate-500 whitespace-nowrap ml-4">{d.timestamp}</span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

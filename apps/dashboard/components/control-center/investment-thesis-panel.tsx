"use client";

import React, { useState } from "react";
import {
  FileText,
  ShieldCheck,
  AlertTriangle,
  CheckCircle2,
  TrendingUp,
  Percent,
  Activity,
  Award,
} from "lucide-react";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

export interface InvestmentThesisPanelProps {
  theses: Array<{
    thesis_id: string;
    symbol: string;
    asset_name: string;
    market: string;
    asset_class: string;
    horizon: string;
    growth_thesis: string;
    quality_thesis: string;
    valuation_thesis: string;
    competitive_advantage: string;
    catalysts: string[];
    risks: string[];
    bear_case: string;
    bull_case: string;
    expected_cagr_pct: number;
    dividend_yield_pct: number;
    expected_max_drawdown_pct: number;
    invalidation_conditions: string[];
    health_score: number;
    health_status: string;
    owner_decision: string;
    last_review_date: string;
    next_review_date: string;
  }>;
}

export function InvestmentThesisPanel({ theses }: InvestmentThesisPanelProps) {
  const [selectedThesisId, setSelectedThesisId] = useState<string>(theses[0]?.thesis_id || "");

  const activeThesis = theses.find((t) => t.thesis_id === selectedThesisId) || theses[0];

  const getHealthBadge = (score: number, status: string) => {
    if (score >= 85) {
      return <span className="px-2.5 py-1 rounded bg-emerald-950 text-emerald-300 border border-emerald-800 text-xs font-bold">{status} ({score}/100)</span>;
    }
    if (score >= 70) {
      return <span className="px-2.5 py-1 rounded bg-cyan-950 text-cyan-300 border border-cyan-800 text-xs font-bold">{status} ({score}/100)</span>;
    }
    return <span className="px-2.5 py-1 rounded bg-amber-950 text-amber-300 border border-amber-800 text-xs font-bold">{status} ({score}/100)</span>;
  };

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Structured Investment Thesis Engine"
        subtitle="Persistent fundamental investment theses, algorithmic health scoring (0-100), and owner review actions."
        icon={<FileText className="w-5 h-5 text-purple-400" />}
        rightElement={
          <div className="flex items-center space-x-2 font-mono">
            <span className="text-xs text-slate-400">Select Thesis:</span>
            <select
              value={selectedThesisId}
              onChange={(e) => setSelectedThesisId(e.target.value)}
              className="bg-slate-950 border border-slate-800 rounded px-2 py-1 text-xs text-purple-300 focus:outline-none"
            >
              {theses.map((t) => (
                <option key={t.thesis_id} value={t.thesis_id}>
                  {t.symbol} — {t.asset_name} ({t.health_score}/100)
                </option>
              ))}
            </select>
          </div>
        }
      />

      {activeThesis && (
        <div className="space-y-4 font-mono">
          {/* Top Metadata & Action Strip */}
          <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 flex items-center justify-between shadow-sm">
            <div>
              <div className="text-lg font-bold text-white flex items-center space-x-2">
                <span>{activeThesis.symbol}</span>
                <span className="text-sm text-slate-400">({activeThesis.asset_name})</span>
              </div>
              <div className="text-xs text-slate-500">
                Market: {activeThesis.market} | Horizon: {activeThesis.horizon} | Last Reviewed: {activeThesis.last_review_date}
              </div>
            </div>

            <div className="flex items-center space-x-4">
              {getHealthBadge(activeThesis.health_score, activeThesis.health_status)}
              <div className="flex items-center space-x-1.5 bg-slate-950 p-1.5 rounded border border-slate-800">
                <span className="text-[10px] text-slate-400 px-1">Owner Action:</span>
                {["HOLD", "INCREASE", "REDUCE", "REVIEW", "EXIT"].map((act) => (
                  <button
                    key={act}
                    className={`px-2 py-0.5 rounded text-[10px] font-bold transition-all ${
                      activeThesis.owner_decision === act
                        ? "bg-purple-950 text-purple-300 border border-purple-800"
                        : "text-slate-400 hover:text-white"
                    }`}
                  >
                    {act}
                  </button>
                ))}
              </div>
            </div>
          </div>

          {/* Thesis Core Pillars */}
          <div className="grid grid-cols-2 gap-4">
            <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3">
              <div className="text-xs font-bold text-slate-300 uppercase tracking-wider border-b border-slate-800 pb-2">
                1. Growth & Quality Theses
              </div>
              <div className="text-xs space-y-2 text-slate-300 leading-relaxed">
                <div>
                  <strong className="text-cyan-300">Growth Driver:</strong> {activeThesis.growth_thesis}
                </div>
                <div>
                  <strong className="text-emerald-300">Quality & Balance Sheet:</strong> {activeThesis.quality_thesis}
                </div>
                <div>
                  <strong className="text-purple-300">Competitive Moat:</strong> {activeThesis.competitive_advantage}
                </div>
              </div>
            </div>

            <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3">
              <div className="text-xs font-bold text-slate-300 uppercase tracking-wider border-b border-slate-800 pb-2">
                2. Valuation, Return & Invalidation
              </div>
              <div className="text-xs space-y-2 text-slate-300 leading-relaxed">
                <div>
                  <strong className="text-amber-300">Valuation Context:</strong> {activeThesis.valuation_thesis}
                </div>
                <div className="flex justify-between p-2 rounded bg-slate-950 border border-slate-800">
                  <span>Expected CAGR: <strong className="text-emerald-400">+{activeThesis.expected_cagr_pct}%</strong></span>
                  <span>Dividend Yield: <strong className="text-cyan-400">{activeThesis.dividend_yield_pct}%</strong></span>
                  <span>Max Drawdown: <strong className="text-rose-400">{activeThesis.expected_max_drawdown_pct}%</strong></span>
                </div>
                <div>
                  <strong className="text-rose-400">Invalidation Conditions:</strong>
                  <ul className="list-disc pl-4 text-slate-400 text-[11px] mt-1 space-y-0.5">
                    {activeThesis.invalidation_conditions.map((inv, idx) => (
                      <li key={idx}>{inv}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

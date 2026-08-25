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
  theses?: Array<{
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
  onRefresh?: () => void;
}

const DEFAULT_THESES = [
  {
    thesis_id: "THESIS-MSFT-01",
    symbol: "MSFT",
    asset_name: "Microsoft Corporation",
    market: "EQUITIES",
    asset_class: "Quality Enterprise Software & Cloud",
    horizon: "3-5 Years (Strategic Compounding)",
    growth_thesis: "Enterprise AI monetization via Azure and Microsoft 365 Copilot driving 14%+ multi-year FCF CAGR.",
    quality_thesis: "Unassailable enterprise switching moats, ROIC > 28%, net cash balance sheet, high recurring revenue.",
    valuation_thesis: "Fair value floor at 28x Owner Earnings; attractive 18% expected annualized return on pullbacks.",
    competitive_advantage: "Global enterprise ecosystem lock-in, hybrid cloud scale, enterprise security suite integration.",
    catalysts: ["Azure AI infrastructure expansion", "Copilot ARR acceleration", "Commercial Cloud margin expansion"],
    risks: ["Enterprise IT spending digestion", "Datacenter CapEx cycle returns", "Antitrust scrutiny"],
    bear_case: "CapEx expansion compresses margins to 38%; AI adoption slows down.",
    bull_case: "Azure AI workloads accelerate commercial cloud growth to >24% sustained.",
    expected_cagr_pct: 18.5,
    dividend_yield_pct: 0.85,
    expected_max_drawdown_pct: 18.0,
    invalidation_conditions: ["Azure constant currency growth drops below 18%", "ROIC falls below 20% for 4 quarters"],
    health_score: 92,
    health_status: "HEALTHY",
    owner_decision: "ACCUMULATE_ON_DIPS",
    last_review_date: "2026-08-15",
    next_review_date: "2026-09-15",
  },
  {
    thesis_id: "THESIS-O-02",
    symbol: "O",
    asset_name: "Realty Income Corporation",
    market: "REITS",
    asset_class: "Triple-Net Commercial Real Estate",
    horizon: "5+ Years (Monthly Income Stream)",
    growth_thesis: "Accretive sale-leaseback transactions in Europe and US retail driving 5-6% AFFO growth + monthly yield.",
    quality_thesis: "98.8% occupancy rate across 15,000+ properties, investment-grade client base, 55-year dividend record.",
    valuation_thesis: "P/AFFO at 13.5x represents attractive 5.8% initial dividend yield plus compounding spread.",
    competitive_advantage: "Lowest cost of capital in net-lease sector, proprietary real estate underwriting platform.",
    catalysts: ["European commercial property acquisitions", "Interest rate cycle easing", "Credit rating stability"],
    risks: ["Higher-for-longer sovereign yield curves", "Retail tenant bankruptcies", "Debt refinancing spreads"],
    bear_case: "Refinancing spreads reduce AFFO growth to 1.5%; dividend growth slows.",
    bull_case: "Accelerated European deployment expands portfolio to >$60B asset base.",
    expected_cagr_pct: 11.2,
    dividend_yield_pct: 5.65,
    expected_max_drawdown_pct: 14.5,
    invalidation_conditions: ["Portfolio occupancy drops below 96%", "AFFO payout ratio exceeds 85%"],
    health_score: 87,
    health_status: "HEALTHY",
    owner_decision: "HOLD_AND_COLLECT_YIELD",
    last_review_date: "2026-08-10",
    next_review_date: "2026-09-10",
  },
];

export function InvestmentThesisPanel({ theses = DEFAULT_THESES }: InvestmentThesisPanelProps) {
  const thesesList = theses && theses.length > 0 ? theses : DEFAULT_THESES;
  const [selectedThesisId, setSelectedThesisId] = useState<string>(thesesList[0]?.thesis_id || "");

  const activeThesis = thesesList.find((t) => t.thesis_id === selectedThesisId) || thesesList[0];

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

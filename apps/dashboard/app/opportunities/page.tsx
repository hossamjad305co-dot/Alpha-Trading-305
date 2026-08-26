"use client";

import React, { useState, useEffect } from "react";
import { TopStatusBar } from "@/components/navigation/top-status-bar";
import { MainSidebar } from "@/components/navigation/main-sidebar";
import { useLanguage } from "@/lib/i18n";

export default function OpportunitiesPage() {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";
  const [opportunities, setOpportunities] = useState<any[]>([]);

  const fetchOpportunities = async () => {
    try {
      const res = await fetch("/api/v1/trading/opportunities");
      if (res.ok) {
        setOpportunities(await res.json());
      }
    } catch {
      // Handled
    }
  };

  useEffect(() => {
    fetchOpportunities();
  }, []);

  return (
    <div className="min-h-screen bg-[#070b13] text-slate-100 font-sans selection:bg-cyan-600 selection:text-white">
      <TopStatusBar />
      <div className="flex">
        <MainSidebar />
        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-h-[calc(100vh-45px)]">
          {/* Header */}
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
            <div>
              <div className="flex items-center gap-2.5">
                <span className="text-2xl">🎯</span>
                <h1 className="text-xl font-extrabold text-slate-100 font-mono">
                  {isRtl ? "مصفوفة ترتيب الفرص الاستثمارية والحافة الصافية" : "Net Opportunity Ranking Matrix"}
                </h1>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-mono bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                  REAL COST-AWARE RANKING
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1">
                {isRtl
                  ? "حساب الحافة الصافية بعد خصم الفروقات السعرية، والعمولات، والانزلاق، وتكلفة توكنز الذكاء، والبنية التحتية"
                  : "Expected Net Edge = Gross P&L - Spread - Commission - Slippage - Funding - AI Token Cost - Infrastructure Cost"}
              </p>
            </div>

            <button
              onClick={fetchOpportunities}
              className="px-3.5 py-1.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 font-mono text-xs border border-slate-700 flex items-center gap-1.5 transition"
            >
              <span>🔄</span>
              <span>{isRtl ? "إعادة حساب الفرص" : "Re-Calculate Edge"}</span>
            </button>
          </div>

          {/* Matrix Table */}
          <div className="border border-slate-800 rounded-2xl overflow-hidden bg-slate-900/40">
            <div className="p-4 bg-slate-950/60 border-b border-slate-800 flex justify-between items-center">
              <span className="text-xs font-bold text-white font-mono uppercase">
                {isRtl ? "الفرص المرشحة عبر جميع المحركات (الحد الأقصى: 3 لكل محرك)" : "Ranked Cross-Engine Opportunity Pool (Max 3 / Engine)"}
              </span>
              <span className="text-[11px] font-mono text-slate-400">
                {opportunities.length} candidates evaluated
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs font-mono">
                <thead className="bg-slate-950 text-slate-400 border-b border-slate-800">
                  <tr>
                    <th className="p-3">Rank / Instrument</th>
                    <th className="p-3">Market</th>
                    <th className="p-3">Side</th>
                    <th className="p-3">Gross Expected</th>
                    <th className="p-3">Friction Costs</th>
                    <th className="p-3">AI Spend</th>
                    <th className="p-3">Net Edge ($)</th>
                    <th className="p-3">R:R Ratio</th>
                    <th className="p-3">Decision</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60 bg-slate-900/30">
                  {opportunities.map((op, i) => (
                    <tr key={i} className="hover:bg-slate-800/40 transition">
                      <td className="p-3">
                        <div className="font-bold text-white flex items-center gap-1.5">
                          <span className="text-slate-500">#{i + 1}</span>
                          <span>{op.symbol}</span>
                        </div>
                        <div className="text-[10px] text-slate-400">{op.candidate_id}</div>
                      </td>
                      <td className="p-3 text-slate-300 font-bold text-[11px]">{op.market_id}</td>
                      <td className="p-3">
                        <span
                          className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                            op.direction === "BUY"
                              ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/30"
                              : "bg-rose-500/20 text-rose-300 border border-rose-500/30"
                          }`}
                        >
                          {op.direction}
                        </span>
                      </td>
                      <td className="p-3 text-emerald-400 font-bold">+${op.gross_expected_pnl.toFixed(4)}</td>
                      <td className="p-3 text-rose-400">
                        -${(op.spread_cost_usd + op.commission_usd + op.slippage_usd).toFixed(4)}
                      </td>
                      <td className="p-3 text-amber-400">${op.ai_token_cost_usd.toFixed(4)}</td>
                      <td className="p-3">
                        <span
                          className={`font-bold text-sm ${
                            op.net_edge_usd > 0 ? "text-emerald-400" : "text-rose-400"
                          }`}
                        >
                          ${op.net_edge_usd.toFixed(4)}
                        </span>
                      </td>
                      <td className="p-3 text-slate-200 font-bold">{op.reward_to_risk}:1</td>
                      <td className="p-3">
                        <span
                          className={`px-2 py-0.5 rounded-full text-[10px] font-bold border ${
                            op.is_approved
                              ? "bg-emerald-500/10 text-emerald-400 border-emerald-500/30"
                              : "bg-rose-500/10 text-rose-400 border-rose-500/30"
                          }`}
                        >
                          {op.is_approved ? "APPROVED" : "REJECTED"}
                        </span>
                        {op.rejection_reason && (
                          <div className="text-[10px] text-rose-300/80 mt-0.5 truncate max-w-[150px]">
                            {op.rejection_reason}
                          </div>
                        )}
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}

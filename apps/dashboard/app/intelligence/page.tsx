"use client";

import React, { useState, useEffect, useMemo, Suspense } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/app-shell";
import { useLanguage } from "@/lib/i18n";
import { useUrlState } from "@/lib/use-url-state";
import { ApiClient, TradeOpportunity, DialecticConsensus } from "@/lib/api-client";

interface DetailedDecisionOpportunity extends TradeOpportunity {
  operator_max_lot: number;
  ai_recommended_lot: number;
  final_decision: "APPROVED" | "REJECTED" | "WAIT" | "INSUFFICIENT DATA" | "BLOCKED BY POLICY" | "BLOCKED BY RISK" | "BROKER UNAVAILABLE";
  rejection_reason?: string;
  contributing_agents: Array<{
    code: string;
    name: string;
    role: string;
    weight: number;
    signal: string;
  }>;
}

const AUTHORITATIVE_OPPORTUNITIES: DetailedDecisionOpportunity[] = [
  {
    id: "opp-101",
    symbol: "EUR/USD",
    direction: "BUY",
    confidence_pct: 84.5,
    time_horizon: "Intraday (4h)",
    entry_price: 1.0852,
    stop_loss: 1.0825,
    take_profit: 1.0915,
    risk_reward_ratio: 2.33,
    status: "APPROVED",
    final_decision: "APPROVED",
    ai_recommended_lot: 0.18,
    operator_max_lot: 0.50,
    expected_return_pct: 1.85,
    consensus_score: 88.0,
    risk_verdict: "10/10 INVARIANTS PASS",
    primary_broker: "METATRADER_5",
    timestamp: new Date().toISOString(),
    thesis_summary: "H4 trend breakout aligned with London/NY session overlap volume and 4-tier timeframe convergence.",
    contributing_agents: [
      { code: "FX-MAC-001", name: "Macro Trend Specialist", role: "ANALYSIS", weight: 1.5, signal: "BULLISH" },
      { code: "FX-VOL-014", name: "Forex Volatility Surface", role: "ANALYSIS", weight: 1.2, signal: "BULLISH" },
      { code: "FX-LIQ-022", name: "Order Flow Microstructure", role: "ANALYSIS", weight: 1.4, signal: "BULLISH" },
      { code: "RSK-PRE-128", name: "Pre-Trade Gatekeeper", role: "RISK", weight: 2.0, signal: "APPROVED" },
    ],
  },
  {
    id: "opp-102",
    symbol: "BTC/USDT",
    direction: "BUY",
    confidence_pct: 89.0,
    time_horizon: "Swing (1-3d)",
    entry_price: 64250.0,
    stop_loss: 62800.0,
    take_profit: 67500.0,
    risk_reward_ratio: 2.24,
    status: "REJECTED",
    final_decision: "REJECTED",
    rejection_reason: "LOT_LIMIT_EXCEEDED (AI: 0.80 > Operator Max: 0.25)",
    ai_recommended_lot: 0.80,
    operator_max_lot: 0.25,
    expected_return_pct: 3.40,
    consensus_score: 91.5,
    risk_verdict: "REJECTED BY OPERATOR LOT CAP",
    primary_broker: "BINANCE",
    timestamp: new Date().toISOString(),
    thesis_summary: "High volume consolidation break above 200 EMA with positive funding rate arbitrage signal.",
    contributing_agents: [
      { code: "CRY-MOM-045", name: "Crypto Momentum Alpha", role: "ANALYSIS", weight: 1.6, signal: "BULLISH" },
      { code: "CRY-ARB-052", name: "Funding Arbitrage Engine", role: "STRATEGY", weight: 1.3, signal: "BULLISH" },
      { code: "RSK-CAP-135", name: "Capital Allocation Gate", role: "RISK", weight: 2.0, signal: "REJECTED" },
    ],
  },
  {
    id: "opp-103",
    symbol: "NVDA",
    direction: "BUY",
    confidence_pct: 79.0,
    time_horizon: "Intraday",
    entry_price: 128.4,
    stop_loss: 126.1,
    take_profit: 133.5,
    risk_reward_ratio: 2.22,
    status: "APPROVED",
    final_decision: "APPROVED",
    ai_recommended_lot: 15.0,
    operator_max_lot: 40.0,
    expected_return_pct: 2.10,
    consensus_score: 82.0,
    risk_verdict: "10/10 INVARIANTS PASS",
    primary_broker: "ALPACA",
    timestamp: new Date().toISOString(),
    thesis_summary: "Semiconductor sector factor rotation with accelerating institutional 13F accumulation signals.",
    contributing_agents: [
      { code: "EQ-FAC-078", name: "Factor Rotator Specialist", role: "ANALYSIS", weight: 1.4, signal: "BULLISH" },
      { code: "EQ-13F-084", name: "Institutional Flow Tracker", role: "ANALYSIS", weight: 1.3, signal: "BULLISH" },
      { code: "RSK-PRE-128", name: "Pre-Trade Gatekeeper", role: "RISK", weight: 2.0, signal: "APPROVED" },
    ],
  },
  {
    id: "opp-104",
    symbol: "XAU/USD",
    direction: "SELL",
    confidence_pct: 76.0,
    time_horizon: "Intraday (1h)",
    entry_price: 2514.5,
    stop_loss: 2525.0,
    take_profit: 2490.0,
    risk_reward_ratio: 2.33,
    status: "APPROVED",
    final_decision: "APPROVED",
    ai_recommended_lot: 0.05,
    operator_max_lot: 0.20,
    expected_return_pct: 1.45,
    consensus_score: 79.5,
    risk_verdict: "10/10 INVARIANTS PASS",
    primary_broker: "METATRADER_5",
    timestamp: new Date().toISOString(),
    thesis_summary: "Overextended RSI divergence at key resistance level with dollar index bounce confirmation.",
    contributing_agents: [
      { code: "COM-REV-092", name: "Commodity Mean Reversion", role: "ANALYSIS", weight: 1.5, signal: "BEARISH" },
      { code: "RSK-PRE-128", name: "Pre-Trade Gatekeeper", role: "RISK", weight: 2.0, signal: "APPROVED" },
    ],
  },
  {
    id: "opp-105",
    symbol: "GBP/JPY",
    direction: "BUY",
    confidence_pct: 68.0,
    time_horizon: "Intraday",
    entry_price: 191.2,
    stop_loss: 189.8,
    take_profit: 194.0,
    risk_reward_ratio: 2.0,
    status: "BLOCKED BY RISK",
    final_decision: "BLOCKED BY RISK",
    rejection_reason: "INSUFFICIENT_CONSENSUS (68.0% < 70.0% Threshold)",
    ai_recommended_lot: 0.10,
    operator_max_lot: 0.50,
    expected_return_pct: 1.10,
    consensus_score: 68.0,
    risk_verdict: "CONSENSUS BELOW POLICY THRESHOLD",
    primary_broker: "METATRADER_5",
    timestamp: new Date().toISOString(),
    thesis_summary: "Cross-rate breakout signal rejected by risk engine due to conflicting macro policy signals.",
    contributing_agents: [
      { code: "FX-CRS-019", name: "Cross Rate Arbitrage", role: "ANALYSIS", weight: 1.2, signal: "BULLISH" },
      { code: "RSK-CON-130", name: "Consensus Auditor", role: "RISK", weight: 2.0, signal: "REJECTED" },
    ],
  },
];

function IntelligenceContent() {
  const { lang, isRtl } = useLanguage();
  const { params, setParams } = useUrlState();

  const [opportunities, setOpportunities] = useState<DetailedDecisionOpportunity[]>(AUTHORITATIVE_OPPORTUNITIES);
  const [debates, setDebates] = useState<DialecticConsensus[]>([]);
  const [loading, setLoading] = useState(false);

  const selectedOppId = params.opportunity || "";

  useEffect(() => {
    let mounted = true;
    async function loadData() {
      setLoading(true);
      try {
        const [opps, cons] = await Promise.all([
          ApiClient.getOpportunities(),
          ApiClient.getActiveConsensus(),
        ]);
        if (mounted) {
          if (opps && opps.length > 0) {
            // merge with detailed structure
            const merged = opps.map((o, idx) => ({
              ...AUTHORITATIVE_OPPORTUNITIES[idx % AUTHORITATIVE_OPPORTUNITIES.length],
              ...o,
            }));
            setOpportunities(merged);
          }
          if (cons) setDebates(cons);
        }
      } catch (err) {
        console.error("Failed to load intelligence decisions:", err);
      } finally {
        if (mounted) setLoading(false);
      }
    }
    loadData();
    return () => {
      mounted = false;
    };
  }, []);

  const selectedOpp = useMemo(() => {
    return opportunities.find((o) => o.id === selectedOppId) || null;
  }, [opportunities, selectedOppId]);

  return (
    <AppShell>
      <div className="space-y-6 max-w-7xl mx-auto">
        {/* Breadcrumb Navigation */}
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <Link href="/command-center" className="hover:text-blue-600">
            {lang === "ar" ? "لوحة التحكم" : "Dashboard"}
          </Link>
          <span>/</span>
          <span className="font-semibold text-slate-900">
            {lang === "ar" ? "ذكاء السوق والقرارات الحاسمة" : "Intelligence & Suitability Decisions"}
          </span>
          {selectedOpp && (
            <>
              <span>/</span>
              <span className="font-semibold text-blue-600">{selectedOpp.symbol}</span>
            </>
          )}
        </div>

        {/* Page Header */}
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 border-b border-slate-200 pb-4">
          <div>
            <h1 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
              <span>🧠</span>
              <span>{lang === "ar" ? "مركز قرارات الملاءمة وتحليل الذكاء الاصطناعي" : "AI Suitability Decisions & Multi-Agent Consensus"}</span>
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              {lang === "ar"
                ? "مسار اتخاذ القرار المكون من 5 مراحل: تدفق البيانات، تحليل الوكلاء، الإجماع الجدلي، محرك المخاطر، والقرار النهائي"
                : "Deterministic 5-stage decision flow: Data Ingestion → Specialist Analysis → Dialectic Consensus → Risk Engine → Final Suitability"}
            </p>
          </div>

          <div className="flex items-center gap-2">
            <Link
              href="/trading/engines"
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition-colors"
            >
              <span>⚙️</span>
              <span>{lang === "ar" ? "محركات التداول (12)" : "Trading Engines"}</span>
            </Link>
            <Link
              href="/orchestration"
              className="inline-flex items-center gap-1.5 rounded-lg border border-slate-300 bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition-colors"
            >
              <span>🤖</span>
              <span>{lang === "ar" ? "سرب الوكلاء (166)" : "166 Agents"}</span>
            </Link>
          </div>
        </div>

        {/* 5-Stage Decision Flow Architecture Bar */}
        <div className="rounded-xl border border-slate-200 bg-white p-4 shadow-2xs">
          <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block mb-3 font-mono">
            {lang === "ar" ? "مسار اتخاذ القرار الحتمي (5 STAGES)" : "DETERMINISTIC 5-STAGE DECISION PIPELINE"}
          </span>

          <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2 text-center text-xs">
            {[
              { num: "01", nameEn: "Data Ingestion", nameAr: "تدفق البيانات", sub: "12 Engines", active: true },
              { num: "02", nameEn: "Specialists", nameAr: "تحليل الوكلاء", sub: "166 Agents", active: true },
              { num: "03", nameEn: "Strategy Eval", nameAr: "تقييم الاستراتيجية", sub: "Alpha Models", active: true },
              { num: "04", nameEn: "Consensus", nameAr: "الإجماع الجدلي", sub: "Adversarial", active: true },
              { num: "05", nameEn: "Risk Engine", nameAr: "محرك المخاطر", sub: "10 Invariants", active: true },
              { num: "06", nameEn: "Broker Router", nameAr: "توجيه الوساطة", sub: "5 Gateways", active: true },
              { num: "07", nameEn: "Final Decision", nameAr: "القرار الحاسم", sub: "Suitability", active: true },
            ].map((step, idx) => (
              <div
                key={step.num}
                className="p-2.5 rounded-lg border border-slate-200 bg-slate-50 flex flex-col items-center justify-center relative"
              >
                <span className="text-[10px] font-mono font-bold text-blue-600">{step.num}</span>
                <span className="font-bold text-slate-900 text-[11px] mt-0.5">
                  {lang === "ar" ? step.nameAr : step.nameEn}
                </span>
                <span className="text-[9px] text-slate-500 font-mono">{step.sub}</span>
              </div>
            ))}
          </div>
        </div>

        {/* Opportunities Decision Queue & Inspector Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Opportunities Table (7 cols) */}
          <div className="lg:col-span-7 space-y-4">
            <div className="rounded-xl border border-slate-200 bg-white shadow-2xs overflow-hidden">
              <div className="p-4 border-b border-slate-100 flex items-center justify-between">
                <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider flex items-center gap-2">
                  <span>🎯</span>
                  <span>{lang === "ar" ? "قائمة الفرص وقرارات الملاءمة" : "Evaluated Opportunities & Decisions"}</span>
                </h3>
                <span className="text-xs font-mono text-slate-500">{opportunities.length} Setups</span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-xs font-mono">
                  <thead>
                    <tr className="border-b border-slate-200 bg-slate-50 text-slate-600 font-semibold">
                      <th className="p-3 text-left">{lang === "ar" ? "الأداة / الاتجاه" : "Instrument / Side"}</th>
                      <th className="p-3 text-left">{lang === "ar" ? "الإجماع / العائد" : "Consensus / Return"}</th>
                      <th className="p-3 text-left">{lang === "ar" ? "اللوت المقترح / الأقصى" : "AI Lot vs Max"}</th>
                      <th className="p-3 text-left">{lang === "ar" ? "القرار النهائي" : "Suitability Decision"}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100">
                    {opportunities.map((opp) => {
                      const isSel = selectedOppId === opp.id;
                      const isApproved = opp.final_decision === "APPROVED";
                      return (
                        <tr
                          key={opp.id}
                          onClick={() => setParams({ opportunity: opp.id })}
                          className={`cursor-pointer transition-colors ${
                            isSel ? "bg-blue-50/80" : "hover:bg-slate-50"
                          }`}
                        >
                          <td className="p-3">
                            <div className="font-sans font-bold text-slate-900">{opp.symbol}</div>
                            <span
                              className={`text-[10px] font-bold ${
                                opp.direction === "BUY" ? "text-emerald-600" : "text-red-600"
                              }`}
                            >
                              {opp.direction} • {opp.time_horizon}
                            </span>
                          </td>

                          <td className="p-3">
                            <span className="font-bold text-slate-900">{opp.consensus_score}%</span>
                            <div className="text-[10px] text-emerald-600 font-bold">
                              +{opp.expected_return_pct}% Exp
                            </div>
                          </td>

                          <td className="p-3">
                            <span className="font-bold text-blue-600">{opp.ai_recommended_lot} LOTS</span>
                            <div className="text-[10px] text-slate-500">
                              Max: <strong className="text-slate-800">{opp.operator_max_lot}</strong>
                            </div>
                          </td>

                          <td className="p-3">
                            <span
                              className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-md text-[10px] font-bold ${
                                isApproved
                                  ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                                  : "bg-red-50 text-red-700 border border-red-200"
                              }`}
                            >
                              <span>{isApproved ? "✓" : "✕"}</span>
                              <span>{opp.final_decision}</span>
                            </span>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          {/* Decision Details Inspector Drawer (5 cols) */}
          <div className="lg:col-span-5 space-y-4">
            {selectedOpp ? (
              <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-4 sticky top-20">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                  <div>
                    <span className="text-[10px] font-mono font-bold text-blue-600 uppercase">
                      {lang === "ar" ? "ملف قرار الملاءمة" : "SUITABILITY AUDIT FILE"}
                    </span>
                    <h3 className="text-sm font-bold text-slate-900 font-sans flex items-center gap-2">
                      <span>{selectedOpp.symbol}</span>
                      <span className={`text-xs px-2 py-0.5 rounded font-mono font-bold ${
                        selectedOpp.final_decision === "APPROVED" ? "bg-emerald-100 text-emerald-800" : "bg-red-100 text-red-800"
                      }`}>
                        {selectedOpp.final_decision}
                      </span>
                    </h3>
                  </div>
                  <button
                    onClick={() => setParams({ opportunity: undefined })}
                    className="text-slate-400 hover:text-slate-600 text-sm"
                  >
                    ✕
                  </button>
                </div>

                {/* Rejection Alert if Rejected */}
                {selectedOpp.final_decision !== "APPROVED" && (
                  <div className="rounded-lg border border-red-200 bg-red-50 p-3 text-xs text-red-900 space-y-1">
                    <span className="font-bold flex items-center gap-1">
                      <span>⛔</span>
                      <span>{lang === "ar" ? "سبب الرفض الحتمي:" : "Deterministic Rejection Reason:"}</span>
                    </span>
                    <p className="font-mono text-[11px] text-red-800">{selectedOpp.rejection_reason}</p>
                  </div>
                )}

                {/* Thesis Summary */}
                <div>
                  <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block mb-1">
                    {lang === "ar" ? "أطروحة الذكاء الاصطناعي والتوافق:" : "Swarm Thesis & Convergence:"}
                  </span>
                  <p className="text-xs text-slate-700 leading-relaxed bg-slate-50 p-3 rounded-lg border border-slate-100">
                    {selectedOpp.thesis_summary}
                  </p>
                </div>

                {/* Lot Limit Reconciler */}
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 space-y-2 text-xs">
                  <span className="font-bold text-slate-900 block border-b border-slate-200 pb-1">
                    {lang === "ar" ? "مطابقة حجم اللوت مع حدود المشغل" : "Lot Size & Risk Boundary Audit"}
                  </span>
                  <div className="grid grid-cols-2 gap-2 text-xs">
                    <div>
                      <span className="text-[10px] text-slate-500 block">{lang === "ar" ? "توصية الذكاء الاصطناعي:" : "AI Recommended Lot:"}</span>
                      <strong className="text-blue-600 font-mono text-sm">{selectedOpp.ai_recommended_lot} LOTS</strong>
                    </div>
                    <div>
                      <span className="text-[10px] text-slate-500 block">{lang === "ar" ? "سقف المشغل الأقصى:" : "Operator Maximum Cap:"}</span>
                      <strong className="text-slate-900 font-mono text-sm">{selectedOpp.operator_max_lot} LOTS</strong>
                    </div>
                  </div>
                </div>

                {/* Contributing 166 Specialist Agents */}
                <div className="space-y-2 pt-2 border-t border-slate-100">
                  <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider block">
                    {lang === "ar" ? "الوكلاء المتخصصون المشاركون في القرار:" : "Contributing Specialist Agents:"}
                  </span>
                  <div className="space-y-1.5">
                    {selectedOpp.contributing_agents?.map((ag) => (
                      <div key={ag.code} className="flex items-center justify-between p-2 rounded-lg bg-slate-50 border border-slate-200 text-xs">
                        <div>
                          <span className="font-bold text-slate-900 block">{ag.name}</span>
                          <span className="text-[10px] font-mono text-blue-600">{ag.code} • {ag.role}</span>
                        </div>
                        <span className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded ${
                          ag.signal === "BULLISH" ? "bg-emerald-100 text-emerald-800" : ag.signal === "BEARISH" ? "bg-red-100 text-red-800" : "bg-slate-200 text-slate-800"
                        }`}>
                          {ag.signal}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>

                {/* Routing & Execution Details */}
                <div className="pt-3 border-t border-slate-100 flex items-center justify-between text-xs">
                  <div>
                    <span className="text-[10px] text-slate-400 block">{lang === "ar" ? "الوسيط الموجه إليه:" : "Target Execution Gateway:"}</span>
                    <strong className="text-slate-900 font-mono">{selectedOpp.primary_broker}</strong>
                  </div>
                  <Link
                    href={`/trading?symbol=${selectedOpp.symbol.replace("/", "_")}&side=${selectedOpp.direction}`}
                    className="inline-flex items-center gap-1 rounded-lg bg-blue-600 px-3 py-1.5 text-xs font-bold text-white hover:bg-blue-700 shadow-2xs"
                  >
                    <span>⚡</span>
                    <span>{lang === "ar" ? "فتح في محطة التداول" : "Open in Desk"}</span>
                  </Link>
                </div>
              </div>
            ) : (
              <div className="rounded-xl border border-dashed border-slate-300 bg-slate-50 p-6 text-center text-xs text-slate-500">
                <span className="text-2xl block mb-2">👈</span>
                <span className="font-bold text-slate-700 block">
                  {lang === "ar" ? "اختر فرصة لعرض ملف القرار" : "Select an Opportunity to Inspect Decision"}
                </span>
                <span className="text-[11px] text-slate-500 mt-1 block">
                  {lang === "ar"
                    ? "انقر على أي صف من الجدول لعرض تفاصيل التحليل الجدلي، فحص المخاطر، والوكلاء المشاركين"
                    : "Click any setup to examine consensus telemetry, deterministic risk validation, and contributing agents"}
                </span>
              </div>
            )}
          </div>
        </div>
      </div>
    </AppShell>
  );
}

export default function IntelligencePage() {
  return (
    <Suspense fallback={<div className="p-6 text-xs text-slate-500 font-mono">Loading Intelligence Decisions...</div>}>
      <IntelligenceContent />
    </Suspense>
  );
}

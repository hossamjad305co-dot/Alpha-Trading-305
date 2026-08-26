"use client";

import React, { useState } from "react";
import { TopStatusBar } from "@/components/navigation/top-status-bar";
import { MainSidebar } from "@/components/navigation/main-sidebar";
import { useLanguage } from "@/lib/i18n";

export default function ReportsPage() {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [activeTab, setActiveTab] = useState<"paper" | "ai" | "incidents">("paper");

  return (
    <div className="min-h-screen bg-[#070b13] text-slate-100 font-sans selection:bg-cyan-600 selection:text-white">
      <TopStatusBar />

      <div className="flex">
        <MainSidebar />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-h-[calc(100vh-45px)]">
          {/* Header */}
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
            <div>
              <h1 className="text-xl font-extrabold text-slate-100 flex items-center gap-2.5">
                <span>📑</span>
                <span>{isRtl ? "التقارير المؤسسية والتحليلات وسجل الأداء" : "Institutional Reports & Paper Audit"}</span>
              </h1>
              <p className="text-xs text-slate-400 mt-0.5">
                {isRtl
                  ? "تقارير فترة التحقق التجريبي (30 يوماً)، تحليل مناظرات الذكاء الاصطناعي، ومطابقة الأوامر"
                  : "30-day paper trading validation reports, AI consensus audit, and slippage reconciliation"}
              </p>
            </div>
          </div>

          {/* Navigation Tabs */}
          <div className="flex gap-2 border-b border-slate-800 text-xs">
            <button
              onClick={() => setActiveTab("paper")}
              className={`px-4 py-2.5 font-bold border-b-2 transition ${
                activeTab === "paper" ? "border-cyan-400 text-cyan-400 bg-cyan-500/5" : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              {isRtl ? "تقرير التحقق من التداول التجريبي (30 يوماً)" : "30-Day Paper Trading Program"}
            </button>
            <button
              onClick={() => setActiveTab("ai")}
              className={`px-4 py-2.5 font-bold border-b-2 transition ${
                activeTab === "ai" ? "border-cyan-400 text-cyan-400 bg-cyan-500/5" : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              {isRtl ? "تقرير دقة سرب الذكاء والمناظرة" : "AI Swarm Accuracy & Consensus"}
            </button>
            <button
              onClick={() => setActiveTab("incidents")}
              className={`px-4 py-2.5 font-bold border-b-2 transition ${
                activeTab === "incidents" ? "border-cyan-400 text-cyan-400 bg-cyan-500/5" : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              {isRtl ? "سجل الحوادث وصمامات الأمان" : "Safety Vetoes & Incidents"}
            </button>
          </div>

          {/* Tab 1: Paper Program */}
          {activeTab === "paper" && (
            <div className="p-5 bg-[#0c1322] border border-slate-800 rounded-2xl space-y-4 shadow-xl text-xs">
              <div className="flex items-center justify-between">
                <span className="font-bold text-sm text-slate-100">{isRtl ? "برنامج التحقق والتأهيل التجريبي المستمر:" : "Continuous Paper Validation Program:"}</span>
                <span className="px-2.5 py-1 rounded-full font-mono text-[10px] bg-emerald-950 text-emerald-400 border border-emerald-800">
                  DAY 1 / 30 (PASSING 100%)
                </span>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 font-mono text-[11px]">
                <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800">
                  <span className="text-slate-400 block">{isRtl ? "نسبة الصفقات الرابحة:" : "Win Rate:"}</span>
                  <span className="text-emerald-400 font-bold text-sm">66.7%</span>
                </div>
                <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800">
                  <span className="text-slate-400 block">{isRtl ? "معامل الربح (Profit Factor):" : "Profit Factor:"}</span>
                  <span className="text-cyan-400 font-bold text-sm">2.42</span>
                </div>
                <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800">
                  <span className="text-slate-400 block">{isRtl ? "أقصى تراجع لحظي:" : "Max Drawdown:"}</span>
                  <span className="text-indigo-400 font-bold text-sm">0.18% (&lt; 4.0%)</span>
                </div>
              </div>
            </div>
          )}

          {/* Tab 2: AI */}
          {activeTab === "ai" && (
            <div className="p-5 bg-[#0c1322] border border-slate-800 rounded-2xl space-y-3 text-xs">
              <div className="font-bold text-sm text-slate-100">{isRtl ? "تحليل جولات النقاش والرفض المعاكس:" : "Dialectic Debate & Adversarial Rejections:"}</div>
              <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800 font-mono text-[11px] text-slate-300">
                Total Decisions Evaluated: 24 | Consensus Rate: 79.2% | Critic Veto Rate: 20.8%
              </div>
            </div>
          )}

          {/* Tab 3: Incidents */}
          {activeTab === "incidents" && (
            <div className="p-5 bg-[#0c1322] border border-slate-800 rounded-2xl space-y-3 text-xs">
              <div className="font-bold text-sm text-slate-100">{isRtl ? "سجل تفعيل صمامات الأمان وإيقاف الأوامر:" : "Safety Interventions & Risk Vetoes:"}</div>
              <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800 font-mono text-[11px] text-amber-300">
                Zero security breaches. 2 orders safely intercepted by deterministic risk invariants before dispatch.
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

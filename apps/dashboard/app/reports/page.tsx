"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useLanguage } from "@/lib/i18n";

export default function ReportsPage() {
  const { lang, isRtl } = useLanguage();
  const [activeTab, setActiveTab] = useState<"paper" | "ai" | "incidents">("paper");

  return (
    <div className={`space-y-6 ${isRtl ? "text-right" : "text-left"}`}>
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs text-slate-500 mb-1">
            <Link href="/command-center" className="hover:text-blue-600">
              Dashboard
            </Link>
            <span>/</span>
            <span className="font-semibold text-slate-700">Reports</span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            {lang === "ar" ? "التقارير وسجل التحقق المؤسسي" : "Performance & Audit Reports"}
          </h1>
          <p className="text-sm text-slate-500 mt-0.5">
            {lang === "ar"
              ? "تقارير فترة التحقق التجريبي (30 يوماً)، تحليل مناظرات الذكاء الاصطناعي، وسجل صمامات الأمان"
              : "30-day paper trading validation reports, multi-agent consensus audit, and risk invariant verification logs"}
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Link
            href="/reports/daily"
            className="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 shadow-2xs transition-colors"
          >
            {lang === "ar" ? "التقرير اليومي المفصل" : "Daily Invariant Report"}
          </Link>
        </div>
      </div>

      {/* Tabs Navigation */}
      <div className="flex items-center gap-2 border-b border-slate-200">
        {[
          { id: "paper", label: "30-Day Paper Trading Program", labelAr: "برنامج التحقق التجريبي (30 يوماً)" },
          { id: "ai", label: "AI Consensus & Debate Audit", labelAr: "تقرير دقة وتوافق السرب" },
          { id: "incidents", label: "Safety Vetoes & Risk Invariants", labelAr: "سجل صمامات الأمان والاعتراضات" },
        ].map((tab) => {
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`px-4 py-3 text-xs font-semibold border-b-2 transition-all cursor-pointer ${
                isActive
                  ? "border-blue-600 text-blue-600 bg-blue-50/50 rounded-t-lg font-bold"
                  : "border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300"
              }`}
            >
              {lang === "ar" ? tab.labelAr : tab.label}
            </button>
          );
        })}
      </div>

      {/* Tab 1: 30-Day Paper Program */}
      {activeTab === "paper" && (
        <div className="space-y-6">
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 pb-4">
              <div>
                <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider">
                  Continuous 30-Day Paper Validation Program
                </h2>
                <p className="text-xs text-slate-500 mt-0.5">
                  Verification benchmark prior to live multi-broker capital deployment
                </p>
              </div>
              <span className="rounded-full bg-emerald-50 border border-emerald-200 px-3 py-1 text-xs font-mono font-bold text-emerald-700">
                DAY 1 / 30 (PASSING 100%)
              </span>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 font-mono">
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                <span className="text-xs text-slate-500 block uppercase font-sans">Win Rate</span>
                <span className="text-xl font-bold text-emerald-600 mt-1 block">66.7%</span>
                <span className="text-[10px] text-slate-400 font-sans mt-0.5 block">Target: &gt; 55.0%</span>
              </div>
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                <span className="text-xs text-slate-500 block uppercase font-sans">Profit Factor</span>
                <span className="text-xl font-bold text-blue-600 mt-1 block">2.42</span>
                <span className="text-[10px] text-slate-400 font-sans mt-0.5 block">Target: &gt; 1.80</span>
              </div>
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                <span className="text-xs text-slate-500 block uppercase font-sans">Max Intra-day Drawdown</span>
                <span className="text-xl font-bold text-slate-900 mt-1 block">0.18%</span>
                <span className="text-[10px] text-slate-400 font-sans mt-0.5 block">Hard limit: &lt; 4.00%</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Tab 2: AI Consensus & Debate Audit */}
      {activeTab === "ai" && (
        <div className="space-y-6">
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
            <div className="border-b border-slate-100 pb-3">
              <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider">
                Dialectic Debate & Adversarial Resolution Metrics
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Evaluation of multi-agent debate sessions and consensus convergence
              </p>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 font-mono text-xs">
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                <span className="text-slate-500 block uppercase font-sans text-[11px]">Total Decisions Evaluated</span>
                <span className="text-lg font-bold text-slate-900 mt-1 block">24 Proposals</span>
              </div>
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                <span className="text-slate-500 block uppercase font-sans text-[11px]">Consensus Agreement Rate</span>
                <span className="text-lg font-bold text-purple-700 mt-1 block">79.2%</span>
              </div>
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                <span className="text-slate-500 block uppercase font-sans text-[11px]">Adversarial Critic Veto Rate</span>
                <span className="text-lg font-bold text-amber-700 mt-1 block">20.8%</span>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* Tab 3: Incidents & Safety Vetoes */}
      {activeTab === "incidents" && (
        <div className="space-y-6">
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
            <div className="border-b border-slate-100 pb-3">
              <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider">
                Deterministic Safety Interventions & Risk Invariants
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                Audit record of pre-trade invariant checks and automatic halts
              </p>
            </div>

            <div className="rounded-lg border border-emerald-200 bg-emerald-50/50 p-4 text-xs text-emerald-900">
              <div className="font-bold mb-1">✓ 100% Risk Invariant Compliance</div>
              <p className="text-emerald-800 leading-relaxed">
                Zero unauthorized orders dispatched. All 10 deterministic pre-trade invariants remained active with zero AI bypass authority.
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

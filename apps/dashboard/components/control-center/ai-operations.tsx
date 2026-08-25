"use client";

import React, { useState } from "react";
import {
  Brain,
  Cpu,
  Layers,
  Sparkles,
  Zap,
  Activity,
  AlertCircle,
  Database,
  ArrowRight,
  ShieldCheck,
  RotateCcw,
} from "lucide-react";
import { useI18n } from "@/lib/i18n";

export interface AIOperationsProps {
  overview?: any;
  profitability?: any;
}

export function AIOperations({ overview, profitability }: AIOperationsProps) {
  const { isRtl } = useI18n();

  return (
    <div className="space-y-6 animate-fade-in font-sans">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 p-5 bg-gradient-to-r from-slate-900 via-purple-950/40 to-slate-900 border border-purple-500/20 rounded-2xl shadow-xl">
        <div className="flex items-center gap-3.5">
          <div className="p-3 bg-purple-500/10 text-purple-400 rounded-xl border border-purple-500/30">
            <Brain className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-lg font-extrabold text-white">
              {isRtl ? "عمليات وسرب عملاء الذكاء الاصطناعي (AI Swarm Operations)" : "AI Swarm Operations & Escalation Hierarchy"}
            </h2>
            <p className="text-xs text-slate-400 font-mono">
              166+ Specialized Agents • L0-L3 Escalation Matrix • Zero-Cost Token Governance
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2 font-mono text-xs">
          <span className="px-3 py-1 bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 rounded-full font-bold flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
            SWARM RUNNING
          </span>
        </div>
      </div>

      {/* Escalation Hierarchy (L0 to L3) */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 font-mono text-xs">
        {/* Tier L0 */}
        <div className="p-5 bg-slate-900/90 border border-slate-800 rounded-2xl space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-emerald-400">TIER L0: PURE QUANT</span>
            <span className="px-2 py-0.5 bg-emerald-500/20 text-emerald-400 rounded text-[10px]">$0.00 COST</span>
          </div>
          <p className="text-[11px] text-slate-400 leading-relaxed">
            Local ultra-low latency mathematical filters, HMM market regime classifier, BOS / FVG detection, 1.8x ATR stops.
          </p>
          <div className="pt-2 border-t border-slate-800 text-[10px] text-slate-500">
            Latency: <strong>&lt; 5ms</strong> • Model: <strong>Local Math Core</strong>
          </div>
        </div>

        {/* Tier L1 */}
        <div className="p-5 bg-slate-900/90 border border-slate-800 rounded-2xl space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-cyan-400">TIER L1: FAST FILTER</span>
            <span className="px-2 py-0.5 bg-cyan-500/20 text-cyan-400 rounded text-[10px]">MICRO COST</span>
          </div>
          <p className="text-[11px] text-slate-400 leading-relaxed">
            Rapid news screening, economic calendar impact filtering, sentiment categorization, and initial candidate veto.
          </p>
          <div className="pt-2 border-t border-slate-800 text-[10px] text-slate-500">
            Latency: <strong>200-400ms</strong> • Model: <strong>Gemini 2.0 Flash / Haiku</strong>
          </div>
        </div>

        {/* Tier L2 */}
        <div className="p-5 bg-slate-900/90 border border-slate-800 rounded-2xl space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-indigo-400">TIER L2: DEEP SYNTHESIS</span>
            <span className="px-2 py-0.5 bg-indigo-500/20 text-indigo-400 rounded text-[10px]">BALANCED</span>
          </div>
          <p className="text-[11px] text-slate-400 leading-relaxed">
            Market regime thesis generation, cross-asset correlation analysis, order book liquidity profiling, and risk analysis.
          </p>
          <div className="pt-2 border-t border-slate-800 text-[10px] text-slate-500">
            Latency: <strong>500-1200ms</strong> • Model: <strong>Claude 3.5 Sonnet / GPT-4o</strong>
          </div>
        </div>

        {/* Tier L3 */}
        <div className="p-5 bg-slate-900/90 border border-slate-800 rounded-2xl space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-bold text-purple-400">TIER L3: REASONING & VETO</span>
            <span className="px-2 py-0.5 bg-purple-500/20 text-purple-400 rounded text-[10px]">FLAGSHIP</span>
          </div>
          <p className="text-[11px] text-slate-400 leading-relaxed">
            Adversarial Devil's Advocate debate, portfolio tail-risk evaluation, complex macro scenario forecasting, and consensus supervisor.
          </p>
          <div className="pt-2 border-t border-slate-800 text-[10px] text-slate-500">
            Latency: <strong>1.5-3.0s</strong> • Model: <strong>Claude 3.7 / o3-mini / R1</strong>
          </div>
        </div>
      </div>
    </div>
  );
}

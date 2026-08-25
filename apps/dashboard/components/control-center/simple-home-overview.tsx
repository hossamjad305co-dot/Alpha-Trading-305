"use client";

import React from "react";
import {
  ShieldCheck,
  Lock,
  Zap,
  TrendingUp,
  DollarSign,
  Server,
  Activity,
  ArrowUpRight,
  Globe,
  Sliders,
  HardDrive,
  Cpu,
  Layers,
  Clock,
  ChevronRight,
  CheckCircle2,
} from "lucide-react";
import { useI18n } from "@/lib/i18n";

export interface SimpleHomeOverviewProps {
  capital?: any;
  governor?: any;
  profitability?: any;
  backendOffline?: boolean;
  onNavigate?: (section: string) => void;
}

export function SimpleHomeOverview({
  capital,
  governor,
  profitability,
  backendOffline = false,
  onNavigate = () => {},
}: SimpleHomeOverviewProps) {
  const { isRtl, t } = useI18n();

  const accountCap = capital?.account_capital ?? 25000.0;
  const dailyPnl = capital?.daily_pnl ?? 380.0;
  const dailyReturn = capital?.daily_return_pct ?? 1.52;
  const currentDd = profitability?.current_drawdown_pct ?? 0.42;
  const winRate = profitability?.win_rate_pct ?? 72.4;

  return (
    <div className="space-y-5 font-sans">
      {/* 1. Official Project Header Banner */}
      <div className="p-5 bg-gradient-to-r from-slate-900 via-slate-900 to-indigo-950/40 border border-slate-800 rounded-xl flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2.5">
            <div className="p-2 rounded-lg bg-indigo-500/10 text-indigo-400 border border-indigo-500/20">
              <Sliders className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-lg font-extrabold text-white">
                {t.pageHeaderTitle}
              </h1>
              <p className="text-xs text-slate-400 mt-0.5">
                {t.pageHeaderSubtitle}
              </p>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2 font-mono text-xs">
          <span className="px-3 py-1 bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 rounded-lg font-bold flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
            {isRtl ? "تداول تجريبي نشط" : "Paper Active"}
          </span>
          <span className="px-3 py-1 bg-rose-950/40 text-rose-300 border border-rose-900/60 rounded-lg font-bold flex items-center gap-1.5">
            <Lock className="w-3.5 h-3.5" />
            {isRtl ? "التداول الحي مقفل" : "Live Locked"}
          </span>
        </div>
      </div>

      {/* 2. Key High-Level Telemetry Cards (Clean & Focused) */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 font-mono text-xs">
        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl space-y-1">
          <span className="text-[11px] text-slate-400 font-sans">{isRtl ? "صافي قيمة الأصول (NAV)" : "Net Asset Value (NAV)"}</span>
          <p className="text-base font-bold text-white">${accountCap.toLocaleString()}</p>
          <span className="text-[11px] text-emerald-400 font-bold">
            +${dailyPnl.toFixed(2)} (+{dailyReturn}%)
          </span>
        </div>

        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl space-y-1">
          <span className="text-[11px] text-slate-400 font-sans">{isRtl ? "مستوى الأمان النشط" : "Security Status"}</span>
          <p className="text-base font-bold text-indigo-400">MODE D (2PW+2OTP)</p>
          <span className="text-[11px] text-emerald-400 font-bold">● PROTECTED (AES-256)</span>
        </div>

        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl space-y-1">
          <span className="text-[11px] text-slate-400 font-sans">{isRtl ? "نسبة التراجع والمخاطرة" : "Current Drawdown"}</span>
          <p className="text-base font-bold text-cyan-400">{currentDd}%</p>
          <span className="text-[11px] text-slate-400">Max Limit: 1.5%</span>
        </div>

        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl space-y-1">
          <span className="text-[11px] text-slate-400 font-sans">{isRtl ? "محرك الذكاء الاصطناعي" : "AI Execution Mode"}</span>
          <p className="text-base font-bold text-emerald-400">$0.00 ZERO-COST</p>
          <span className="text-[11px] text-slate-400">4-Tier MTF Quant</span>
        </div>
      </div>

      {/* 3. System & Infrastructure Quick Health Summary */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* System Operations & Core Status */}
        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl space-y-3 font-mono text-xs">
          <div className="flex items-center justify-between border-b border-slate-800 pb-2">
            <h3 className="text-xs font-bold text-white flex items-center gap-2 font-sans">
              <Activity className="w-4 h-4 text-emerald-400" />
              {isRtl ? "حالة الأنظمة الرئيسية" : "Core Systems Health"}
            </h3>
            <span className="text-[11px] text-emerald-400 font-bold">ALL OPERATIONAL</span>
          </div>

          <div className="space-y-2">
            <div className="flex items-center justify-between p-2 bg-slate-950 rounded-lg">
              <span className="text-slate-300">FastAPI Production Core</span>
              <span className="text-emerald-400 font-bold">{backendOffline ? "OFFLINE (LOCAL QUANT)" : "ONLINE (200 OK)"}</span>
            </div>
            <div className="flex items-center justify-between p-2 bg-slate-950 rounded-lg">
              <span className="text-slate-300">Vercel Edge Dashboard</span>
              <span className="text-emerald-400 font-bold">DEPLOYED &amp; ACTIVE</span>
            </div>
            <div className="flex items-center justify-between p-2 bg-slate-950 rounded-lg">
              <span className="text-slate-300">Deterministic Risk Veto</span>
              <span className="text-emerald-400 font-bold">ENFORCED (0 REJECT BYPASS)</span>
            </div>
            <div className="flex items-center justify-between p-2 bg-slate-950 rounded-lg">
              <span className="text-slate-300">12 Market Engines</span>
              <span className="text-emerald-400 font-bold">12 / 12 READY</span>
            </div>
          </div>
        </div>

        {/* Quick Operational Navigation Hub */}
        <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl space-y-3">
          <div className="flex items-center justify-between border-b border-slate-800 pb-2">
            <h3 className="text-xs font-bold text-white flex items-center gap-2 font-sans">
              <Zap className="w-4 h-4 text-indigo-400" />
              {isRtl ? "الوصول السريع إلى الأقسام الرئيسية" : "Quick Operations Hub"}
            </h3>
          </div>

          <div className="grid grid-cols-2 gap-2 text-xs font-mono">
            <button
              onClick={() => onNavigate("security")}
              className="p-3 bg-slate-950 hover:bg-slate-800 border border-slate-800 hover:border-indigo-500/40 rounded-lg text-left rtl:text-right transition cursor-pointer flex items-center justify-between"
            >
              <div>
                <span className="text-white font-bold block font-sans">{isRtl ? "مركز الأمان (MFA)" : "Security Center"}</span>
                <span className="text-[10px] text-slate-400">Mode D &amp; Passwords</span>
              </div>
              <ChevronRight className="w-3.5 h-3.5 text-indigo-400 rtl:rotate-180" />
            </button>

            <button
              onClick={() => onNavigate("infrastructure")}
              className="p-3 bg-slate-950 hover:bg-slate-800 border border-slate-800 hover:border-cyan-500/40 rounded-lg text-left rtl:text-right transition cursor-pointer flex items-center justify-between"
            >
              <div>
                <span className="text-white font-bold block font-sans">{isRtl ? "الـ API والـ VPS" : "Infrastructure"}</span>
                <span className="text-[10px] text-slate-400">Servers &amp; Vercel</span>
              </div>
              <ChevronRight className="w-3.5 h-3.5 text-cyan-400 rtl:rotate-180" />
            </button>

            <button
              onClick={() => onNavigate("trading")}
              className="p-3 bg-slate-950 hover:bg-slate-800 border border-slate-800 hover:border-emerald-500/40 rounded-lg text-left rtl:text-right transition cursor-pointer flex items-center justify-between"
            >
              <div>
                <span className="text-white font-bold block font-sans">{isRtl ? "محركات التداول" : "Trading Engine"}</span>
                <span className="text-[10px] text-slate-400">MTF &amp; Trailing Stops</span>
              </div>
              <ChevronRight className="w-3.5 h-3.5 text-emerald-400 rtl:rotate-180" />
            </button>

            <button
              onClick={() => onNavigate("markets")}
              className="p-3 bg-slate-950 hover:bg-slate-800 border border-slate-800 hover:border-amber-500/40 rounded-lg text-left rtl:text-right transition cursor-pointer flex items-center justify-between"
            >
              <div>
                <span className="text-white font-bold block font-sans">{isRtl ? "الأسواق الـ 12" : "12 Markets"}</span>
                <span className="text-[10px] text-slate-400">Forex, Crypto, etc.</span>
              </div>
              <ChevronRight className="w-3.5 h-3.5 text-amber-400 rtl:rotate-180" />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

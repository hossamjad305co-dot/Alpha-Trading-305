"use client";

import React from "react";
import { Lock, ShieldAlert, ShieldCheck, Activity, RefreshCw, Zap, AlertOctagon, Globe, Server, Cpu } from "lucide-react";
import { StatusBadge } from "./ui-elements";
import { useI18n } from "@/lib/i18n";

export interface SystemStatusBarProps {
  capital?: {
    account_capital?: number;
    daily_pnl?: number;
    daily_return_pct?: number;
  };
  governor?: {
    stage?: string;
  };
  securityMode?: string;
  isRefreshing?: boolean;
  backendOffline?: boolean;
  onRefresh?: () => void;
  onEmergencyHalt?: () => void;
}

export function SystemStatusBar({
  capital = { account_capital: 25000.0, daily_pnl: 380.0, daily_return_pct: 1.52 },
  governor = { stage: "NORMAL" },
  securityMode = "MODE_D",
  isRefreshing = false,
  backendOffline = false,
  onRefresh = () => {},
  onEmergencyHalt,
}: SystemStatusBarProps) {
  const { language, setLanguage, t, isRtl } = useI18n();

  const accountCap = capital.account_capital ?? 25000.0;
  const dailyPnl = capital.daily_pnl ?? 380.0;
  const dailyReturn = capital.daily_return_pct ?? 1.52;
  const govStage = governor.stage ?? "NORMAL";

  return (
    <header className="sticky top-0 z-30 flex flex-wrap items-center justify-between border-b border-slate-800 bg-[#0a0f1d]/95 backdrop-blur px-6 py-2 font-mono text-xs shadow-md gap-2">
      {/* Title & Official Project Identity */}
      <div className="flex items-center space-x-3 rtl:space-x-reverse">
        <div className="h-2.5 w-2.5 rounded-full bg-cyan-400 animate-pulse shadow-sm shadow-cyan-400/50" />
        <span className="font-extrabold text-slate-100 tracking-wider text-sm font-sans flex items-center gap-1.5">
          {t.brandTitle}{" "}
          <span className="text-indigo-400 text-xs font-mono font-semibold px-2 py-0.5 rounded bg-indigo-950/60 border border-indigo-500/30">
            {t.brandSubtitle}
          </span>
        </span>
      </div>

      {/* Global Real-Time Operational Badges */}
      <div className="flex flex-wrap items-center space-x-2 rtl:space-x-reverse">
        {/* System Health */}
        <div className="hidden sm:flex items-center space-x-1.5 rtl:space-x-reverse px-2.5 py-1 rounded bg-slate-900/90 border border-slate-800 text-emerald-400">
          <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-pulse" />
          <span className="text-[11px] font-sans font-medium">{t.systemOperational}</span>
        </div>

        {/* Security Status & Mode */}
        <div className="flex items-center space-x-1.5 rtl:space-x-reverse px-2.5 py-1 rounded bg-indigo-950/60 border border-indigo-500/40 text-indigo-300">
          <ShieldCheck className="w-3.5 h-3.5 text-indigo-400" />
          <span className="text-[11px] font-sans font-bold">{t.securityProtected}</span>
          <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-indigo-900/80 border border-indigo-400/40 text-indigo-200">
            {securityMode}
          </span>
        </div>

        {/* Paper Simulation Mode */}
        <div className="hidden md:flex items-center space-x-1.5 rtl:space-x-reverse px-2.5 py-1 rounded bg-emerald-950/40 border border-emerald-500/30 text-emerald-300">
          <span className="text-[11px] font-sans">{t.paperActive}</span>
        </div>

        {/* NAV & Daily Net */}
        <div className="flex items-center space-x-2 rtl:space-x-reverse px-3 py-1 rounded bg-slate-900/90 border border-slate-800">
          <span className="text-slate-400 font-sans">{t.navTitle}</span>
          <span className="font-bold text-white">${accountCap.toLocaleString()}</span>
          <span className="text-emerald-400 font-bold">
            +${dailyPnl.toFixed(2)} (+{dailyReturn}%)
          </span>
        </div>

        {/* Live Execution Policy (Hard Locked) */}
        <div className="flex items-center space-x-1.5 rtl:space-x-reverse px-2.5 py-1 rounded bg-rose-950/40 border border-rose-800/60 text-rose-300">
          <Lock className="w-3.5 h-3.5" />
          <span className="font-sans font-semibold text-[11px]">{t.liveLocked}</span>
        </div>

        {/* API Status Indicator */}
        <div
          className={`flex items-center space-x-1.5 rtl:space-x-reverse px-2 py-1 rounded text-[11px] font-sans border ${
            backendOffline
              ? "bg-amber-950/50 border-amber-500/40 text-amber-300"
              : "bg-slate-900/90 border-slate-800 text-slate-300"
          }`}
        >
          <Server className="w-3 h-3 text-cyan-400" />
          <span>{backendOffline ? t.apiOffline : t.apiConnected}</span>
        </div>

        {/* Language Switcher (AR / EN) */}
        <button
          onClick={() => setLanguage(language === "ar" ? "en" : "ar")}
          className="flex items-center space-x-1.5 rtl:space-x-reverse px-2.5 py-1 rounded-lg bg-indigo-950/50 hover:bg-indigo-900/60 border border-indigo-500/40 text-indigo-300 font-bold transition-all cursor-pointer text-xs"
          title="Toggle Language / تبديل اللغة"
        >
          <Globe className="w-3.5 h-3.5 text-indigo-400" />
          <span>{language === "ar" ? "English" : "العربية"}</span>
        </button>

        {/* Refresh All Telemetry */}
        <button
          onClick={onRefresh}
          disabled={isRefreshing}
          className="p-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 transition-colors disabled:opacity-50 cursor-pointer"
          title={t.refreshTooltip}
        >
          <RefreshCw className={`w-3.5 h-3.5 ${isRefreshing ? "animate-spin text-cyan-400" : ""}`} />
        </button>
      </div>
    </header>
  );
}

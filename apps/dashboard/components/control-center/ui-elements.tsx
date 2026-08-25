"use client";

import React from "react";
import {
  Activity,
  AlertOctagon,
  AlertTriangle,
  ArrowUpRight,
  CheckCircle2,
  Lock,
  Shield,
  ShieldAlert,
  ShieldCheck,
  TrendingDown,
  TrendingUp,
  XCircle,
} from "lucide-react";

export interface KpiCardProps {
  label: string;
  value: string | number;
  subValue?: string;
  subType?: "positive" | "negative" | "neutral" | "warning" | "highlight";
  icon?: React.ReactNode;
  hint?: string;
}

export function KpiCard({ label, value, subValue, subType = "neutral", icon, hint }: KpiCardProps) {
  const getSubColor = () => {
    switch (subType) {
      case "positive":
        return "text-emerald-400";
      case "negative":
        return "text-rose-400";
      case "warning":
        return "text-amber-400";
      case "highlight":
        return "text-cyan-400";
      default:
        return "text-slate-400";
    }
  };

  return (
    <div className="p-3.5 rounded-lg border border-slate-800 bg-[#0d1424]/90 backdrop-blur font-mono flex flex-col justify-between shadow-sm hover:border-slate-700 transition-colors">
      <div className="flex items-center justify-between text-slate-400 text-[11px] uppercase tracking-wider">
        <span>{label}</span>
        {icon && <span className="text-slate-500">{icon}</span>}
      </div>
      <div className="mt-2 text-xl font-bold text-slate-100 tracking-tight">{value}</div>
      {(subValue || hint) && (
        <div className="mt-1.5 flex items-center justify-between text-[11px]">
          {subValue && <span className={`font-semibold ${getSubColor()}`}>{subValue}</span>}
          {hint && <span className="text-slate-500 text-[10px]">{hint}</span>}
        </div>
      )}
    </div>
  );
}

export interface StatusBadgeProps {
  status: string;
  size?: "sm" | "md";
  variant?: "success" | "warning" | "danger" | "info" | "neutral";
}

export function StatusBadge({ status, size = "sm", variant }: StatusBadgeProps) {
  const normalized = status.toUpperCase();

  let v = variant;
  if (!v) {
    if (["CONNECTED", "ONLINE", "NORMAL", "PASS", "EXECUTED", "APPROVED", "PERFORMING", "LOCKED"].includes(normalized)) {
      v = "success";
    } else if (["REDUCED_RISK", "PROTECTED", "DEGRADED", "WARNING", "MODERATE", "STANDBY"].includes(normalized)) {
      v = "warning";
    } else if (["DAILY_LOSS_LOCK", "EMERGENCY", "DEFENSIVE", "REJECTED", "OFFLINE", "ERROR", "CRITICAL"].includes(normalized)) {
      v = "danger";
    } else if (["ACTIVE", "DISCOVERED", "CONFIGURED"].includes(normalized)) {
      v = "info";
    } else {
      v = "neutral";
    }
  }

  const getStyles = () => {
    switch (v) {
      case "success":
        return "bg-emerald-950/60 text-emerald-300 border-emerald-700/60";
      case "warning":
        return "bg-amber-950/60 text-amber-300 border-amber-700/60";
      case "danger":
        return "bg-rose-950/60 text-rose-300 border-rose-700/60";
      case "info":
        return "bg-cyan-950/60 text-cyan-300 border-cyan-700/60";
      default:
        return "bg-slate-900 text-slate-400 border-slate-700";
    }
  };

  const pad = size === "sm" ? "px-1.5 py-0.5 text-[10px]" : "px-2 py-1 text-xs";

  return (
    <span className={`inline-flex items-center space-x-1 font-mono uppercase font-bold rounded border ${pad} ${getStyles()}`}>
      <span className="h-1.5 w-1.5 rounded-full bg-current opacity-80" />
      <span>{status}</span>
    </span>
  );
}

export function SectionHeader({ title, subtitle, icon, rightElement }: { title: string; subtitle: string; icon?: React.ReactNode; rightElement?: React.ReactNode }) {
  return (
    <div className="flex items-center justify-between border-b border-slate-800/80 pb-3 mb-4">
      <div className="flex items-center space-x-2.5">
        {icon && <div className="p-1.5 rounded bg-slate-900 border border-slate-800 text-cyan-400">{icon}</div>}
        <div>
          <h2 className="text-base font-bold text-slate-100 font-sans tracking-wide uppercase">{title}</h2>
          <p className="text-xs text-slate-400 font-sans mt-0.5">{subtitle}</p>
        </div>
      </div>
      {rightElement && <div>{rightElement}</div>}
    </div>
  );
}

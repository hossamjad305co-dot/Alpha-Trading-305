"use client";

import React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useLanguage } from "@/lib/i18n";

interface NavItem {
  id: string;
  href: string;
  labelEn: string;
  labelAr: string;
  icon: string;
  badge?: string;
}

const NAV_ITEMS: NavItem[] = [
  { id: "control-center", href: "/control-center", labelEn: "AI Command Center", labelAr: "غرفة التحكم الذكية (166)", icon: "🛡️", badge: "166 Swarm" },
  { id: "local-llm", href: "/control-center/local-llm", labelEn: "Local LLM Studio", labelAr: "متحكم الذكاء المحلي", icon: "⚡", badge: "Ollama" },
  { id: "agent-prompts", href: "/control-center/agents", labelEn: "166 Agent Prompts", labelAr: "استوديو مطالبات الوكلاء", icon: "👥", badge: "v1-v12" },
  { id: "overview", href: "/overview", labelEn: "Overview", labelAr: "نظرة عامة والتحكم", icon: "📊" },
  { id: "trading", href: "/trading", labelEn: "Trading & Orders", labelAr: "التداول والأوامر", icon: "⚡", badge: "Paper" },
  { id: "accounts", href: "/trading/accounts", labelEn: "Trading Accounts", labelAr: "حسابات التداول والوسطاء", icon: "📻", badge: "Demo" },
  { id: "reports-daily", href: "/reports/daily", labelEn: "Daily Reports & P&L", labelAr: "التقارير وسجل الأرباح", icon: "📑", badge: "Ledger" },
  { id: "markets", href: "/markets", labelEn: "Markets & Data", labelAr: "الأسواق والبيانات", icon: "📈" },
  { id: "engines", href: "/engines", labelEn: "12 Market Engines", labelAr: "محركات الأسواق (12)", icon: "⚙️", badge: "12 Act" },
  { id: "opportunities", href: "/opportunities", labelEn: "Net Opportunities", labelAr: "مصفوفة الفرص الصافية", icon: "🎯", badge: "Net" },
  { id: "ai-lab", href: "/ai-lab", labelEn: "AI Lab & Registry", labelAr: "مختبر الذكاء والنماذج", icon: "🧠", badge: "NVIDIA" },
  { id: "integrations", href: "/integrations", labelEn: "Integrations & Brokers", labelAr: "الوسطاء والتكاملات", icon: "🔌" },
  { id: "infrastructure", href: "/infrastructure", labelEn: "Servers & VPS", labelAr: "السيرفرات والشبكة", icon: "🖥️" },
  { id: "security", href: "/security", labelEn: "Security & MFA", labelAr: "الأمان والمصادقة", icon: "🔒" },
  { id: "settings", href: "/settings/trading-controls", labelEn: "Trading Controls", labelAr: "ضوابط التداول والمخاطر", icon: "🎛️" },
];

export const MainSidebar: React.FC = () => {
  const { lang } = useLanguage();
  const pathname = usePathname();
  const isRtl = lang === "ar";

  return (
    <aside className="w-64 shrink-0 bg-[#090d16] border-r border-slate-800/80 flex flex-col justify-between p-3 select-none min-h-[calc(100vh-42px)]">
      <div>
        {/* Workspace Brand Subtitle */}
        <div className="px-3 py-2 mb-3 bg-slate-900/60 rounded-lg border border-slate-800/50">
          <div className="text-[10px] text-cyan-400 font-mono font-semibold uppercase tracking-wider">
            {isRtl ? "منصة المشرف الموحدة" : "Operator Canonical Platform"}
          </div>
          <div className="text-xs text-slate-300 font-medium">
            {isRtl ? "ALPHA TRADING 305 — AIFOS-V1" : "ALPHA TRADING 305 — AIFOS-V1"}
          </div>
        </div>

        {/* Navigation List */}
        <nav className="space-y-1 overflow-y-auto max-h-[calc(100vh-170px)] pr-1">
          {NAV_ITEMS.map((item) => {
            const isActive = pathname === item.href || (item.href !== "/overview" && pathname.startsWith(item.href));
            return (
              <Link
                key={item.id}
                href={item.href}
                className={`flex items-center justify-between px-3 py-2 rounded-lg text-xs font-semibold transition-all ${
                  isActive
                    ? "bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 shadow-sm"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/50"
                }`}
              >
                <div className="flex items-center gap-2.5">
                  <span className="text-sm">{item.icon}</span>
                  <span className="truncate">{isRtl ? item.labelAr : item.labelEn}</span>
                </div>
                {item.badge && (
                  <span className="px-1.5 py-0.2 rounded text-[9px] font-mono font-bold bg-slate-800 text-slate-300 border border-slate-700">
                    {item.badge}
                  </span>
                )}
              </Link>
            );
          })}
        </nav>
      </div>

      {/* Footer System Status */}
      <div className="pt-3 border-t border-slate-800/60 text-[11px] text-slate-400">
        <div className="flex items-center justify-between px-2 py-1 bg-slate-900/40 rounded font-mono">
          <span>{isRtl ? "حالة النظام:" : "System Mode:"}</span>
          <span className="text-emerald-400 font-bold">{isRtl ? "تداول تجريبي فقط" : "PAPER ONLY"}</span>
        </div>
      </div>
    </aside>
  );
};

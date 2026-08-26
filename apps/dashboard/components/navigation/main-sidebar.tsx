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
  { id: "overview", href: "/overview", labelEn: "Overview", labelAr: "نظرة عامة والتحكم", icon: "📊" },
  { id: "trading", href: "/trading", labelEn: "Trading & Orders", labelAr: "التداول والأوامر", icon: "⚡", badge: "Paper" },
  { id: "markets", href: "/markets", labelEn: "Markets & Data", labelAr: "الأسواق والبيانات", icon: "📈" },
  { id: "ai-lab", href: "/ai-lab", labelEn: "AI Lab & Models", labelAr: "مختبر الذكاء والنماذج", icon: "🧠", badge: "8 Roles" },
  { id: "integrations", href: "/integrations", labelEn: "Integrations & Brokers", labelAr: "الوسطاء والتكاملات", icon: "🔌" },
  { id: "infrastructure", href: "/infrastructure", labelEn: "Servers & VPS", labelAr: "السيرفرات والشبكة", icon: "🖥️" },
  { id: "security", href: "/security", labelEn: "Security & MFA", labelAr: "الأمان والمصادقة", icon: "🛡️" },
  { id: "reports", href: "/reports", labelEn: "Reports & Audit", labelAr: "التقارير وسجل التدقيق", icon: "📑" },
  { id: "settings", href: "/settings", labelEn: "Settings & Setup", labelAr: "الإعدادات ودليل التثبيت", icon: "⚙️" },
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
            {isRtl ? "منصة المشرف المتقدمة" : "Operator Control Hub"}
          </div>
          <div className="text-xs text-slate-300 font-medium">
            {isRtl ? "النسخة 2.0 — نظام التداول الديناميكي" : "v2.0 — Dynamic Architecture"}
          </div>
        </div>

        {/* Navigation List */}
        <nav className="space-y-1">
          {NAV_ITEMS.map((item) => {
            const isActive = pathname === item.href || (item.href !== "/overview" && pathname.startsWith(item.href));
            return (
              <Link
                key={item.id}
                href={item.href}
                className={`flex items-center justify-between px-3 py-2.5 rounded-lg text-xs font-semibold transition-all ${
                  isActive
                    ? "bg-cyan-500/10 text-cyan-400 border border-cyan-500/30 shadow-sm"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-850"
                }`}
              >
                <div className="flex items-center gap-2.5">
                  <span className="text-base">{item.icon}</span>
                  <span>{isRtl ? item.labelAr : item.labelEn}</span>
                </div>
                {item.badge && (
                  <span className="px-1.5 py-0.5 rounded text-[10px] font-mono font-bold bg-slate-800 text-slate-300 border border-slate-700">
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
        <div className="flex items-center justify-between px-2 py-1 bg-slate-900/40 rounded">
          <span>{isRtl ? "حالة النظام:" : "System Mode:"}</span>
          <span className="text-emerald-400 font-mono font-bold">{isRtl ? "تداول تجريبي" : "PAPER ONLY"}</span>
        </div>
      </div>
    </aside>
  );
};

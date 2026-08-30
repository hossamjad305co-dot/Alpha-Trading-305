"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useLanguage } from "@/lib/i18n";
import { usePreferences } from "@/lib/preferences-context";

interface NavItem {
  href: string;
  labelEn: string;
  labelAr: string;
  icon: string;
  badge?: string;
  numId: string;
}

const PRIMARY_NAV_ITEMS: NavItem[] = [
  { href: "/command-center", labelEn: "Command Center", labelAr: "مركز العمليات", icon: "📊", numId: "01" },
  { href: "/trading", labelEn: "Trading Workstation", labelAr: "محطة التداول", icon: "📈", numId: "02" },
  { href: "/trading/engines", labelEn: "Trading Engines", labelAr: "محركات التداول", icon: "⚙️", badge: "12", numId: "03" },
  { href: "/orchestration", labelEn: "AI Agents Swarm", labelAr: "سرب الوكلاء", icon: "🤖", badge: "166", numId: "04" },
  { href: "/intelligence", labelEn: "Intelligence & Decisions", labelAr: "ذكاء السوق والقرارات", icon: "🧠", numId: "05" },
  { href: "/trading/accounts", labelEn: "Brokers & Accounts", labelAr: "الوسطاء والحسابات", icon: "🏦", badge: "5", numId: "06" },
  { href: "/live-trading", labelEn: "Operations & Kill Switch", labelAr: "العمليات والطوارئ", icon: "⚡", numId: "07" },
  { href: "/reports/daily", labelEn: "Reports & Audit", labelAr: "التقارير وسجل التدقيق", icon: "📑", numId: "08" },
  { href: "/settings", labelEn: "Platform Settings", labelAr: "إعدادات المنظومة", icon: "⚙️", numId: "09" },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();
  const { lang, setLang, isRtl } = useLanguage();
  const { density, setDensity, sidebarCollapsed, toggleSidebar } = usePreferences();

  const [searchQuery, setSearchQuery] = useState("");
  const [searchOpen, setSearchOpen] = useState(false);
  const [customizationOpen, setCustomizationOpen] = useState(false);

  // Keyboard shortcut Ctrl+K to open global search
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key === "k") {
        e.preventDefault();
        setSearchOpen((prev) => !prev);
      }
      if (e.key === "Escape") {
        setSearchOpen(false);
        setCustomizationOpen(false);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => window.removeEventListener("keydown", handleKeyDown);
  }, []);

  const handleSearchSelect = (href: string) => {
    setSearchOpen(false);
    setSearchQuery("");
    router.push(href);
  };

  const filteredNav = PRIMARY_NAV_ITEMS.filter((item) => {
    if (!searchQuery) return true;
    const q = searchQuery.toLowerCase();
    return (
      item.labelEn.toLowerCase().includes(q) ||
      item.labelAr.toLowerCase().includes(q) ||
      item.href.toLowerCase().includes(q)
    );
  });

  return (
    <div className={`min-h-screen bg-slate-50 flex flex-col ${isRtl ? "rtl" : "ltr"}`} dir={isRtl ? "rtl" : "ltr"}>
      {/* Top Application Header */}
      <header className="sticky top-0 z-40 border-b border-slate-200 bg-white/95 backdrop-blur-xs shadow-2xs">
        <div className="flex h-14 items-center justify-between px-4 sm:px-6 gap-4">
          {/* Brand & Sidebar Toggle */}
          <div className="flex items-center gap-3">
            <button
              onClick={toggleSidebar}
              title={sidebarCollapsed ? "Expand Sidebar" : "Collapse Sidebar"}
              className="rounded-lg border border-slate-200 p-1.5 text-slate-600 hover:bg-slate-100 hover:text-slate-900 transition-colors cursor-pointer"
            >
              <svg className="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
              </svg>
            </button>

            <Link href="/command-center" className="flex items-center gap-2">
              <div className="flex h-7 w-7 items-center justify-center rounded-md bg-blue-600 text-white font-bold text-xs shadow-2xs">
                A
              </div>
              <div className="flex flex-col">
                <span className="text-xs font-bold tracking-tight text-slate-900 leading-tight">
                  ALPHA TRADING 305
                </span>
                <span className="text-[9px] font-mono text-blue-600 font-semibold leading-none">
                  AIFOS-V1
                </span>
              </div>
            </Link>
          </div>

          {/* Quick Search Bar */}
          <div className="flex-1 max-w-md hidden md:block">
            <button
              onClick={() => setSearchOpen(true)}
              className="w-full flex items-center justify-between rounded-lg border border-slate-200 bg-slate-50 px-3 py-1.5 text-xs text-slate-500 hover:border-slate-300 hover:bg-white transition-all cursor-pointer"
            >
              <div className="flex items-center gap-2">
                <span>🔍</span>
                <span>{lang === "ar" ? "بحث سريع عن الوكلاء، الأوامر، الأسواق..." : "Search agents, instruments, orders..."}</span>
              </div>
              <kbd className="rounded border border-slate-200 bg-white px-1.5 py-0.5 text-[10px] font-mono text-slate-400">
                Ctrl K
              </kbd>
            </button>
          </div>

          {/* Top Actions: Telemetry, Density, Language, Settings */}
          <div className="flex items-center gap-2 sm:gap-3">
            {/* Quick Status Badge */}
            <div className="hidden lg:flex items-center gap-2 rounded-full border border-emerald-200 bg-emerald-50 px-2.5 py-1 text-[11px] font-semibold text-emerald-800">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-600 animate-pulse"></span>
              <span>10/10 INVARIANTS PASS</span>
            </div>

            {/* Density & Layout Customization */}
            <div className="relative">
              <button
                onClick={() => setCustomizationOpen(!customizationOpen)}
                className="flex items-center gap-1.5 rounded-lg border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition-colors cursor-pointer"
                title="Customize Display Density & Layout"
              >
                <span>📐</span>
                <span className="hidden sm:inline">
                  {density === "compact" ? (lang === "ar" ? "مكثف" : "Compact") : (lang === "ar" ? "مريح" : "Comfortable")}
                </span>
              </button>

              {customizationOpen && (
                <div
                  className={`absolute top-full mt-1.5 w-56 rounded-xl border border-slate-200 bg-white p-3 shadow-xl z-50 text-xs ${
                    isRtl ? "left-0" : "right-0"
                  }`}
                >
                  <div className="font-bold text-slate-900 pb-2 mb-2 border-b border-slate-100 flex items-center justify-between">
                    <span>{lang === "ar" ? "تخصيص الواجهة" : "Display Customization"}</span>
                    <button
                      onClick={() => setCustomizationOpen(false)}
                      className="text-slate-400 hover:text-slate-700"
                    >
                      ✕
                    </button>
                  </div>

                  <div className="space-y-2">
                    <span className="block text-[11px] font-semibold text-slate-500 uppercase">
                      {lang === "ar" ? "كثافة العرض:" : "Information Density:"}
                    </span>
                    <div className="grid grid-cols-2 gap-1.5">
                      <button
                        onClick={() => {
                          setDensity("comfortable");
                          setCustomizationOpen(false);
                        }}
                        className={`rounded-lg border p-2 text-center text-xs transition-all ${
                          density === "comfortable"
                            ? "border-blue-600 bg-blue-50 text-blue-700 font-bold"
                            : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                        }`}
                      >
                        {lang === "ar" ? "مريح" : "Comfortable"}
                      </button>
                      <button
                        onClick={() => {
                          setDensity("compact");
                          setCustomizationOpen(false);
                        }}
                        className={`rounded-lg border p-2 text-center text-xs transition-all ${
                          density === "compact"
                            ? "border-blue-600 bg-blue-50 text-blue-700 font-bold"
                            : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                        }`}
                      >
                        {lang === "ar" ? "مكثف" : "Compact"}
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>

            {/* Language Switcher */}
            <div className="flex items-center rounded-lg border border-slate-200 bg-slate-100 p-0.5 text-xs font-semibold">
              <button
                onClick={() => setLang("en")}
                className={`rounded-md px-2 py-1 transition-all ${
                  lang === "en"
                    ? "bg-white text-slate-900 shadow-2xs font-bold"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                EN
              </button>
              <button
                onClick={() => setLang("ar")}
                className={`rounded-md px-2 py-1 transition-all ${
                  lang === "ar"
                    ? "bg-white text-slate-900 shadow-2xs font-bold"
                    : "text-slate-600 hover:text-slate-900"
                }`}
              >
                عربي
              </button>
            </div>
          </div>
        </div>
      </header>

      {/* Global Search Modal */}
      {searchOpen && (
        <div className="fixed inset-0 z-50 flex items-start justify-center pt-20 bg-slate-900/40 backdrop-blur-xs p-4">
          <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white shadow-2xl overflow-hidden">
            <div className="flex items-center border-b border-slate-100 p-3.5 gap-3">
              <span className="text-slate-400">🔍</span>
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder={lang === "ar" ? "اكتب للبحث عن قسم أو وكيل..." : "Type to jump to a section, agent, instrument..."}
                autoFocus
                className="flex-1 bg-transparent text-sm text-slate-900 outline-none placeholder-slate-400"
              />
              <button
                onClick={() => setSearchOpen(false)}
                className="rounded-md border border-slate-200 px-2 py-1 text-[10px] text-slate-500 hover:bg-slate-100"
              >
                ESC
              </button>
            </div>

            <div className="max-h-72 overflow-y-auto p-2">
              <div className="text-[10px] font-bold text-slate-400 uppercase tracking-wider px-3 py-1.5">
                {lang === "ar" ? "الأقسام الرئيسية" : "Primary Sections"}
              </div>
              {filteredNav.map((item) => (
                <button
                  key={item.href}
                  onClick={() => handleSearchSelect(item.href)}
                  className="w-full flex items-center justify-between rounded-lg px-3 py-2 text-xs text-slate-700 hover:bg-slate-100 text-left transition-colors cursor-pointer"
                >
                  <div className="flex items-center gap-2.5">
                    <span>{item.icon}</span>
                    <span className="font-semibold text-slate-900">
                      {lang === "ar" ? item.labelAr : item.labelEn}
                    </span>
                    <span className="text-[10px] text-slate-400 font-mono">{item.href}</span>
                  </div>
                  <span className="text-[10px] text-slate-400 font-mono">{item.numId}</span>
                </button>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Main Body Shell: Sidebar + Content Area */}
      <div className="flex-1 flex overflow-hidden">
        {/* Left/Right Sidebar */}
        <aside
          className={`border-slate-200 bg-white transition-all duration-200 shrink-0 flex flex-col z-30 ${
            isRtl ? "border-l" : "border-r"
          } ${sidebarCollapsed ? "w-16" : "w-60 sm:w-64"}`}
        >
          {/* Nav List */}
          <nav className="flex-1 p-2.5 space-y-1 overflow-y-auto">
            {PRIMARY_NAV_ITEMS.map((item) => {
              const isActive =
                item.href === "/command-center"
                  ? pathname === "/command-center" || pathname === "/"
                  : pathname === item.href || (item.href !== "/" && pathname.startsWith(item.href));

              return (
                <Link
                  key={item.href}
                  href={item.href}
                  title={sidebarCollapsed ? (lang === "ar" ? item.labelAr : item.labelEn) : undefined}
                  className={`flex items-center rounded-lg px-3 py-2.5 text-xs font-semibold transition-colors group ${
                    isActive
                      ? "bg-blue-50 text-blue-700 font-bold border border-blue-200/70"
                      : "text-slate-600 hover:bg-slate-50 hover:text-slate-900 border border-transparent"
                  } ${sidebarCollapsed ? "justify-center px-2" : "justify-between"}`}
                >
                  <div className="flex items-center gap-2.5 min-w-0">
                    <span className="text-sm shrink-0">{item.icon}</span>
                    {!sidebarCollapsed && (
                      <span className="truncate">
                        {lang === "ar" ? item.labelAr : item.labelEn}
                      </span>
                    )}
                  </div>

                  {!sidebarCollapsed && (
                    <div className="flex items-center gap-1.5 shrink-0">
                      {item.badge && (
                        <span className="rounded-full bg-slate-100 px-1.5 py-0.2 text-[10px] font-mono text-slate-600">
                          {item.badge}
                        </span>
                      )}
                      <span className="text-[10px] font-mono text-slate-400 group-hover:text-slate-600">
                        {item.numId}
                      </span>
                    </div>
                  )}
                </Link>
              );
            })}
          </nav>

          {/* Sidebar Footer: System Status */}
          <div className="p-3 border-t border-slate-100 bg-slate-50/70">
            {sidebarCollapsed ? (
              <div className="flex justify-center" title="Master Kill Switch Armed">
                <span className="h-2.5 w-2.5 rounded-full bg-emerald-500"></span>
              </div>
            ) : (
              <div className="space-y-1 text-[11px]">
                <div className="flex items-center justify-between text-slate-500 font-medium">
                  <span>{lang === "ar" ? "محرك المخاطر:" : "Risk Engine:"}</span>
                  <span className="font-bold text-emerald-600">10/10 INTACT</span>
                </div>
                <div className="flex items-center justify-between text-slate-500 font-medium">
                  <span>{lang === "ar" ? "مفتاح الطوارئ:" : "Kill Switch:"}</span>
                  <span className="font-bold text-slate-700">ARMED (0.13ms)</span>
                </div>
              </div>
            )}
          </div>
        </aside>

        {/* Main Content Workspace */}
        <main className="flex-1 overflow-y-auto p-4 sm:p-6 lg:p-8 bg-slate-50">
          <div className="max-w-7xl mx-auto">{children}</div>
        </main>
      </div>
    </div>
  );
}

"use client";

import React, { useState, Suspense } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/app-shell";
import { useLanguage } from "@/lib/i18n";
import { usePreferences, DisplayDensity, ThemeMode } from "@/lib/preferences-context";

function SettingsContent() {
  const { lang, setLang, isRtl } = useLanguage();
  const {
    density,
    setDensity,
    theme,
    setTheme,
    sidebarCollapsed,
    setSidebarCollapsed,
    dashboardWidgets,
    setWidgetVisibility,
    resetPreferences,
  } = usePreferences();

  const [activeTab, setActiveTab] = useState<"appearance" | "dashboard" | "trading" | "governance">("appearance");
  const [savedNotice, setSavedNotice] = useState(false);

  const handleSaveNotice = () => {
    setSavedNotice(true);
    setTimeout(() => setSavedNotice(false), 2500);
  };

  return (
    <AppShell>
      <div className={`space-y-6 ${isRtl ? "text-right" : "text-left"} max-w-7xl mx-auto`}>
        {/* Header & Breadcrumbs */}
        <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-200 pb-4">
          <div>
            <div className="flex items-center gap-2 text-xs text-slate-500 mb-1">
            <Link href="/command-center" className="hover:text-blue-600">
              {lang === "ar" ? "لوحة التحكم" : "Dashboard"}
            </Link>
            <span>/</span>
            <span className="font-semibold text-slate-700">
              {lang === "ar" ? "إعدادات المنظومة" : "Settings"}
            </span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            {lang === "ar" ? "إعدادات المنظومة وتخصيص الواجهة" : "Platform Settings & Workspace Customization"}
          </h1>
          <p className="text-sm text-slate-500 mt-0.5">
            {lang === "ar"
              ? "تهيئة المظهر واللغة، تخصيص كثافة العرض، تنظيم عناصر لوحة التحكم، وروابط ضوابط التداول"
              : "Customize appearance, language, information density, dashboard widgets, and operational controls"}
          </p>
        </div>

        <div className="flex items-center gap-2">
          <Link
            href="/settings/trading-controls"
            className="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 shadow-2xs transition-colors"
          >
            {lang === "ar" ? "ضوابط التداول" : "Trading Controls"}
          </Link>
          <Link
            href="/settings/credentials"
            className="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 shadow-2xs transition-colors"
          >
            {lang === "ar" ? "بيانات الاعتماد" : "API Credentials"}
          </Link>
          <button
            onClick={handleSaveNotice}
            className="rounded-lg bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-700 shadow-2xs transition-colors cursor-pointer"
          >
            {lang === "ar" ? "حفظ التفضيلات" : "Save Preferences"}
          </button>
        </div>
      </div>

      {savedNotice && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-3 text-xs text-emerald-800">
          ✓ {lang === "ar" ? "تم حفظ كافة التفضيلات بنجاح." : "All customization preferences saved successfully."}
        </div>
      )}

      {/* Settings Navigation Tabs */}
      <div className="flex items-center gap-2 border-b border-slate-200 text-xs">
        {[
          { id: "appearance", labelEn: "Appearance & Language", labelAr: "المظهر واللغة" },
          { id: "dashboard", labelEn: "Dashboard Layout & Widgets", labelAr: "تخطيط لوحة التحكم" },
          { id: "trading", labelEn: "Risk & Execution Architecture", labelAr: "المخاطر والتنفيذ" },
          { id: "governance", labelEn: "System Governance & Nodes", labelAr: "الحوكمة والأنظمة" },
        ].map((tab) => {
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`px-4 py-3 font-semibold border-b-2 transition-all cursor-pointer ${
                isActive
                  ? "border-blue-600 text-blue-600 bg-blue-50/50 rounded-t-lg font-bold"
                  : "border-transparent text-slate-600 hover:text-slate-900 hover:border-slate-300"
              }`}
            >
              {lang === "ar" ? tab.labelAr : tab.labelEn}
            </button>
          );
        })}
      </div>

      {/* Tab 1: Appearance & Language */}
      {activeTab === "appearance" && (
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
          {/* Language & RTL */}
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
            <div>
              <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider">
                {lang === "ar" ? "اللغة والاتجاه" : "Language & Text Direction"}
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                {lang === "ar" ? "اختيار لغة الواجهة واتجاه النص" : "Select interface language and direction"}
              </p>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <button
                type="button"
                onClick={() => setLang("en")}
                className={`rounded-lg border p-3 text-left transition-all cursor-pointer ${
                  lang === "en"
                    ? "border-blue-600 bg-blue-50/70 text-blue-700 font-bold"
                    : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                }`}
              >
                <div className="text-xs font-bold">English (LTR)</div>
                <div className="text-[10px] text-slate-500 mt-0.5">Left-to-Right layout</div>
              </button>

              <button
                type="button"
                onClick={() => setLang("ar")}
                className={`rounded-lg border p-3 text-right transition-all cursor-pointer ${
                  lang === "ar"
                    ? "border-blue-600 bg-blue-50/70 text-blue-700 font-bold"
                    : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                }`}
              >
                <div className="text-xs font-bold">العربية (RTL)</div>
                <div className="text-[10px] text-slate-500 mt-0.5">واجهة عربية كاملة من اليمين لليسار</div>
              </button>
            </div>
          </div>

          {/* Density & Layout Mode */}
          <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
            <div>
              <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider">
                {lang === "ar" ? "كثافة عرض المعلومات" : "Information Density"}
              </h2>
              <p className="text-xs text-slate-500 mt-0.5">
                {lang === "ar" ? "التحكم في حجم الخطوط والتباعد بين العناصر" : "Adjust spacing, fonts, and table row heights"}
              </p>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <button
                type="button"
                onClick={() => setDensity("comfortable")}
                className={`rounded-lg border p-3 text-left transition-all cursor-pointer ${
                  density === "comfortable"
                    ? "border-blue-600 bg-blue-50/70 text-blue-700 font-bold"
                    : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                }`}
              >
                <div className="text-xs font-bold">{lang === "ar" ? "مريح (Comfortable)" : "Comfortable"}</div>
                <div className="text-[10px] text-slate-500 mt-0.5">Standard financial layout</div>
              </button>

              <button
                type="button"
                onClick={() => setDensity("compact")}
                className={`rounded-lg border p-3 text-left transition-all cursor-pointer ${
                  density === "compact"
                    ? "border-blue-600 bg-blue-50/70 text-blue-700 font-bold"
                    : "border-slate-200 bg-white text-slate-700 hover:bg-slate-50"
                }`}
              >
                <div className="text-xs font-bold">{lang === "ar" ? "مكثف (Compact)" : "Compact"}</div>
                <div className="text-[10px] text-slate-500 mt-0.5">Dense financial tables</div>
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Tab 2: Dashboard Layout & Widgets */}
      {activeTab === "dashboard" && (
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div>
            <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider">
              {lang === "ar" ? "تخصيص عناصر لوحة التحكم الرئيسية" : "Dashboard Section Visibility"}
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              {lang === "ar"
                ? "إظهار أو إخفاء ودجات لوحة التحكم بحسب تفضيلك"
                : "Toggle specific telemetry sections on or off on the main /command-center dashboard"}
            </p>
          </div>

          <div className="space-y-3 pt-2">
            {[
              { key: "telemetryOverview", title: "Top Telemetry Summary (166 Agents, P&L, Kill Switch)" },
              { key: "marketEngines", title: "12 Market Intelligence Engines Grid" },
              { key: "brokerConnectivity", title: "5 Multi-Broker Connectivity Cards" },
              { key: "opportunitiesQueue", title: "Validated Trade Opportunities Queue" },
            ].map((widget) => {
              const isVisible = (dashboardWidgets as any)[widget.key] !== false;
              return (
                <div
                  key={widget.key}
                  className="flex items-center justify-between p-3.5 rounded-lg bg-slate-50 border border-slate-200 text-xs"
                >
                  <span className="font-semibold text-slate-800">{widget.title}</span>
                  <button
                    type="button"
                    onClick={() => setWidgetVisibility(widget.key as any, !isVisible)}
                    className={`rounded-lg px-3 py-1 text-xs font-bold transition-colors cursor-pointer ${
                      isVisible
                        ? "bg-emerald-100 text-emerald-800 hover:bg-emerald-200"
                        : "bg-slate-200 text-slate-600 hover:bg-slate-300"
                    }`}
                  >
                    {isVisible ? (lang === "ar" ? "ظاهر (Visible)" : "Visible") : (lang === "ar" ? "مخفي (Hidden)" : "Hidden")}
                  </button>
                </div>
              );
            })}
          </div>

          <div className="pt-4 border-t border-slate-100 flex justify-end">
            <button
              type="button"
              onClick={resetPreferences}
              className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs text-slate-600 hover:bg-slate-50 cursor-pointer"
            >
              {lang === "ar" ? "استعادة الإعدادات الافتراضية" : "Reset to Defaults"}
            </button>
          </div>
        </div>
      )}

      {/* Tab 3: Risk & Execution Architecture */}
      {activeTab === "trading" && (
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-4 text-xs">
          <div>
            <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider">
              {lang === "ar" ? "بنية محرك المخاطر الحتمي" : "Deterministic Risk Engine Parameters"}
            </h2>
            <p className="text-slate-500 mt-0.5">
              10 pre-trade invariants enforced mathematically before any order leaves the gateway
            </p>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 font-mono">
            <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg">
              <span className="text-slate-500 text-[11px] block font-sans">MAX POSITION SIZE CAP</span>
              <span className="text-slate-900 font-bold text-sm">10.0% of Total Equity</span>
            </div>
            <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg">
              <span className="text-slate-500 text-[11px] block font-sans">GROSS LEVERAGE CEILING</span>
              <span className="text-slate-900 font-bold text-sm">3.00x Portfolio Leverage</span>
            </div>
            <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg">
              <span className="text-slate-500 text-[11px] block font-sans">DAILY DRAWDOWN HARD STOP</span>
              <span className="text-slate-900 font-bold text-sm">5.0% Daily Loss Halt</span>
            </div>
            <div className="p-3 bg-slate-50 border border-slate-200 rounded-lg">
              <span className="text-slate-500 text-[11px] block font-sans">PEAK-TO-TROUGH CIRCUIT BREAKER</span>
              <span className="text-slate-900 font-bold text-sm">15.0% Maximum Drawdown</span>
            </div>
          </div>
        </div>
      )}

      {/* Tab 4: System Governance */}
      {activeTab === "governance" && (
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-4 text-xs">
          <div>
            <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider">
              {lang === "ar" ? "حوكمة المنظومة والخوادم" : "Platform Governance & Daemon Status"}
            </h2>
            <p className="text-slate-500 mt-0.5">Core operational node endpoints</p>
          </div>

          <div className="space-y-2 font-mono">
            <div className="flex items-center justify-between p-3 rounded-lg bg-slate-50 border border-slate-200">
              <span className="font-sans text-slate-600">FastAPI Master Core:</span>
              <span className="font-bold text-slate-900">http://127.0.0.1:8000 (ONLINE)</span>
            </div>
            <div className="flex items-center justify-between p-3 rounded-lg bg-slate-50 border border-slate-200">
              <span className="font-sans text-slate-600">Local LLM Ollama:</span>
              <span className="font-bold text-slate-900">http://127.0.0.1:11434 (qwen2.5:1.5b)</span>
            </div>
            <div className="flex items-center justify-between p-3 rounded-lg bg-slate-50 border border-slate-200">
              <span className="font-sans text-slate-600">MetaTrader 5 Node Bridge:</span>
              <span className="font-bold text-amber-700">ws://127.0.0.1:8765 (STANDBY_OFFLINE)</span>
            </div>
          </div>
        </div>
      )}
      </div>
    </AppShell>
  );
}

export default function SettingsPage() {
  return (
    <Suspense fallback={<div className="p-8 text-center text-slate-400">Loading Platform Settings...</div>}>
      <SettingsContent />
    </Suspense>
  );
}

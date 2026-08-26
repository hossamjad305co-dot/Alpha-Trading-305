"use client";

import React, { useState } from "react";
import { TopStatusBar } from "@/components/navigation/top-status-bar";
import { MainSidebar } from "@/components/navigation/main-sidebar";
import { useLanguage } from "@/lib/i18n";
import { FirstRunSetupModal } from "@/components/wizards/first-run-setup-modal";
import { DashboardCustomizerDrawer } from "@/components/wizards/dashboard-customizer-drawer";

export default function SettingsPage() {
  const { lang, setLang } = useLanguage();
  const isRtl = lang === "ar";

  const [showSetup, setShowSetup] = useState(false);
  const [showCustomizer, setShowCustomizer] = useState(false);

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
                <span>⚙️</span>
                <span>{isRtl ? "إعدادات النظام والتهيئة والتخصيص" : "System Settings & Operator Preferences"}</span>
              </h1>
              <p className="text-xs text-slate-400 mt-0.5">
                {isRtl
                  ? "تخصيص لغة النظام، ترتيب واجهات لوحة التحكم، وإعادة تشغيل معالج التهيئة الأولي"
                  : "Configure global language, customize dashboard widget layout, and launch setup onboarding"}
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Language & Localization */}
            <div className="p-5 bg-[#0c1322] border border-slate-800 rounded-2xl space-y-4 shadow-xl text-xs">
              <div className="font-bold text-sm text-slate-100">{isRtl ? "اللغة والاتجاه (Localization):" : "Language & RTL Preferences:"}</div>
              <p className="text-slate-300">
                {isRtl
                  ? "يدعم النظام واجهة عربية كاملة بخط Cairo مع دعم كامل للاتجاه من اليمين لليسار (RTL) بالإضافة للغة الإنجليزية."
                  : "Switch between English and Arabic (RTL) interfaces dynamically across all control panels."}
              </p>
              <div className="flex gap-2">
                <button
                  onClick={() => setLang("ar")}
                  className={`px-4 py-2 rounded-lg font-bold border transition ${
                    lang === "ar" ? "bg-cyan-600 text-slate-950 border-cyan-500" : "bg-slate-900 text-slate-300 border-slate-700"
                  }`}
                >
                  العربية (RTL)
                </button>
                <button
                  onClick={() => setLang("en")}
                  className={`px-4 py-2 rounded-lg font-bold border transition ${
                    lang === "en" ? "bg-cyan-600 text-slate-950 border-cyan-500" : "bg-slate-900 text-slate-300 border-slate-700"
                  }`}
                >
                  English (LTR)
                </button>
              </div>
            </div>

            {/* Layout Customizer Quick Trigger */}
            <div className="p-5 bg-[#0c1322] border border-slate-800 rounded-2xl space-y-4 shadow-xl text-xs">
              <div className="font-bold text-sm text-slate-100">{isRtl ? "تخصيص لوحة التحكم والمؤشرات:" : "Dashboard Layout Customizer:"}</div>
              <p className="text-slate-300">
                {isRtl
                  ? "تخصيص بطاقات النظرة العامة والمؤشرات اللحظية بحسب أولويات المشغل وحفظها في قاعدة البيانات."
                  : "Show, hide, and customize live telemetry cards according to operational requirements."}
              </p>
              <button
                onClick={() => setShowCustomizer(true)}
                className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-cyan-300 border border-slate-700 font-bold"
              >
                🎛️ {isRtl ? "فتح نافذة تخصيص اللوحة" : "Open Layout Customizer"}
              </button>
            </div>

            {/* First-Run Setup Checklist Trigger */}
            <div className="p-5 bg-[#0c1322] border border-slate-800 rounded-2xl space-y-4 shadow-xl text-xs md:col-span-2">
              <div className="font-bold text-sm text-slate-100">{isRtl ? "دليل التثبيت والتهيئة والجاهزية (13 خطوة):" : "First-Run Onboarding Wizard:"}</div>
              <p className="text-slate-300">
                {isRtl
                  ? "تحقق من اكتمال كافة متطلبات النظام المؤسسية خطوة بخطوة من تغيير كلمة المرور وحتى بدء التداول التجريبي."
                  : "Progressive checklist verifying that credentials, server nodes, feeds, and risk limits are configured."}
              </p>
              <button
                onClick={() => setShowSetup(true)}
                className="px-4 py-2 rounded-lg bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-bold shadow-lg shadow-cyan-600/20"
              >
                🚀 {isRtl ? "عرض ومتابعة خطوات دليل التهيئة" : "Launch 13-Step Setup Checklist"}
              </button>
            </div>
          </div>
        </main>
      </div>

      <FirstRunSetupModal isOpen={showSetup} onClose={() => setShowSetup(false)} />
      <DashboardCustomizerDrawer isOpen={showCustomizer} onClose={() => setShowCustomizer(false)} onLayoutSaved={() => {}} />
    </div>
  );
}

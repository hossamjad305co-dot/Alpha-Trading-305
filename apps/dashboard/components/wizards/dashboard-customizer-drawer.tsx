"use client";

import React, { useState, useEffect } from "react";
import { useLanguage } from "@/lib/i18n";

interface DashboardCustomizerDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  onLayoutSaved: () => void;
}

const ALL_WIDGETS = [
  { id: "SYSTEM_HEALTH", titleEn: "System & Backend Health", titleAr: "صحة النظام والواجهة الخلفية", category: "INFRA" },
  { id: "WORKER_HEALTH", titleEn: "Market Worker Telemetry", titleAr: "مؤشرات العامل الخلفي اللحظية", category: "INFRA" },
  { id: "BROKER_STATUS", titleEn: "Broker Sandbox Connectivity", titleAr: "اتصال الوسطاء وحسابات المحاكاة", category: "TRADING" },
  { id: "MARKET_STATUS", titleEn: "Market Feeds & Freshness", titleAr: "حداثة وتدفق أسعار الأسواق", category: "MARKETS" },
  { id: "AI_PROVIDERS", titleEn: "Active AI Swarm Providers", titleAr: "مزودات سرب الذكاء الاصطناعي", category: "AI" },
  { id: "AI_COST", titleEn: "Real-time AI Token Cost", titleAr: "تكلفة التوكنز واستهلاك الميزانية", category: "AI" },
  { id: "OPEN_POSITIONS", titleEn: "Open Portfolio Positions", titleAr: "المراكز المفتوحة والأرباح/الخسائر", category: "TRADING" },
  { id: "RECENT_ORDERS", titleEn: "Recent Order Executions", titleAr: "سجل تنفيذ الأوامر الأخيرة", category: "TRADING" },
  { id: "RISK_EVENTS", titleEn: "Deterministic Risk Vetoes", titleAr: "صمامات الرفض والتحكم بالمخاطر", category: "RISK" },
  { id: "MODEL_CONSENSUS", titleEn: "Multi-Model Dialectic Consensus", titleAr: "إجماع المناظرة المتعددة والنقاد", category: "AI" },
  { id: "VPS_RESOURCES", titleEn: "VPS Host CPU / RAM / Disk", titleAr: "استهلاك موارد السيرفر والمضيف", category: "INFRA" },
];

export const DashboardCustomizerDrawer: React.FC<DashboardCustomizerDrawerProps> = ({ isOpen, onClose, onLayoutSaved }) => {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [activeWidgets, setActiveWidgets] = useState<string[]>([
    "SYSTEM_HEALTH",
    "WORKER_HEALTH",
    "BROKER_STATUS",
    "MARKET_STATUS",
    "AI_PROVIDERS",
    "AI_COST",
    "OPEN_POSITIONS",
    "RECENT_ORDERS",
    "RISK_EVENTS",
    "MODEL_CONSENSUS",
  ]);
  const [isSaving, setIsSaving] = useState(false);

  useEffect(() => {
    const loadLayout = async () => {
      try {
        const res = await fetch("/api/v1/dashboard/layout");
        if (res.ok) {
          const data = await res.json();
          if (data.widgets) {
            setActiveWidgets(data.widgets);
          }
        }
      } catch {
        // Fallback
      }
    };
    if (isOpen) {
      loadLayout();
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const toggleWidget = (id: string) => {
    if (activeWidgets.includes(id)) {
      setActiveWidgets(activeWidgets.filter((w) => w !== id));
    } else {
      setActiveWidgets([...activeWidgets, id]);
    }
  };

  const handleSave = async () => {
    setIsSaving(true);
    try {
      await fetch("/api/v1/dashboard/layout", {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          layout_name: "Custom Institutional Layout",
          widgets: activeWidgets,
        }),
      });
      onLayoutSaved();
      onClose();
    } catch {
      onLayoutSaved();
      onClose();
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/70 backdrop-blur-sm flex justify-end">
      <div className="bg-[#0f172a] border-l rtl:border-r rtl:border-l-0 border-slate-700 w-full max-w-md h-full p-6 shadow-2xl flex flex-col justify-between text-slate-100 overflow-y-auto">
        <div>
          <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
            <div>
              <h2 className="text-base font-bold text-slate-100 flex items-center gap-2">
                <span>🎛️</span>
                <span>{isRtl ? "تخصيص وترتيب لوحة التحكم" : "Customize Dashboard Widgets"}</span>
              </h2>
              <p className="text-xs text-slate-400">
                {isRtl ? "إظهار أو إخفاء وترتيب البطاقات والمؤشرات اللحظية" : "Show, hide, and customize live telemetry widgets"}
              </p>
            </div>
            <button onClick={onClose} className="text-slate-400 hover:text-slate-200 text-lg font-bold">✕</button>
          </div>

          <div className="space-y-2">
            {ALL_WIDGETS.map((widget) => {
              const isChecked = activeWidgets.includes(widget.id);
              return (
                <div
                  key={widget.id}
                  onClick={() => toggleWidget(widget.id)}
                  className={`p-3 rounded-xl border transition cursor-pointer flex items-center justify-between text-xs ${
                    isChecked
                      ? "bg-cyan-950/30 border-cyan-500/50 text-slate-100"
                      : "bg-slate-900/50 border-slate-800 text-slate-400 opacity-60"
                  }`}
                >
                  <div>
                    <div className="font-semibold">{isRtl ? widget.titleAr : widget.titleEn}</div>
                    <span className="text-[10px] font-mono text-slate-400">[{widget.category}]</span>
                  </div>
                  <div
                    className={`w-5 h-5 rounded flex items-center justify-center border text-xs font-bold ${
                      isChecked ? "bg-cyan-500 text-slate-950 border-cyan-400" : "border-slate-700 bg-slate-950 text-transparent"
                    }`}
                  >
                    ✓
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="pt-4 border-t border-slate-800 flex items-center justify-between">
          <button
            type="button"
            onClick={() => setActiveWidgets(ALL_WIDGETS.map((w) => w.id))}
            className="px-3 py-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold"
          >
            {isRtl ? "تحديد الكل" : "Select All"}
          </button>

          <div className="flex gap-2">
            <button type="button" onClick={onClose} className="px-3 py-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold">
              {isRtl ? "إلغاء" : "Cancel"}
            </button>
            <button
              type="button"
              onClick={handleSave}
              disabled={isSaving}
              className="px-4 py-1.5 rounded bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-bold text-xs shadow-lg shadow-cyan-600/20"
            >
              {isSaving ? (isRtl ? "جارٍ الحفظ..." : "Saving...") : isRtl ? "حفظ التخطيط" : "Save Layout"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

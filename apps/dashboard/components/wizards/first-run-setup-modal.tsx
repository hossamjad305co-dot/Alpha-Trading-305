"use client";

import React, { useState, useEffect } from "react";
import { useLanguage } from "@/lib/i18n";

interface FirstRunSetupModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const FirstRunSetupModal: React.FC<FirstRunSetupModalProps> = ({ isOpen, onClose }) => {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [setupState, setSetupState] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  const fetchState = async () => {
    try {
      const res = await fetch("/api/v1/dashboard/setup-wizard");
      if (res.ok) {
        const data = await res.json();
        setSetupState(data);
      }
    } catch {
      // Fallback
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (isOpen) {
      fetchState();
    }
  }, [isOpen]);

  if (!isOpen) return null;

  const toggleStep = async (stepNum: number, currentCompleted: boolean) => {
    try {
      await fetch("/api/v1/dashboard/setup-wizard/step", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          step_number: stepNum,
          is_completed: !currentCompleted,
        }),
      });
      fetchState();
    } catch {
      // Fallback
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-[#0f172a] border border-slate-700 rounded-2xl max-w-xl w-full p-6 shadow-2xl text-slate-100 max-h-[90vh] overflow-y-auto">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
          <div>
            <h2 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <span>🚀</span>
              <span>{isRtl ? "دليل التثبيت والتهيئة الأولية (13 خطوة)" : "First-Run Onboarding Setup Checklist"}</span>
            </h2>
            <p className="text-xs text-slate-400">
              {isRtl ? "خطوات التحقق التدريجية للانتقال الآمن إلى التداول التجريبي" : "Progressive setup checklist to verify paper-readiness"}
            </p>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-200 text-lg font-bold">✕</button>
        </div>

        {setupState && (
          <div className="mb-4 p-3 bg-slate-900/80 border border-slate-800 rounded-xl">
            <div className="flex items-center justify-between text-xs mb-1.5 font-semibold">
              <span>{isRtl ? "نسبة اكتمال التهيئة:" : "Onboarding Progress:"}</span>
              <span className="text-cyan-400 font-mono">{setupState.progress_pct}%</span>
            </div>
            <div className="w-full bg-slate-800 rounded-full h-2 overflow-hidden">
              <div
                className="bg-gradient-to-r from-cyan-500 to-emerald-400 h-full transition-all duration-500"
                style={{ width: `${setupState.progress_pct}%` }}
              />
            </div>
          </div>
        )}

        <div className="space-y-2 text-xs">
          {setupState?.steps?.map((step: any) => (
            <div
              key={step.step}
              onClick={() => toggleStep(step.step, step.is_completed)}
              className={`p-3 rounded-xl border transition cursor-pointer flex items-center justify-between ${
                step.is_completed
                  ? "bg-emerald-950/20 border-emerald-500/40 text-slate-200"
                  : "bg-slate-900/60 border-slate-800 text-slate-400 hover:border-slate-700"
              }`}
            >
              <div className="flex items-center gap-3">
                <div
                  className={`w-6 h-6 rounded-full flex items-center justify-center font-mono text-[11px] font-bold ${
                    step.is_completed ? "bg-emerald-500 text-slate-950" : "bg-slate-800 text-slate-400"
                  }`}
                >
                  {step.step}
                </div>
                <div>
                  <div className="font-semibold text-slate-100">{step.title}</div>
                  <div className="text-[11px] text-slate-400">{step.description}</div>
                </div>
              </div>
              <div
                className={`w-5 h-5 rounded flex items-center justify-center text-xs font-bold ${
                  step.is_completed ? "text-emerald-400" : "text-slate-600"
                }`}
              >
                {step.is_completed ? "✓" : "○"}
              </div>
            </div>
          ))}
        </div>

        <div className="flex justify-end pt-4 border-t border-slate-800 mt-4">
          <button
            type="button"
            onClick={onClose}
            className="px-4 py-1.5 rounded bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-bold text-xs shadow-lg shadow-cyan-600/20"
          >
            {isRtl ? "إغلاق ومتابعة التحكم" : "Close & Continue"}
          </button>
        </div>
      </div>
    </div>
  );
};

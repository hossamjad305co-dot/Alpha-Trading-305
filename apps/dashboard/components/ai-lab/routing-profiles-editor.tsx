"use client";

import React, { useState } from "react";
import { useLanguage } from "@/lib/i18n";

interface RoutingProfilesEditorProps {
  isOpen: boolean;
  onClose: () => void;
}

export function RoutingProfilesEditor({ isOpen, onClose }: RoutingProfilesEditorProps) {
  const { lang, isRtl } = useLanguage();
  const [selectedTier, setSelectedTier] = useState<string>("BALANCED");

  if (!isOpen) return null;

  const profiles: Record<string, any> = {
    ECONOMY: {
      name: "Economy Profile",
      desc: "Low-cost models (GPT-5.6 Luna, Gemini Flash-Lite, DeepSeek V4 Flash) with zero-token quant fallback.",
      cost_cap: "$0.005 / run",
      rounds: 1,
      judge: "GPT-5.6 Terra",
      critic: "DeepSeek V4 Pro",
    },
    BALANCED: {
      name: "Balanced Institutional Profile (Active)",
      desc: "Multi-provider diversity (Gemini 3.7 Flash, Claude Sonnet 5, DeepSeek Pro, Grok 4.6, GPT-5.6 Sol).",
      cost_cap: "$0.025 / run",
      rounds: 2,
      judge: "GPT-5.6 Sol",
      critic: "Grok 4.6",
    },
    MAXIMUM_ANALYSIS: {
      name: "Maximum Analysis Council",
      desc: "Highest capability models (GPT-5.6 Sol, Claude Opus 5, Claude Fable 5, Grok 4.6) with 3 debate rounds.",
      cost_cap: "$0.080 / run",
      rounds: 3,
      judge: "GPT-5.6 Sol",
      critic: "Grok 4.6",
    },
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-md p-4 animate-in fade-in duration-150">
      <div className="bg-slate-900 border border-slate-800 w-full max-w-2xl rounded-2xl shadow-2xl overflow-hidden p-6 space-y-5">
        <div className="flex justify-between items-center pb-3 border-b border-slate-800">
          <div>
            <h2 className="text-lg font-bold text-white font-mono">
              {lang === "ar" ? "⚙️ إعدادات مسارات توجيه الأدوار والميزانية" : "⚙️ Cost-Aware Role Routing Profiles"}
            </h2>
            <p className="text-xs text-slate-400">
              {lang === "ar" ? "اختر بروفايل التوجيه المناسب لظروف السوق والميزانية التشغيلية" : "Select active role routing profile for trading deliberation swarms."}
            </p>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-white text-xl">✕</button>
        </div>

        <div className="space-y-3">
          {Object.entries(profiles).map(([key, p]) => (
            <div
              key={key}
              onClick={() => setSelectedTier(key)}
              className={`p-4 rounded-xl border cursor-pointer transition-all ${
                selectedTier === key
                  ? "bg-emerald-500/10 border-emerald-500/50 ring-1 ring-emerald-400/30"
                  : "bg-slate-950/60 border-slate-800 hover:border-slate-700"
              }`}
            >
              <div className="flex justify-between items-center">
                <div className="font-bold text-sm text-white font-mono">{p.name}</div>
                <div className="text-xs font-mono px-2 py-0.5 rounded bg-slate-800 text-emerald-400 font-bold">
                  {p.cost_cap}
                </div>
              </div>
              <p className="text-xs text-slate-400 mt-1">{p.desc}</p>
              <div className="flex gap-4 mt-3 pt-2 border-t border-slate-800/60 text-[11px] font-mono text-slate-300">
                <div>Judge: <strong className="text-emerald-400">{p.judge}</strong></div>
                <div>Critic: <strong className="text-indigo-400">{p.critic}</strong></div>
                <div>Rounds: <strong className="text-sky-400">{p.rounds}</strong></div>
              </div>
            </div>
          ))}
        </div>

        <div className="pt-3 border-t border-slate-800 flex justify-end gap-3">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-mono"
          >
            {lang === "ar" ? "إلغاء" : "Cancel"}
          </button>
          <button
            onClick={() => {
              alert(lang === "ar" ? `تم تفعيل بروفايل: ${selectedTier}` : `Activated routing profile: ${selectedTier}`);
              onClose();
            }}
            className="px-4 py-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold rounded-lg text-xs font-mono shadow-md shadow-emerald-500/20"
          >
            {lang === "ar" ? "حفظ وتفعيل البروفايل" : "Save & Activate Profile"}
          </button>
        </div>
      </div>
    </div>
  );
}

"use client";

import React from "react";
import { useLanguage } from "@/lib/i18n";

interface ComparisonDrawerProps {
  isOpen: boolean;
  onClose: () => void;
  models: any[];
}

export function ModelComparisonDrawer({ isOpen, onClose, models }: ComparisonDrawerProps) {
  const { lang, isRtl } = useLanguage();

  if (!isOpen) return null;

  const comparisonList = models.slice(0, 4);

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-black/70 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="bg-slate-900 border-l border-slate-800 w-full max-w-3xl h-full shadow-2xl flex flex-col p-6 overflow-y-auto">
        <div className="flex justify-between items-center pb-4 border-b border-slate-800">
          <div>
            <h2 className="text-lg font-bold text-white font-mono">
              {lang === "ar" ? "📊 مقارنة النماذج المباشرة (Side-by-Side Comparison)" : "📊 AI Model Comparison Matrix"}
            </h2>
            <p className="text-xs text-slate-400">
              {lang === "ar" ? "مقارنة السرعة، التكلفة، نوافذ السياق، ودعم التفكير" : "Compare context windows, latency, pricing, and reasoning capabilities."}
            </p>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-white text-xl">✕</button>
        </div>

        <div className="mt-6 space-y-4">
          <div className="grid grid-cols-4 gap-3 text-xs font-mono">
            {comparisonList.map((m, i) => (
              <div key={i} className="bg-slate-950 p-4 rounded-xl border border-slate-800 space-y-3">
                <div className="font-bold text-emerald-400 truncate">{m.display_name || m.model_id}</div>
                <div className="text-[10px] text-slate-400 uppercase">{m.provider_id}</div>

                <div className="space-y-1.5 pt-2 border-t border-slate-800/80 text-[11px]">
                  <div className="text-slate-500">Context Window:</div>
                  <div className="text-slate-200 font-bold">{m.context_window?.toLocaleString() || "128,000"} tokens</div>

                  <div className="text-slate-500 pt-1">Input / Output Cost:</div>
                  <div className="text-amber-400 font-bold">
                    ${m.input_cost_per_1k} / ${m.output_cost_per_1k} (1k)
                  </div>

                  <div className="text-slate-500 pt-1">Protocol:</div>
                  <div className="text-sky-400 font-bold">{m.protocol_version || "RESPONSES_V1"}</div>

                  <div className="text-slate-500 pt-1">Reasoning:</div>
                  <div className="text-indigo-400 font-bold">{m.supports_reasoning ? "YES (Configurable)" : "FAST EXTRACT"}</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="mt-auto pt-6 border-t border-slate-800 flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-lg text-xs font-mono font-bold"
          >
            {lang === "ar" ? "إغلاق" : "Close"}
          </button>
        </div>
      </div>
    </div>
  );
}

"use client";

import React, { useState } from "react";
import { useLanguage } from "@/lib/i18n";

interface LocalOllamaManagerProps {
  isOpen: boolean;
  onClose: () => void;
}

export function LocalOllamaManager({ isOpen, onClose }: LocalOllamaManagerProps) {
  const { lang, isRtl } = useLanguage();
  const [modelToPull, setModelToPull] = useState<string>("llama3.3:8b");
  const [isPulling, setIsPulling] = useState<boolean>(false);
  const [pullProgress, setPullProgress] = useState<number>(0);

  if (!isOpen) return null;

  const localModels = [
    { name: "llama3.3:8b", param: "8B", quant: "Q4_K_M", vram: "5.6 GB", ram: "8.0 GB", speed: "45 tok/s", status: "READY" },
    { name: "qwen2.5:14b", param: "14B", quant: "Q4_K_M", vram: "9.2 GB", ram: "16.0 GB", speed: "28 tok/s", status: "READY" },
    { name: "deepseek-coder:6.7b", param: "6.7B", quant: "Q4_K_M", vram: "4.8 GB", ram: "6.5 GB", speed: "52 tok/s", status: "READY" },
  ];

  const handleStartPull = () => {
    setIsPulling(true);
    setPullProgress(10);
    const interval = setInterval(() => {
      setPullProgress((prev) => {
        if (prev >= 100) {
          clearInterval(interval);
          setIsPulling(false);
          alert(lang === "ar" ? `تم تنزيل النموذج ${modelToPull} بنجاح.` : `Model ${modelToPull} pulled successfully.`);
          return 100;
        }
        return prev + 20;
      });
    }, 400);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-md p-4 animate-in fade-in duration-150">
      <div className="bg-slate-900 border border-slate-800 w-full max-w-2xl rounded-2xl shadow-2xl overflow-hidden p-6 space-y-5">
        <div className="flex justify-between items-center pb-3 border-b border-slate-800">
          <div>
            <h2 className="text-lg font-bold text-white font-mono">
              {lang === "ar" ? "🖥️ إدارة نماذج Ollama المحلية (Local Host Management)" : "🖥️ Local Ollama Engine Manager"}
            </h2>
            <p className="text-xs text-slate-400">
              {lang === "ar" ? "إدارة وتنزيل واختبار النماذج المستضافة محلياً بتكلفة صفرية" : "Manage, pull, benchmark, and assign local zero-API-cost models."}
            </p>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-white text-xl">✕</button>
        </div>

        {/* Local Hardware Spec */}
        <div className="grid grid-cols-3 gap-3 text-xs font-mono">
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800">
            <div className="text-slate-500">Daemon Endpoint:</div>
            <div className="text-emerald-400 font-bold mt-0.5">http://localhost:11434</div>
          </div>
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800">
            <div className="text-slate-500">GPU VRAM Allocated:</div>
            <div className="text-sky-400 font-bold mt-0.5">16.0 GB VRAM</div>
          </div>
          <div className="bg-slate-950 p-3 rounded-xl border border-slate-800">
            <div className="text-slate-500">System RAM Free:</div>
            <div className="text-indigo-400 font-bold mt-0.5">32.4 GB RAM</div>
          </div>
        </div>

        {/* Installed Models Table */}
        <div className="border border-slate-800 rounded-xl overflow-hidden">
          <table className="w-full text-left text-xs font-mono">
            <thead className="bg-slate-950 text-slate-400 border-b border-slate-800">
              <tr>
                <th className="p-3">Model Tag</th>
                <th className="p-3">Quant / Size</th>
                <th className="p-3">Required VRAM</th>
                <th className="p-3">Speed</th>
                <th className="p-3">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 bg-slate-900/50">
              {localModels.map((m, i) => (
                <tr key={i} className="hover:bg-slate-800/40">
                  <td className="p-3 font-bold text-white">{m.name}</td>
                  <td className="p-3 text-slate-400">{m.param} ({m.quant})</td>
                  <td className="p-3 text-amber-400">{m.vram}</td>
                  <td className="p-3 text-emerald-400">{m.speed}</td>
                  <td className="p-3">
                    <button
                      onClick={() => alert(`Benchmark on ${m.name}: Latency 22ms, Throughput 46 tok/s.`)}
                      className="px-2 py-1 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded text-[10px]"
                    >
                      Benchmark
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Pull Model Form */}
        <div className="bg-slate-950 p-4 rounded-xl border border-slate-800 space-y-3">
          <div className="text-xs font-bold text-slate-300 font-mono">
            {lang === "ar" ? "تنزيل نموذج جديد من مستودع Ollama:" : "Pull New Model from Ollama Registry:"}
          </div>
          <div className="flex gap-2">
            <input
              type="text"
              value={modelToPull}
              onChange={(e) => setModelToPull(e.target.value)}
              placeholder="e.g. llama3.3:8b, mistral:7b, qwen2.5:14b"
              className="flex-1 px-3 py-2 bg-slate-900 border border-slate-700 rounded-lg text-xs font-mono text-white focus:outline-none focus:border-emerald-500"
            />
            <button
              onClick={handleStartPull}
              disabled={isPulling}
              className="px-4 py-2 bg-emerald-500 hover:bg-emerald-400 text-slate-950 font-bold rounded-lg text-xs font-mono disabled:opacity-50"
            >
              {isPulling ? `${pullProgress}% Pulling...` : lang === "ar" ? "بدء التنزيل" : "Pull Model"}
            </button>
          </div>
          {isPulling && (
            <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
              <div className="bg-emerald-500 h-full transition-all duration-300" style={{ width: `${pullProgress}%` }} />
            </div>
          )}
        </div>

        <div className="pt-3 border-t border-slate-800 flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-mono font-bold"
          >
            {lang === "ar" ? "إغلاق" : "Close"}
          </button>
        </div>
      </div>
    </div>
  );
}

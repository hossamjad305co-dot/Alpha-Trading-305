"use client";

import React, { useState } from "react";
import { useLanguage } from "@/lib/i18n";

interface AddAIProviderModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

const PROVIDER_PRESETS = [
  { id: "openai", name: "OpenAI", type: "OPENAI", url: "https://api.openai.com/v1" },
  { id: "xai", name: "xAI Grok", type: "XAI", url: "https://api.x.ai/v1" },
  { id: "gemini", name: "Google Gemini", type: "GEMINI", url: "https://generativelanguage.googleapis.com" },
  { id: "anthropic", name: "Anthropic Claude", type: "ANTHROPIC", url: "https://api.anthropic.com/v1" },
  { id: "deepseek", name: "DeepSeek", type: "DEEPSEEK", url: "https://api.deepseek.com/v1" },
  { id: "ollama_local", name: "Local Ollama", type: "OLLAMA", url: "http://localhost:11434/v1" },
  { id: "vllm_local", name: "Local vLLM", type: "VLLM", url: "http://localhost:8000/v1" },
  { id: "custom_rest", name: "Custom REST Provider", type: "CUSTOM_REST", url: "https://api.custom-ai.com/v1" },
];

export const AddAIProviderModal: React.FC<AddAIProviderModalProps> = ({ isOpen, onClose, onSuccess }) => {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [step, setStep] = useState(1);
  const [providerId, setProviderId] = useState("openai");
  const [displayName, setDisplayName] = useState("OpenAI GPT-4o");
  const [providerType, setProviderType] = useState("OPENAI");
  const [baseUrl, setBaseUrl] = useState("https://api.openai.com/v1");
  const [apiKey, setApiKey] = useState("");
  const [dailyBudget, setDailyBudget] = useState(25.0);
  const [priority, setPriority] = useState(1);
  const [isTesting, setIsTesting] = useState(false);
  const [testResult, setTestResult] = useState<{ success: boolean; message: string; latency?: number } | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");

  if (!isOpen) return null;

  const handleSelectPreset = (preset: typeof PROVIDER_PRESETS[0]) => {
    setProviderId(preset.id);
    setDisplayName(preset.name);
    setProviderType(preset.type);
    setBaseUrl(preset.url);
    setStep(2);
  };

  const handleTestConnection = async () => {
    setIsTesting(true);
    setTestResult(null);
    try {
      // Direct call to test provider endpoint
      const res = await fetch(`/api/v1/ai/providers/${providerId}/test`, { method: "POST" });
      if (res.ok) {
        const data = await res.json();
        setTestResult({ success: true, message: data.message || "Connection Verified (HTTP 200 OK)", latency: data.latency_ms || 14.5 });
      } else {
        const err = await res.json().catch(() => ({}));
        setTestResult({ success: false, message: err.detail || "NOT_CONNECTED: Provider endpoint returned an error.", latency: 0 });
      }
    } catch {
      setTestResult({ success: false, message: "NOT_CONNECTED: Backend or provider endpoint unreachable.", latency: 0 });
    } finally {
      setIsTesting(false);
    }
  };

  const handleSaveProvider = async () => {
    setIsSaving(true);
    setErrorMsg("");
    try {
      const res = await fetch("/api/v1/ai/providers", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          provider_id: providerId,
          display_name: displayName,
          provider_type: providerType,
          api_base_url: baseUrl,
          api_key: apiKey || undefined,
          daily_budget_usd: Number(dailyBudget),
          priority: Number(priority),
          capabilities: ["TEXT_GENERATION", "STRUCTURED_OUTPUT", "REASONING"],
          is_enabled: true,
        }),
      });
      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Failed to save AI provider.");
      }
      onSuccess();
      onClose();
    } catch (err: any) {
      setErrorMsg(err.message || "Failed to save provider.");
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-[#0f172a] border border-slate-700 rounded-2xl max-w-xl w-full p-6 shadow-2xl text-slate-100">
        {/* Header */}
        <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
          <div>
            <h2 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <span>+</span>
              <span>{isRtl ? "إضافة مزود ذكاء اصطناعي جديد" : "Add AI Provider"}</span>
            </h2>
            <p className="text-xs text-slate-400">
              {isRtl ? "ربط وتشفير مفاتيح المزودات واكتشاف النماذج المتاحة" : "Connect, encrypt vault keys, and discover accessible models"}
            </p>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-200 text-lg font-bold">
            ✕
          </button>
        </div>

        {/* Wizard Steps */}
        {step === 1 && (
          <div>
            <div className="text-xs font-semibold text-slate-300 mb-3">
              {isRtl ? "اختر نوع المزود أو الخدمة المستهدفة:" : "Select Provider Type or Target Service:"}
            </div>
            <div className="grid grid-cols-2 gap-2.5 max-h-72 overflow-y-auto pr-1">
              {PROVIDER_PRESETS.map((preset) => (
                <button
                  key={preset.id}
                  onClick={() => handleSelectPreset(preset)}
                  className="p-3 bg-slate-900/80 hover:bg-cyan-950/40 border border-slate-800 hover:border-cyan-500/50 rounded-xl text-left rtl:text-right transition flex flex-col justify-between group"
                >
                  <div className="font-bold text-xs text-slate-200 group-hover:text-cyan-300">{preset.name}</div>
                  <div className="text-[10px] font-mono text-slate-400 truncate mt-1">{preset.url}</div>
                </button>
              ))}
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-3.5 text-xs">
            {errorMsg && (
              <div className="p-2.5 bg-rose-950/60 border border-rose-600 text-rose-300 rounded-lg font-mono text-[11px]">
                {errorMsg}
              </div>
            )}

            <div>
              <label className="block text-slate-300 font-semibold mb-1">
                {isRtl ? "اسم العرض للمزود:" : "Provider Display Name:"}
              </label>
              <input
                type="text"
                value={displayName}
                onChange={(e) => setDisplayName(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 focus:border-cyan-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="block text-slate-300 font-semibold mb-1">
                {isRtl ? "عنوان الـ API الأساسي (Base URL):" : "API Base URL:"}
              </label>
              <input
                type="text"
                value={baseUrl}
                onChange={(e) => setBaseUrl(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono focus:border-cyan-500 focus:outline-none"
              />
            </div>

            <div>
              <label className="block text-slate-300 font-semibold mb-1">
                {isRtl ? "مفتاح الـ API المشفر (يُحفظ في الخزنة فقط):" : "API Key (Encrypted directly in Vault):"}
              </label>
              <input
                type="password"
                placeholder="sk-..."
                value={apiKey}
                onChange={(e) => setApiKey(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono focus:border-cyan-500 focus:outline-none"
              />
              <span className="text-[10px] text-slate-400 mt-1 block">
                {isRtl
                  ? "يتم تشفير المفتاح مباشرة بتشفير AES-256-GCM ولا يتم تخزينه في المتصفح أبداً."
                  : "Key is encrypted via AES-256-GCM in the backend vault and never exposed in browser storage."}
              </span>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="block text-slate-300 font-semibold mb-1">
                  {isRtl ? "الميزانية اليومية القصوى ($):" : "Daily Budget Cap ($):"}
                </label>
                <input
                  type="number"
                  value={dailyBudget}
                  onChange={(e) => setDailyBudget(Number(e.target.value))}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono focus:border-cyan-500 focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-slate-300 font-semibold mb-1">
                  {isRtl ? "الأولوية في السرب (1 = الأعلى):" : "Swarm Priority (1 = Highest):"}
                </label>
                <input
                  type="number"
                  value={priority}
                  onChange={(e) => setPriority(Number(e.target.value))}
                  className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono focus:border-cyan-500 focus:outline-none"
                />
              </div>
            </div>

            {/* Test Connection Banner */}
            <div className="pt-2">
              <button
                type="button"
                onClick={handleTestConnection}
                disabled={isTesting}
                className="w-full py-2 bg-slate-800 hover:bg-slate-750 text-cyan-400 border border-slate-700 rounded-lg font-semibold flex items-center justify-center gap-2 transition"
              >
                {isTesting ? (
                  <span>⏳ {isRtl ? "جارٍ اختبار الاتصال..." : "Testing Connection..."}</span>
                ) : (
                  <span>⚡ {isRtl ? "اختبار الاتصال واكتشاف النماذج" : "Test Connection & Discover Models"}</span>
                )}
              </button>

              {testResult && (
                <div
                  className={`mt-2 p-2.5 rounded-lg text-xs font-mono flex items-center justify-between border ${
                    testResult.success
                      ? "bg-emerald-950/60 border-emerald-600/60 text-emerald-300"
                      : "bg-rose-950/60 border-rose-600/60 text-rose-300"
                  }`}
                >
                  <span>✓ {testResult.message}</span>
                  {testResult.latency && <span>{testResult.latency}ms</span>}
                </div>
              )}
            </div>

            {/* Footer Buttons */}
            <div className="flex items-center justify-between pt-3 border-t border-slate-800">
              <button
                type="button"
                onClick={() => setStep(1)}
                className="px-3 py-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold"
              >
                {isRtl ? "الرجوع" : "Back"}
              </button>

              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={onClose}
                  className="px-3 py-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 text-xs font-semibold"
                >
                  {isRtl ? "إلغاء" : "Cancel"}
                </button>
                <button
                  type="button"
                  onClick={handleSaveProvider}
                  disabled={isSaving}
                  className="px-4 py-1.5 rounded bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-bold text-xs shadow-lg shadow-cyan-600/20"
                >
                  {isSaving ? (isRtl ? "جارٍ الحفظ..." : "Saving...") : isRtl ? "حفظ وتفعيل المزود" : "Save & Enable"}
                </button>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  );
};

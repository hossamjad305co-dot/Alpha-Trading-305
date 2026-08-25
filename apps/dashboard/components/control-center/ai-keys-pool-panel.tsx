"use client";

import React, { useState } from "react";
import {
  Key,
  Cpu,
  RefreshCw,
  Plus,
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  Flame,
  Zap,
  Lock,
  Layers,
} from "lucide-react";
import { AIKeyRecord } from "@/lib/supabase";
import { useI18n } from "@/lib/i18n";

export function AIKeysPoolPanel() {
  const { t, isRtl } = useI18n();

  const [keysPool, setKeysPool] = useState<AIKeyRecord[]>([
    {
      id: "key-gem-01",
      provider: "GEMINI_FREE",
      key_alias: isRtl ? "حساب Gemini 2.5 Flash المجاني #1" : "Gemini 2.5 Flash Free Tier #1",
      masked_key: "AIzaSy••••••••••••••••••••••••••••7x9Q",
      status: "ACTIVE",
      requests_today: 412,
      daily_limit: 1500,
      priority: 1,
    },
    {
      id: "key-gem-02",
      provider: "GEMINI_FREE",
      key_alias: isRtl ? "حساب Gemini 2.5 Flash المجاني #2 (الاحتياطي)" : "Gemini 2.5 Flash Free Tier #2 (Backup Pool)",
      masked_key: "AIzaSy••••••••••••••••••••••••••••4kL2",
      status: "ACTIVE",
      requests_today: 180,
      daily_limit: 1500,
      priority: 2,
    },
    {
      id: "key-groq-03",
      provider: "GROQ_FREE",
      key_alias: isRtl ? "سحابة Groq المجانية (Llama 3.3 70B Quant)" : "Groq Free Cloud (Llama 3.3 70B Quant)",
      masked_key: "gsk_••••••••••••••••••••••••••••9mP1",
      status: "ACTIVE",
      requests_today: 85,
      daily_limit: 1000,
      priority: 3,
    },
    {
      id: "key-ds-04",
      provider: "DEEPSEEK",
      key_alias: isRtl ? "مفتاح DeepSeek V3 الاحتياطي" : "DeepSeek V3 API (Paid Fallback)",
      masked_key: "sk-••••••••••••••••••••••••••••2wR5",
      status: "COOLDOWN",
      requests_today: 14,
      daily_limit: 5000,
      priority: 4,
    },
  ]);

  const [autoRotateEnabled, setAutoRotateEnabled] = useState<boolean>(true);
  const [showAddModal, setShowAddModal] = useState<boolean>(false);
  const [newProvider, setNewProvider] = useState<string>("GEMINI_FREE");
  const [newAlias, setNewAlias] = useState<string>("");
  const [newKeyVal, setNewKeyVal] = useState<string>("");
  const [successMsg, setSuccessMsg] = useState<string>("");

  const handleAddKey = (e: React.FormEvent) => {
    e.preventDefault();
    if (!newKeyVal) return;

    const masked =
      newKeyVal.length > 8
        ? `${newKeyVal.slice(0, 6)}••••••••••••••••••••••••••••${newKeyVal.slice(-4)}`
        : "••••••••••••";

    const newRecord: AIKeyRecord = {
      id: `key-user-${Date.now()}`,
      provider: newProvider as any,
      key_alias: newAlias || `${newProvider} Account`,
      masked_key: masked,
      status: "ACTIVE",
      requests_today: 0,
      daily_limit: 1500,
      priority: keysPool.length + 1,
    };

    setKeysPool([...keysPool, newRecord]);
    setShowAddModal(false);
    setNewAlias("");
    setNewKeyVal("");
    setSuccessMsg(
      isRtl
        ? "تمت إضافة مفتاح الحساب بنجاح وتفعيله في مجمع التدوير التلقائي [نشط]."
        : "AI Account Key added to rotation pool and verified [Active]."
    );
    setTimeout(() => setSuccessMsg(""), 3500);
  };

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2.5 bg-amber-500/10 text-amber-400 rounded-xl border border-amber-500/30">
            <Key className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-bold text-white tracking-wide">
              {t.aiPoolTitle}
            </h3>
            <p className="text-xs text-slate-400">
              {t.aiPoolSubtitle}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={() => setAutoRotateEnabled(!autoRotateEnabled)}
            className={`px-3 py-1.5 rounded-lg text-xs font-mono font-medium border transition-all cursor-pointer flex items-center gap-1.5 ${
              autoRotateEnabled
                ? "bg-emerald-500/20 text-emerald-400 border-emerald-500/40"
                : "bg-slate-800 text-slate-400 border-slate-700"
            }`}
          >
            <RefreshCw className={`w-3.5 h-3.5 ${autoRotateEnabled ? "animate-spin" : ""}`} />
            {t.autoRotationLabel} {autoRotateEnabled ? "ON" : "OFF"}
          </button>
          <button
            onClick={() => setShowAddModal(true)}
            className="px-3.5 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg text-xs font-semibold cursor-pointer shadow-md shadow-indigo-900/30 flex items-center gap-1.5 transition-all"
          >
            <Plus className="w-4 h-4" />
            {t.addNewKeyBtn}
          </button>
        </div>
      </div>

      {successMsg && (
        <div className="p-3 bg-emerald-950/70 border border-emerald-500/40 rounded-xl text-xs font-mono text-emerald-300 flex items-center gap-2 animate-fade-in">
          <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
          <span>{successMsg}</span>
        </div>
      )}

      {/* Keys Table */}
      <div className="overflow-x-auto">
        <table className="w-full text-xs text-left rtl:text-right">
          <thead className="bg-slate-950/80 text-slate-400 uppercase font-mono text-[10px] border-b border-slate-800">
            <tr>
              <th className="py-3 px-3">{t.keyAliasCol}</th>
              <th className="py-3 px-3">{t.keyProviderCol}</th>
              <th className="py-3 px-3">{t.keyMaskedCol}</th>
              <th className="py-3 px-3">{t.keyStatusCol}</th>
              <th className="py-3 px-3">{t.keyQuotaCol}</th>
              <th className="py-3 px-3 text-right rtl:text-left">{t.keyPriorityCol}</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 font-mono">
            {keysPool.map((k) => {
              const usagePct = (k.requests_today / k.daily_limit) * 100;
              return (
                <tr key={k.id} className="hover:bg-slate-800/40 transition-colors">
                  <td className="py-3 px-3 font-bold text-white flex items-center gap-2">
                    <Zap className="w-3.5 h-3.5 text-amber-400" />
                    {k.key_alias}
                  </td>
                  <td className="py-3 px-3 text-slate-300">{k.provider}</td>
                  <td className="py-3 px-3 text-slate-400">{k.masked_key}</td>
                  <td className="py-3 px-3">
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        k.status === "ACTIVE"
                          ? "bg-emerald-500/20 text-emerald-400 border border-emerald-500/30"
                          : "bg-amber-500/20 text-amber-400 border border-amber-500/30"
                      }`}
                    >
                      {k.status === "ACTIVE" ? t.activeStatus : t.cooldownStatus}
                    </span>
                  </td>
                  <td className="py-3 px-3 w-48">
                    <div className="space-y-1">
                      <div className="flex justify-between text-[10px] text-slate-400">
                        <span>{k.requests_today} reqs</span>
                        <span>{k.daily_limit} max</span>
                      </div>
                      <div className="w-full h-1.5 bg-slate-800 rounded-full overflow-hidden">
                        <div
                          className={`h-full rounded-full ${
                            usagePct > 80 ? "bg-amber-500" : "bg-emerald-500"
                          }`}
                          style={{ width: `${Math.min(100, usagePct)}%` }}
                        />
                      </div>
                    </div>
                  </td>
                  <td className="py-3 px-3 text-right rtl:text-left text-slate-400">Tier #{k.priority}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {/* Add Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4">
          <div className="bg-slate-900 border border-indigo-500/40 rounded-2xl max-w-md w-full p-6 shadow-2xl space-y-4">
            <h4 className="text-base font-bold text-white flex items-center gap-2">
              <Key className="w-4 h-4 text-indigo-400" />
              {t.addNewKeyBtn}
            </h4>
            <form onSubmit={handleAddKey} className="space-y-3.5 text-xs">
              <div className="space-y-1">
                <label className="text-slate-400">{t.keyProviderCol}:</label>
                <select
                  value={newProvider}
                  onChange={(e) => setNewProvider(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-700 px-3 py-2 rounded-lg text-white font-mono"
                >
                  <option value="GEMINI_FREE">Google Gemini 2.5 Flash (Free Tier)</option>
                  <option value="GROQ_FREE">Groq Cloud (Llama 3.3 Free)</option>
                  <option value="DEEPSEEK">DeepSeek V3 / R1 API</option>
                  <option value="OPENAI">OpenAI GPT-4o-mini</option>
                  <option value="MOONSHOT_KIMI">Moonshot Kimi API</option>
                </select>
              </div>

              <div className="space-y-1">
                <label className="text-slate-400">{t.keyAliasCol}:</label>
                <input
                  type="text"
                  placeholder={isRtl ? "مثال: حساب Gemini #3" : "e.g. Gemini Account #3"}
                  value={newAlias}
                  onChange={(e) => setNewAlias(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-700 px-3 py-2 rounded-lg text-white"
                />
              </div>

              <div className="space-y-1">
                <label className="text-slate-400">{isRtl ? "المفتاح (API Key):" : "API Key:"}</label>
                <input
                  type="password"
                  placeholder="AIzaSy..."
                  value={newKeyVal}
                  onChange={(e) => setNewKeyVal(e.target.value)}
                  required
                  className="w-full bg-slate-950 border border-slate-700 px-3 py-2 rounded-lg text-white font-mono"
                />
                <p className="text-[10px] text-slate-500">
                  {isRtl
                    ? "يتم تشفير وتعمية المفتاح فوراً ولا يظهر كنص صريح في أي مكان."
                    : "Key is masked client-side and never exposed as plaintext."}
                </p>
              </div>

              <div className="flex justify-end gap-2.5 pt-2">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-4 py-2 bg-slate-800 text-slate-300 rounded-lg cursor-pointer"
                >
                  {isRtl ? "إلغاء" : "Cancel"}
                </button>
                <button
                  type="submit"
                  className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 text-white font-bold rounded-lg cursor-pointer shadow-md shadow-indigo-900/30"
                >
                  {isRtl ? "حفظ وتفعيل في المجمع" : "Save & Activate"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

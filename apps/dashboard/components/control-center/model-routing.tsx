"use client";

import React, { useState, useEffect } from "react";
import {
  Cpu,
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  ArrowRight,
  Layers,
  Wifi,
  ShieldAlert,
  RefreshCw,
  Sliders,
  Lock,
} from "lucide-react";
import { apiUrl, safeFetchJson } from "@/lib/api";
import { useI18n } from "@/lib/i18n";

export interface ModelRoutingProps {
  models?: Array<{
    provider: string;
    model_id: string;
    alias: string;
    display_name: string;
    model_family?: string;
    tier_level: string;
    context_limit: number;
    latency_class: string;
    cost_class: string;
    input_pricing_per_million: number;
    output_pricing_per_million: number;
    availability_status?: string;
    health_status?: string;
    is_persona?: boolean;
    base_model_id?: string;
    fallback_models?: string[];
    is_deprecated: boolean;
    deprecated_reason?: string;
  }>;
}

export function ModelRouting({ models: initialModels }: ModelRoutingProps) {
  const { isRtl } = useI18n();

  const [modelsList, setModelsList] = useState<any[]>(initialModels || []);
  const [loading, setLoading] = useState<boolean>(false);
  const [selectedFamilyFilter, setSelectedFamilyFilter] = useState<string>("ALL");

  const fetchLiveModels = async () => {
    setLoading(true);
    const res = await safeFetchJson<any[]>("/api/v1/control-center/models");
    if (res.data && res.data.length > 0) {
      setModelsList(res.data);
    }
    setLoading(false);
  };

  useEffect(() => {
    if (!initialModels || initialModels.length === 0) {
      fetchLiveModels();
    }
  }, [initialModels]);

  const verifiedModels = modelsList.filter((m) => m.availability_status === "ACTIVE" && !m.is_deprecated);
  const requestedModels = modelsList.filter((m) => m.availability_status === "REQUESTED / NOT VERIFIED");
  const deprecatedModels = modelsList.filter((m) => m.is_deprecated);

  const filteredModels =
    selectedFamilyFilter === "ALL"
      ? modelsList
      : modelsList.filter((m) => m.provider?.toLowerCase() === selectedFamilyFilter.toLowerCase());

  return (
    <div className="space-y-6 animate-fade-in font-sans">
      {/* Header Banner */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 p-5 bg-gradient-to-r from-slate-900 via-indigo-950/40 to-slate-900 border border-indigo-500/20 rounded-2xl shadow-xl">
        <div className="flex items-center gap-3.5">
          <div className="p-3 bg-purple-500/10 text-purple-400 rounded-xl border border-purple-500/30">
            <Cpu className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-lg font-extrabold text-white">
              {isRtl ? "سجل وموجه نماذج الذكاء الاصطناعي الحي (AI Model Registry)" : "Live AI Model Registry & Capability Routing"}
            </h2>
            <p className="text-xs text-slate-400 font-mono">
              Dynamic Model Matrix • Requested Architectures • Verified Production Models • Zero Rate Limits
            </p>
          </div>
        </div>

        <button
          onClick={fetchLiveModels}
          disabled={loading}
          className="px-3.5 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-mono flex items-center gap-1.5 border border-slate-700 cursor-pointer"
        >
          <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin text-indigo-400" : ""}`} />
          {isRtl ? "تحديث السجل الحي" : "Sync Model Registry"}
        </button>
      </div>

      {/* KPI Summary Cards */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 font-mono text-xs">
        <div className="p-4 bg-slate-900/90 border border-slate-800 rounded-xl space-y-1">
          <span className="text-[11px] text-slate-400">{isRtl ? "النماذج المعتمدة والنشطة:" : "Verified Active Models:"}</span>
          <p className="text-lg font-bold text-emerald-400">{verifiedModels.length} Models</p>
          <span className="text-[10px] text-slate-500">Tier L1 / L2 / L3 Verified</span>
        </div>

        <div className="p-4 bg-slate-900/90 border border-slate-800 rounded-xl space-y-1">
          <span className="text-[11px] text-slate-400">{isRtl ? "النماذج المطلوبة (قيد التأكيد):" : "Requested Architectures:"}</span>
          <p className="text-lg font-bold text-indigo-400">{requestedModels.length} Personas</p>
          <span className="text-[10px] text-slate-500">GPT-5.6 / Sol / Terra</span>
        </div>

        <div className="p-4 bg-slate-900/90 border border-slate-800 rounded-xl space-y-1">
          <span className="text-[11px] text-slate-400">{isRtl ? "النماذج المهملة (Deprecated):" : "Deprecated Models:"}</span>
          <p className="text-lg font-bold text-rose-400">{deprecatedModels.length} Models</p>
          <span className="text-[10px] text-slate-500">GPT-3.5 / Claude 2</span>
        </div>

        <div className="p-4 bg-slate-900/90 border border-slate-800 rounded-xl space-y-1">
          <span className="text-[11px] text-slate-400">{isRtl ? "نمط التكلفة الافتراضي:" : "Default Execution Mode:"}</span>
          <p className="text-lg font-bold text-cyan-400">Zero-Cost Pure Quant</p>
          <span className="text-[10px] text-emerald-400 font-bold">$0.00 Token Spend</span>
        </div>
      </div>

      {/* Provider Filter Tabs */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1 text-xs font-mono">
        {["ALL", "openai", "anthropic", "google", "deepseek", "kimi", "magnific"].map((prov) => (
          <button
            key={prov}
            onClick={() => setSelectedFamilyFilter(prov)}
            className={`px-3 py-1.5 rounded-lg border transition-all cursor-pointer uppercase ${
              selectedFamilyFilter.toLowerCase() === prov.toLowerCase()
                ? "bg-indigo-600/30 text-indigo-300 border-indigo-500 font-bold"
                : "bg-slate-900 text-slate-400 border-slate-800 hover:border-slate-700"
            }`}
          >
            {prov}
          </button>
        ))}
      </div>

      {/* Live Models Table */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left rtl:text-right font-mono">
            <thead className="bg-slate-950/80 text-slate-400 uppercase text-[10px] border-b border-slate-800">
              <tr>
                <th className="py-3 px-3">Model Display Name</th>
                <th className="py-3 px-3">Provider</th>
                <th className="py-3 px-3">Tier</th>
                <th className="py-3 px-3">Context</th>
                <th className="py-3 px-3">Status</th>
                <th className="py-3 px-3">Input / Output ($/1M)</th>
                <th className="py-3 px-3 text-right rtl:text-left">Fallback Chain</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60">
              {filteredModels.map((m, idx) => (
                <tr key={m.model_id || idx} className="hover:bg-slate-800/40 transition-colors">
                  <td className="py-3 px-3">
                    <span className="font-bold text-white block">{m.display_name}</span>
                    <span className="text-[10px] text-slate-500">{m.model_id}</span>
                  </td>
                  <td className="py-3 px-3 uppercase text-slate-300 font-semibold">{m.provider}</td>
                  <td className="py-3 px-3">
                    <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-slate-800 border border-slate-700 text-slate-300">
                      {m.tier_level}
                    </span>
                  </td>
                  <td className="py-3 px-3 text-slate-400">{(m.context_limit / 1000).toFixed(0)}k</td>
                  <td className="py-3 px-3">
                    <span
                      className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                        m.is_deprecated
                          ? "bg-rose-500/20 text-rose-400 border border-rose-500/30"
                          : m.availability_status === "ACTIVE"
                          ? "bg-emerald-500/20 text-emerald-400 border border-emerald-500/30"
                          : "bg-indigo-500/20 text-indigo-300 border border-indigo-500/30"
                      }`}
                    >
                      {m.is_deprecated ? "DEPRECATED" : m.availability_status || "ACTIVE"}
                    </span>
                  </td>
                  <td className="py-3 px-3 text-slate-400">
                    ${m.input_pricing_per_million?.toFixed(2)} / ${m.output_pricing_per_million?.toFixed(2)}
                  </td>
                  <td className="py-3 px-3 text-right rtl:text-left text-[11px] text-cyan-400">
                    {m.fallback_models && m.fallback_models.length > 0
                      ? m.fallback_models.slice(0, 2).join(" → ")
                      : "deterministic-safety-engine"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

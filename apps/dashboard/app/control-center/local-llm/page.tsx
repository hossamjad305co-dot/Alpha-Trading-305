"use client";

import React, { useState, useEffect } from "react";
import {
  Cpu,
  Database,
  Activity,
  Layers,
  Zap,
  RefreshCw,
  Trash2,
  CheckCircle,
  AlertTriangle,
  Play,
  Shield,
  Clock,
  DollarSign,
  Terminal
} from "lucide-react";

interface LocalLLMTelemetry {
  runtime: string;
  active_model: string;
  is_online: boolean;
  max_concurrency: number;
  active_inferences: number;
  queue_depth: number;
  total_local_requests: number;
  total_external_requests: number;
  cached_requests: number;
  failed_requests: number;
  avg_latency_ms: number;
  tokens_per_second: number;
  estimated_api_savings_usd: number;
  cpu_percent_limit: number;
  memory_limit_mb: number;
  last_health_check: string;
}

export default function LocalLLMPage() {
  const [telemetry, setTelemetry] = useState<LocalLLMTelemetry | null>(null);
  const [loading, setLoading] = useState(true);
  const [testPrompt, setTestPrompt] = useState(
    "Analyze EURUSD 1h momentum with RSI at 32.4 and price breaking below 200 EMA. State probabilistic market bias."
  );
  const [promptResult, setPromptResult] = useState<any | null>(null);
  const [promptLoading, setPromptLoading] = useState(false);
  const [selectedModel, setSelectedModel] = useState("qwen2.5:1.5b-instruct");
  const [statusMsg, setStatusMsg] = useState("");

  const fetchTelemetry = async () => {
    try {
      const res = await fetch("/api/v1/local-llm/status");
      if (res.ok) {
        const data = await res.json();
        setTelemetry(data);
      }
    } catch (e) {
      console.error("Telemetry fetch error:", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchTelemetry();
    const interval = setInterval(fetchTelemetry, 4000);
    return () => clearInterval(interval);
  }, []);

  const handleTestPrompt = async () => {
    setPromptLoading(true);
    setPromptResult(null);
    try {
      const res = await fetch("/api/v1/local-llm/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          prompt: testPrompt,
          system_prompt:
            "You are an institutional quantitative trading AI specialist in the Alpha Trading 305 swarm.",
          temperature: 0.2,
          max_tokens: 400,
        }),
      });
      const data = await res.json();
      setPromptResult(data);
      fetchTelemetry();
    } catch (e) {
      setPromptResult({ success: false, error: String(e) });
    } finally {
      setPromptLoading(false);
    }
  };

  const handleClearCache = async () => {
    try {
      const res = await fetch("/api/v1/local-llm/cache/clear", { method: "POST" });
      const data = await res.json();
      setStatusMsg(data.message || "Prompt cache purged.");
      fetchTelemetry();
      setTimeout(() => setStatusMsg(""), 4000);
    } catch (e) {
      setStatusMsg("Failed to clear cache.");
    }
  };

  const handleModelSwitch = async (model: string) => {
    try {
      setSelectedModel(model);
      const res = await fetch("/api/v1/local-llm/model/change", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ model_name: model }),
      });
      const data = await res.json();
      setStatusMsg(data.message || `Switched to ${model}`);
      fetchTelemetry();
      setTimeout(() => setStatusMsg(""), 4000);
    } catch (e) {
      setStatusMsg("Failed to switch model.");
    }
  };

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 border-b border-slate-800 pb-4">
        <div>
          <div className="flex items-center gap-3">
            <div className="p-2 bg-emerald-500/10 border border-emerald-500/30 rounded-lg text-emerald-400">
              <Zap className="w-6 h-6" />
            </div>
            <div>
              <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
                Local LLM Control Center
                <span className="text-xs px-2.5 py-0.5 rounded-full bg-emerald-950 text-emerald-400 border border-emerald-800 font-mono">
                  RESOURCE-AWARE
                </span>
              </h1>
              <p className="text-sm text-slate-400">
                Ollama runtime governor for the 166-Agent Cognitive Swarm with bounded CPU & RAM limits.
              </p>
            </div>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleClearCache}
            className="flex items-center gap-1.5 px-3 py-1.5 bg-slate-900 hover:bg-slate-800 border border-slate-700 text-slate-300 rounded text-xs transition-colors"
          >
            <Trash2 className="w-3.5 h-3.5" />
            Purge Cache
          </button>
          <button
            onClick={fetchTelemetry}
            className="flex items-center gap-1.5 px-3 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded text-xs font-semibold transition-colors"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            Refresh Telemetry
          </button>
        </div>
      </div>

      {statusMsg && (
        <div className="p-3 bg-emerald-950/80 border border-emerald-700 rounded-lg text-emerald-300 text-sm flex items-center gap-2">
          <CheckCircle className="w-4 h-4" />
          {statusMsg}
        </div>
      )}

      {/* Resource & Telemetry Stat Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-medium uppercase tracking-wider">Inference Runtime</span>
            <Activity className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-bold text-white">
              {telemetry?.runtime || "Ollama"}
            </span>
            <span className={`text-xs font-mono px-2 py-0.5 rounded ${telemetry?.is_online ? "bg-emerald-950 text-emerald-400 border border-emerald-800" : "bg-amber-950 text-amber-400 border border-amber-800"}`}>
              {telemetry?.is_online ? "ONLINE" : "STANDBY"}
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1 font-mono">
            Model: {telemetry?.active_model || selectedModel}
          </p>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-medium uppercase tracking-wider">Hardware Allocation</span>
            <Cpu className="w-4 h-4 text-blue-400" />
          </div>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-bold text-white">
              {telemetry?.cpu_percent_limit || 60}%
            </span>
            <span className="text-xs text-slate-400">max CPU cap</span>
          </div>
          <p className="text-xs text-slate-500 mt-1 font-mono">
            RAM Limit: {telemetry?.memory_limit_mb || 3500} MB (Leaves 7GB+ for Trading)
          </p>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-medium uppercase tracking-wider">Concurrency & Queue</span>
            <Layers className="w-4 h-4 text-purple-400" />
          </div>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-bold text-white">
              {telemetry?.active_inferences || 0} / {telemetry?.max_concurrency || 2}
            </span>
            <span className="text-xs text-slate-400 font-mono">Queue: {telemetry?.queue_depth || 0}/20</span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Avg Latency: <span className="text-slate-300 font-mono">{telemetry?.avg_latency_ms || 0} ms</span>
          </p>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-xl p-4">
          <div className="flex items-center justify-between text-slate-400 mb-2">
            <span className="text-xs font-medium uppercase tracking-wider">API Cost Savings</span>
            <DollarSign className="w-4 h-4 text-emerald-400" />
          </div>
          <div className="flex items-baseline gap-2">
            <span className="text-2xl font-bold text-emerald-400 font-mono">
              ${telemetry?.estimated_api_savings_usd.toFixed(2) || "0.00"}
            </span>
            <span className="text-xs text-slate-400 font-mono">USD saved</span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Local: <span className="text-slate-300 font-mono">{telemetry?.total_local_requests || 0}</span> | Cache Hits: <span className="text-slate-300 font-mono">{telemetry?.cached_requests || 0}</span>
          </p>
        </div>
      </div>

      {/* Model Selection & Invariants */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1 bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
          <h2 className="text-base font-semibold text-white flex items-center gap-2">
            <Shield className="w-4 h-4 text-emerald-400" />
            Quantized Model Governor
          </h2>
          <p className="text-xs text-slate-400 leading-relaxed">
            Select the active quantized model running on the CPU inference engine. All 166 agents share this single gateway instance.
          </p>

          <div className="space-y-2">
            {[
              { id: "qwen2.5:1.5b-instruct", name: "Qwen 2.5 1.5B Instruct", mem: "1.1 GB RAM", speed: "~55 tok/s", tag: "RECOMMENDED" },
              { id: "qwen2.5:3b-instruct", name: "Qwen 2.5 3B Instruct", mem: "2.1 GB RAM", speed: "~32 tok/s", tag: "DEEPER REASONING" },
              { id: "phi3:mini", name: "Phi-3 Mini 3.8B", mem: "2.3 GB RAM", speed: "~28 tok/s", tag: "ALTERNATIVE" },
            ].map((m) => (
              <div
                key={m.id}
                onClick={() => handleModelSwitch(m.id)}
                className={`p-3 rounded-lg border cursor-pointer transition-all ${
                  (telemetry?.active_model === m.id || selectedModel === m.id)
                    ? "bg-emerald-950/40 border-emerald-500/50 text-white"
                    : "bg-slate-950 border-slate-800 text-slate-400 hover:border-slate-700"
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-xs text-white">{m.name}</span>
                  <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-800 text-emerald-400">
                    {m.tag}
                  </span>
                </div>
                <div className="flex items-center justify-between text-[11px] text-slate-500 mt-1 font-mono">
                  <span>Footprint: {m.mem}</span>
                  <span>Speed: {m.speed}</span>
                </div>
              </div>
            ))}
          </div>

          <div className="p-3 bg-amber-950/30 border border-amber-800/40 rounded-lg text-amber-300 text-xs space-y-1">
            <div className="font-semibold flex items-center gap-1.5">
              <AlertTriangle className="w-3.5 h-3.5" />
              Strict Safety Separation
            </div>
            <p className="text-slate-400">
              The Local LLM produces quantitative and tactical analysis proposals ONLY. The Deterministic Pre-Trade Risk Engine retains absolute execution authority.
            </p>
          </div>
        </div>

        {/* Test Prompt & Interactive Workbench */}
        <div className="lg:col-span-2 bg-slate-900 border border-slate-800 rounded-xl p-5 space-y-4">
          <div className="flex items-center justify-between">
            <h2 className="text-base font-semibold text-white flex items-center gap-2">
              <Terminal className="w-4 h-4 text-blue-400" />
              Inference Test Workbench
            </h2>
            <span className="text-xs text-slate-400 font-mono">Bounded 15s Timeout</span>
          </div>

          <div className="space-y-2">
            <label className="text-xs font-medium text-slate-400">Prompt Directive</label>
            <textarea
              rows={3}
              value={testPrompt}
              onChange={(e) => setTestPrompt(e.target.value)}
              className="w-full bg-slate-950 border border-slate-800 rounded-lg p-3 text-sm text-slate-200 focus:outline-none focus:border-emerald-500 font-mono resize-none"
            />
          </div>

          <button
            onClick={handleTestPrompt}
            disabled={promptLoading || !testPrompt.trim()}
            className="flex items-center justify-center gap-2 w-full py-2.5 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white font-semibold rounded-lg text-sm transition-colors"
          >
            {promptLoading ? (
              <>
                <RefreshCw className="w-4 h-4 animate-spin" />
                Executing Local Inference...
              </>
            ) : (
              <>
                <Play className="w-4 h-4" />
                Run Local Inference
              </>
            )}
          </button>

          {promptResult && (
            <div className="mt-4 p-4 bg-slate-950 border border-slate-800 rounded-lg space-y-2">
              <div className="flex items-center justify-between text-xs border-b border-slate-800 pb-2">
                <span className="font-mono text-emerald-400">
                  Model: {promptResult.model || "local_ollama"}
                </span>
                <div className="flex items-center gap-3 text-slate-400 font-mono">
                  <span>Latency: {promptResult.latency_ms} ms</span>
                  <span>Tokens: {promptResult.completion_tokens}</span>
                </div>
              </div>
              <div className="text-sm text-slate-200 font-mono whitespace-pre-wrap leading-relaxed">
                {promptResult.content || JSON.stringify(promptResult, null, 2)}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

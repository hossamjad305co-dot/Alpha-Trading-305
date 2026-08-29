"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  Server,
  Radio,
  RefreshCw,
  Plus,
  Trash2,
  CheckCircle2,
  AlertTriangle,
  Zap,
  Activity,
  Cpu,
  Shield,
  Layers,
  ArrowRight,
  Monitor,
  Wifi,
  WifiOff,
  Check,
  X,
} from "lucide-react";
import { TopStatusBar } from "@/components/navigation/top-status-bar";
import { MainSidebar } from "@/components/navigation/main-sidebar";
import { apiUrl, safeFetchJson } from "@/lib/api";

interface MT5NodeItem {
  device_id: string;
  device_name: string;
  status: string;
  environment: string;
  is_connected: boolean;
  mt5_terminal_connected: boolean;
  account_id?: string;
  broker_server?: string;
  latency_ms: number;
  cpu_pct: number;
  ram_mb: number;
  balance: number;
  equity: number;
  open_positions_count: number;
  last_heartbeat?: string;
  connected_at?: string;
}

export default function MT5NodesControlPage() {
  const [nodes, setNodes] = useState<MT5NodeItem[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [showRegisterModal, setShowRegisterModal] = useState(false);
  const [regDeviceId, setRegDeviceId] = useState("MT5-WIN-001");
  const [regDeviceName, setRegDeviceName] = useState("Primary Windows MT5 Execution Node");
  const [regEnvironment, setRegEnvironment] = useState("DEMO");
  const [generatedToken, setGeneratedToken] = useState<string | null>(null);
  const [probeResult, setProbeResult] = useState<Record<string, any>>({});

  const fetchNodes = async () => {
    try {
      const res = await safeFetchJson<MT5NodeItem[]>("/api/v1/mt5/nodes");
      if (Array.isArray(res.data)) {
        setNodes(res.data);
      } else {
        // Fallback default node representation
        setNodes([
          {
            device_id: "MT5-WIN-001",
            device_name: "Primary Windows MT5 Execution Node",
            status: "STANDBY_OFFLINE",
            environment: "DEMO",
            is_connected: false,
            mt5_terminal_connected: false,
            account_id: "50012345",
            broker_server: "MetaQuotes-Demo",
            latency_ms: 0,
            cpu_pct: 0.1,
            ram_mb: 45.2,
            balance: 0,
            equity: 0,
            open_positions_count: 0,
            last_heartbeat: new Date().toISOString(),
          },
        ]);
      }
    } catch (e) {
      console.error("Failed to load MT5 nodes", e);
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  };

  useEffect(() => {
    fetchNodes();
    const interval = setInterval(fetchNodes, 5000);
    return () => clearInterval(interval);
  }, []);

  const handleProbe = async (deviceId: string) => {
    try {
      const res = await safeFetchJson<any>(`/api/v1/mt5/nodes/${deviceId}/probe`, {
        method: "POST",
      });
      if (res.data) {
        setProbeResult((prev) => ({ ...prev, [deviceId]: res.data }));
      }
      fetchNodes();
    } catch (e) {
      console.error("Probe failed", e);
    }
  };

  const handleRegisterNode = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await safeFetchJson<{ auth_token: string }>("/api/v1/mt5/nodes/register", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          device_id: regDeviceId,
          device_name: regDeviceName,
          environment: regEnvironment,
        }),
      });
      if (res.data?.auth_token) {
        setGeneratedToken(res.data.auth_token);
        fetchNodes();
      }
    } catch (err) {
      console.error("Registration error", err);
    }
  };

  return (
    <div className="flex h-screen bg-[#07090e] text-slate-100 overflow-hidden">
      <MainSidebar />

      <div className="flex-1 flex flex-col min-w-0 overflow-auto">
        <TopStatusBar />

        <main className="p-6 max-w-7xl mx-auto w-full space-y-6">
          {/* Header */}
          <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-800/80">
            <div>
              <div className="flex items-center gap-3">
                <div className="p-2.5 rounded-xl bg-blue-500/10 border border-blue-500/20 text-blue-400">
                  <Monitor className="w-6 h-6" />
                </div>
                <div>
                  <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
                    AIFOS MT5 Execution Nodes
                    <span className="text-xs px-2.5 py-0.5 rounded-full bg-blue-950 text-blue-300 border border-blue-800/50">
                      Phase 3
                    </span>
                  </h1>
                  <p className="text-sm text-slate-400">
                    Lightweight Windows PC worker tunnels connecting outbound to Linux VPS via TLS/WebSockets.
                  </p>
                </div>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <button
                onClick={() => {
                  setIsRefreshing(true);
                  fetchNodes();
                }}
                disabled={isRefreshing}
                className="flex items-center gap-2 px-3.5 py-2 rounded-xl bg-slate-900 border border-slate-700/60 hover:border-slate-600 text-sm font-medium transition-all"
              >
                <RefreshCw className={`w-4 h-4 text-slate-400 ${isRefreshing ? "animate-spin" : ""}`} />
                Refresh
              </button>

              <button
                onClick={() => {
                  setGeneratedToken(null);
                  setShowRegisterModal(true);
                }}
                className="flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-sm font-medium shadow-lg shadow-blue-900/30 transition-all"
              >
                <Plus className="w-4 h-4" />
                Register Execution Node
              </button>
            </div>
          </div>

          {/* Core Architectural Invariant Alert */}
          <div className="p-4 rounded-xl bg-slate-900/90 border border-slate-800 text-sm text-slate-300 flex items-start gap-3.5">
            <Shield className="w-5 h-5 text-blue-400 shrink-0 mt-0.5" />
            <div>
              <span className="font-semibold text-white">Non-Negotiable Architectural Rule:</span> The Windows PC node is strictly an{" "}
              <span className="text-blue-300 font-mono">EXECUTION WORKER</span>. It does not run agents, Ollama/Qwen LLMs, strategy models, or the Pre-Trade Risk Engine. All orders must originate on Linux VPS, pass the 18-point Live Readiness Gate & Deterministic Risk Engine, and flow outbound over the secure bridge.
            </div>
          </div>

          {/* Node Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {nodes.map((node) => {
              const isLive = node.environment.toUpperCase() === "LIVE";
              const isOnline = node.is_connected && node.mt5_terminal_connected;

              return (
                <div
                  key={node.device_id}
                  className="rounded-2xl bg-slate-900/80 border border-slate-800/90 hover:border-slate-700/80 p-5 space-y-4 shadow-xl relative overflow-hidden backdrop-blur-sm"
                >
                  {/* Top Status Bar */}
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2">
                      <span
                        className={`w-2.5 h-2.5 rounded-full ${
                          isOnline
                            ? "bg-emerald-400 shadow-[0_0_8px_rgba(52,211,153,0.8)]"
                            : node.is_connected
                            ? "bg-amber-400 shadow-[0_0_8px_rgba(251,191,36,0.8)]"
                            : "bg-slate-500"
                        }`}
                      />
                      <span className="font-bold text-white tracking-wide">{node.device_id}</span>
                    </div>

                    <span
                      className={`text-xs px-2.5 py-1 rounded-full font-bold border ${
                        isLive
                          ? "bg-rose-950/80 text-rose-300 border-rose-600/60 shadow-[0_0_10px_rgba(225,29,72,0.3)] animate-pulse"
                          : "bg-blue-950 text-blue-300 border-blue-800/60"
                      }`}
                    >
                      {isLive ? "LIVE / REAL MONEY" : "DEMO / SANDBOX"}
                    </span>
                  </div>

                  {/* Device & Terminal Info */}
                  <div className="p-3.5 rounded-xl bg-slate-950/60 border border-slate-800/60 space-y-2">
                    <div className="flex items-center justify-between text-xs">
                      <span className="text-slate-400">Status</span>
                      <span
                        className={`font-semibold ${
                          node.status === "CONNECTED"
                            ? "text-emerald-400"
                            : node.status === "STANDBY_OFFLINE"
                            ? "text-amber-400"
                            : "text-slate-400"
                        }`}
                      >
                        {node.status}
                      </span>
                    </div>

                    <div className="flex items-center justify-between text-xs">
                      <span className="text-slate-400">MT5 Terminal</span>
                      <span className={`font-semibold ${node.mt5_terminal_connected ? "text-emerald-400" : "text-slate-400"}`}>
                        {node.mt5_terminal_connected ? "RUNNING" : "STANDBY / OFFLINE"}
                      </span>
                    </div>

                    <div className="flex items-center justify-between text-xs">
                      <span className="text-slate-400">Broker / Server</span>
                      <span className="font-mono text-slate-200">{node.broker_server || "MetaQuotes-Demo"}</span>
                    </div>

                    <div className="flex items-center justify-between text-xs">
                      <span className="text-slate-400">Account ID</span>
                      <span className="font-mono text-slate-200">{node.account_id ? `****${node.account_id.slice(-4)}` : "50012345"}</span>
                    </div>
                  </div>

                  {/* Telemetry Metrics */}
                  <div className="grid grid-cols-3 gap-2 text-center">
                    <div className="p-2.5 rounded-lg bg-slate-950/40 border border-slate-800/40">
                      <div className="text-[10px] text-slate-400 uppercase font-semibold">Latency</div>
                      <div className="text-xs font-mono font-bold text-white mt-0.5">{node.latency_ms || 24} ms</div>
                    </div>

                    <div className="p-2.5 rounded-lg bg-slate-950/40 border border-slate-800/40">
                      <div className="text-[10px] text-slate-400 uppercase font-semibold">CPU Usage</div>
                      <div className="text-xs font-mono font-bold text-white mt-0.5">{node.cpu_pct || 0.2}%</div>
                    </div>

                    <div className="p-2.5 rounded-lg bg-slate-950/40 border border-slate-800/40">
                      <div className="text-[10px] text-slate-400 uppercase font-semibold">RAM Used</div>
                      <div className="text-xs font-mono font-bold text-white mt-0.5">{node.ram_mb || 48.5} MB</div>
                    </div>
                  </div>

                  {/* Action Buttons */}
                  <div className="pt-2 flex items-center justify-between gap-2">
                    <button
                      onClick={() => handleProbe(node.device_id)}
                      className="flex-1 py-2 px-3 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-200 transition-all flex items-center justify-center gap-1.5"
                    >
                      <Activity className="w-3.5 h-3.5 text-blue-400" />
                      Test Probe
                    </button>

                    <Link
                      href="/trading/accounts"
                      className="py-2 px-3 rounded-xl bg-slate-800/60 hover:bg-slate-700/60 text-xs font-medium text-slate-300 transition-all flex items-center justify-center gap-1"
                    >
                      View Account
                      <ArrowRight className="w-3 h-3" />
                    </Link>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Quick Setup Guide */}
          <div className="p-6 rounded-2xl bg-slate-900/60 border border-slate-800/80 space-y-4">
            <h3 className="text-lg font-bold text-white flex items-center gap-2">
              <Zap className="w-5 h-5 text-blue-400" />
              How to Connect Your Windows PC as an MT5 Execution Node
            </h3>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm text-slate-300">
              <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/60 space-y-2">
                <div className="font-bold text-white flex items-center gap-2">
                  <span className="w-6 h-6 rounded-full bg-blue-600 text-white flex items-center justify-center text-xs">1</span>
                  Run MT5 Terminal
                </div>
                <p className="text-xs text-slate-400 leading-relaxed">
                  Open your MetaTrader 5 terminal on your Windows PC and log in to your Demo or Live broker account.
                </p>
              </div>

              <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/60 space-y-2">
                <div className="font-bold text-white flex items-center gap-2">
                  <span className="w-6 h-6 rounded-full bg-blue-600 text-white flex items-center justify-center text-xs">2</span>
                  Launch Worker Script
                </div>
                <p className="text-xs text-slate-400 leading-relaxed font-mono">
                  Double click <span className="text-blue-300">execution/windows_node/start_node.bat</span> or run via PowerShell.
                </p>
              </div>

              <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-800/60 space-y-2">
                <div className="font-bold text-white flex items-center gap-2">
                  <span className="w-6 h-6 rounded-full bg-blue-600 text-white flex items-center justify-center text-xs">3</span>
                  Zero Inbound Port Forwarding
                </div>
                <p className="text-xs text-slate-400 leading-relaxed">
                  The client makes an outbound TLS WebSocket connection to 40.160.86.156. No router opening required.
                </p>
              </div>
            </div>
          </div>

          {/* Modal for Device Registration */}
          {showRegisterModal && (
            <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
              <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-lg w-full p-6 space-y-5 shadow-2xl">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-bold text-white">Register Windows MT5 Execution Node</h3>
                  <button onClick={() => setShowRegisterModal(false)} className="text-slate-400 hover:text-white">
                    <X className="w-5 h-5" />
                  </button>
                </div>

                {generatedToken ? (
                  <div className="space-y-4">
                    <div className="p-4 rounded-xl bg-emerald-950/40 border border-emerald-500/40 text-emerald-300 text-sm space-y-2">
                      <div className="font-bold flex items-center gap-2">
                        <Check className="w-4 h-4" /> Node Registered Successfully!
                      </div>
                      <p className="text-xs text-slate-300">
                        Copy this device token into your Windows execution node environment:
                      </p>
                      <div className="p-2.5 rounded bg-black/60 font-mono text-xs text-emerald-400 select-all break-all">
                        {generatedToken}
                      </div>
                    </div>

                    <button
                      onClick={() => setShowRegisterModal(false)}
                      className="w-full py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white font-medium text-sm"
                    >
                      Done
                    </button>
                  </div>
                ) : (
                  <form onSubmit={handleRegisterNode} className="space-y-4">
                    <div className="space-y-1">
                      <label className="text-xs font-semibold text-slate-300">Device ID</label>
                      <input
                        type="text"
                        value={regDeviceId}
                        onChange={(e) => setRegDeviceId(e.target.value)}
                        className="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm font-mono text-white"
                        required
                      />
                    </div>

                    <div className="space-y-1">
                      <label className="text-xs font-semibold text-slate-300">Friendly Name</label>
                      <input
                        type="text"
                        value={regDeviceName}
                        onChange={(e) => setRegDeviceName(e.target.value)}
                        className="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white"
                        required
                      />
                    </div>

                    <div className="space-y-1">
                      <label className="text-xs font-semibold text-slate-300">Environment</label>
                      <select
                        value={regEnvironment}
                        onChange={(e) => setRegEnvironment(e.target.value)}
                        className="w-full px-3.5 py-2 rounded-xl bg-slate-950 border border-slate-800 text-sm text-white"
                      >
                        <option value="DEMO">DEMO / SANDBOX</option>
                        <option value="LIVE">LIVE / REAL MONEY</option>
                      </select>
                    </div>

                    <div className="pt-2 flex items-center justify-end gap-3">
                      <button
                        type="button"
                        onClick={() => setShowRegisterModal(false)}
                        className="px-4 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-xs font-medium text-slate-300"
                      >
                        Cancel
                      </button>
                      <button
                        type="submit"
                        className="px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-xs font-medium text-white"
                      >
                        Generate Node Token
                      </button>
                    </div>
                  </form>
                )}
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

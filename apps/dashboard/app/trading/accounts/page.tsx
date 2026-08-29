"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import {
  Shield,
  Radio,
  Plus,
  RefreshCw,
  Trash2,
  Power,
  CheckCircle2,
  AlertTriangle,
  Lock,
  ArrowRight,
  TrendingUp,
  DollarSign,
  Activity,
  Layers,
  Key,
  Server,
  Zap,
  Cpu,
  Users,
  Check,
  X,
  Sliders,
  AlertOctagon,
} from "lucide-react";
import { TopStatusBar } from "@/components/navigation/top-status-bar";
import { MainSidebar } from "@/components/navigation/main-sidebar";
import { useLanguage } from "@/lib/i18n";
import { apiUrl, safeFetchJson } from "@/lib/api";

interface ApiRestrictions {
  enable_spot?: boolean;
  enable_futures?: boolean;
  enable_withdrawals?: boolean;
  ip_restrict?: boolean;
  create_time?: number;
  security_warning?: string;
}

interface TradingAccountItem {
  id: string;
  account_name: string;
  provider: string;
  category: string;
  environment: string;
  account_type: string;
  currency: string;
  server?: string | null;
  execution_node_id?: string | null;
  terminal_session_id?: string | null;
  trading_permissions?: string[];
  live_status?: string;
  masked_identifier: string;
  masked_credentials: Record<string, string>;
  is_enabled: boolean;
  connection_status: string;
  status: "NOT_CONFIGURED" | "CREDENTIALS_STORED" | "AUTHENTICATION_FAILED" | "CONNECTED" | "LIVE_READY" | "LIVE_ACTIVE" | "STANDBY_OFFLINE" | "DISABLED" | "ERROR";
  api_restrictions?: ApiRestrictions;
  security_warning?: string | null;
  assigned_agents: string[];
  live_activated_at?: string | null;
  balance_usd: number;
  equity_usd: number;
  latency_ms?: number | null;
  last_tested_at?: string | null;
}

const SUPPORTED_BROKERS = [
  { id: "binance", name: "Binance Spot & USD-M Futures", asset_class: "CRYPTO", defaultEnv: "LIVE", defaultPort: 443 },
  { id: "mt5", name: "MetaTrader 5 (MT5 Terminal)", asset_class: "FOREX / COMMODITIES", defaultEnv: "LIVE", defaultPort: 5555 },
  { id: "oanda", name: "OANDA Forex ECN", asset_class: "FOREX", defaultEnv: "DEMO", defaultPort: 443 },
  { id: "alpaca", name: "Alpaca Securities", asset_class: "EQUITIES / ETFS", defaultEnv: "SANDBOX", defaultPort: 443 },
  { id: "ibkr", name: "Interactive Brokers (IBKR TWS)", asset_class: "MULTI-ASSET / DERIVATIVES", defaultEnv: "PAPER", defaultPort: 7497 },
];

export default function TradingAccountsPage() {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [accounts, setAccounts] = useState<TradingAccountItem[]>([]);
  const [isLoading, setIsLoading] = useState<boolean>(true);
  const [testingId, setTestingId] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<{ type: "success" | "error" | "warning"; message: string } | null>(null);

  // New Account Modal State
  const [showAddModal, setShowAddModal] = useState<boolean>(false);
  const [newAccName, setNewAccName] = useState<string>("");
  const [newAccProvider, setNewAccProvider] = useState<string>("binance");
  const [newAccEnv, setNewAccEnv] = useState<string>("LIVE");
  const [newAccServer, setNewAccServer] = useState<string>("");
  const [newAccExecutionNode, setNewAccExecutionNode] = useState<string>("MT5-WIN-001");
  const [newAccTerminalSession, setNewAccTerminalSession] = useState<string>("MT5_SESSION_01");
  const [binanceKey, setBinanceKey] = useState<string>("");
  const [binanceSecret, setBinanceSecret] = useState<string>("");
  const [mt5Login, setMt5Login] = useState<string>("");
  const [mt5Password, setMt5Password] = useState<string>("");
  const [mt5Server, setMt5Server] = useState<string>("");
  const [mt5Host, setMt5Host] = useState<string>("127.0.0.1");
  const [mt5Port, setMt5Port] = useState<string>("5555");
  const [genericApiKey, setGenericApiKey] = useState<string>("");
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);

  // Agent Assignment Drawer State
  const [selectedAccForAgents, setSelectedAccForAgents] = useState<TradingAccountItem | null>(null);
  const [assignedAgentCodes, setAssignedAgentCodes] = useState<string[]>([]);
  const [isSavingAgents, setIsSavingAgents] = useState<boolean>(false);

  // Live Activation Safety Modal State
  const [selectedAccForActivation, setSelectedAccForActivation] = useState<TradingAccountItem | null>(null);
  const [confirmPhrase, setConfirmPhrase] = useState<string>("");
  const [mfaToken, setMfaToken] = useState<string>("");
  const [isActivating, setIsActivating] = useState<boolean>(false);

  const fetchAccounts = async () => {
    setIsLoading(true);
    try {
      const res = await safeFetchJson<TradingAccountItem[]>("/api/v1/accounts");
      if (res.data) {
        setAccounts(res.data);
      }
    } catch {
      // Fallback
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchAccounts();
  }, []);

  const handleTestConnection = async (accId: string) => {
    setTestingId(accId);
    setFeedback(null);
    try {
      const res = await safeFetchJson<any>(`/api/v1/accounts/${accId}/test`, { method: "POST" });
      if (res.data) {
        const d = res.data;
        if (d.success) {
          if (d.security_warning) {
            setFeedback({
              type: "warning",
              message: `⚠️ Connection Succeeded (${d.latency_ms}ms), but: ${d.security_warning}`,
            });
          } else {
            setFeedback({
              type: "success",
              message: `✓ ${d.provider} (${d.environment}) Authenticated Successfully. Latency: ${d.latency_ms}ms.`,
            });
          }
        } else {
          setFeedback({
            type: "error",
            message: `✗ Diagnostic Failed: ${d.message}`,
          });
        }
        fetchAccounts();
      }
    } catch (e: any) {
      setFeedback({ type: "error", message: `Test network error: ${e.message}` });
    } finally {
      setTestingId(null);
      setTimeout(() => setFeedback(null), 7000);
    }
  };

  const handleCreateAccount = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);

    let creds: Record<string, any> = {};
    if (newAccProvider === "binance") {
      creds = { api_key: binanceKey, api_secret: binanceSecret };
    } else if (newAccProvider === "mt5") {
      creds = { login: mt5Login, password: mt5Password, server: mt5Server, host: mt5Host, port: parseInt(mt5Port, 10) || 5555 };
    } else {
      creds = { api_key: genericApiKey };
    }

    try {
      const isMt5 = newAccProvider === "mt5";
      const res = await safeFetchJson<any>("/api/v1/accounts", {
        method: "POST",
        body: JSON.stringify({
          account_name: newAccName || `${newAccProvider.toUpperCase()} ${newAccEnv}`,
          provider: newAccProvider,
          environment: newAccEnv,
          account_type: newAccEnv === "LIVE" ? "live" : "paper",
          server: isMt5 ? (mt5Server || newAccServer) : (newAccServer || undefined),
          execution_node_id: isMt5 ? newAccExecutionNode : undefined,
          terminal_session_id: isMt5 ? newAccTerminalSession : undefined,
          credentials: creds,
          is_enabled: true,
        }),
      });

      if (res.data) {
        setShowAddModal(false);
        setNewAccName("");
        setBinanceKey("");
        setBinanceSecret("");
        setMt5Login("");
        setMt5Password("");
        setMt5Server("");
        setNewAccServer("");
        setGenericApiKey("");
        setFeedback({ type: "success", message: `Account created and stored in AES-256 Vault.` });
        fetchAccounts();
      } else {
        setFeedback({ type: "error", message: "Failed to create account. Check inputs." });
      }
    } catch (err: any) {
      setFeedback({ type: "error", message: `Error: ${err.message}` });
    } finally {
      setIsSubmitting(false);
      setTimeout(() => setFeedback(null), 5000);
    }
  };

  const handleSaveAgents = async () => {
    if (!selectedAccForAgents) return;
    setIsSavingAgents(true);
    try {
      const res = await safeFetchJson<any>(`/api/v1/accounts/${selectedAccForAgents.id}/assign-agents`, {
        method: "POST",
        body: JSON.stringify({ agent_codes: assignedAgentCodes }),
      });
      if (res.data) {
        setFeedback({ type: "success", message: `Assigned ${assignedAgentCodes.length} agents to ${selectedAccForAgents.account_name}.` });
        setSelectedAccForAgents(null);
        fetchAccounts();
      }
    } catch (err: any) {
      setFeedback({ type: "error", message: `Failed to assign agents: ${err.message}` });
    } finally {
      setIsSavingAgents(false);
      setTimeout(() => setFeedback(null), 5000);
    }
  };

  const handleActivateLive = async () => {
    if (!selectedAccForActivation) return;
    setIsActivating(true);
    try {
      const res = await safeFetchJson<any>(`/api/v1/accounts/${selectedAccForActivation.id}/activate-live`, {
        method: "POST",
        body: JSON.stringify({
          confirmation_phrase: confirmPhrase,
          mfa_token: mfaToken,
        }),
      });
      if (res.data && res.data.success) {
        setFeedback({ type: "success", message: `✓ Account ${selectedAccForActivation.account_name} is now LIVE ACTIVE.` });
        setSelectedAccForActivation(null);
        setConfirmPhrase("");
        setMfaToken("");
        fetchAccounts();
      } else {
        setFeedback({ type: "error", message: `Activation blocked: ${res.data?.message || "Verification failed"}` });
      }
    } catch (err: any) {
      setFeedback({ type: "error", message: `Activation error: ${err.message}` });
    } finally {
      setIsActivating(false);
      setTimeout(() => setFeedback(null), 7000);
    }
  };

  const getStatusBadge = (status: string, env: string) => {
    switch (status) {
      case "LIVE_ACTIVE":
        return <span className="px-2.5 py-0.5 rounded-full bg-red-500/20 text-red-300 font-bold border border-red-500/40 animate-pulse flex items-center gap-1"><span className="w-1.5 h-1.5 rounded-full bg-red-400" />LIVE ACTIVE</span>;
      case "LIVE_READY":
        return <span className="px-2.5 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 font-bold border border-emerald-500/40 flex items-center gap-1"><CheckCircle2 className="w-3 h-3 text-emerald-400" />LIVE READY</span>;
      case "CONNECTED":
        return <span className="px-2.5 py-0.5 rounded-full bg-cyan-500/20 text-cyan-300 font-bold border border-cyan-500/40 flex items-center gap-1"><CheckCircle2 className="w-3 h-3 text-cyan-400" />CONNECTED ({env})</span>;
      case "STANDBY_OFFLINE":
        return <span className="px-2.5 py-0.5 rounded-full bg-amber-500/20 text-amber-300 font-bold border border-amber-500/40 flex items-center gap-1"><AlertTriangle className="w-3 h-3 text-amber-400" />STANDBY OFFLINE</span>;
      case "AUTHENTICATION_FAILED":
        return <span className="px-2.5 py-0.5 rounded-full bg-rose-500/20 text-rose-300 font-bold border border-rose-500/40 flex items-center gap-1"><X className="w-3 h-3 text-rose-400" />AUTH FAILED</span>;
      case "CREDENTIALS_STORED":
        return <span className="px-2.5 py-0.5 rounded-full bg-blue-500/20 text-blue-300 font-bold border border-blue-500/40 flex items-center gap-1"><Lock className="w-3 h-3 text-blue-400" />VAULT STORED</span>;
      default:
        return <span className="px-2.5 py-0.5 rounded-full bg-slate-800 text-slate-400 font-bold border border-slate-700">NOT CONFIGURED</span>;
    }
  };

  return (
    <div className="min-h-screen bg-[#060911] text-slate-100 font-sans selection:bg-cyan-600 selection:text-white">
      <TopStatusBar />

      <div className="flex">
        <MainSidebar />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-h-[calc(100vh-45px)]">
          {/* Header */}
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
            <div>
              <div className="flex items-center gap-2 mb-1">
                <span className="px-2 py-0.5 rounded bg-cyan-500/20 border border-cyan-500/40 text-cyan-300 font-mono text-[10px] font-bold">
                  AES-256-GCM VAULT
                </span>
                <span className="px-2 py-0.5 rounded bg-emerald-500/20 border border-emerald-500/40 text-emerald-300 font-mono text-[10px] font-bold">
                  LIVE ORDERS: 0
                </span>
                <span className="px-2 py-0.5 rounded bg-slate-800 border border-slate-700 text-slate-300 font-mono text-[10px] font-bold">
                  DEMO ORDERS: 0
                </span>
              </div>
              <h1 className="text-xl font-black text-white font-mono flex items-center gap-2">
                <Radio className="w-5 h-5 text-cyan-400" />
                <span>{isRtl ? "مركز إدارة حسابات التداول والوسطاء الحقيقيين" : "Trading Accounts & Broker Control Center"}</span>
              </h1>
              <p className="text-xs text-slate-400 font-mono mt-0.5">
                {isRtl
                  ? "إدارة حسابات Binance و MetaTrader 5 الحقيقية، والتحقق من أذونات SAPI، وتعيين الوكلاء الـ 166"
                  : "Onboard and verify real Binance and MT5 accounts, inspect SAPI restrictions, and route 166 specialist agents"}
              </p>
            </div>

            <div className="flex items-center gap-2">
              <button
                onClick={fetchAccounts}
                className="px-3.5 py-2 rounded-xl bg-slate-900 border border-slate-800 text-slate-300 hover:text-white text-xs font-mono font-bold flex items-center gap-1.5 transition"
              >
                <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? "animate-spin" : ""}`} />
                <span>{isRtl ? "تحديث" : "Refresh"}</span>
              </button>
              <button
                onClick={() => setShowAddModal(true)}
                className="px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-600 to-teal-600 hover:brightness-110 text-slate-950 font-mono font-bold text-xs shadow-lg shadow-cyan-600/20 flex items-center gap-1.5 transition"
              >
                <Plus className="w-4 h-4" />
                <span>{isRtl ? "إضافة حساب تداول جديد" : "Add Trading Account"}</span>
              </button>
            </div>
          </div>

          {/* Feedback Toast */}
          {feedback && (
            <div
              className={`p-3.5 rounded-2xl text-xs font-mono border flex items-center gap-2.5 transition-all shadow-xl ${
                feedback.type === "success"
                  ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-300"
                  : feedback.type === "warning"
                  ? "bg-amber-500/10 border-amber-500/30 text-amber-300"
                  : "bg-rose-500/10 border-rose-500/30 text-rose-300"
              }`}
            >
              {feedback.type === "success" ? <CheckCircle2 className="w-4 h-4 shrink-0" /> : <AlertTriangle className="w-4 h-4 shrink-0" />}
              <span>{feedback.message}</span>
            </div>
          )}

          {/* Accounts Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {accounts.map((acc) => {
              const isLive = acc.environment.toUpperCase() === "LIVE";
              const isBinance = acc.provider.toLowerCase().includes("binance");
              const isMt5 = acc.provider.toLowerCase().includes("mt5");

              return (
                <div
                  key={acc.id}
                  className={`p-5 bg-slate-900/80 border rounded-3xl space-y-4 transition-all duration-200 shadow-xl font-mono text-xs backdrop-blur-md relative ${
                    isLive ? "border-amber-500/30 hover:border-amber-500/60" : "border-slate-800 hover:border-cyan-500/40"
                  }`}
                >
                  {/* Account Card Header */}
                  <div className="flex items-start justify-between">
                    <div>
                      <div className="flex flex-wrap items-center gap-1.5">
                        <span className="px-2 py-0.5 rounded bg-slate-950 border border-slate-800 text-[10px] font-bold text-cyan-300">
                          {acc.provider.toUpperCase()}
                        </span>
                        <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${isLive ? "bg-red-500/20 border border-red-500/50 text-red-300 animate-pulse" : "bg-blue-500/20 border border-blue-500/40 text-blue-300"}`}>
                          {isLive ? "[ LIVE / REAL MONEY ]" : "[ DEMO / SANDBOX ]"}
                        </span>
                        {acc.execution_node_id && (
                          <span className="px-2 py-0.5 rounded bg-indigo-950/60 border border-indigo-700/50 text-[10px] font-bold text-indigo-300 flex items-center gap-1">
                            <Cpu className="w-2.5 h-2.5" />
                            {acc.execution_node_id}
                          </span>
                        )}
                        {acc.terminal_session_id && (
                          <span className="px-2 py-0.5 rounded bg-purple-950/60 border border-purple-700/50 text-[10px] font-bold text-purple-300">
                            {acc.terminal_session_id}
                          </span>
                        )}
                      </div>
                      <h2 className="text-sm font-bold text-white mt-1.5">{acc.account_name}</h2>
                      <div className="text-[10px] text-slate-400 flex flex-wrap items-center gap-2 mt-0.5">
                        <span className="flex items-center gap-1"><Lock className="w-3 h-3 text-slate-500" />Key: {acc.masked_identifier}</span>
                        {acc.server && <span className="flex items-center gap-1"><Server className="w-3 h-3 text-slate-500" />Server: {acc.server}</span>}
                      </div>
                    </div>
                    <div>{getStatusBadge(acc.status, acc.environment)}</div>
                  </div>

                  {/* Security Warning If Any */}
                  {acc.security_warning && (
                    <div className="p-2.5 bg-amber-500/10 border border-amber-500/40 rounded-xl text-[10px] text-amber-300 flex items-start gap-1.5">
                      <AlertTriangle className="w-4 h-4 shrink-0 text-amber-400 mt-0.5" />
                      <span>{acc.security_warning}</span>
                    </div>
                  )}

                  {/* SAPI API Restrictions Badge Panel (for Binance) */}
                  {isBinance && acc.api_restrictions && (
                    <div className="p-3 bg-slate-950 border border-slate-800 rounded-2xl space-y-1.5">
                      <div className="text-[10px] text-slate-400 font-bold uppercase tracking-wider flex items-center justify-between">
                        <span>SAPI Restrictions</span>
                        <span className="text-[9px] text-slate-500">/sapi/v1/account/apiRestrictions</span>
                      </div>
                      <div className="grid grid-cols-2 gap-1.5 text-[10px] pt-1">
                        <div className="flex items-center justify-between px-2 py-1 rounded bg-slate-900 border border-slate-800">
                          <span className="text-slate-400">Spot:</span>
                          <span className={acc.api_restrictions.enable_spot ? "text-emerald-400 font-bold" : "text-slate-500"}>
                            {acc.api_restrictions.enable_spot ? "ENABLED" : "DISABLED"}
                          </span>
                        </div>
                        <div className="flex items-center justify-between px-2 py-1 rounded bg-slate-900 border border-slate-800">
                          <span className="text-slate-400">Futures:</span>
                          <span className={acc.api_restrictions.enable_futures ? "text-emerald-400 font-bold" : "text-slate-500"}>
                            {acc.api_restrictions.enable_futures ? "ENABLED" : "DISABLED"}
                          </span>
                        </div>
                        <div className="flex items-center justify-between px-2 py-1 rounded bg-slate-900 border border-slate-800">
                          <span className="text-slate-400">Withdrawals:</span>
                          <span className={acc.api_restrictions.enable_withdrawals ? "text-rose-400 font-bold" : "text-emerald-400 font-bold"}>
                            {acc.api_restrictions.enable_withdrawals ? "ENABLED (WARN)" : "DISABLED (SAFE)"}
                          </span>
                        </div>
                        <div className="flex items-center justify-between px-2 py-1 rounded bg-slate-900 border border-slate-800">
                          <span className="text-slate-400">IP Whitelist:</span>
                          <span className={acc.api_restrictions.ip_restrict ? "text-emerald-400 font-bold" : "text-amber-400"}>
                            {acc.api_restrictions.ip_restrict ? "RESTRICTED" : "UNRESTRICTED"}
                          </span>
                        </div>
                      </div>
                    </div>
                  )}

                  {/* MT5 Bridge Diagnostics Panel */}
                  {isMt5 && (
                    <div className="p-3 bg-slate-950 border border-slate-800 rounded-2xl space-y-1 text-[10px]">
                      <div className="text-slate-400 font-bold flex items-center justify-between">
                        <span>MT5 Bridge Socket</span>
                        <span className="text-slate-500">127.0.0.1:5555</span>
                      </div>
                      <p className="text-slate-400">
                        {acc.status === "STANDBY_OFFLINE"
                          ? "Linux VPS requires Windows MT5 Terminal Bridge process. Execution failing closed safely."
                          : "Bridge handshake operational."}
                      </p>
                    </div>
                  )}

                  {/* Financial Telemetry (Truthful live balances) */}
                  <div className="p-3.5 bg-slate-950 border border-slate-800 rounded-2xl space-y-1.5">
                    <div className="flex justify-between items-center text-[11px]">
                      <span className="text-slate-400">Balance:</span>
                      <span className="font-bold text-white">${acc.balance_usd?.toLocaleString(undefined, { minimumFractionDigits: 2 })}</span>
                    </div>
                    <div className="flex justify-between items-center text-[11px]">
                      <span className="text-slate-400">Equity:</span>
                      <span className="font-bold text-emerald-400">${acc.equity_usd?.toLocaleString(undefined, { minimumFractionDigits: 2 })}</span>
                    </div>
                    <div className="flex justify-between items-center text-[10px] text-slate-500 pt-1 border-t border-slate-800">
                      <span>Latency: {acc.latency_ms ? `${acc.latency_ms}ms` : "Unchecked"}</span>
                      <span>Tested: {acc.last_tested_at ? new Date(acc.last_tested_at).toLocaleTimeString() : "Never"}</span>
                    </div>
                  </div>

                  {/* Assigned Agents */}
                  <div className="flex items-center justify-between text-[11px] px-1 text-slate-400">
                    <span className="flex items-center gap-1"><Users className="w-3.5 h-3.5 text-cyan-400" />Assigned Agents:</span>
                    <button
                      onClick={() => {
                        setSelectedAccForAgents(acc);
                        setAssignedAgentCodes(acc.assigned_agents || []);
                      }}
                      className="text-cyan-300 hover:text-cyan-200 underline font-bold"
                    >
                      {acc.assigned_agents?.length || 0} Agents (Configure)
                    </button>
                  </div>

                  {/* Action Buttons */}
                  <div className="pt-2 flex items-center gap-2 border-t border-slate-800/80">
                    <button
                      onClick={() => handleTestConnection(acc.id)}
                      disabled={testingId === acc.id}
                      className="flex-1 py-2 px-3 bg-slate-950 hover:bg-slate-800 text-cyan-300 border border-slate-800 rounded-xl text-[11px] font-bold transition flex items-center justify-center gap-1.5"
                    >
                      <Activity className={`w-3.5 h-3.5 ${testingId === acc.id ? "animate-spin" : ""}`} />
                      <span>{testingId === acc.id ? "Testing..." : "Test Diagnostic"}</span>
                    </button>

                    {isLive && acc.status !== "LIVE_ACTIVE" && (
                      <button
                        onClick={() => setSelectedAccForActivation(acc)}
                        className="py-2 px-3 bg-gradient-to-r from-red-600 to-rose-600 hover:brightness-110 text-white rounded-xl text-[11px] font-bold transition flex items-center gap-1 shadow-lg shadow-red-600/20"
                      >
                        <Power className="w-3.5 h-3.5" />
                        <span>Activate Live</span>
                      </button>
                    )}
                  </div>
                </div>
              );
            })}
          </div>

          {/* Add Account Modal */}
          {showAddModal && (
            <div className="fixed inset-0 bg-black/80 backdrop-blur-md flex items-center justify-center p-4 z-50">
              <div className="w-full max-w-lg bg-slate-900 border border-slate-800 rounded-3xl p-6 shadow-2xl space-y-4 font-mono text-xs max-h-[90vh] overflow-y-auto">
                <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                  <h3 className="text-sm font-bold text-white flex items-center gap-2">
                    <Plus className="w-4 h-4 text-cyan-400" />
                    <span>Onboard Broker Trading Account</span>
                  </h3>
                  <button onClick={() => setShowAddModal(false)} className="text-slate-500 hover:text-slate-300">
                    ✕
                  </button>
                </div>

                <form onSubmit={handleCreateAccount} className="space-y-3">
                  <div>
                    <label className="block text-slate-400 mb-1">Account Label</label>
                    <input
                      type="text"
                      value={newAccName}
                      onChange={(e) => setNewAccName(e.target.value)}
                      placeholder="e.g. Primary Binance Live Key"
                      className="w-full px-3 py-2 bg-slate-950 border border-slate-800 rounded-xl text-white focus:outline-none focus:border-cyan-500 font-mono text-xs"
                    />
                  </div>

                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="block text-slate-400 mb-1">Broker Platform</label>
                      <select
                        value={newAccProvider}
                        onChange={(e) => setNewAccProvider(e.target.value)}
                        className="w-full px-3 py-2 bg-slate-950 border border-slate-800 rounded-xl text-slate-200 focus:outline-none focus:border-cyan-500 font-mono text-xs"
                      >
                        {SUPPORTED_BROKERS.map((b) => (
                          <option key={b.id} value={b.id}>
                            {b.name}
                          </option>
                        ))}
                      </select>
                    </div>

                    <div>
                      <label className="block text-slate-400 mb-1">Environment Classification</label>
                      <select
                        value={newAccEnv}
                        onChange={(e) => setNewAccEnv(e.target.value)}
                        className="w-full px-3 py-2 bg-slate-950 border border-slate-800 rounded-xl text-slate-200 focus:outline-none focus:border-cyan-500 font-mono text-xs"
                      >
                        <option value="LIVE">LIVE / REAL MONEY</option>
                        <option value="DEMO">DEMO / SANDBOX ONLY</option>
                        <option value="TESTNET">TESTNET</option>
                        <option value="PAPER">PAPER TRADING</option>
                      </select>
                    </div>
                  </div>

                  {/* Provider-Specific Fields */}
                  {newAccProvider === "binance" ? (
                    <div className="space-y-3 p-3 bg-slate-950 border border-slate-800 rounded-2xl">
                      <div>
                        <label className="block text-slate-400 mb-1">Binance API Key</label>
                        <input
                          type="text"
                          value={binanceKey}
                          onChange={(e) => setBinanceKey(e.target.value)}
                          required
                          placeholder="vmPU... (64-char API key)"
                          className="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-white focus:outline-none focus:border-cyan-500 font-mono text-xs"
                        />
                      </div>
                      <div>
                        <label className="block text-slate-400 mb-1">Binance API Secret (HMAC-SHA256)</label>
                        <input
                          type="password"
                          value={binanceSecret}
                          onChange={(e) => setBinanceSecret(e.target.value)}
                          required
                          placeholder="••••••••••••••••"
                          className="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-white focus:outline-none focus:border-cyan-500 font-mono text-xs"
                        />
                      </div>
                      <div className="p-2.5 bg-cyan-950/40 border border-cyan-800/40 rounded-xl text-[10px] text-cyan-300">
                        🔒 Stored with AES-256-GCM authenticated encryption. SAPI /sapi/v1/account/apiRestrictions will be audited upon connection testing.
                      </div>
                    </div>
                  ) : newAccProvider === "mt5" ? (
                    <div className="space-y-3 p-3 bg-slate-950 border border-slate-800 rounded-2xl">
                      <div className="grid grid-cols-2 gap-2">
                        <div>
                          <label className="block text-slate-400 mb-1">MT5 Login ID</label>
                          <input
                            type="text"
                            value={mt5Login}
                            onChange={(e) => setMt5Login(e.target.value)}
                            required
                            placeholder="e.g. 50123984"
                            className="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-white font-mono text-xs"
                          />
                        </div>
                        <div>
                          <label className="block text-slate-400 mb-1">MT5 Password</label>
                          <input
                            type="password"
                            value={mt5Password}
                            onChange={(e) => setMt5Password(e.target.value)}
                            required
                            placeholder="••••••••"
                            className="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-white font-mono text-xs"
                          />
                        </div>
                      </div>
                      <div>
                        <label className="block text-slate-400 mb-1">Broker Server Name</label>
                        <input
                          type="text"
                          value={mt5Server}
                          onChange={(e) => setMt5Server(e.target.value)}
                          required
                          placeholder="e.g. MetaQuotes-Demo or ICMarkets-Live"
                          className="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-white font-mono text-xs"
                        />
                      </div>
                      <div className="grid grid-cols-2 gap-2">
                        <div>
                          <label className="block text-slate-400 mb-1">Execution Node</label>
                          <select
                            value={newAccExecutionNode}
                            onChange={(e) => setNewAccExecutionNode(e.target.value)}
                            className="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-cyan-300 font-mono text-xs"
                          >
                            <option value="MT5-WIN-001">MT5-WIN-001 (Windows PC)</option>
                            <option value="MT5-WIN-002">MT5-WIN-002 (Secondary Node)</option>
                          </select>
                        </div>
                        <div>
                          <label className="block text-slate-400 mb-1">Terminal Session</label>
                          <select
                            value={newAccTerminalSession}
                            onChange={(e) => setNewAccTerminalSession(e.target.value)}
                            className="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-purple-300 font-mono text-xs"
                          >
                            <option value="MT5_SESSION_01">MT5 Session 01</option>
                            <option value="MT5_SESSION_02">MT5 Session 02</option>
                            <option value="MT5_SESSION_03">MT5 Session 03</option>
                          </select>
                        </div>
                      </div>
                    </div>
                  ) : (
                    <div className="p-3 bg-slate-950 border border-slate-800 rounded-2xl">
                      <label className="block text-slate-400 mb-1">API Token / Secret Key</label>
                      <input
                        type="password"
                        value={genericApiKey}
                        onChange={(e) => setGenericApiKey(e.target.value)}
                        required
                        placeholder="••••••••••••••••"
                        className="w-full px-3 py-2 bg-slate-900 border border-slate-800 rounded-xl text-white font-mono text-xs"
                      />
                    </div>
                  )}

                  <div className="p-3 bg-amber-500/10 border border-amber-500/30 rounded-xl text-[10px] text-amber-300">
                    Safety Invariant: Onboarding credentials does NOT enable live execution. Live trading requires passing the 18-Point Live Readiness Gate.
                  </div>

                  <div className="pt-2 flex justify-end gap-2">
                    <button
                      type="button"
                      onClick={() => setShowAddModal(false)}
                      className="px-4 py-2 bg-slate-800 rounded-xl text-slate-300 hover:text-white transition"
                    >
                      Cancel
                    </button>
                    <button
                      type="submit"
                      disabled={isSubmitting}
                      className="px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-bold rounded-xl transition disabled:opacity-50"
                    >
                      {isSubmitting ? "Encrypting & Saving..." : "Save to Vault"}
                    </button>
                  </div>
                </form>
              </div>
            </div>
          )}

          {/* Agent Assignment Drawer Modal */}
          {selectedAccForAgents && (
            <div className="fixed inset-0 bg-black/80 backdrop-blur-md flex items-center justify-center p-4 z-50">
              <div className="w-full max-w-xl bg-slate-900 border border-slate-800 rounded-3xl p-6 shadow-2xl space-y-4 font-mono text-xs max-h-[85vh] flex flex-col">
                <div className="flex items-center justify-between border-b border-slate-800 pb-3">
                  <h3 className="text-sm font-bold text-white flex items-center gap-2">
                    <Users className="w-4 h-4 text-cyan-400" />
                    <span>Assign 166 Agents to {selectedAccForAgents.account_name}</span>
                  </h3>
                  <button onClick={() => setSelectedAccForAgents(null)} className="text-slate-500 hover:text-slate-300">
                    ✕
                  </button>
                </div>

                <div className="flex items-center justify-between gap-2 py-1">
                  <span className="text-slate-400">{assignedAgentCodes.length} of 166 Agents Assigned</span>
                  <div className="flex gap-2">
                    <button
                      onClick={() => setAssignedAgentCodes(Array.from({ length: 166 }, (_, i) => `FX-MAC-${String(i + 1).padStart(3, "0")}`))}
                      className="px-2 py-1 rounded bg-slate-800 text-cyan-300 text-[10px]"
                    >
                      Select All 166
                    </button>
                    <button
                      onClick={() => setAssignedAgentCodes([])}
                      className="px-2 py-1 rounded bg-slate-800 text-slate-400 text-[10px]"
                    >
                      Clear All
                    </button>
                  </div>
                </div>

                <div className="flex-1 overflow-y-auto border border-slate-800 rounded-2xl p-3 bg-slate-950 grid grid-cols-3 gap-2">
                  {Array.from({ length: 166 }, (_, i) => {
                    const code = i < 28 ? `FX-MAC-${String(i + 1).padStart(3, "0")}` : i < 56 ? `CRY-MOM-${String(i + 1).padStart(3, "0")}` : `PRT-DEV-${String(i + 1).padStart(3, "0")}`;
                    const isSelected = assignedAgentCodes.includes(code);
                    return (
                      <button
                        key={code}
                        type="button"
                        onClick={() => {
                          if (isSelected) {
                            setAssignedAgentCodes(assignedAgentCodes.filter((c) => c !== code));
                          } else {
                            setAssignedAgentCodes([...assignedAgentCodes, code]);
                          }
                        }}
                        className={`p-2 rounded-xl text-left border transition text-[10px] font-mono flex items-center justify-between ${
                          isSelected ? "bg-cyan-950/60 border-cyan-500/60 text-cyan-300" : "bg-slate-900 border-slate-800 text-slate-400 hover:border-slate-700"
                        }`}
                      >
                        <span>{code}</span>
                        {isSelected && <Check className="w-3 h-3 text-cyan-400" />}
                      </button>
                    );
                  })}
                </div>

                <div className="pt-2 flex justify-end gap-2 border-t border-slate-800">
                  <button
                    type="button"
                    onClick={() => setSelectedAccForAgents(null)}
                    className="px-4 py-2 bg-slate-800 rounded-xl text-slate-300 hover:text-white transition"
                  >
                    Cancel
                  </button>
                  <button
                    type="button"
                    onClick={handleSaveAgents}
                    disabled={isSavingAgents}
                    className="px-4 py-2 bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-bold rounded-xl transition disabled:opacity-50"
                  >
                    {isSavingAgents ? "Saving..." : `Save ${assignedAgentCodes.length} Assignments`}
                  </button>
                </div>
              </div>
            </div>
          )}

          {/* Live Activation Modal */}
          {selectedAccForActivation && (
            <div className="fixed inset-0 bg-black/85 backdrop-blur-md flex items-center justify-center p-4 z-50">
              <div className="w-full max-w-lg bg-slate-900 border border-red-500/40 rounded-3xl p-6 shadow-2xl space-y-4 font-mono text-xs">
                <div className="flex items-center justify-between border-b border-red-500/30 pb-3">
                  <h3 className="text-sm font-bold text-white flex items-center gap-2">
                    <AlertOctagon className="w-5 h-5 text-red-500" />
                    <span>Real-Money Live Execution Activation Guard</span>
                  </h3>
                  <button onClick={() => setSelectedAccForActivation(null)} className="text-slate-500 hover:text-slate-300">
                    ✕
                  </button>
                </div>

                <div className="p-3.5 bg-red-950/30 border border-red-500/40 rounded-2xl space-y-2 text-red-200">
                  <div className="font-bold flex items-center gap-1.5">
                    <AlertTriangle className="w-4 h-4 text-red-400" />
                    <span>WARNING: Real-Money Activation</span>
                  </div>
                  <p className="text-[11px] leading-relaxed">
                    You are about to activate account <strong className="text-white">{selectedAccForActivation.account_name}</strong> for LIVE REAL-MONEY order routing.
                    All orders will be routed to the live exchange under strict Pre-Trade Risk Engine and Sub-50ms Master Kill Switch enforcement.
                  </p>
                </div>

                <div className="space-y-3">
                  <div>
                    <label className="block text-slate-300 mb-1">
                      Type exact confirmation phrase to proceed:
                      <span className="block text-cyan-400 font-bold mt-0.5">I understand this account can execute real-money orders.</span>
                    </label>
                    <input
                      type="text"
                      value={confirmPhrase}
                      onChange={(e) => setConfirmPhrase(e.target.value)}
                      placeholder="I understand this account can execute real-money orders."
                      className="w-full px-3 py-2 bg-slate-950 border border-slate-800 rounded-xl text-white font-mono text-xs focus:border-red-500"
                    />
                  </div>

                  <div>
                    <label className="block text-slate-300 mb-1">Operator MFA / 2FA Token (Optional in Stage 2)</label>
                    <input
                      type="text"
                      value={mfaToken}
                      onChange={(e) => setMfaToken(e.target.value)}
                      placeholder="6-digit TOTP code"
                      className="w-full px-3 py-2 bg-slate-950 border border-slate-800 rounded-xl text-white font-mono text-xs"
                    />
                  </div>
                </div>

                <div className="pt-2 flex justify-end gap-2 border-t border-slate-800">
                  <button
                    type="button"
                    onClick={() => setSelectedAccForActivation(null)}
                    className="px-4 py-2 bg-slate-800 rounded-xl text-slate-300 hover:text-white transition"
                  >
                    Cancel
                  </button>
                  <button
                    type="button"
                    onClick={handleActivateLive}
                    disabled={isActivating || confirmPhrase.trim() !== "I understand this account can execute real-money orders."}
                    className="px-5 py-2 bg-red-600 hover:bg-red-500 text-white font-bold rounded-xl transition disabled:opacity-40 disabled:cursor-not-allowed flex items-center gap-1.5 shadow-lg shadow-red-600/30"
                  >
                    <Power className="w-4 h-4" />
                    <span>{isActivating ? "Verifying..." : "Confirm Live Activation"}</span>
                  </button>
                </div>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

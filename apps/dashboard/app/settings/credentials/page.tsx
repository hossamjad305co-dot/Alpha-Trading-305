"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { apiUrl } from "@/lib/api";
import {
  Shield,
  Key,
  Lock,
  RefreshCw,
  Plus,
  Trash2,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  ArrowLeft,
  Server,
  Zap,
  Eye,
  EyeOff,
  Activity,
  History,
  Check,
  Power,
  Sliders,
  ExternalLink
} from "lucide-react";

interface Account {
  account_id: string;
  account_name: string;
  provider: string;
  environment: string;
  is_enabled: boolean;
  is_active: boolean;
  masked_credentials: Record<string, string>;
  last_tested_at?: string;
  last_test_status?: string;
  last_test_latency_ms?: number;
  created_at: string;
}

interface Provider {
  provider_id: string;
  name: string;
  category: string;
  description: string;
  required_fields: {
    field_name: string;
    label: string;
    field_type: string;
    is_secret: boolean;
    placeholder?: string;
    description?: string;
  }[];
}

interface AuditLog {
  timestamp: string;
  action: string;
  actor: string;
  account_id?: string;
  provider?: string;
  details: string;
  status: string;
}

export default function CredentialsCenterPage() {
  const [accounts, setAccounts] = useState<Account[]>([]);
  const [providers, setProviders] = useState<Provider[]>([]);
  const [auditLogs, setAuditLogs] = useState<AuditLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedCategory, setSelectedCategory] = useState<string>("ALL");
  const [testingId, setTestingId] = useState<string | null>(null);
  const [testResult, setTestResult] = useState<{ id: string; success: boolean; message: string; latency?: number } | null>(null);

  // New Account Modal State
  const [showAddModal, setShowAddModal] = useState(false);
  const [newAccountProvider, setNewAccountProvider] = useState<string>("openai");
  const [newAccountName, setNewAccountName] = useState<string>("");
  const [newAccountEnv, setNewAccountEnv] = useState<string>("PRODUCTION");
  const [newAccountCredentials, setNewAccountCredentials] = useState<Record<string, string>>({});
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [formError, setFormError] = useState<string | null>(null);

  // Fetch Accounts, Providers, Audit Logs
  const loadData = async () => {
    setLoading(true);
    try {
      const [accRes, provRes, auditRes] = await Promise.allSettled([
        fetch(apiUrl("/api/v1/credentials")),
        fetch(apiUrl("/api/v1/credentials/providers")),
        fetch(apiUrl("/api/v1/credentials/audit")),
      ]);

      if (accRes.status === "fulfilled" && accRes.value.ok) {
        const accData = await accRes.value.json();
        setAccounts(accData);
      }
      if (provRes.status === "fulfilled" && provRes.value.ok) {
        const provData = await provRes.value.json();
        setProviders(provData);
      }
      if (auditRes.status === "fulfilled" && auditRes.value.ok) {
        const auditData = await auditRes.value.json();
        setAuditLogs(auditData);
      }
    } catch (e) {
      console.error("Failed to load credential data:", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  // Test Connection
  const handleTestConnection = async (accountId: string) => {
    setTestingId(accountId);
    setTestResult(null);
    try {
      const res = await fetch(apiUrl(`/api/v1/credentials/${accountId}/test`), {
        method: "POST",
      });
      const data = await res.json();
      setTestResult({
        id: accountId,
        success: data.success,
        message: data.message || (data.success ? "Connection Verified" : "Authentication Failed"),
        latency: data.latency_ms,
      });
      // Refresh accounts
      loadData();
    } catch (err: any) {
      setTestResult({
        id: accountId,
        success: false,
        message: err.message || "Failed to reach backend tester",
      });
    } finally {
      setTestingId(null);
    }
  };

  // Toggle Account
  const handleToggle = async (accountId: string, currentState: boolean) => {
    try {
      await fetch(apiUrl(`/api/v1/credentials/${accountId}/toggle?is_enabled=${!currentState}`), {
        method: "POST",
      });
      loadData();
    } catch (e) {
      console.error("Failed to toggle account:", e);
    }
  };

  // Delete Account
  const handleDelete = async (accountId: string) => {
    if (!confirm("Are you sure you want to purge this credential from the AES-256-GCM vault?")) return;
    try {
      await fetch(apiUrl(`/api/v1/credentials/${accountId}`), {
        method: "DELETE",
      });
      loadData();
    } catch (e) {
      console.error("Failed to delete account:", e);
    }
  };

  // Save New Account
  const handleCreateAccount = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setFormError(null);

    try {
      const res = await fetch(apiUrl("/api/v1/credentials"), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          account_name: newAccountName || `${newAccountProvider.toUpperCase()} Account`,
          provider: newAccountProvider,
          environment: newAccountEnv,
          credentials: newAccountCredentials,
          is_enabled: true,
        }),
      });

      if (!res.ok) {
        const err = await res.json();
        throw new Error(err.detail || "Failed to encrypt and store credentials");
      }

      setShowAddModal(false);
      setNewAccountName("");
      setNewAccountCredentials({});
      loadData();
    } catch (err: any) {
      setFormError(err.message);
    } finally {
      setIsSubmitting(false);
    }
  };

  const categories = ["ALL", "LLM", "BROKER", "MARKET_DATA", "NOTIFICATIONS", "WORKFLOW"];
  const currentProviderDef = providers.find((p) => p.provider_id === newAccountProvider);

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 font-sans p-6">
      {/* Top Header */}
      <div className="max-w-7xl mx-auto space-y-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800 pb-6">
          <div className="space-y-1">
            <div className="flex items-center gap-3">
              <Link
                href="/"
                className="p-2 rounded-lg bg-slate-900 border border-slate-800 hover:bg-slate-800 text-slate-400 hover:text-white transition"
              >
                <ArrowLeft className="w-4 h-4" />
              </Link>
              <div className="p-2.5 rounded-xl bg-amber-500/10 border border-amber-500/20 text-amber-400">
                <Shield className="w-6 h-6" />
              </div>
              <div>
                <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
                  Credentials & Vault Center
                  <span className="text-xs px-2.5 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 font-mono">
                    AES-256-GCM SECURED
                  </span>
                </h1>
                <p className="text-sm text-slate-400">
                  Manage API keys, broker connections, and data provider credentials with zero plaintext exposure.
                </p>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={loadData}
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-slate-900 border border-slate-800 hover:bg-slate-800 text-slate-300 transition text-sm font-medium"
            >
              <RefreshCw className={`w-4 h-4 ${loading ? "animate-spin" : ""}`} />
              Sync Vault
            </button>
            <button
              onClick={() => setShowAddModal(true)}
              className="flex items-center gap-2 px-4 py-2 rounded-lg bg-amber-500 hover:bg-amber-400 text-slate-950 font-semibold transition text-sm shadow-lg shadow-amber-500/20"
            >
              <Plus className="w-4 h-4" />
              Add Credential
            </button>
          </div>
        </div>

        {/* Security Overview Cards */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80 backdrop-blur">
            <div className="flex items-center justify-between text-slate-400 text-xs font-semibold mb-2">
              <span>REGISTERED KEYS</span>
              <Key className="w-4 h-4 text-amber-400" />
            </div>
            <div className="text-2xl font-bold font-mono text-white">{accounts.length}</div>
            <div className="text-xs text-slate-500 mt-1">Across {providers.length} supported providers</div>
          </div>

          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80 backdrop-blur">
            <div className="flex items-center justify-between text-slate-400 text-xs font-semibold mb-2">
              <span>ENCRYPTION ALGORITHM</span>
              <Lock className="w-4 h-4 text-emerald-400" />
            </div>
            <div className="text-2xl font-bold font-mono text-emerald-400">AES-256-GCM</div>
            <div className="text-xs text-slate-500 mt-1">Hardware authenticated envelope</div>
          </div>

          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80 backdrop-blur">
            <div className="flex items-center justify-between text-slate-400 text-xs font-semibold mb-2">
              <span>ACTIVE CONNECTIONS</span>
              <Zap className="w-4 h-4 text-blue-400" />
            </div>
            <div className="text-2xl font-bold font-mono text-blue-400">
              {accounts.filter((a) => a.is_enabled).length}
            </div>
            <div className="text-xs text-slate-500 mt-1">Zero plaintext stored in database</div>
          </div>

          <div className="p-4 rounded-xl bg-slate-900/60 border border-slate-800/80 backdrop-blur">
            <div className="flex items-center justify-between text-slate-400 text-xs font-semibold mb-2">
              <span>LIVE TRADING GATE</span>
              <Power className="w-4 h-4 text-rose-400" />
            </div>
            <div className="text-2xl font-bold font-mono text-rose-400">DISABLED</div>
            <div className="text-xs text-slate-500 mt-1">Paper trading mode enforced</div>
          </div>
        </div>

        {/* Category Filters */}
        <div className="flex items-center gap-2 overflow-x-auto pb-2 border-b border-slate-800/60">
          {categories.map((cat) => (
            <button
              key={cat}
              onClick={() => setSelectedCategory(cat)}
              className={`px-3.5 py-1.5 rounded-lg text-xs font-medium transition ${
                selectedCategory === cat
                  ? "bg-amber-500 text-slate-950 font-semibold shadow-md shadow-amber-500/10"
                  : "bg-slate-900 border border-slate-800 text-slate-400 hover:text-white"
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        {/* Credentials Table / Grid */}
        <div className="space-y-4">
          <div className="rounded-xl border border-slate-800 bg-slate-900/40 backdrop-blur overflow-hidden">
            <div className="p-4 border-b border-slate-800/80 flex items-center justify-between">
              <h2 className="text-sm font-semibold text-white flex items-center gap-2">
                <Lock className="w-4 h-4 text-amber-400" />
                Vault Credential Inventory
              </h2>
              <span className="text-xs text-slate-500 font-mono">{accounts.length} Entries</span>
            </div>

            {loading ? (
              <div className="p-12 text-center text-slate-500 flex flex-col items-center gap-3">
                <RefreshCw className="w-6 h-6 animate-spin text-amber-400" />
                <span>Decrypting vault inventory headers...</span>
              </div>
            ) : accounts.length === 0 ? (
              <div className="p-12 text-center text-slate-500 space-y-3">
                <Key className="w-8 h-8 mx-auto text-slate-600" />
                <p>No credentials stored in the vault yet.</p>
                <button
                  onClick={() => setShowAddModal(true)}
                  className="px-4 py-2 rounded-lg bg-amber-500 text-slate-950 font-semibold text-xs inline-flex items-center gap-2"
                >
                  <Plus className="w-3.5 h-3.5" />
                  Add First Credential
                </button>
              </div>
            ) : (
              <div className="divide-y divide-slate-800/60">
                {accounts
                  .filter((acc) => {
                    if (selectedCategory === "ALL") return true;
                    const prov = providers.find((p) => p.provider_id === acc.provider);
                    return prov ? prov.category.toUpperCase() === selectedCategory : true;
                  })
                  .map((acc) => (
                    <div
                      key={acc.account_id}
                      className="p-4 flex flex-col md:flex-row md:items-center justify-between gap-4 hover:bg-slate-800/30 transition"
                    >
                      <div className="flex items-start gap-3.5">
                        <div className="p-2.5 rounded-xl bg-slate-800 border border-slate-700/60 text-amber-400 mt-0.5">
                          <Key className="w-5 h-5" />
                        </div>
                        <div className="space-y-1">
                          <div className="flex items-center gap-2 flex-wrap">
                            <span className="font-semibold text-white text-sm">{acc.account_name}</span>
                            <span className="text-xs px-2 py-0.5 rounded bg-slate-800 border border-slate-700 text-slate-300 uppercase font-mono">
                              {acc.provider}
                            </span>
                            <span className="text-xs px-2 py-0.5 rounded bg-blue-500/10 border border-blue-500/20 text-blue-400 uppercase font-mono">
                              {acc.environment}
                            </span>
                            {acc.is_enabled ? (
                              <span className="text-xs px-2 py-0.5 rounded bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 font-mono">
                                ENABLED
                              </span>
                            ) : (
                              <span className="text-xs px-2 py-0.5 rounded bg-rose-500/10 border border-rose-500/20 text-rose-400 font-mono">
                                DISABLED
                              </span>
                            )}
                          </div>

                          {/* Masked Credentials Fields */}
                          <div className="flex items-center gap-3 text-xs text-slate-400 font-mono">
                            {Object.entries(acc.masked_credentials).map(([k, v]) => (
                              <div key={k} className="flex items-center gap-1.5">
                                <span className="text-slate-500">{k}:</span>
                                <span className="bg-slate-950 px-2 py-0.5 rounded border border-slate-800 text-slate-300">
                                  {v}
                                </span>
                              </div>
                            ))}
                          </div>
                        </div>
                      </div>

                      <div className="flex items-center gap-2 flex-wrap md:flex-nowrap">
                        {testResult && testResult.id === acc.account_id && (
                          <div
                            className={`text-xs px-3 py-1.5 rounded-lg border font-mono flex items-center gap-1.5 ${
                              testResult.success
                                ? "bg-emerald-500/10 border-emerald-500/30 text-emerald-400"
                                : "bg-rose-500/10 border-rose-500/30 text-rose-400"
                            }`}
                          >
                            {testResult.success ? (
                              <CheckCircle2 className="w-3.5 h-3.5" />
                            ) : (
                              <XCircle className="w-3.5 h-3.5" />
                            )}
                            <span>{testResult.message}</span>
                            {testResult.latency && <span>({testResult.latency}ms)</span>}
                          </div>
                        )}

                        <button
                          onClick={() => handleTestConnection(acc.account_id)}
                          disabled={testingId === acc.account_id}
                          className="px-3 py-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-200 text-xs font-medium flex items-center gap-1.5 transition disabled:opacity-50"
                        >
                          <Activity className={`w-3.5 h-3.5 ${testingId === acc.account_id ? "animate-pulse" : ""}`} />
                          {testingId === acc.account_id ? "Testing..." : "Test Connection"}
                        </button>

                        <button
                          onClick={() => handleToggle(acc.account_id, acc.is_enabled)}
                          className={`px-3 py-1.5 rounded-lg text-xs font-medium border transition ${
                            acc.is_enabled
                              ? "bg-slate-900 border-slate-800 text-slate-400 hover:text-white"
                              : "bg-emerald-500/10 border-emerald-500/30 text-emerald-400 hover:bg-emerald-500/20"
                          }`}
                        >
                          {acc.is_enabled ? "Disable" : "Enable"}
                        </button>

                        <button
                          onClick={() => handleDelete(acc.account_id)}
                          className="p-1.5 rounded-lg bg-slate-900 border border-slate-800 text-slate-500 hover:text-rose-400 hover:border-rose-500/30 transition"
                          title="Purge Credential"
                        >
                          <Trash2 className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  ))}
              </div>
            )}
          </div>

          {/* Audit Logs Section */}
          <div className="rounded-xl border border-slate-800 bg-slate-900/40 backdrop-blur p-4 space-y-3">
            <div className="flex items-center justify-between border-b border-slate-800 pb-3">
              <h3 className="text-sm font-semibold text-white flex items-center gap-2">
                <History className="w-4 h-4 text-blue-400" />
                Immutable Credential Security Audit Trail
              </h3>
              <span className="text-xs text-slate-500 font-mono">{auditLogs.length} Events</span>
            </div>

            {auditLogs.length === 0 ? (
              <div className="text-xs text-slate-500 text-center py-4">No audit records recorded in this session.</div>
            ) : (
              <div className="max-h-48 overflow-y-auto space-y-2 font-mono text-xs pr-2">
                {auditLogs.slice(-10).reverse().map((log, i) => (
                  <div
                    key={i}
                    className="p-2.5 rounded-lg bg-slate-950/70 border border-slate-800/80 flex items-center justify-between gap-2"
                  >
                    <div className="flex items-center gap-2">
                      <span className="text-slate-500">{new Date(log.timestamp).toLocaleTimeString()}</span>
                      <span className="px-1.5 py-0.5 rounded bg-slate-800 text-amber-400 uppercase text-[10px]">
                        {log.action}
                      </span>
                      <span className="text-slate-300">{log.details}</span>
                    </div>
                    <span className="text-slate-500 text-[10px]">{log.actor}</span>
                  </div>
                ))}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* Add Credential Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="w-full max-w-lg rounded-2xl bg-slate-900 border border-slate-800 shadow-2xl p-6 space-y-5 animate-in fade-in zoom-in-95 duration-150">
            <div className="flex items-center justify-between border-b border-slate-800 pb-4">
              <div className="flex items-center gap-2.5">
                <div className="p-2 rounded-lg bg-amber-500/10 text-amber-400 border border-amber-500/20">
                  <Key className="w-5 h-5" />
                </div>
                <div>
                  <h3 className="font-bold text-white text-base">Add New Credential</h3>
                  <p className="text-xs text-slate-400">Values are encrypted via AES-256-GCM before storage</p>
                </div>
              </div>
              <button
                onClick={() => setShowAddModal(false)}
                className="p-1 rounded-lg text-slate-400 hover:text-white"
              >
                <XCircle className="w-5 h-5" />
              </button>
            </div>

            <form onSubmit={handleCreateAccount} className="space-y-4">
              {formError && (
                <div className="p-3 rounded-lg bg-rose-500/10 border border-rose-500/20 text-rose-400 text-xs flex items-center gap-2">
                  <AlertTriangle className="w-4 h-4 flex-shrink-0" />
                  <span>{formError}</span>
                </div>
              )}

              <div className="space-y-1">
                <label className="text-xs font-semibold text-slate-300">Provider</label>
                <select
                  value={newAccountProvider}
                  onChange={(e) => {
                    setNewAccountProvider(e.target.value);
                    setNewAccountCredentials({});
                  }}
                  className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-amber-500"
                >
                  {providers.map((p) => (
                    <option key={p.provider_id} value={p.provider_id}>
                      {p.name} ({p.category.toUpperCase()})
                    </option>
                  ))}
                </select>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div className="space-y-1">
                  <label className="text-xs font-semibold text-slate-300">Account Label</label>
                  <input
                    type="text"
                    value={newAccountName}
                    onChange={(e) => setNewAccountName(e.target.value)}
                    placeholder="e.g. Main Production Key"
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-amber-500"
                    required
                  />
                </div>

                <div className="space-y-1">
                  <label className="text-xs font-semibold text-slate-300">Environment</label>
                  <select
                    value={newAccountEnv}
                    onChange={(e) => setNewAccountEnv(e.target.value)}
                    className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-white text-sm focus:outline-none focus:border-amber-500"
                  >
                    <option value="PRODUCTION">PRODUCTION</option>
                    <option value="PAPER">PAPER</option>
                    <option value="TESTNET">TESTNET</option>
                    <option value="DEMO">DEMO</option>
                  </select>
                </div>
              </div>

              {/* Dynamic Fields */}
              <div className="space-y-3 pt-2 border-t border-slate-800/80">
                <h4 className="text-xs font-semibold text-amber-400 uppercase tracking-wider">
                  Provider Credentials
                </h4>
                {currentProviderDef ? (
                  currentProviderDef.required_fields.map((field) => (
                    <div key={field.field_name} className="space-y-1">
                      <label className="text-xs font-medium text-slate-300 flex items-center justify-between">
                        <span>{field.label}</span>
                        {field.is_secret && <span className="text-[10px] text-amber-400/80">AES Encrypted</span>}
                      </label>
                      <input
                        type={field.is_secret ? "password" : "text"}
                        placeholder={field.placeholder || `Enter ${field.label}`}
                        value={newAccountCredentials[field.field_name] || ""}
                        onChange={(e) =>
                          setNewAccountCredentials({
                            ...newAccountCredentials,
                            [field.field_name]: e.target.value,
                          })
                        }
                        className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-amber-500"
                        required
                      />
                    </div>
                  ))
                ) : (
                  <div className="space-y-1">
                    <label className="text-xs font-medium text-slate-300">API Key / Token</label>
                    <input
                      type="password"
                      placeholder="sk-..."
                      value={newAccountCredentials["api_key"] || ""}
                      onChange={(e) =>
                        setNewAccountCredentials({
                          ...newAccountCredentials,
                          api_key: e.target.value,
                        })
                      }
                      className="w-full px-3 py-2 rounded-lg bg-slate-950 border border-slate-800 text-white font-mono text-sm focus:outline-none focus:border-amber-500"
                      required
                    />
                  </div>
                )}
              </div>

              <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-800">
                <button
                  type="button"
                  onClick={() => setShowAddModal(false)}
                  className="px-4 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300 text-sm font-medium transition"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isSubmitting}
                  className="px-4 py-2 rounded-lg bg-amber-500 hover:bg-amber-400 text-slate-950 font-semibold text-sm transition shadow-lg shadow-amber-500/20 disabled:opacity-50"
                >
                  {isSubmitting ? "Encrypting & Storing..." : "Save to Vault"}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

"use client";

import React, { useState, useEffect } from "react";
import {
  Users,
  Search,
  Filter,
  Edit3,
  History,
  RotateCcw,
  CheckCircle,
  AlertTriangle,
  Play,
  Shield,
  Layers,
  Save,
  ToggleLeft,
  ToggleRight,
  TrendingUp,
  Cpu
} from "lucide-react";

interface AgentNode {
  agent_id: string;
  agent_code: string;
  numeric_id: number;
  name: string;
  department_id: string;
  department_name: string;
  asset_class: string;
  role: string;
  layer: string;
  description: string;
  preferred_model_id: string;
  tier_level: string;
  is_active: boolean;
  status: string;
  current_decision: string;
  decision_confidence_pct: number;
  prompt_version: string;
  system_prompt?: string;
  strategy: string;
  risk_profile: string;
  win_rate_pct: number;
  net_pnl_usd: number;
  updated_at: string;
}

export default function AgentsManagementPage() {
  const [agents, setAgents] = useState<AgentNode[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchQuery, setSearchQuery] = useState("");
  const [selectedDept, setSelectedDept] = useState<string>("ALL");
  const [selectedLayer, setSelectedLayer] = useState<string>("ALL");

  // Selected agent for prompt editor modal
  const [activeAgent, setActiveAgent] = useState<AgentNode | null>(null);
  const [promptText, setPromptText] = useState("");
  const [changeSummary, setChangeSummary] = useState("");
  const [promptHistory, setPromptHistory] = useState<any[]>([]);
  const [savingPrompt, setSavingPrompt] = useState(false);
  const [statusMsg, setStatusMsg] = useState("");

  const fetchAgents = async () => {
    try {
      const res = await fetch("/api/v1/agents");
      if (res.ok) {
        const data = await res.json();
        setAgents(data);
      }
    } catch (e) {
      console.error("Agents fetch error:", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAgents();
  }, []);

  const openPromptEditor = async (agent: AgentNode) => {
    setActiveAgent(agent);
    setStatusMsg("");
    setChangeSummary("Institutional prompt tuning");
    try {
      const promptRes = await fetch(`/api/v1/agents/${agent.agent_code}/prompt`);
      if (promptRes.ok) {
        const pData = await promptRes.json();
        setPromptText(pData.system_prompt || "");
      }
      const histRes = await fetch(`/api/v1/agents/${agent.agent_code}/prompts/history`);
      if (histRes.ok) {
        const hData = await histRes.json();
        setPromptHistory(hData.history || []);
      }
    } catch (e) {
      console.error("Failed to load prompt:", e);
    }
  };

  const handleSavePrompt = async () => {
    if (!activeAgent) return;
    setSavingPrompt(true);
    try {
      const res = await fetch(`/api/v1/agents/${activeAgent.agent_code}/prompts`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          system_prompt: promptText,
          change_summary: changeSummary || "Operator prompt update",
          operator: "OPERATOR_ADMIN",
        }),
      });
      const data = await res.json();
      if (res.ok) {
        setStatusMsg(`Prompt version ${data.new_version} activated!`);
        fetchAgents();
        // Refresh history
        const histRes = await fetch(`/api/v1/agents/${activeAgent.agent_code}/prompts/history`);
        if (histRes.ok) {
          const hData = await histRes.json();
          setPromptHistory(hData.history || []);
        }
      }
    } catch (e) {
      setStatusMsg("Failed to save prompt.");
    } finally {
      setSavingPrompt(false);
    }
  };

  const handleRollback = async (versionNumber: number) => {
    if (!activeAgent) return;
    try {
      const res = await fetch(`/api/v1/agents/${activeAgent.agent_code}/prompts/rollback`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          target_version_number: versionNumber,
          operator: "OPERATOR_ADMIN",
        }),
      });
      const data = await res.json();
      if (res.ok) {
        setStatusMsg(`Rolled back to v${versionNumber} (now active as ${data.active_version})`);
        fetchAgents();
        openPromptEditor(activeAgent);
      }
    } catch (e) {
      setStatusMsg("Rollback failed.");
    }
  };

  const handleToggleAgent = async (agent: AgentNode) => {
    try {
      const res = await fetch(`/api/v1/agents/${agent.agent_code}/toggle`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ is_active: !agent.is_active }),
      });
      if (res.ok) {
        fetchAgents();
      }
    } catch (e) {
      console.error("Toggle error:", e);
    }
  };

  const filteredAgents = agents.filter((a) => {
    const matchesSearch =
      a.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      a.agent_code.toLowerCase().includes(searchQuery.toLowerCase()) ||
      a.role.toLowerCase().includes(searchQuery.toLowerCase());
    const matchesDept = selectedDept === "ALL" || a.department_id === selectedDept || a.asset_class === selectedDept;
    const matchesLayer = selectedLayer === "ALL" || a.layer === selectedLayer;
    return matchesSearch && matchesDept && matchesLayer;
  });

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4 border-b border-slate-800 pb-4">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-blue-500/10 border border-blue-500/30 rounded-lg text-blue-400">
            <Users className="w-6 h-6" />
          </div>
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-white flex items-center gap-2">
              166-Agent Identity & Prompt Studio
              <span className="text-xs px-2.5 py-0.5 rounded-full bg-blue-950 text-blue-400 border border-blue-800 font-mono">
                166 SPECIALISTS
              </span>
            </h1>
            <p className="text-sm text-slate-400">
              Deterministic numerical identities, role hierarchies, and audited prompt versioning.
            </p>
          </div>
        </div>

        <div className="flex items-center gap-3">
          <span className="text-xs font-mono text-slate-400 px-3 py-1 bg-slate-900 border border-slate-800 rounded">
            Active Agents: {agents.filter((a) => a.is_active).length} / 166
          </span>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="flex flex-col md:flex-row items-center gap-4 bg-slate-900 border border-slate-800 rounded-xl p-4">
        <div className="relative flex-1 w-full">
          <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            placeholder="Search by agent code (e.g. FX-MAC-001), name, or role..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full bg-slate-950 border border-slate-800 rounded-lg pl-9 pr-4 py-2 text-sm text-white placeholder:text-slate-500 focus:outline-none focus:border-blue-500 font-mono"
          />
        </div>

        <div className="flex items-center gap-3 w-full md:w-auto">
          <select
            value={selectedDept}
            onChange={(e) => setSelectedDept(e.target.value)}
            className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-slate-300 focus:outline-none font-mono"
          >
            <option value="ALL">All Departments (13)</option>
            {["FOREX", "CRYPTO", "EQUITIES", "ETF", "COMMODITIES", "INDICES", "FUTURES", "OPTIONS", "BONDS", "REITS", "CARBON_MARKETS", "INTEREST_RATES", "PORTFOLIO"].map((d) => (
              <option key={d} value={d}>{d}</option>
            ))}
          </select>

          <select
            value={selectedLayer}
            onChange={(e) => setSelectedLayer(e.target.value)}
            className="bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-slate-300 focus:outline-none font-mono"
          >
            <option value="ALL">All Layers (6)</option>
            {["DATA_INGESTION", "SIGNAL_ANALYSIS", "RISK_EVALUATION", "STRATEGY_EXECUTION", "PORTFOLIO_COORDINATION", "MASTER_SUPERVISOR"].map((l) => (
              <option key={l} value={l}>{l}</option>
            ))}
          </select>
        </div>
      </div>

      {/* Agents Inventory Table */}
      <div className="bg-slate-900 border border-slate-800 rounded-xl overflow-hidden shadow-xl">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-950 border-b border-slate-800 text-slate-400 font-mono uppercase tracking-wider">
              <tr>
                <th className="py-3 px-4">#</th>
                <th className="py-3 px-4">Agent Code</th>
                <th className="py-3 px-4">Name & Role</th>
                <th className="py-3 px-4">Department</th>
                <th className="py-3 px-4">Layer</th>
                <th className="py-3 px-4">Prompt Ver</th>
                <th className="py-3 px-4">Decision</th>
                <th className="py-3 px-4">Win Rate</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 font-mono">
              {filteredAgents.map((agent) => (
                <tr key={agent.agent_code} className="hover:bg-slate-800/30 transition-colors">
                  <td className="py-3 px-4 text-slate-500 font-semibold">{agent.numeric_id}</td>
                  <td className="py-3 px-4 font-bold text-blue-400">{agent.agent_code}</td>
                  <td className="py-3 px-4 font-sans">
                    <div className="font-semibold text-white">{agent.name}</div>
                    <div className="text-[11px] text-slate-400">{agent.role}</div>
                  </td>
                  <td className="py-3 px-4 text-slate-300">{agent.department_name}</td>
                  <td className="py-3 px-4">
                    <span className="text-[10px] px-2 py-0.5 rounded bg-slate-800 text-slate-300">
                      {agent.layer}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-emerald-400 font-semibold">{agent.prompt_version}</td>
                  <td className="py-3 px-4">
                    <span className={`text-[10px] px-2 py-0.5 rounded font-bold ${
                      agent.current_decision === "BUY" ? "bg-emerald-950 text-emerald-400 border border-emerald-800" :
                      agent.current_decision === "SELL" ? "bg-rose-950 text-rose-400 border border-rose-800" :
                      "bg-slate-800 text-slate-400"
                    }`}>
                      {agent.current_decision} ({agent.decision_confidence_pct}%)
                    </span>
                  </td>
                  <td className="py-3 px-4 text-slate-300">{agent.win_rate_pct}%</td>
                  <td className="py-3 px-4">
                    <span className={`text-[10px] px-2 py-0.5 rounded font-semibold ${
                      agent.is_active ? "bg-emerald-950 text-emerald-400" : "bg-slate-800 text-slate-500"
                    }`}>
                      {agent.status}
                    </span>
                  </td>
                  <td className="py-3 px-4 text-right">
                    <div className="flex items-center justify-end gap-2">
                      <button
                        onClick={() => openPromptEditor(agent)}
                        className="flex items-center gap-1 px-2.5 py-1 bg-blue-600/20 hover:bg-blue-600/40 text-blue-400 rounded text-[11px] transition-colors border border-blue-500/30"
                      >
                        <Edit3 className="w-3 h-3" />
                        Prompt
                      </button>
                      <button
                        onClick={() => handleToggleAgent(agent)}
                        className="text-slate-400 hover:text-white transition-colors"
                        title={agent.is_active ? "Disable Agent" : "Enable Agent"}
                      >
                        {agent.is_active ? (
                          <ToggleRight className="w-5 h-5 text-emerald-400" />
                        ) : (
                          <ToggleLeft className="w-5 h-5 text-slate-600" />
                        )}
                      </button>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Prompt Editor & Versioning Modal */}
      {activeAgent && (
        <div className="fixed inset-0 bg-black/80 backdrop-blur-sm z-50 flex items-center justify-center p-4">
          <div className="bg-slate-900 border border-slate-800 rounded-2xl max-w-4xl w-full max-h-[90vh] flex flex-col shadow-2xl overflow-hidden">
            <div className="p-5 border-b border-slate-800 flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold text-white flex items-center gap-2">
                  <Edit3 className="w-5 h-5 text-blue-400" />
                  Agent Operating Prompt Studio: {activeAgent.agent_code}
                </h2>
                <p className="text-xs text-slate-400">
                  {activeAgent.name} ({activeAgent.department_name} — {activeAgent.layer}) | Active Version: <span className="text-emerald-400 font-mono font-bold">{activeAgent.prompt_version}</span>
                </p>
              </div>
              <button
                onClick={() => setActiveAgent(null)}
                className="text-slate-400 hover:text-white text-sm px-3 py-1 rounded bg-slate-800"
              >
                Close
              </button>
            </div>

            <div className="p-5 overflow-y-auto space-y-4 flex-1">
              {statusMsg && (
                <div className="p-3 bg-blue-950 border border-blue-700 rounded-lg text-blue-300 text-xs flex items-center gap-2">
                  <CheckCircle className="w-4 h-4" />
                  {statusMsg}
                </div>
              )}

              <div className="space-y-2">
                <label className="text-xs font-medium text-slate-300">System Prompt Instructions</label>
                <textarea
                  rows={10}
                  value={promptText}
                  onChange={(e) => setPromptText(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg p-3 text-xs text-slate-200 focus:outline-none focus:border-blue-500 font-mono leading-relaxed resize-none"
                />
              </div>

              <div className="space-y-2">
                <label className="text-xs font-medium text-slate-300">Audit Change Summary</label>
                <input
                  type="text"
                  placeholder="Reason for prompt change..."
                  value={changeSummary}
                  onChange={(e) => setChangeSummary(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-800 rounded-lg px-3 py-2 text-xs text-white placeholder:text-slate-500 focus:outline-none focus:border-blue-500 font-mono"
                />
              </div>

              {/* Version History */}
              <div className="space-y-2 pt-2 border-t border-slate-800">
                <h3 className="text-xs font-semibold text-slate-300 flex items-center gap-1.5">
                  <History className="w-3.5 h-3.5 text-slate-400" />
                  Version History & Rollback Ledger
                </h3>
                <div className="space-y-1.5 max-h-40 overflow-y-auto font-mono text-xs">
                  {promptHistory.map((h: any, idx: number) => (
                    <div key={idx} className="p-2 bg-slate-950 border border-slate-800/80 rounded flex items-center justify-between">
                      <div>
                        <span className="text-emerald-400 font-bold">{h.version}</span>
                        <span className="text-slate-400 ml-2">{h.change_summary}</span>
                        <span className="text-slate-500 ml-2 text-[10px]">by {h.created_by} at {new Date(h.created_at).toLocaleTimeString()}</span>
                      </div>
                      <button
                        onClick={() => handleRollback(h.version_number)}
                        className="px-2 py-0.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded text-[10px] flex items-center gap-1"
                      >
                        <RotateCcw className="w-3 h-3" />
                        Rollback
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            <div className="p-4 border-t border-slate-800 bg-slate-950 flex items-center justify-between">
              <div className="text-[11px] text-slate-500 flex items-center gap-1">
                <Shield className="w-3.5 h-3.5 text-amber-400" />
                Prompt changes control agent reasoning only. Risk engine limits are strictly immutable.
              </div>
              <button
                onClick={handleSavePrompt}
                disabled={savingPrompt || !promptText.trim()}
                className="flex items-center gap-1.5 px-4 py-2 bg-blue-600 hover:bg-blue-500 disabled:opacity-50 text-white text-xs font-semibold rounded-lg transition-colors"
              >
                <Save className="w-4 h-4" />
                {savingPrompt ? "Saving Version..." : "Save & Activate Version"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

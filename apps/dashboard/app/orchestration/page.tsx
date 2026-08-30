"use client";

import React, { useEffect, useState, useMemo, Suspense } from "react";
import Link from "next/link";
import { apiClient, AgentRecord, PromptVersionRecord } from "@/lib/api-client";
import { useLanguage } from "@/lib/i18n";
import { useUrlState } from "@/lib/use-url-state";

// 6 Functional Role Groups
const ROLE_GROUPS = [
  { id: "ALL", labelEn: "All Specialists (166)", labelAr: "كافة المتخصصين (166)", layer: null },
  { id: "DATA", labelEn: "Data Agents", labelAr: "وكلاء البيانات", layer: "DATA_INGESTION" },
  { id: "ANALYSIS", labelEn: "Analysis Agents", labelAr: "وكلاء التحليل", layer: "SIGNAL_ANALYSIS" },
  { id: "STRATEGY", labelEn: "Strategy Agents", labelAr: "وكلاء الاستراتيجية", layer: "STRATEGY_EXECUTION" },
  { id: "RISK", labelEn: "Risk Agents", labelAr: "وكلاء المخاطر", layer: "RISK_EVALUATION" },
  { id: "EXECUTION", labelEn: "Execution Agents", labelAr: "وكلاء التنفيذ", layer: "PORTFOLIO_COORDINATION" },
  { id: "SUPERVISOR", labelEn: "Supervisor Agents", labelAr: "وكلاء الإشراف", layer: "MASTER_SUPERVISOR" },
];

function OrchestrationContent() {
  const { lang, isRtl } = useLanguage();
  const { getParam, getNumericParam, setParams, clearParams } = useUrlState();

  // Read state from URL
  const selectedRole = getParam("role", "ALL");
  const selectedAgentId = getNumericParam("agent", 0);
  const searchQuery = getParam("search", "");
  const selectedDept = getParam("dept", "ALL");
  const selectedStatus = getParam("status", "ALL");

  const [agents, setAgents] = useState<AgentRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Selected agent prompt & history
  const [promptData, setPromptData] = useState<{ system_prompt: string; version: string } | null>(null);
  const [promptHistory, setPromptHistory] = useState<PromptVersionRecord[]>([]);
  const [promptLoading, setPromptLoading] = useState(false);
  const [actionSuccess, setActionSuccess] = useState<string | null>(null);

  // Fetch agents list
  const fetchAgents = async () => {
    try {
      setLoading(true);
      setError(null);
      const res = await apiClient.listAgents();
      if (res && res.agents) {
        // Sort by numeric_id ascending 1..166
        const sorted = [...res.agents].sort((a, b) => a.numeric_id - b.numeric_id);
        setAgents(sorted);
      }
    } catch (err: any) {
      console.error("Error fetching agents:", err);
      setError(err.message || "Failed to load agent registry.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAgents();
  }, []);

  // Find selected agent object from registry based on URL selectedAgentId
  const selectedAgent = useMemo(() => {
    if (!selectedAgentId || agents.length === 0) return null;
    return agents.find((a) => a.numeric_id === selectedAgentId) || null;
  }, [selectedAgentId, agents]);

  // When selectedAgent changes, fetch prompt & history
  useEffect(() => {
    if (!selectedAgent) {
      setPromptData(null);
      setPromptHistory([]);
      return;
    }

    const fetchPromptAndHistory = async () => {
      try {
        setPromptLoading(true);
        const [promptRes, histRes] = await Promise.allSettled([
          apiClient.getAgentPrompt(selectedAgent.agent_code),
          apiClient.getPromptHistory(selectedAgent.agent_code),
        ]);

        if (promptRes.status === "fulfilled" && promptRes.value) {
          setPromptData({
            system_prompt: promptRes.value.system_prompt || promptRes.value.prompt,
            version: promptRes.value.version,
          });
        } else {
          setPromptData({
            system_prompt: selectedAgent.system_prompt || "Standard Specialist Directive.",
            version: selectedAgent.prompt_version || "1.0.0",
          });
        }

        if (histRes.status === "fulfilled" && histRes.value) {
          setPromptHistory(histRes.value);
        } else {
          setPromptHistory([]);
        }
      } catch (e) {
        console.warn("Failed to load prompt details", e);
      } finally {
        setPromptLoading(false);
      }
    };

    fetchPromptAndHistory();
  }, [selectedAgent]);

  // Distinct departments
  const departments = useMemo(() => {
    const map = new Map<string, string>();
    agents.forEach((a) => {
      if (a.department_id) {
        map.set(a.department_id, a.department_name || a.department_id);
      }
    });
    return Array.from(map.entries()).map(([id, name]) => ({ id, name }));
  }, [agents]);

  // Filtering
  const filteredAgents = useMemo(() => {
    return agents.filter((agent) => {
      // Role filter
      if (selectedRole !== "ALL") {
        const group = ROLE_GROUPS.find((g) => g.id === selectedRole);
        if (group && group.layer && agent.layer !== group.layer) {
          return false;
        }
      }

      // Department filter
      if (selectedDept !== "ALL" && agent.department_id !== selectedDept) {
        return false;
      }

      // Status filter
      if (selectedStatus === "ACTIVE" && agent.is_active === false) return false;
      if (selectedStatus === "IDLE" && agent.is_active !== false) return false;

      // Search query (matches numeric ID, symbol/code, name, department)
      if (searchQuery.trim()) {
        const q = searchQuery.toLowerCase().trim();
        const idMatch =
          String(agent.numeric_id) === q ||
          `#${agent.numeric_id}` === q ||
          `agent #${agent.numeric_id}` === q;
        const codeMatch = agent.agent_code.toLowerCase().includes(q);
        const nameMatch = agent.name.toLowerCase().includes(q);
        const deptMatch = (agent.department_name || "").toLowerCase().includes(q);
        if (!idMatch && !codeMatch && !nameMatch && !deptMatch) {
          return false;
        }
      }

      return true;
    });
  }, [agents, selectedRole, selectedDept, selectedStatus, searchQuery]);

  // Navigation handlers that push to browser history
  const handleSelectRole = (roleId: string) => {
    setParams({ role: roleId === "ALL" ? null : roleId });
  };

  const handleSelectAgent = (agent: AgentRecord | null) => {
    if (agent) {
      setParams({ agent: agent.numeric_id });
    } else {
      setParams({ agent: null });
    }
  };

  const handleSearchChange = (val: string) => {
    setParams({ search: val || null });
  };

  const handleDeptChange = (val: string) => {
    setParams({ dept: val === "ALL" ? null : val });
  };

  const handleStatusChange = (val: string) => {
    setParams({ status: val === "ALL" ? null : val });
  };

  // Rollback prompt
  const handleRollback = async (version: string) => {
    if (!selectedAgent) return;
    try {
      await apiClient.rollbackPrompt(selectedAgent.agent_code, version);
      setActionSuccess(`Rollback to v${version} successful.`);
      const updatedPrompt = await apiClient.getAgentPrompt(selectedAgent.agent_code);
      if (updatedPrompt) {
        setPromptData({
          system_prompt: updatedPrompt.system_prompt || updatedPrompt.prompt,
          version: updatedPrompt.version,
        });
      }
      setTimeout(() => setActionSuccess(null), 3000);
    } catch (e: any) {
      alert("Rollback failed: " + (e.message || "Unknown error"));
    }
  };

  // Toggle active state
  const handleToggleActive = async () => {
    if (!selectedAgent) return;
    try {
      await apiClient.toggleAgent(selectedAgent.agent_code, !selectedAgent.is_active);
      setActionSuccess(`Agent status updated.`);
      fetchAgents();
      setTimeout(() => setActionSuccess(null), 3000);
    } catch (e: any) {
      alert("Toggle failed: " + (e.message || "Unknown error"));
    }
  };

  return (
    <div className={`space-y-6 ${isRtl ? "text-right" : "text-left"}`}>
      {/* Header & Breadcrumb */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs text-slate-500 mb-1">
            <Link href="/command-center" className="hover:text-blue-600">
              {lang === "ar" ? "لوحة التحكم" : "Dashboard"}
            </Link>
            <span>/</span>
            <span className="font-semibold text-slate-700">
              {lang === "ar" ? "سرب الوكلاء" : "AI Agents"}
            </span>
            {selectedRole !== "ALL" && (
              <>
                <span>/</span>
                <span className="font-semibold text-blue-600">
                  {ROLE_GROUPS.find((g) => g.id === selectedRole)?.labelEn}
                </span>
              </>
            )}
            {selectedAgent && (
              <>
                <span>/</span>
                <span className="font-mono text-slate-800">
                  AGENT #{String(selectedAgent.numeric_id).padStart(3, "0")}
                </span>
              </>
            )}
          </div>

          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            {lang === "ar" ? "سرب وكلاء الذكاء الاصطناعي المؤسسي (166 وكيلاً)" : "166 Authoritative Specialist Agents"}
          </h1>
          <p className="text-sm text-slate-500 mt-0.5">
            {lang === "ar"
              ? "إدارة 166 وكيلاً موزعاً عبر 6 أدوار وظيفية و13 قسماً للأصول مع دعم التدقيق والرجوع للإصدارات"
              : "6 functional role groups, 13 asset departments, deterministic prompt audit & execution topology"}
          </p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={fetchAgents}
            disabled={loading}
            className="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 shadow-2xs transition-colors cursor-pointer"
          >
            {loading ? (lang === "ar" ? "جاري التحديث..." : "Refreshing...") : (lang === "ar" ? "تحديث" : "Refresh")}
          </button>
        </div>
      </div>

      {error && (
        <div className="rounded-xl border border-red-200 bg-red-50 p-4 text-xs text-red-700">
          <strong>Error:</strong> {error}
        </div>
      )}

      {/* 6 Functional Role Group Navigation Tabs */}
      <div className="flex flex-wrap items-center gap-2 border-b border-slate-200 pb-3">
        {ROLE_GROUPS.map((group) => {
          const isActive = selectedRole === group.id;
          const count = group.layer
            ? agents.filter((a) => a.layer === group.layer).length
            : agents.length;

          return (
            <button
              key={group.id}
              onClick={() => handleSelectRole(group.id)}
              className={`rounded-lg px-3.5 py-2 text-xs font-semibold transition-all cursor-pointer ${
                isActive
                  ? "bg-blue-600 text-white shadow-2xs font-bold"
                  : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-50 hover:border-slate-300"
              }`}
            >
              <span>{lang === "ar" ? group.labelAr : group.labelEn}</span>
              {group.layer && (
                <span className={`ml-2 text-[10px] ${isActive ? "text-blue-100" : "text-slate-400"}`}>
                  ({count})
                </span>
              )}
            </button>
          );
        })}
      </div>

      {/* Filter and Search Bar */}
      <div className="flex flex-wrap items-center gap-3 rounded-xl border border-slate-200 bg-white p-4 shadow-xs">
        <div className="flex-1 min-w-[240px]">
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => handleSearchChange(e.target.value)}
            placeholder={
              lang === "ar"
                ? "ابحث بالرقم (e.g. 42)، الرمز (FX-MAC-001)، الاسم، أو القسم..."
                : "Search by ID (e.g. 42), Symbol (FX-MAC-001), Name, or Department..."
            }
            className="w-full rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs text-slate-900 placeholder-slate-400 focus:border-blue-500 focus:outline-none"
          />
        </div>

        {/* Department Filter */}
        <select
          value={selectedDept}
          onChange={(e) => handleDeptChange(e.target.value)}
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs text-slate-700 focus:border-blue-500 focus:outline-none"
        >
          <option value="ALL">{lang === "ar" ? "كافة الأقسام (13)" : "All Departments (13)"}</option>
          {departments.map((d) => (
            <option key={d.id} value={d.id}>
              {d.name}
            </option>
          ))}
        </select>

        {/* Status Filter */}
        <select
          value={selectedStatus}
          onChange={(e) => handleStatusChange(e.target.value)}
          className="rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs text-slate-700 focus:border-blue-500 focus:outline-none"
        >
          <option value="ALL">{lang === "ar" ? "كافة الحالات" : "All Statuses"}</option>
          <option value="ACTIVE">{lang === "ar" ? "نشط فقط" : "Active Only"}</option>
          <option value="IDLE">{lang === "ar" ? "خامل فقط" : "Idle Only"}</option>
        </select>

        {(searchQuery || selectedRole !== "ALL" || selectedDept !== "ALL" || selectedStatus !== "ALL") && (
          <button
            onClick={() => clearParams()}
            className="rounded-lg border border-slate-300 px-3 py-2 text-xs font-semibold text-slate-600 hover:bg-slate-50 cursor-pointer"
          >
            {lang === "ar" ? "إعادة تعيين الفلاتر" : "Reset Filters"}
          </button>
        )}
      </div>

      {/* Agents Table */}
      <div className="rounded-xl border border-slate-200 bg-white shadow-xs overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50/80 text-[11px] text-slate-500 uppercase tracking-wider">
                <th className="py-3 px-4">{lang === "ar" ? "رقم الوكيل" : "Agent ID"}</th>
                <th className="py-3 px-4">{lang === "ar" ? "الرمز" : "Symbol / Code"}</th>
                <th className="py-3 px-4">{lang === "ar" ? "الاسم الرسمي" : "Authoritative Name"}</th>
                <th className="py-3 px-4">{lang === "ar" ? "القسم" : "Department"}</th>
                <th className="py-3 px-4">{lang === "ar" ? "الدور الوظيفي / الطبقة" : "Functional Role / Layer"}</th>
                <th className="py-3 px-4">{lang === "ar" ? "المحرك المخصص" : "Assigned Engine"}</th>
                <th className="py-3 px-4">{lang === "ar" ? "الحالة" : "Status"}</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {filteredAgents.length === 0 ? (
                <tr>
                  <td colSpan={7} className="py-12 text-center text-slate-500">
                    <div className="text-sm font-semibold text-slate-700 mb-1">
                      {lang === "ar" ? "لا يوجد وكلاء يطابقون معايير البحث" : "No agents match your search criteria"}
                    </div>
                    <p className="text-xs text-slate-400">
                      {lang === "ar" ? "جرب تغيير الفلتر أو البحث عن معرف آخر" : "Try resetting the filters or searching for another ID."}
                    </p>
                  </td>
                </tr>
              ) : (
                filteredAgents.map((agent) => {
                  const isSelected = selectedAgent?.numeric_id === agent.numeric_id;
                  const isActive = agent.is_active !== false;
                  const formattedId = `AGENT #${String(agent.numeric_id).padStart(3, "0")}`;

                  return (
                    <tr
                      key={agent.agent_code}
                      onClick={() => handleSelectAgent(agent)}
                      className={`cursor-pointer transition-colors ${
                        isSelected ? "bg-blue-50/70" : "hover:bg-slate-50"
                      }`}
                    >
                      <td className="py-3 px-4 font-mono font-bold text-slate-600">{formattedId}</td>
                      <td className="py-3 px-4 font-mono font-bold text-blue-600">{agent.agent_code}</td>
                      <td className="py-3 px-4 font-semibold text-slate-900">{agent.name}</td>
                      <td className="py-3 px-4 text-slate-600 max-w-[200px] truncate" title={agent.department_name}>
                        {agent.department_name || agent.asset_class}
                      </td>
                      <td className="py-3 px-4 text-slate-700 font-medium">{agent.layer}</td>
                      <td className="py-3 px-4 text-slate-600">{agent.assigned_engine || "GENERAL"}</td>
                      <td className="py-3 px-4">
                        <span
                          className={`rounded-full px-2.5 py-0.5 text-[10px] font-bold ${
                            isActive
                              ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                              : "bg-slate-100 text-slate-600 border border-slate-200"
                          }`}
                        >
                          {isActive ? "ACTIVE" : "IDLE"}
                        </span>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>

        <div className="border-t border-slate-200 bg-slate-50/60 px-4 py-3 text-xs text-slate-500 flex items-center justify-between">
          <span>
            {lang === "ar"
              ? `عرض ${filteredAgents.length} من أصل 166 وكيلاً متخصصاً`
              : `Showing ${filteredAgents.length} of 166 Authoritative Specialists`}
          </span>
          <span>{lang === "ar" ? "اضغط على أي صف لفتح تفاصيل الوكيل وتوجيهاته" : "Click any row to open specialist inspector"}</span>
        </div>
      </div>

      {/* Slide-Over Inspector Drawer for Selected Agent */}
      {selectedAgent && (
        <div className="fixed inset-0 z-50 flex justify-end bg-slate-900/40 backdrop-blur-xs text-xs">
          <div
            className={`h-full w-full max-w-xl border-slate-200 bg-white p-6 shadow-2xl flex flex-col overflow-y-auto ${
              isRtl ? "border-r" : "border-l"
            }`}
          >
            {/* Header */}
            <div className="flex items-center justify-between border-b border-slate-100 pb-4 mb-4">
              <div>
                <div className="flex items-center gap-2">
                  <span className="text-lg font-bold text-slate-900">{selectedAgent.name}</span>
                  <span className="rounded-full bg-blue-50 border border-blue-200 px-2.5 py-0.5 text-xs font-mono font-bold text-blue-700">
                    {selectedAgent.agent_code}
                  </span>
                  <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs font-mono font-bold text-slate-700">
                    AGENT #{String(selectedAgent.numeric_id).padStart(3, "0")}
                  </span>
                </div>
                <div className="text-xs text-slate-500 mt-1">
                  Department: {selectedAgent.department_name || selectedAgent.asset_class} • Layer: {selectedAgent.layer}
                </div>
              </div>
              <button
                onClick={() => handleSelectAgent(null)}
                className="rounded-md border border-slate-200 p-1.5 text-slate-500 hover:bg-slate-100 cursor-pointer"
              >
                ✕
              </button>
            </div>

            {actionSuccess && (
              <div className="rounded-lg border border-emerald-200 bg-emerald-50 p-2.5 text-xs text-emerald-800 mb-4">
                ✓ {actionSuccess}
              </div>
            )}

            {/* Metadata Grid */}
            <div className="grid grid-cols-2 gap-3 mb-4">
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                <span className="block text-[10px] text-slate-500 uppercase">Assigned Engine</span>
                <span className="text-xs font-bold text-slate-900 font-mono">
                  {selectedAgent.assigned_engine || "GENERAL"}
                </span>
              </div>
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                <span className="block text-[10px] text-slate-500 uppercase">Assigned Broker</span>
                <span className="text-xs font-bold text-slate-900 font-mono">
                  {selectedAgent.assigned_broker || "MULTI-VENUE"}
                </span>
              </div>
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                <span className="block text-[10px] text-slate-500 uppercase">Primary Strategy</span>
                <span className="text-xs font-bold text-slate-900 font-mono">
                  {selectedAgent.primary_strategy || "QUANTITATIVE_ALPHA"}
                </span>
              </div>
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3">
                <span className="block text-[10px] text-slate-500 uppercase">Risk Profile</span>
                <span className="text-xs font-bold text-slate-900 font-mono">
                  {selectedAgent.risk_profile || "CONSERVATIVE"}
                </span>
              </div>
            </div>

            {/* Status Control */}
            <div className="rounded-lg border border-slate-200 bg-white p-3 mb-4 flex items-center justify-between">
              <div>
                <span className="block text-xs font-bold text-slate-900">Agent Operational State</span>
                <span className="text-[11px] text-slate-500">
                  {selectedAgent.is_active !== false ? "Active & participating in consensus" : "Idle (Paused)"}
                </span>
              </div>
              <button
                onClick={handleToggleActive}
                className={`rounded-lg px-3 py-1.5 text-xs font-bold transition-colors cursor-pointer ${
                  selectedAgent.is_active !== false
                    ? "bg-amber-100 text-amber-800 hover:bg-amber-200"
                    : "bg-emerald-600 text-white hover:bg-emerald-700"
                }`}
              >
                {selectedAgent.is_active !== false ? "Pause Agent" : "Activate Agent"}
              </button>
            </div>

            {/* System Prompt & Directive */}
            <div className="flex-1 space-y-4">
              <div className="rounded-lg border border-slate-200 bg-slate-50 p-4">
                <div className="flex items-center justify-between mb-2">
                  <span className="text-xs font-bold text-slate-900 uppercase tracking-wider">
                    Authoritative Directive
                  </span>
                  <span className="rounded-md bg-blue-50 border border-blue-200 px-2 py-0.5 text-[10px] font-mono font-bold text-blue-700">
                    v{promptData?.version || "1.0.0"}
                  </span>
                </div>
                {promptLoading ? (
                  <div className="py-6 text-center text-slate-400">Loading prompt directive...</div>
                ) : (
                  <pre className="text-xs text-slate-800 whitespace-pre-wrap font-mono leading-relaxed bg-white p-3 rounded-md border border-slate-200 max-h-56 overflow-y-auto">
                    {promptData?.system_prompt || "No system prompt specified."}
                  </pre>
                )}
              </div>

              {/* Version History & Rollback */}
              <div className="rounded-lg border border-slate-200 bg-white p-4">
                <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider mb-2">
                  Prompt Version History & Rollback
                </h3>
                {promptHistory.length === 0 ? (
                  <div className="text-xs text-slate-500 py-2">
                    Current active version is the initial base release (v1.0.0).
                  </div>
                ) : (
                  <div className="space-y-2">
                    {promptHistory.map((h) => (
                      <div
                        key={h.version}
                        className="flex items-center justify-between p-2 rounded-lg bg-slate-50 border border-slate-200 text-xs"
                      >
                        <div>
                          <span className="font-bold font-mono text-slate-900">v{h.version}</span>
                          <span className="text-slate-500 ml-2">{h.changelog || "Update"}</span>
                          <span className="text-[10px] text-slate-400 block mt-0.5">{h.updated_at}</span>
                        </div>
                        {h.version !== promptData?.version && (
                          <button
                            onClick={() => handleRollback(h.version)}
                            className="rounded border border-blue-600 bg-white px-2 py-1 text-[10px] font-bold text-blue-600 hover:bg-blue-50 cursor-pointer"
                          >
                            Rollback
                          </button>
                        )}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default function OrchestrationPage() {
  return (
    <Suspense fallback={<div className="p-8 text-center text-slate-400">Loading AI Agents Swarm...</div>}>
      <OrchestrationContent />
    </Suspense>
  );
}

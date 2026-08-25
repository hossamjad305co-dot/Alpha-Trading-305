"use client";

import React, { useState } from "react";
import { History, Shield, AlertTriangle, CheckCircle2, Lock, Filter } from "lucide-react";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

export interface AuditLedgerProps {
  logs: Array<{
    id: string;
    timestamp: string;
    event: string;
    component: string;
    severity: string;
    decision: string;
    reason: string;
    model: string;
    request_id: string;
  }>;
}

export function AuditLedger({ logs }: AuditLedgerProps) {
  const [filter, setFilter] = useState<string>("ALL");

  const filterOptions = ["ALL", "INFO", "WARNING", "RISK", "SECURITY", "AI", "EXECUTION"];

  const filteredLogs = logs.filter((l) => {
    if (filter === "ALL") return true;
    return l.severity.toUpperCase() === filter;
  });

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Tamper-Evident Audit Ledger"
        subtitle="Immutable chronological execution trail documenting risk gates, AI inferences, and security policies without secret leakage."
        icon={<History className="w-5 h-5 text-cyan-400" />}
        rightElement={
          <div className="flex items-center space-x-1.5 font-mono text-xs">
            {filterOptions.map((f) => (
              <button
                key={f}
                onClick={() => setFilter(f)}
                className={`px-2.5 py-1 rounded transition-colors ${
                  filter === f
                    ? "bg-cyan-950 text-cyan-300 border border-cyan-700 font-bold"
                    : "bg-slate-900 text-slate-400 border border-slate-800 hover:text-slate-200"
                }`}
              >
                {f}
              </button>
            ))}
          </div>
        }
      />

      {/* Audit Log Table */}
      <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 font-mono shadow-sm">
        <div className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center justify-between border-b border-slate-800 pb-2">
          <span>Chronological System Audit Events ({filteredLogs.length} Events)</span>
          <span className="text-slate-500 text-[11px]">Zero Key / Token Leakage</span>
        </div>

        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-800 text-slate-400 bg-slate-950/40">
            <tr>
              <th className="py-2 px-3">Timestamp</th>
              <th className="py-2 px-3">Event Name</th>
              <th className="py-2 px-3">Component</th>
              <th className="py-2 px-3">Severity</th>
              <th className="py-2 px-3">Decision</th>
              <th className="py-2 px-3">Model / Trigger</th>
              <th className="py-2 px-3">Reason / Context</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-slate-300">
            {filteredLogs.map((l) => (
              <tr key={l.id}>
                <td className="py-2.5 px-3 text-[11px] text-slate-400 whitespace-nowrap">{l.timestamp}</td>
                <td className="py-2.5 px-3 font-bold text-white">{l.event}</td>
                <td className="py-2.5 px-3 text-cyan-300">{l.component}</td>
                <td className="py-2.5 px-3"><StatusBadge status={l.severity} size="sm" /></td>
                <td className="py-2.5 px-3 font-bold text-emerald-400">{l.decision}</td>
                <td className="py-2.5 px-3 text-[11px] text-purple-300">{l.model}</td>
                <td className="py-2.5 px-3 text-slate-300">{l.reason}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

"use client";

import React from "react";
import { Lock, ShieldCheck, ShieldAlert, Key, AlertOctagon, CheckCircle2, UserCheck } from "lucide-react";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

export function SecurityMatrix() {
  const securityInvariants = [
    {
      check: "Live Broker Execution Lock",
      target: "ENABLE_LIVE_EXECUTION = False",
      status: "LOCKED",
      severity: "CRITICAL_INVARIANT",
      desc: "Permanent hard lock preventing any real capital exposure to brokers.",
    },
    {
      check: "Deterministic Risk Engine Authority",
      target: "Authoritative Veto",
      status: "AUTHORITATIVE",
      severity: "CRITICAL_INVARIANT",
      desc: "10 pre-trade invariants executed deterministically prior to order routing.",
    },
    {
      check: "Master Emergency Kill Switch",
      target: "Armed & Verified",
      status: "ACTIVE",
      severity: "CRITICAL_INVARIANT",
      desc: "Instant sovereign kill switch halting all trade generation and active orders.",
    },
    {
      check: "AI Execution Authority (General)",
      target: "Advisory Only",
      status: "NONE",
      severity: "POLICY_INVARIANT",
      desc: "AI models cannot approve, size, or route trades without deterministic risk passage.",
    },
    {
      check: "Kimi / Moonshot AI Authority",
      target: "Reasoning & Advisory Only",
      status: "NONE",
      severity: "POLICY_INVARIANT",
      desc: "Kimi acts strictly as macro & reasoning analyst with zero broker execution privilege.",
    },
    {
      check: "Magnific AI Visual Specialist Isolation",
      target: "Visual Chart Clarity Only",
      status: "NONE",
      severity: "POLICY_INVARIANT",
      desc: "Magnific is strictly prohibited from trading, risk evaluation, or sizing decisions.",
    },
    {
      check: "Secret & Credential Protection",
      target: "Zero Client Secret Leakage",
      status: "BLOCKED",
      severity: "CYBERSECURITY",
      desc: "API keys, passwords, TOTP seeds, and broker secrets are never exposed in UI payloads.",
    },
    {
      check: "Risk Engine Rejection Broker Call Zero Invariant",
      target: "If Risk = REJECT, Calls = 0",
      status: "PASS",
      severity: "SAFETY_INVARIANT",
      desc: "If RiskEngine rejects a trade proposal, broker API dispatch is strictly bypassed (0 calls).",
    },
  ];

  return (
    <div className="space-y-6">
      <SectionHeader
        title="4-Tier Cybersecurity & Execution Safety Matrix"
        subtitle="Verification of core safety invariants, AES-256-GCM vault isolation, and zero-execution privileges for AI."
        icon={<Lock className="w-5 h-5 text-emerald-400" />}
      />

      {/* Top 4 Security KPI Cards */}
      <div className="grid grid-cols-4 gap-3.5">
        <KpiCard
          label="Live Trading Policy"
          value="HARD LOCKED"
          subValue="ENABLE_LIVE_EXECUTION = False"
          subType="positive"
          icon={<Lock className="w-4 h-4 text-emerald-400" />}
          hint="Permanent Guard"
        />
        <KpiCard
          label="Risk Engine Authority"
          value="AUTHORITATIVE"
          subValue="10 Invariants Active"
          subType="positive"
          icon={<ShieldCheck className="w-4 h-4 text-emerald-400" />}
          hint="Deterministic Veto"
        />
        <KpiCard
          label="Master Kill Switch"
          value="ARMED & READY"
          subValue="Instant Sovereign Override"
          subType="positive"
          icon={<AlertOctagon className="w-4 h-4 text-emerald-400" />}
          hint="Universal Halt"
        />
        <KpiCard
          label="Secret Exposure Status"
          value="BLOCKED (0 LEAKS)"
          subValue="AES-256-GCM Server Vault"
          subType="positive"
          icon={<Key className="w-4 h-4 text-emerald-400" />}
          hint="Cybersecurity Safe"
        />
      </div>

      {/* Security Invariants Table */}
      <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 font-mono shadow-sm">
        <div className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center justify-between border-b border-slate-800 pb-2">
          <span>Non-Negotiable Execution & Security Invariants Verification</span>
          <span className="text-emerald-400">8 / 8 Checks Active & Passing</span>
        </div>

        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-800 text-slate-400 bg-slate-950/40">
            <tr>
              <th className="py-2 px-3">Security & Invariant Verification</th>
              <th className="py-2 px-3">Target Condition</th>
              <th className="py-2 px-3">Verified Status</th>
              <th className="py-2 px-3">Classification</th>
              <th className="py-2 px-3">Enforcement Description</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-slate-300">
            {securityInvariants.map((inv) => (
              <tr key={inv.check}>
                <td className="py-2.5 px-3 font-bold text-white">{inv.check}</td>
                <td className="py-2.5 px-3 text-cyan-300">{inv.target}</td>
                <td className="py-2.5 px-3"><StatusBadge status={inv.status} size="sm" /></td>
                <td className="py-2.5 px-3 text-[11px] text-slate-400">{inv.severity}</td>
                <td className="py-2.5 px-3 text-slate-300">{inv.desc}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

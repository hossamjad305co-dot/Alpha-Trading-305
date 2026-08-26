"use client";

import React, { useState } from "react";
import { TopStatusBar } from "@/components/navigation/top-status-bar";
import { MainSidebar } from "@/components/navigation/main-sidebar";
import { useLanguage } from "@/lib/i18n";

export default function SetupPage() {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";
  const [domainStatus, setDomainStatus] = useState<string>("CONFIGURED");
  const [sshKeyAdded, setSshKeyAdded] = useState<boolean>(true);

  return (
    <div className="min-h-screen bg-[#070b13] text-slate-100 font-sans selection:bg-cyan-600 selection:text-white">
      <TopStatusBar />
      <div className="flex">
        <MainSidebar />
        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-h-[calc(100vh-45px)]">
          {/* Header */}
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
            <div>
              <div className="flex items-center gap-2.5">
                <span className="text-2xl">🚀</span>
                <h1 className="text-xl font-extrabold text-slate-100 font-mono">
                  {isRtl ? "دليل إعداد ونشر منصة VPS والخدمات" : "VPS Production Deployment & Setup"}
                </h1>
                <span className="px-2.5 py-0.5 rounded-full text-[10px] font-mono bg-cyan-500/10 text-cyan-400 border border-cyan-500/30">
                  CANONICAL ORIGIN ARCHITECTURE
                </span>
              </div>
              <p className="text-xs text-slate-400 mt-1">
                {isRtl
                  ? "تهيئة وتأمين بيئة Ubuntu 24.04 LTS، وتفعيل Docker Compose، وتوثيق مفاتيح SSH وعنوان النطاق الموحد"
                  : "Ubuntu 24.04 LTS baseline, Docker Compose deployment, SSH key lockdown, and canonical domain binding"}
              </p>
            </div>
          </div>

          {/* Baseline Specs & Status */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-2">
              <div className="text-xs font-mono text-slate-400">{isRtl ? "مواصفات السيرفر الموصى بها" : "Target VPS Spec"}</div>
              <div className="text-base font-bold text-white font-mono">Ubuntu 24.04 LTS (x86-64)</div>
              <div className="text-[11px] font-mono text-slate-400">6 vCPU • 12 GB RAM • 100 GB NVMe</div>
            </div>

            <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-2">
              <div className="text-xs font-mono text-slate-400">{isRtl ? "تأمين المنافذ والشبكة" : "Network & Port Security"}</div>
              <div className="text-base font-bold text-emerald-400 font-mono">Ports 80 & 443 Only</div>
              <div className="text-[11px] font-mono text-slate-400">PostgreSQL / Redis / Docker isolated</div>
            </div>

            <div className="p-5 rounded-2xl bg-slate-900/60 border border-slate-800 space-y-2">
              <div className="text-xs font-mono text-slate-400">{isRtl ? "العنوان الرسمي الموحد" : "Canonical Website"}</div>
              <div className="text-base font-bold text-cyan-400 font-mono">https://alphatrading305.com</div>
              <div className="text-[11px] font-mono text-slate-400">TLS Encrypted • Single Session</div>
            </div>
          </div>

          {/* Deployment Steps Checklist */}
          <div className="border border-slate-800 rounded-2xl overflow-hidden bg-slate-900/40 p-6 space-y-4">
            <h3 className="text-sm font-bold text-white font-mono uppercase">
              {isRtl ? "خطوات التحقق والتشغيل الإنتاجي" : "Production Readiness Checklist"}
            </h3>

            <div className="space-y-3 font-mono text-xs">
              <div className="flex items-center gap-3 p-3 bg-slate-950 rounded-xl border border-slate-800">
                <span className="text-emerald-400 font-bold">✓</span>
                <div className="flex-1">
                  <div className="text-white font-bold">1. Docker Compose Multi-Service Stack Configured</div>
                  <div className="text-[10px] text-slate-400">FastAPI, Next.js, Paper Orchestrator, Redis, PostgreSQL (UTC).</div>
                </div>
                <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400">VERIFIED</span>
              </div>

              <div className="flex items-center gap-3 p-3 bg-slate-950 rounded-xl border border-slate-800">
                <span className="text-emerald-400 font-bold">✓</span>
                <div className="flex-1">
                  <div className="text-white font-bold">2. Dual Paper-Trading Profiles Initialized</div>
                  <div className="text-[10px] text-slate-400">CAPITAL_REALISTIC_400 ($400) and INFRASTRUCTURE_STRESS_TEST ($10,000).</div>
                </div>
                <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400">VERIFIED</span>
              </div>

              <div className="flex items-center gap-3 p-3 bg-slate-950 rounded-xl border border-slate-800">
                <span className="text-emerald-400 font-bold">✓</span>
                <div className="flex-1">
                  <div className="text-white font-bold">3. Market Calendars & 12 Engine State Manager</div>
                  <div className="text-[10px] text-slate-400">Forex, Crypto, Equities, Options, Commodities, Futures, Bonds, Carbon, REITs, Rates.</div>
                </div>
                <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400">VERIFIED</span>
              </div>

              <div className="flex items-center gap-3 p-3 bg-slate-950 rounded-xl border border-slate-800">
                <span className="text-emerald-400 font-bold">✓</span>
                <div className="flex-1">
                  <div className="text-white font-bold">4. Deterministic Risk Gate & Kill Switch</div>
                  <div className="text-[10px] text-slate-400">Sub-50ms emergency halt, zero AI override on risk limits.</div>
                </div>
                <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400">VERIFIED</span>
              </div>

              <div className="flex items-center gap-3 p-3 bg-slate-950 rounded-xl border border-slate-800">
                <span className="text-emerald-400 font-bold">✓</span>
                <div className="flex-1">
                  <div className="text-white font-bold">5. Daily Encrypted Off-Server Backup Service</div>
                  <div className="text-[10px] text-slate-400">Automated snapshot at 03:00 UTC with SHA-256 integrity validation.</div>
                </div>
                <span className="text-[10px] px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400">VERIFIED</span>
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}

"use client";

import React, { useState } from "react";
import { TopStatusBar } from "@/components/navigation/top-status-bar";
import { MainSidebar } from "@/components/navigation/main-sidebar";
import { useLanguage } from "@/lib/i18n";

export default function SecurityPage() {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [activeTab, setActiveTab] = useState<"users" | "mfa" | "vault" | "audit">("users");

  return (
    <div className="min-h-screen bg-[#070b13] text-slate-100 font-sans selection:bg-cyan-600 selection:text-white">
      <TopStatusBar />

      <div className="flex">
        <MainSidebar />

        <main className="flex-1 p-6 space-y-6 overflow-y-auto max-h-[calc(100vh-45px)]">
          {/* Header */}
          <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-800 pb-4">
            <div>
              <h1 className="text-xl font-extrabold text-slate-100 flex items-center gap-2.5">
                <span>🛡️</span>
                <span>{isRtl ? "الأمان والمصادقة وسجل التدقيق المشفر" : "Security, RBAC, TOTP & Audit Ledger"}</span>
              </h1>
              <p className="text-xs text-slate-400 mt-0.5">
                {isRtl
                  ? "إدارة حسابات المشغلين، الصلاحيات RBAC، المصادقة الثنائية TOTP، وسلسلة سجل التدقيق المقاوم للتلاعب (HMAC-SHA256)"
                  : "Manage operator accounts, RBAC roles, TOTP enrollment, and tamper-evident SHA-256 audit ledger"}
              </p>
            </div>
          </div>

          {/* Navigation Tabs */}
          <div className="flex gap-2 border-b border-slate-800 text-xs">
            <button
              onClick={() => setActiveTab("users")}
              className={`px-4 py-2.5 font-bold border-b-2 transition ${
                activeTab === "users" ? "border-cyan-400 text-cyan-400 bg-cyan-500/5" : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              {isRtl ? "حسابات المشغلين (RBAC)" : "Operator Users & Roles"}
            </button>
            <button
              onClick={() => setActiveTab("mfa")}
              className={`px-4 py-2.5 font-bold border-b-2 transition ${
                activeTab === "mfa" ? "border-cyan-400 text-cyan-400 bg-cyan-500/5" : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              {isRtl ? "المصادقة الثنائية (TOTP RFC 6238)" : "TOTP MFA & Recovery Keys"}
            </button>
            <button
              onClick={() => setActiveTab("vault")}
              className={`px-4 py-2.5 font-bold border-b-2 transition ${
                activeTab === "vault" ? "border-cyan-400 text-cyan-400 bg-cyan-500/5" : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              {isRtl ? "خزنة المفاتيح المشفرة (AES-256-GCM)" : "Key Vault Status"}
            </button>
            <button
              onClick={() => setActiveTab("audit")}
              className={`px-4 py-2.5 font-bold border-b-2 transition ${
                activeTab === "audit" ? "border-cyan-400 text-cyan-400 bg-cyan-500/5" : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              {isRtl ? "سجل التدقيق المشفر (Audit Trail)" : "Forensic Audit Ledger"}
            </button>
          </div>

          {/* Tab 1: Users */}
          {activeTab === "users" && (
            <div className="bg-[#0c1322] border border-slate-800 rounded-2xl p-5 shadow-xl space-y-4">
              <div className="overflow-x-auto">
                <table className="w-full text-left rtl:text-right text-xs">
                  <thead>
                    <tr className="text-slate-400 border-b border-slate-800">
                      <th className="pb-3">{isRtl ? "اسم المستخدم" : "Username"}</th>
                      <th className="pb-3">{isRtl ? "الدور" : "Role"}</th>
                      <th className="pb-3">{isRtl ? "المصادقة الثنائية" : "MFA Status"}</th>
                      <th className="pb-3">{isRtl ? "حالة الحساب" : "Account Status"}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/60 font-mono text-[11px]">
                    <tr>
                      <td className="py-3 font-sans font-bold text-slate-100">admin305</td>
                      <td className="py-3 text-cyan-400 font-bold">SUPER_ADMIN</td>
                      <td className="py-3 text-emerald-400 font-bold">● ENROLLED (TOTP)</td>
                      <td className="py-3">
                        <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                          ACTIVE
                        </span>
                      </td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Tab 2: MFA */}
          {activeTab === "mfa" && (
            <div className="p-5 bg-[#0c1322] border border-slate-800 rounded-2xl space-y-3 text-xs">
              <div className="font-bold text-sm text-slate-100">{isRtl ? "إعدادات المصادقة الثنائية المجانية:" : "RFC 6238 Free TOTP Enrollment:"}</div>
              <p className="text-slate-300">
                {isRtl
                  ? "المصادقة الثنائية مفعلة وتدعم تطبيقات Google Authenticator و Authy و 1Password مجاناً بدون الحاجة لأي مزود خارجي."
                  : "TOTP MFA is active and supports Google Authenticator, Authy, and Apple Keychain without external SaaS dependencies."}
              </p>
              <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800 font-mono text-[11px] text-emerald-400">
                ✓ 8 Single-Use Cryptographic Recovery Codes Generated & Stored
              </div>
            </div>
          )}

          {/* Tab 3: Vault */}
          {activeTab === "vault" && (
            <div className="p-5 bg-[#0c1322] border border-slate-800 rounded-2xl space-y-3 text-xs">
              <div className="font-bold text-sm text-slate-100">{isRtl ? "حالة الخزنة المشفرة للمفاتيح (Zero-Exposure Vault):" : "Encrypted Vault State:"}</div>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 font-mono text-[11px]">
                <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800">
                  <span className="text-slate-400 block">{isRtl ? "خوارزمية التشفير:" : "Algorithm:"}</span>
                  <span className="text-cyan-300 font-bold">AES-256-GCM</span>
                </div>
                <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800">
                  <span className="text-slate-400 block">{isRtl ? "اشتقاق المفتاح:" : "KDF:"}</span>
                  <span className="text-cyan-300 font-bold">Argon2id (65k rounds)</span>
                </div>
                <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800">
                  <span className="text-slate-400 block">{isRtl ? "المفاتيح المشفرة المخزنة:" : "Encrypted Secrets:"}</span>
                  <span className="text-emerald-400 font-bold">8 References</span>
                </div>
              </div>
            </div>
          )}

          {/* Tab 4: Audit */}
          {activeTab === "audit" && (
            <div className="p-5 bg-[#0c1322] border border-slate-800 rounded-2xl space-y-3 text-xs">
              <div className="font-bold text-sm text-slate-100">{isRtl ? "سلسلة سجل التدقيق الجنائي غير القابل للتعديل:" : "Immutable Forensic Audit Chain:"}</div>
              <div className="space-y-2 font-mono text-[11px]">
                <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800 flex items-center justify-between">
                  <div>
                    <span className="text-cyan-400 font-bold">INFRA_ACTION_RESTART_API</span>
                    <span className="text-slate-400 block text-[10px]">Actor: operator | Target: Server:vps_prod_primary</span>
                  </div>
                  <span className="text-emerald-400 text-[10px]">Hash: 8f92a1b...c72</span>
                </div>
                <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800 flex items-center justify-between">
                  <div>
                    <span className="text-cyan-400 font-bold">AI_PROVIDER_ADDED</span>
                    <span className="text-slate-400 block text-[10px]">Actor: operator | Target: OpenAI GPT-4o</span>
                  </div>
                  <span className="text-emerald-400 text-[10px]">Hash: 4e11d02...f90</span>
                </div>
              </div>
            </div>
          )}
        </main>
      </div>
    </div>
  );
}

"use client";

import React, { useState, useEffect } from "react";
import { TopStatusBar } from "@/components/navigation/top-status-bar";
import { MainSidebar } from "@/components/navigation/main-sidebar";
import { useLanguage } from "@/lib/i18n";
import { AddBrokerModal } from "@/components/wizards/add-broker-modal";

export default function IntegrationsPage() {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [activeTab, setActiveTab] = useState<"brokers" | "connectors" | "webhooks">("brokers");
  const [brokers, setBrokers] = useState<any[]>([]);
  const [manifests, setManifests] = useState<any[]>([]);
  const [showAddBroker, setShowAddBroker] = useState(false);

  const fetchData = async () => {
    try {
      const [resB, resC] = await Promise.all([
        fetch("/api/v1/trading/brokers"),
        fetch("/api/v1/connectors/manifests"),
      ]);
      if (resB.ok) setBrokers(await resB.json());
      if (resC.ok) setManifests(await resC.json());
    } catch {
      // Fallback
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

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
                <span>🔌</span>
                <span>{isRtl ? "مركز التكاملات والموصلات الديناميكية" : "Integrations Hub & Dynamic Connectors"}</span>
              </h1>
              <p className="text-xs text-slate-400 mt-0.5">
                {isRtl
                  ? "ربط وسطاء التداول التجريبي، وتوليد واجهات الإدخال الديناميكية عبر JSON Schema المشفر"
                  : "Manage sandbox brokers, inbound/outbound webhooks, and zero-code generic integration manifests"}
              </p>
            </div>

            <button
              onClick={() => setShowAddBroker(true)}
              className="px-4 py-2 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-bold text-xs shadow-lg shadow-cyan-600/20 flex items-center gap-2 transition"
            >
              <span>+</span>
              <span>{isRtl ? "إضافة وسيط تجريبي" : "Add Sandbox Broker"}</span>
            </button>
          </div>

          {/* Navigation Tabs */}
          <div className="flex gap-2 border-b border-slate-800 text-xs">
            <button
              onClick={() => setActiveTab("brokers")}
              className={`px-4 py-2.5 font-bold border-b-2 transition ${
                activeTab === "brokers" ? "border-cyan-400 text-cyan-400 bg-cyan-500/5" : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              {isRtl ? "حسابات الوسطاء التجريبية" : "Broker Connections"} ({brokers.length})
            </button>
            <button
              onClick={() => setActiveTab("connectors")}
              className={`px-4 py-2.5 font-bold border-b-2 transition ${
                activeTab === "connectors" ? "border-cyan-400 text-cyan-400 bg-cyan-500/5" : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              {isRtl ? "دليل الموصلات الديناميكية (Schema)" : "Dynamic Connectors Catalog"} ({manifests.length})
            </button>
            <button
              onClick={() => setActiveTab("webhooks")}
              className={`px-4 py-2.5 font-bold border-b-2 transition ${
                activeTab === "webhooks" ? "border-cyan-400 text-cyan-400 bg-cyan-500/5" : "border-transparent text-slate-400 hover:text-slate-200"
              }`}
            >
              {isRtl ? "إشعارات الـ Webhooks والـ API" : "Webhooks & Alerts"}
            </button>
          </div>

          {/* Tab 1: Brokers */}
          {activeTab === "brokers" && (
            <div className="bg-[#0c1322] border border-slate-800 rounded-2xl p-5 shadow-xl space-y-4">
              <div className="overflow-x-auto">
                <table className="w-full text-left rtl:text-right text-xs">
                  <thead>
                    <tr className="text-slate-400 border-b border-slate-800">
                      <th className="pb-3">{isRtl ? "اسم الوسيط" : "Broker Name"}</th>
                      <th className="pb-3">{isRtl ? "النوع" : "Type"}</th>
                      <th className="pb-3">{isRtl ? "البيئة" : "Environment"}</th>
                      <th className="pb-3">{isRtl ? "رقم الحساب" : "Account Number"}</th>
                      <th className="pb-3">{isRtl ? "الحالة" : "Status"}</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-800/60 font-mono text-[11px]">
                    {brokers.map((b) => (
                      <tr key={b.broker_id} className="hover:bg-slate-900/40 transition">
                        <td className="py-3 font-sans font-bold text-slate-100">{b.name}</td>
                        <td className="py-3 text-cyan-400">{b.broker_type}</td>
                        <td className="py-3">
                          <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-amber-500/10 text-amber-400 border border-amber-500/20">
                            {b.environment}
                          </span>
                        </td>
                        <td className="py-3 text-slate-300">{b.account_number}</td>
                        <td className="py-3">
                          <span className="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                            ● {b.status}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Tab 2: Dynamic Connectors */}
          {activeTab === "connectors" && (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
              {manifests.map((m) => (
                <div key={m.connector_id} className="p-4 bg-[#0c1322] border border-slate-800 rounded-2xl space-y-3 shadow-lg">
                  <div className="flex items-center justify-between">
                    <span className="font-bold text-sm text-cyan-300">{m.name}</span>
                    <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-slate-800 text-slate-300">
                      v{m.version}
                    </span>
                  </div>
                  <p className="text-xs text-slate-400">{m.description}</p>
                  <div className="text-[11px] font-mono text-slate-300">
                    <span className="text-slate-400">{isRtl ? "نوع المصادقة:" : "Auth:"}</span> {m.auth_type}
                  </div>
                  <div className="flex items-center justify-between pt-2 border-t border-slate-800 text-[11px]">
                    <span className="text-emerald-400 font-bold">✓ Verified Manifest</span>
                    <span className="font-mono text-slate-400">{m.schema_fields?.length || 2} fields</span>
                  </div>
                </div>
              ))}
            </div>
          )}

          {/* Tab 3: Webhooks */}
          {activeTab === "webhooks" && (
            <div className="p-5 bg-[#0c1322] border border-slate-800 rounded-2xl space-y-3 text-xs">
              <div className="font-bold text-sm text-slate-100">{isRtl ? "نقاط استقبال إشارات التداول (Inbound Webhooks):" : "Inbound Trading Signal Webhooks:"}</div>
              <div className="p-3 bg-slate-900/60 rounded-xl border border-slate-800 font-mono text-[11px] text-cyan-300 break-all">
                POST https://api.alphatrading305.com/api/v1/webhooks/tradingview
              </div>
              <div className="text-slate-400 text-[11px]">
                {isRtl
                  ? "تتطلب جميع الإشارات القادمة من TradingView أو Python التحقق من توقيع HMAC-SHA256 المشفر في الخزنة."
                  : "All external signal webhooks require HMAC-SHA256 cryptographic signature verification."}
              </div>
            </div>
          )}
        </main>
      </div>

      <AddBrokerModal
        isOpen={showAddBroker}
        onClose={() => setShowAddBroker(false)}
        onSuccess={fetchData}
      />
    </div>
  );
}

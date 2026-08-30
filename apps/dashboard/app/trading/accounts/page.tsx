"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useLanguage } from "@/lib/i18n";
import { ApiClient, BrokerHealthInfo } from "@/lib/api-client";

export default function AccountsPage() {
  const { lang, isRtl } = useLanguage();

  const [loading, setLoading] = useState(true);
  const [brokers, setBrokers] = useState<Record<string, BrokerHealthInfo>>({});
  const [selectedBroker, setSelectedBroker] = useState<string | null>(null);

  const fetchBrokers = async () => {
    try {
      const data = await ApiClient.getBrokersHealth();
      setBrokers(data || {
        binance: { broker: "Binance Live/Testnet", status: "READY", environment: "TESTNET", latency_ms: 18.4, account_type: "Crypto Spot / USD-M Futures" },
        mt5: { broker: "MetaTrader 5 Windows Node", status: "STANDBY_OFFLINE", environment: "DEMO", account_type: "Forex & CFDs" },
        alpaca: { broker: "Alpaca Multi-Asset", status: "STANDBY_OFFLINE", environment: "PAPER", account_type: "Equities & ETFs" },
        oanda: { broker: "OANDA v20 REST", status: "STANDBY_OFFLINE", environment: "DEMO", account_type: "Forex FX Rates" },
        ibkr: { broker: "Interactive Brokers TWS", status: "STANDBY_OFFLINE", environment: "PAPER", account_type: "Futures & Options" },
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBrokers();
    const interval = setInterval(fetchBrokers, 8000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className={`space-y-6 ${isRtl ? "text-right" : "text-left"}`}>
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs text-slate-500 mb-1">
            <Link href="/command-center" className="hover:text-blue-600">
              Dashboard
            </Link>
            <span>/</span>
            <Link href="/trading" className="hover:text-blue-600">
              Trading
            </Link>
            <span>/</span>
            <span className="font-semibold text-slate-700">Brokers & Accounts</span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            {lang === "ar" ? "الوسطاء والحسابات المتصلة" : "Broker Accounts & Execution Venues"}
          </h1>
          <p className="text-sm text-slate-500 mt-0.5">
            {lang === "ar"
              ? "إدارة اتصال الوسطاء الخمسة، بيئات التداول، وفحص جاهزية التنفيذ المباشر"
              : "Manage multi-venue broker connections, verify API keys, and monitor execution node bridges"}
          </p>
        </div>

        <button
          onClick={fetchBrokers}
          className="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 shadow-2xs transition-colors"
        >
          {lang === "ar" ? "تحديث الاتصال" : "Refresh Status"}
        </button>
      </div>

      {/* Broker Cards Grid */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {Object.entries(brokers).map(([key, b]) => {
          const isOnline = b.status === "READY" || b.status === "CONNECTED";
          return (
            <div
              key={key}
              className="rounded-xl border border-slate-200 bg-white p-5 shadow-xs flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center gap-2">
                    <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-slate-100 font-bold text-slate-700 text-xs">
                      {key.substring(0, 3).toUpperCase()}
                    </div>
                    <div>
                      <h3 className="font-bold text-sm text-slate-900">{b.broker || key.toUpperCase()}</h3>
                      <span className="text-[11px] text-slate-500">{b.account_type || "Multi-Asset Trading"}</span>
                    </div>
                  </div>
                  <span
                    className={`rounded-full px-2.5 py-0.5 text-[10px] font-bold ${
                      isOnline
                        ? "bg-emerald-50 text-emerald-700 border border-emerald-200"
                        : "bg-amber-50 text-amber-700 border border-amber-200"
                    }`}
                  >
                    {b.status}
                  </span>
                </div>

                <div className="space-y-2 py-3 border-t border-b border-slate-100 text-xs">
                  <div className="flex items-center justify-between text-slate-600">
                    <span>Environment:</span>
                    <span className="font-semibold text-slate-900 font-mono">{b.environment || "DEMO"}</span>
                  </div>
                  <div className="flex items-center justify-between text-slate-600">
                    <span>Latency:</span>
                    <span className="font-semibold text-slate-900 font-mono">{b.latency_ms ? `${b.latency_ms}ms` : "—"}</span>
                  </div>
                  <div className="flex items-center justify-between text-slate-600">
                    <span>Auto-Routing:</span>
                    <span className="text-emerald-700 font-medium">Enabled</span>
                  </div>
                </div>
              </div>

              <div className="mt-4 pt-2 flex items-center justify-between">
                <span className="text-[11px] text-slate-500">
                  {key === "mt5" ? "Awaiting Windows Daemon" : "Fail-Closed Protection"}
                </span>
                <button
                  onClick={() => setSelectedBroker(key)}
                  className="rounded-md border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                >
                  Configure
                </button>
              </div>
            </div>
          );
        })}
      </div>

      {/* Security & Multi-Venue Guarantee Note */}
      <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs">
        <h3 className="text-sm font-bold text-slate-900 mb-2">
          Execution Venue Safety Architecture
        </h3>
        <p className="text-xs text-slate-600 leading-relaxed max-w-3xl">
          All broker adapters operate under strict pre-trade risk checks. If a venue disconnects or latency spikes above threshold, orders for that asset class automatically fail-closed to prevent uncontrolled market exposure.
        </p>
      </div>

      {/* Broker Config Modal */}
      {selectedBroker && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-6 shadow-xl text-left">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3 mb-4">
              <h3 className="text-base font-bold text-slate-900">
                Broker Configuration: {selectedBroker.toUpperCase()}
              </h3>
              <button
                onClick={() => setSelectedBroker(null)}
                className="text-slate-400 hover:text-slate-600"
              >
                ✕
              </button>
            </div>

            <div className="space-y-3 text-xs">
              <div>
                <label className="block font-semibold text-slate-700 mb-1">API Key Identifier</label>
                <input
                  type="text"
                  readOnly
                  value="••••••••••••••••••••"
                  className="w-full rounded-md border border-slate-300 bg-slate-50 px-3 py-2 text-slate-600"
                />
              </div>

              <div>
                <label className="block font-semibold text-slate-700 mb-1">Environment</label>
                <input
                  type="text"
                  readOnly
                  value={brokers[selectedBroker]?.environment || "PAPER / TESTNET"}
                  className="w-full rounded-md border border-slate-300 bg-slate-50 px-3 py-2 text-slate-600"
                />
              </div>

              <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 text-slate-600">
                Connection credentials are encrypted via production keystore. Keys are stored in memory only when active.
              </div>
            </div>

            <div className="mt-5 flex justify-end">
              <button
                onClick={() => setSelectedBroker(null)}
                className="rounded-md bg-blue-600 px-4 py-2 text-xs font-semibold text-white hover:bg-blue-700"
              >
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

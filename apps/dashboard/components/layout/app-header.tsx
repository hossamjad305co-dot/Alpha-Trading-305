"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useLanguage } from "@/lib/i18n";
import { ApiClient } from "@/lib/api-client";

export function AppHeader() {
  const pathname = usePathname();
  const { lang, setLang, isRtl } = useLanguage();

  const [backendHealthy, setBackendHealthy] = useState<boolean>(true);
  const [killSwitchActive, setKillSwitchActive] = useState<boolean>(false);
  const [isEmergencyModalOpen, setIsEmergencyModalOpen] = useState<boolean>(false);
  const [emergencyReason, setEmergencyReason] = useState<string>("");
  const [isProcessingHalt, setIsProcessingHalt] = useState<boolean>(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState<boolean>(false);

  const fetchStatus = async () => {
    try {
      const telemetry = await ApiClient.getOverviewTelemetry();
      if (telemetry) {
        setKillSwitchActive(!!telemetry.status_bar?.kill_switch_active);
        setBackendHealthy(telemetry.status_bar?.backend_status === "HEALTHY");
      }
    } catch {
      setBackendHealthy(false);
    }
  };

  useEffect(() => {
    fetchStatus();
    const interval = setInterval(fetchStatus, 8000);
    return () => clearInterval(interval);
  }, []);

  const handleTriggerEmergencyHalt = async () => {
    setIsProcessingHalt(true);
    try {
      const res = await ApiClient.tripKillSwitch(emergencyReason || "MANUAL_OPERATOR_HALT");
      if (res.success) {
        setKillSwitchActive(true);
        setIsEmergencyModalOpen(false);
        setEmergencyReason("");
      }
    } finally {
      setIsProcessingHalt(false);
      fetchStatus();
    }
  };

  const navItems = [
    { label: "Dashboard", labelAr: "لوحة التحكم", path: "/command-center" },
    { label: "Trading", labelAr: "التداول", path: "/trading" },
    { label: "AI Agents", labelAr: "الوكلاء الذكية", path: "/orchestration" },
    { label: "Intelligence", labelAr: "الذكاء والتحليل", path: "/intelligence" },
    { label: "Brokers & Accounts", labelAr: "الوسطاء والحسابات", path: "/trading/accounts" },
    { label: "Operations", labelAr: "العمليات والطوارئ", path: "/live-trading" },
    { label: "Reports", labelAr: "التقارير", path: "/reports" },
    { label: "Settings", labelAr: "الإعدادات", path: "/settings" },
  ];

  return (
    <header className="sticky top-0 z-40 w-full border-b border-slate-200 bg-white shadow-xs">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8 h-16">
        {/* Left: Brand Identity */}
        <div className="flex items-center gap-6">
          <Link href="/command-center" className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-blue-600 font-mono text-sm font-bold text-white shadow-xs">
              305
            </div>
            <div className="flex flex-col">
              <div className="flex items-center gap-1.5">
                <span className="text-sm font-bold tracking-tight text-slate-900">
                  ALPHA TRADING
                </span>
                <span className="rounded bg-slate-100 px-1.5 py-0.5 text-[10px] font-semibold text-slate-600">
                  v1.0
                </span>
              </div>
              <span className="text-[10px] text-slate-500 font-medium hidden sm:block">
                AI Trading Operations Platform
              </span>
            </div>
          </Link>

          {/* Desktop Navigation */}
          <nav className="hidden lg:flex items-center gap-1">
            {navItems.map((item) => {
              const isActive =
                pathname === item.path ||
                (item.path === "/command-center" && pathname === "/") ||
                (item.path === "/trading" && pathname.startsWith("/trading") && pathname !== "/trading/accounts");

              return (
                <Link
                  key={item.path}
                  href={item.path}
                  className={`rounded-md px-3 py-2 text-xs font-medium transition-colors ${
                    isActive
                      ? "bg-blue-50 text-blue-700 font-semibold"
                      : "text-slate-600 hover:bg-slate-50 hover:text-slate-900"
                  }`}
                >
                  {lang === "ar" ? item.labelAr : item.label}
                </Link>
              );
            })}
          </nav>
        </div>

        {/* Right: Controls & Emergency Button */}
        <div className="flex items-center gap-3">
          {/* Status Badge */}
          <div className="hidden sm:flex items-center gap-1.5 rounded-full bg-slate-50 border border-slate-200 px-2.5 py-1 text-xs text-slate-600">
            <span
              className={`h-2 w-2 rounded-full ${
                backendHealthy ? "bg-emerald-500" : "bg-amber-500"
              }`}
            ></span>
            <span className="font-medium text-[11px]">
              {backendHealthy ? "System Ready" : "Degraded"}
            </span>
          </div>

          {/* Language Switcher */}
          <button
            onClick={() => setLang(lang === "en" ? "ar" : "en")}
            className="rounded-md border border-slate-200 bg-white px-2.5 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50 transition-colors shadow-2xs"
            title="Switch Language"
          >
            {lang === "en" ? "العربية (AR)" : "English (EN)"}
          </button>

          {/* Emergency Halt Button */}
          <button
            onClick={() => setIsEmergencyModalOpen(true)}
            className={`rounded-md px-3 py-1.5 text-xs font-semibold transition-colors shadow-2xs ${
              killSwitchActive
                ? "bg-red-600 text-white animate-pulse"
                : "bg-red-50 text-red-700 border border-red-200 hover:bg-red-100"
            }`}
          >
            {killSwitchActive ? "HALTED" : "Emergency Halt"}
          </button>

          {/* Mobile Menu Button */}
          <button
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            className="lg:hidden rounded-md p-1.5 text-slate-600 hover:bg-slate-100"
            aria-label="Toggle Navigation Menu"
          >
            <svg className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              {mobileMenuOpen ? (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
              ) : (
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
              )}
            </svg>
          </button>
        </div>
      </div>

      {/* Mobile Navigation Dropdown */}
      {mobileMenuOpen && (
        <div className="lg:hidden border-t border-slate-200 bg-white px-4 py-3 space-y-1 shadow-md">
          {navItems.map((item) => {
            const isActive =
              pathname === item.path ||
              (item.path === "/command-center" && pathname === "/");

            return (
              <Link
                key={item.path}
                href={item.path}
                onClick={() => setMobileMenuOpen(false)}
                className={`block rounded-md px-3 py-2 text-sm font-medium ${
                  isActive
                    ? "bg-blue-50 text-blue-700 font-semibold"
                    : "text-slate-700 hover:bg-slate-50"
                }`}
              >
                {lang === "ar" ? item.labelAr : item.label}
              </Link>
            );
          })}
        </div>
      )}

      {/* Emergency Halt Modal */}
      {isEmergencyModalOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/50 backdrop-blur-xs p-4">
          <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-6 shadow-xl text-left">
            <div className="flex items-center gap-3 mb-3">
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-red-100 text-red-600 font-bold">
                ⚠️
              </div>
              <div>
                <h3 className="text-base font-bold text-slate-900">
                  Confirm Emergency Circuit Breaker
                </h3>
                <p className="text-xs text-slate-500">
                  Immediate pre-trade proposal rejection & halt
                </p>
              </div>
            </div>

            <p className="text-sm text-slate-600 mb-4 leading-relaxed">
              Activating the Master Kill Switch will immediately stop automated trade execution across all 12 market engines.
            </p>

            <div className="mb-4">
              <label className="block text-xs font-semibold text-slate-700 mb-1">
                Reason for Emergency Halt:
              </label>
              <input
                type="text"
                value={emergencyReason}
                onChange={(e) => setEmergencyReason(e.target.value)}
                placeholder="e.g. Manual operator halt / Volatility spike"
                className="w-full rounded-md border border-slate-300 px-3 py-2 text-sm text-slate-900 placeholder-slate-400 focus:border-blue-500 focus:outline-none"
              />
            </div>

            <div className="flex items-center justify-end gap-2 pt-3 border-t border-slate-100">
              <button
                onClick={() => setIsEmergencyModalOpen(false)}
                disabled={isProcessingHalt}
                className="rounded-md border border-slate-300 px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50"
              >
                Cancel
              </button>
              <button
                onClick={handleTriggerEmergencyHalt}
                disabled={isProcessingHalt}
                className="rounded-md bg-red-600 px-4 py-2 text-xs font-semibold text-white hover:bg-red-700 disabled:opacity-50"
              >
                {isProcessingHalt ? "Executing..." : "Confirm Emergency Halt"}
              </button>
            </div>
          </div>
        </div>
      )}
    </header>
  );
}

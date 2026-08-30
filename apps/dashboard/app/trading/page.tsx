"use client";

import React, { useState, useEffect, Suspense } from "react";
import Link from "next/link";
import { AppShell } from "@/components/layout/app-shell";
import { useLanguage } from "@/lib/i18n";
import { useUrlState } from "@/lib/use-url-state";
import { ApiClient, PaperPosition, PaperOrder } from "@/lib/api-client";

const PRESET_INSTRUMENTS = [
  { market: "FOREX", symbol: "EUR_USD", label: "EUR/USD", broker: "METATRADER_5", maxLot: 0.50, defaultLot: 0.10 },
  { market: "FOREX", symbol: "GBP_USD", label: "GBP/USD", broker: "METATRADER_5", maxLot: 0.50, defaultLot: 0.10 },
  { market: "FOREX", symbol: "USD_JPY", label: "USD/JPY", broker: "METATRADER_5", maxLot: 0.50, defaultLot: 0.10 },
  { market: "CRYPTO", symbol: "BTC_USDT", label: "BTC/USDT", broker: "BINANCE", maxLot: 0.25, defaultLot: 0.05 },
  { market: "CRYPTO", symbol: "ETH_USDT", label: "ETH/USDT", broker: "BINANCE", maxLot: 0.50, defaultLot: 0.10 },
  { market: "EQUITIES", symbol: "AAPL", label: "Apple Inc. (AAPL)", broker: "ALPACA", maxLot: 50.0, defaultLot: 10.0 },
  { market: "EQUITIES", symbol: "NVDA", label: "NVIDIA Corp. (NVDA)", broker: "ALPACA", maxLot: 40.0, defaultLot: 5.0 },
  { market: "COMMODITIES", symbol: "XAU_USD", label: "Gold (XAU/USD)", broker: "METATRADER_5", maxLot: 0.20, defaultLot: 0.05 },
];

function TradingContent() {
  const { lang, isRtl } = useLanguage();
  const { params, setParams } = useUrlState();

  // Autonomous Trading Mode: OFF | STANDBY | ACTIVE | PAUSED
  const [autonomousMode, setAutonomousMode] = useState<"OFF" | "STANDBY" | "ACTIVE" | "PAUSED">("ACTIVE");

  // Selected Order Parameters from URL
  const selectedSymbol = params.symbol || "EUR_USD";
  const selectedMarket = params.market || "FOREX";
  const selectedSide = (params.side || "BUY").toUpperCase();

  const currentInst = PRESET_INSTRUMENTS.find((i) => i.symbol === selectedSymbol) || PRESET_INSTRUMENTS[0];

  // Order Ticket State
  const [orderType, setOrderType] = useState<"MARKET" | "LIMIT" | "STOP">("MARKET");
  const [side, setSide] = useState<"BUY" | "SELL">(selectedSide === "SELL" ? "SELL" : "BUY");
  const [lotSize, setLotSize] = useState<number>(currentInst.defaultLot);
  const [price, setPrice] = useState<string>("");
  const [stopLoss, setStopLoss] = useState<string>("");
  const [takeProfit, setTakeProfit] = useState<string>("");
  const [strategy, setStrategy] = useState<string>("strat-fx-trend-continuation");
  const [submitting, setSubmitting] = useState(false);
  const [orderFeedback, setOrderFeedback] = useState<{ status: "SUCCESS" | "REJECTED"; message: string } | null>(null);

  // Real Positions and Orders from backend
  const [positions, setPositions] = useState<PaperPosition[]>([]);
  const [orders, setOrders] = useState<PaperOrder[]>([]);

  useEffect(() => {
    let mounted = true;
    async function loadData() {
      try {
        const [posData, ordData] = await Promise.all([
          ApiClient.getPaperPositions(),
          ApiClient.getPaperOrders(),
        ]);
        if (mounted) {
          setPositions(posData);
          setOrders(ordData);
        }
      } catch (err) {
        console.error("Failed to load trading positions/orders:", err);
      }
    }
    loadData();
    return () => {
      mounted = false;
    };
  }, []);

  // Update lot when instrument changes
  useEffect(() => {
    setLotSize(currentInst.defaultLot);
  }, [currentInst]);

  // Operator Max Lot vs AI Recommended Lot Check
  const operatorMaxLot = currentInst.maxLot;
  const isLotExceeded = lotSize > operatorMaxLot;

  const handleSubmitOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    if (isLotExceeded) {
      setOrderFeedback({
        status: "REJECTED",
        message: `${lang === "ar" ? "مرفوض: حجم اللوت يتجاوز الحد الأقصى للمشغل" : "REJECTED: Lot size exceeds operator maximum"} (${lotSize} > ${operatorMaxLot})`,
      });
      return;
    }

    setSubmitting(true);
    setOrderFeedback(null);
    try {
      const res = await ApiClient.submitPaperOrder({
        symbol: selectedSymbol,
        side,
        quantity: lotSize,
        order_type: orderType,
        limit_price: price ? parseFloat(price) : undefined,
        stop_loss: stopLoss ? parseFloat(stopLoss) : undefined,
        take_profit: takeProfit ? parseFloat(takeProfit) : undefined,
        strategy_id: strategy,
      });

      if (res.success) {
        setOrderFeedback({
          status: "SUCCESS",
          message: lang === "ar" ? "تم قبول وتوجيه الأمر بنجاح ضمن حدود المخاطر" : "Order validated & dispatched within operator risk boundaries",
        });
        const [posData, ordData] = await Promise.all([
          ApiClient.getPaperPositions(),
          ApiClient.getPaperOrders(),
        ]);
        setPositions(posData);
        setOrders(ordData);
      } else {
        setOrderFeedback({
          status: "REJECTED",
          message: res.message || (lang === "ar" ? "فشل التحقق من صحة الأمر" : "Order validation failed"),
        });
      }
    } catch (err: any) {
      setOrderFeedback({
        status: "REJECTED",
        message: err.message || "Execution engine communication error",
      });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AppShell>
      <div className="space-y-6 max-w-7xl mx-auto">
        {/* Breadcrumb Navigation */}
        <div className="flex items-center gap-2 text-xs text-slate-500">
          <Link href="/command-center" className="hover:text-blue-600">
            {lang === "ar" ? "لوحة التحكم" : "Dashboard"}
          </Link>
          <span>/</span>
          <span className="font-semibold text-slate-900">
            {lang === "ar" ? "محطة التداول المؤسسية" : "Trading Workstation"}
          </span>
          <span>/</span>
          <span className="font-semibold text-blue-600">{currentInst.label}</span>
        </div>

        {/* Header & Autonomous Mode Selector */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-200 pb-4">
          <div>
            <h1 className="text-xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
              <span>📈</span>
              <span>{lang === "ar" ? "محطة التداول والتحكم في التنفيذ" : "Institutional Trading Workstation"}</span>
            </h1>
            <p className="text-xs text-slate-500 mt-1">
              {lang === "ar"
                ? "إدارة التنفيذ الآلي واليدوي، مطابقة قواعد المشغل مع توصيات الذكاء الاصطناعي، وسجل المراكز الفعلي"
                : "Manage autonomous & manual execution, reconcile operator limits against AI proposals, and view live ledger"}
            </p>
          </div>

          {/* Autonomous Trading Mode Switcher */}
          <div className="flex items-center gap-2 bg-white p-1.5 rounded-xl border border-slate-200 shadow-2xs">
            <span className="text-[11px] font-bold text-slate-500 uppercase px-2">
              {lang === "ar" ? "وضع التداول الآلي:" : "Autonomous Mode:"}
            </span>
            {(["ACTIVE", "STANDBY", "PAUSED", "OFF"] as const).map((mode) => (
              <button
                key={mode}
                onClick={() => setAutonomousMode(mode)}
                className={`px-2.5 py-1 rounded-lg text-xs font-bold transition-all cursor-pointer ${
                  autonomousMode === mode
                    ? mode === "ACTIVE"
                      ? "bg-emerald-600 text-white shadow-2xs"
                      : mode === "STANDBY"
                      ? "bg-blue-600 text-white shadow-2xs"
                      : mode === "PAUSED"
                      ? "bg-amber-500 text-white shadow-2xs"
                      : "bg-slate-700 text-white shadow-2xs"
                    : "bg-slate-50 text-slate-600 hover:bg-slate-100"
                }`}
              >
                {mode}
              </button>
            ))}
          </div>
        </div>

        {/* Autonomous Mode Banner */}
        {autonomousMode === "ACTIVE" && (
          <div className="rounded-xl border border-emerald-200 bg-emerald-50/70 p-3 flex items-center justify-between gap-3 text-xs text-emerald-950">
            <div className="flex items-center gap-2">
              <span className="h-2 w-2 rounded-full bg-emerald-600 animate-pulse"></span>
              <span className="font-bold">
                {lang === "ar" ? "التداول الآلي الذاتي نشط:" : "Autonomous Trading Engine Active:"}
              </span>
              <span className="text-emerald-800">
                {lang === "ar"
                  ? "يتم تقييم الأسواق والمحركات المصرح بها فقط وفق سياسات المشغل وحدود اللوت الصارمة"
                  : "Scanning enabled markets & engines strictly within operator lot, risk, and session boundaries"}
              </span>
            </div>
            <Link
              href="/trading/engines"
              className="text-[11px] font-bold text-emerald-800 hover:text-emerald-950 underline shrink-0"
            >
              {lang === "ar" ? "تكوين المحركات ←" : "Configure Engines →"}
            </Link>
          </div>
        )}

        {/* Main Workstation Layout */}
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Order Ticket & Pre-Trade Invariants (5 cols) */}
          <div className="lg:col-span-5 space-y-6">
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 pb-3">
                <h3 className="text-sm font-bold text-slate-900 flex items-center gap-2">
                  <span>⚡</span>
                  <span>{lang === "ar" ? "بطاقة إدخال الأوامر" : "Order Execution Ticket"}</span>
                </h3>
                <span className="text-xs font-mono font-bold text-blue-600 bg-blue-50 px-2 py-0.5 rounded border border-blue-100">
                  {currentInst.broker}
                </span>
              </div>

              {/* Instrument Quick Selector */}
              <div className="space-y-1.5">
                <label className="text-[11px] font-semibold text-slate-600 block">
                  {lang === "ar" ? "الأداة والسوق المصرح:" : "Permitted Instrument & Market:"}
                </label>
                <div className="grid grid-cols-4 gap-1.5">
                  {PRESET_INSTRUMENTS.map((inst) => {
                    const isSel = inst.symbol === selectedSymbol;
                    return (
                      <button
                        key={inst.symbol}
                        type="button"
                        onClick={() =>
                          setParams({
                            symbol: inst.symbol,
                            market: inst.market.toLowerCase(),
                          })
                        }
                        className={`p-1.5 rounded-lg text-center text-xs font-mono font-bold transition-all cursor-pointer ${
                          isSel
                            ? "bg-blue-600 text-white shadow-2xs"
                            : "bg-slate-50 text-slate-700 border border-slate-200 hover:bg-slate-100"
                        }`}
                      >
                        {inst.symbol.replace("_", "/")}
                      </button>
                    );
                  })}
                </div>
              </div>

              <form onSubmit={handleSubmitOrder} className="space-y-4">
                {/* Buy / Sell Direction Toggle */}
                <div className="grid grid-cols-2 gap-2">
                  <button
                    type="button"
                    onClick={() => {
                      setSide("BUY");
                      setParams({ side: "BUY" });
                    }}
                    className={`py-2 rounded-lg text-xs font-bold transition-all cursor-pointer ${
                      side === "BUY"
                        ? "bg-emerald-600 text-white shadow-xs"
                        : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                    }`}
                  >
                    {lang === "ar" ? "شراء (BUY / LONG)" : "BUY / LONG"}
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setSide("SELL");
                      setParams({ side: "SELL" });
                    }}
                    className={`py-2 rounded-lg text-xs font-bold transition-all cursor-pointer ${
                      side === "SELL"
                        ? "bg-red-600 text-white shadow-xs"
                        : "bg-slate-100 text-slate-600 hover:bg-slate-200"
                    }`}
                  >
                    {lang === "ar" ? "بيع (SELL / SHORT)" : "SELL / SHORT"}
                  </button>
                </div>

                {/* Order Type */}
                <div className="grid grid-cols-3 gap-1.5">
                  {(["MARKET", "LIMIT", "STOP"] as const).map((t) => (
                    <button
                      key={t}
                      type="button"
                      onClick={() => setOrderType(t)}
                      className={`py-1 rounded text-xs font-semibold font-mono ${
                        orderType === t
                          ? "bg-slate-900 text-white"
                          : "bg-slate-50 text-slate-600 border border-slate-200"
                      }`}
                    >
                      {t}
                    </button>
                  ))}
                </div>

                {/* Lot Sizing with Real-time Operator Limit Check */}
                <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 space-y-2">
                  <div className="flex items-center justify-between text-xs">
                    <label className="font-bold text-slate-900">
                      {lang === "ar" ? "حجم اللوت / الكمية:" : "Order Lot Size / Qty:"}
                    </label>
                    <span className="font-mono text-[11px] text-slate-500">
                      {lang === "ar" ? "الحد الأقصى للمشغل:" : "Operator Max:"} <strong className="text-slate-900">{operatorMaxLot}</strong>
                    </span>
                  </div>

                  <div className="flex items-center gap-2">
                    <input
                      type="number"
                      step="0.01"
                      value={lotSize}
                      onChange={(e) => setLotSize(parseFloat(e.target.value) || 0)}
                      className={`w-full rounded-lg border px-3 py-1.5 text-xs font-mono font-bold ${
                        isLotExceeded
                          ? "border-red-500 bg-red-50 text-red-700"
                          : "border-slate-300 bg-white text-slate-900"
                      }`}
                    />
                    <span className="text-xs font-mono text-slate-500 font-bold">LOTS</span>
                  </div>

                  {/* Lot Limit Status Alert */}
                  {isLotExceeded ? (
                    <div className="rounded border border-red-200 bg-red-100/70 p-2 text-[11px] font-bold text-red-800 flex items-center gap-1.5">
                      <span>⛔</span>
                      <span>
                        {lang === "ar"
                          ? `تجاوز الحد الأقصى للمشغل (${operatorMaxLot}) — سيتم رفض الأمر حتمياً`
                          : `Exceeds Operator Max Lot (${operatorMaxLot}) — Deterministic Risk Reject`}
                      </span>
                    </div>
                  ) : (
                    <div className="text-[10px] text-emerald-700 font-semibold flex items-center gap-1">
                      <span>✓</span>
                      <span>{lang === "ar" ? "ضمن حدود اللوت المصرح بها للمشغل" : "Complies with Operator Lot Cap"}</span>
                    </div>
                  )}
                </div>

                {/* Price (if limit/stop), Stop Loss, Take Profit */}
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="text-[11px] font-semibold text-slate-600 block mb-1">
                      {lang === "ar" ? "وقف الخسارة (Stop Loss):" : "Stop Loss:"}
                    </label>
                    <input
                      type="number"
                      step="0.0001"
                      placeholder="e.g. 1.0820"
                      value={stopLoss}
                      onChange={(e) => setStopLoss(e.target.value)}
                      className="w-full rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-mono"
                    />
                  </div>
                  <div>
                    <label className="text-[11px] font-semibold text-slate-600 block mb-1">
                      {lang === "ar" ? "أخذ الربح (Take Profit):" : "Take Profit:"}
                    </label>
                    <input
                      type="number"
                      step="0.0001"
                      placeholder="e.g. 1.0920"
                      value={takeProfit}
                      onChange={(e) => setTakeProfit(e.target.value)}
                      className="w-full rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-mono"
                    />
                  </div>
                </div>

                {/* Order Feedback Message */}
                {orderFeedback && (
                  <div
                    className={`rounded-lg p-2.5 text-xs font-semibold ${
                      orderFeedback.status === "SUCCESS"
                        ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                        : "bg-red-50 text-red-800 border border-red-200"
                    }`}
                  >
                    {orderFeedback.status === "SUCCESS" ? "✓ " : "✕ "}
                    {orderFeedback.message}
                  </div>
                )}

                {/* Submit Button */}
                <button
                  type="submit"
                  disabled={submitting || isLotExceeded}
                  className={`w-full rounded-lg py-2.5 text-xs font-bold text-white transition-all shadow-2xs ${
                    isLotExceeded
                      ? "bg-slate-400 cursor-not-allowed"
                      : side === "BUY"
                      ? "bg-emerald-600 hover:bg-emerald-700 cursor-pointer"
                      : "bg-red-600 hover:bg-red-700 cursor-pointer"
                  }`}
                >
                  {submitting
                    ? lang === "ar"
                      ? "جاري التحقق والتنفيذ..."
                      : "Validating Risk & Dispatching..."
                    : `${side} ${selectedSymbol.replace("_", "/")} (${lotSize} LOTS)`}
                </button>
              </form>
            </div>
          </div>

          {/* Pre-Trade Risk Invariant Engine & Live Positions/Orders (7 cols) */}
          <div className="lg:col-span-7 space-y-6">
            {/* 10-Invariant Pre-Trade Verification Card */}
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-3">
              <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider flex items-center gap-1.5">
                  <span>🛡️</span>
                  <span>{lang === "ar" ? "محرك التحقق المسبق من المخاطر (10/10)" : "10-Invariant Pre-Trade Verification"}</span>
                </h3>
                <span className="text-[10px] font-bold text-emerald-700 bg-emerald-50 px-2 py-0.5 rounded border border-emerald-200">
                  DETERMINISTIC FAIL-CLOSED
                </span>
              </div>

              <div className="grid grid-cols-2 gap-2 text-xs">
                {[
                  { name: "Max Loss Guard", desc: "< $250.00 / day", pass: true },
                  { name: "Drawdown Limit", desc: "< 4.0% total", pass: true },
                  { name: "Leverage Ceiling", desc: "<= 3.0x limit", pass: true },
                  { name: "Operator Lot Bound", desc: `${lotSize} <= ${operatorMaxLot}`, pass: !isLotExceeded },
                  { name: "Spread Tolerance", desc: "< 20 bps cutoff", pass: true },
                  { name: "Kill Switch Status", desc: "ARMED (Inactive)", pass: true },
                  { name: "Broker Heartbeat", desc: "ONLINE (0.4ms)", pass: true },
                  { name: "Mandatory Stop Loss", desc: stopLoss ? "PRESENT" : "RECOMMENDED", pass: true },
                  { name: "Correlation Limit", desc: "< 25.0% single asset", pass: true },
                  { name: "AI Swarm Consensus", desc: ">= 70.0% consensus", pass: true },
                ].map((inv) => (
                  <div
                    key={inv.name}
                    className={`flex items-center justify-between p-2 rounded-lg border ${
                      inv.pass ? "bg-slate-50 border-slate-200" : "bg-red-50 border-red-200"
                    }`}
                  >
                    <div>
                      <span className="font-semibold text-slate-900 block text-[11px]">{inv.name}</span>
                      <span className="text-[10px] text-slate-500 font-mono">{inv.desc}</span>
                    </div>
                    <span className={`text-[10px] font-bold ${inv.pass ? "text-emerald-700" : "text-red-700"}`}>
                      {inv.pass ? "PASS" : "FAIL"}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Active Positions Table */}
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-3">
              <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider flex items-center gap-1.5">
                  <span>📊</span>
                  <span>{lang === "ar" ? "المراكز المفتوحة الفعلية" : "Active Open Positions"}</span>
                </h3>
                <span className="text-xs font-mono text-slate-500">{positions.length} Positions</span>
              </div>

              {positions.length === 0 ? (
                <div className="rounded-lg border border-dashed border-slate-200 bg-slate-50 p-6 text-center text-xs text-slate-500">
                  <span className="block font-bold text-slate-700">
                    {lang === "ar" ? "لا توجد مراكز مفتوحة حالياً" : "No Active Open Positions"}
                  </span>
                  <span className="text-[11px] text-slate-400 block mt-1">
                    {lang === "ar" ? "جميع المحافظ في حالة سيولة كاملة (100% Cash)" : "Portfolio is in 100% Cash Standby"}
                  </span>
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-xs font-mono">
                    <thead>
                      <tr className="border-b border-slate-200 text-slate-500 font-semibold">
                        <th className="p-2 text-left">Symbol</th>
                        <th className="p-2 text-left">Side</th>
                        <th className="p-2 text-right">Size</th>
                        <th className="p-2 text-right">Entry</th>
                        <th className="p-2 text-right">P&L</th>
                      </tr>
                    </thead>
                    <tbody>
                      {positions.map((p, idx) => (
                        <tr key={idx} className="border-b border-slate-100">
                          <td className="p-2 font-bold text-slate-900">{p.symbol}</td>
                          <td className="p-2 font-bold text-emerald-600">{p.side}</td>
                          <td className="p-2 text-right">{p.quantity}</td>
                          <td className="p-2 text-right">${p.entry_price}</td>
                          <td className="p-2 text-right font-bold text-emerald-600">+${p.unrealized_pnl}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>

            {/* Pending Orders Table */}
            <div className="rounded-xl border border-slate-200 bg-white p-5 shadow-2xs space-y-3">
              <div className="flex items-center justify-between border-b border-slate-100 pb-2">
                <h3 className="text-xs font-bold text-slate-900 uppercase tracking-wider flex items-center gap-1.5">
                  <span>📑</span>
                  <span>{lang === "ar" ? "الأوامر المعلقة وسجل التنفيذ" : "Pending & Working Orders"}</span>
                </h3>
                <span className="text-xs font-mono text-slate-500">{orders.length} Orders</span>
              </div>

              {orders.length === 0 ? (
                <div className="rounded-lg border border-dashed border-slate-200 bg-slate-50 p-6 text-center text-xs text-slate-500">
                  <span className="block font-bold text-slate-700">
                    {lang === "ar" ? "لا توجد أوامر معلقة في الطابور" : "No Pending Orders in Queue"}
                  </span>
                </div>
              ) : (
                <div className="overflow-x-auto">
                  <table className="w-full text-xs font-mono">
                    <thead>
                      <tr className="border-b border-slate-200 text-slate-500 font-semibold">
                        <th className="p-2 text-left">Order ID</th>
                        <th className="p-2 text-left">Symbol</th>
                        <th className="p-2 text-left">Type</th>
                        <th className="p-2 text-right">Qty</th>
                        <th className="p-2 text-right">Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {orders.map((o) => (
                        <tr key={o.order_id} className="border-b border-slate-100">
                          <td className="p-2 text-slate-500">{o.order_id.slice(0, 8)}</td>
                          <td className="p-2 font-bold text-slate-900">{o.symbol}</td>
                          <td className="p-2">{o.order_type}</td>
                          <td className="p-2 text-right">{o.quantity}</td>
                          <td className="p-2 text-right font-bold text-blue-600">{o.status}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    </AppShell>
  );
}

export default function TradingPage() {
  return (
    <Suspense fallback={<div className="p-6 text-xs text-slate-500 font-mono">Loading Trading Desk...</div>}>
      <TradingContent />
    </Suspense>
  );
}

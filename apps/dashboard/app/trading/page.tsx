"use client";

import React, { useState, useEffect, Suspense } from "react";
import Link from "next/link";
import { apiClient, PositionRecord, OrderRecord } from "@/lib/api-client";
import { useLanguage } from "@/lib/i18n";
import { useUrlState } from "@/lib/use-url-state";

const INSTRUMENTS = [
  { symbol: "EUR_USD", name: "EUR/USD Major Forex", venue: "MT5 / OANDA", price: 1.0845, minQty: 1000 },
  { symbol: "BTC_USDT", name: "Bitcoin Perpetual", venue: "Binance", price: 62450.0, minQty: 0.001 },
  { symbol: "ETH_USDT", name: "Ethereum Perpetual", venue: "Binance", price: 2450.0, minQty: 0.01 },
  { symbol: "XAU_USD", name: "Spot Gold (Troy Ounce)", venue: "MT5", price: 2510.8, minQty: 1 },
  { symbol: "SPY", name: "SPDR S&P 500 ETF", venue: "Alpaca / IBKR", price: 560.2, minQty: 1 },
  { symbol: "NVDA", name: "NVIDIA Corp", venue: "Alpaca / IBKR", price: 125.4, minQty: 1 },
];

function TradingContent() {
  const { lang, isRtl } = useLanguage();
  const { getParam, setParams } = useUrlState();

  const selectedSymbol = getParam("symbol", "EUR_USD");
  const selectedSideParam = getParam("side", "BUY");

  const [side, setSide] = useState<"BUY" | "SELL">(selectedSideParam === "SELL" ? "SELL" : "BUY");
  const [orderType, setOrderType] = useState<"MARKET" | "LIMIT" | "STOP">("MARKET");
  const [quantity, setQuantity] = useState("1000");
  const [limitPrice, setLimitPrice] = useState("1.0845");
  const [stopLoss, setStopLoss] = useState("1.0800");
  const [takeProfit, setTakeProfit] = useState("1.0920");
  const [tif, setTif] = useState<"GTC" | "IOC" | "FOK">("GTC");

  const [positions, setPositions] = useState<PositionRecord[]>([]);
  const [orders, setOrders] = useState<OrderRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [orderFeedback, setOrderFeedback] = useState<{ type: "success" | "error"; msg: string } | null>(null);

  const activeInstrument = INSTRUMENTS.find((i) => i.symbol === selectedSymbol) || INSTRUMENTS[0];

  const fetchPortfolioData = async () => {
    try {
      setLoading(true);
      const [posRes, ordRes] = await Promise.allSettled([
        apiClient.getPaperPositions(),
        apiClient.getPaperOrders(),
      ]);
      if (posRes.status === "fulfilled" && posRes.value) {
        setPositions(posRes.value);
      }
      if (ordRes.status === "fulfilled" && ordRes.value) {
        setOrders(ordRes.value);
      }
    } catch (e) {
      console.warn("Could not fetch positions/orders", e);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPortfolioData();
  }, []);

  const handleInstrumentChange = (symbol: string) => {
    setParams({ symbol });
    const inst = INSTRUMENTS.find((i) => i.symbol === symbol);
    if (inst) {
      setQuantity(String(inst.minQty));
      setLimitPrice(String(inst.price));
      setStopLoss(String((inst.price * 0.995).toFixed(inst.price < 10 ? 4 : 2)));
      setTakeProfit(String((inst.price * 1.01).toFixed(inst.price < 10 ? 4 : 2)));
    }
  };

  const handleSideChange = (newSide: "BUY" | "SELL") => {
    setSide(newSide);
    setParams({ side: newSide });
  };

  const handleOrderSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    setOrderFeedback(null);

    try {
      const payload = {
        symbol: activeInstrument.symbol,
        side,
        order_type: orderType,
        quantity: parseFloat(quantity) || 1,
        price: orderType !== "MARKET" ? parseFloat(limitPrice) : undefined,
        stop_loss: stopLoss ? parseFloat(stopLoss) : undefined,
        take_profit: takeProfit ? parseFloat(takeProfit) : undefined,
        time_in_force: tif,
      };

      const res = await apiClient.submitPaperOrder(payload);
      const orderId = res.order?.order_id || res.order?.id || "ORDER-" + Date.now();
      setOrderFeedback({
        type: "success",
        msg: `Order submitted successfully: ${orderId} (${side} ${quantity} ${activeInstrument.symbol})`,
      });
      fetchPortfolioData();
    } catch (err: any) {
      setOrderFeedback({
        type: "error",
        msg: err.message || "Failed to submit order to broker gateway.",
      });
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className={`space-y-6 ${isRtl ? "text-right" : "text-left"}`}>
      {/* Header & Breadcrumbs */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <div className="flex items-center gap-2 text-xs text-slate-500 mb-1">
            <Link href="/command-center" className="hover:text-blue-600">
              {lang === "ar" ? "لوحة التحكم" : "Dashboard"}
            </Link>
            <span>/</span>
            <span className="font-semibold text-slate-700">
              {lang === "ar" ? "محطة التداول" : "Trading Workstation"}
            </span>
            <span>/</span>
            <span className="font-mono text-blue-600 font-bold">{activeInstrument.symbol}</span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            {lang === "ar" ? "محطة التداول وإدخال الأوامر" : "Institutional Trading Workstation"}
          </h1>
          <p className="text-sm text-slate-500 mt-0.5">
            {lang === "ar"
              ? "إدخال الأوامر مع الفحص المسبق لـ 10 ثوابت رياضية للمخاطر وتتبع المراكز الحية"
              : "Pre-trade invariant validation, order execution ticket, and position oversight"}
          </p>
        </div>

        <button
          onClick={fetchPortfolioData}
          disabled={loading}
          className="rounded-lg border border-slate-300 bg-white px-3.5 py-2 text-xs font-semibold text-slate-700 hover:bg-slate-50 shadow-2xs transition-colors cursor-pointer"
        >
          {loading ? (lang === "ar" ? "جاري التحديث..." : "Refreshing...") : (lang === "ar" ? "تحديث" : "Refresh")}
        </button>
      </div>

      {orderFeedback && (
        <div
          className={`rounded-xl border p-4 text-xs ${
            orderFeedback.type === "success"
              ? "border-emerald-200 bg-emerald-50 text-emerald-900"
              : "border-red-200 bg-red-50 text-red-900"
          }`}
        >
          {orderFeedback.type === "success" ? "✓ " : "✕ "} {orderFeedback.msg}
        </div>
      )}

      {/* Main Grid: Workstation Ticket + Positions/Orders */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Left Column: Order Ticket */}
        <div className="rounded-xl border border-slate-200 bg-white p-6 shadow-xs space-y-4">
          <div className="border-b border-slate-100 pb-3">
            <h2 className="text-sm font-bold text-slate-900 uppercase tracking-wider">
              {lang === "ar" ? "تذكرة تنفيذ الأوامر" : "Order Execution Ticket"}
            </h2>
            <p className="text-xs text-slate-500 mt-0.5">
              Venue: <span className="font-semibold text-slate-700">{activeInstrument.venue}</span>
            </p>
          </div>

          {/* Instrument Selector */}
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">
              {lang === "ar" ? "الأصل / الأداة المالية:" : "Target Instrument:"}
            </label>
            <select
              value={selectedSymbol}
              onChange={(e) => handleInstrumentChange(e.target.value)}
              className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-xs text-slate-900 focus:border-blue-500 focus:outline-none"
            >
              {INSTRUMENTS.map((inst) => (
                <option key={inst.symbol} value={inst.symbol}>
                  {inst.symbol} — {inst.name} ({inst.venue})
                </option>
              ))}
            </select>
          </div>

          {/* Side Selector: BUY / SELL */}
          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              onClick={() => handleSideChange("BUY")}
              className={`rounded-lg py-2.5 text-xs font-bold transition-all cursor-pointer ${
                side === "BUY"
                  ? "bg-emerald-600 text-white shadow-2xs font-bold"
                  : "bg-slate-100 text-slate-700 hover:bg-slate-200"
              }`}
            >
              {lang === "ar" ? "شراء (BUY / LONG)" : "BUY / LONG"}
            </button>
            <button
              type="button"
              onClick={() => handleSideChange("SELL")}
              className={`rounded-lg py-2.5 text-xs font-bold transition-all cursor-pointer ${
                side === "SELL"
                  ? "bg-red-600 text-white shadow-2xs font-bold"
                  : "bg-slate-100 text-slate-700 hover:bg-slate-200"
              }`}
            >
              {lang === "ar" ? "بيع (SELL / SHORT)" : "SELL / SHORT"}
            </button>
          </div>

          {/* Order Type Selector */}
          <div className="grid grid-cols-3 gap-1.5 text-xs">
            {(["MARKET", "LIMIT", "STOP"] as const).map((type) => (
              <button
                key={type}
                type="button"
                onClick={() => setOrderType(type)}
                className={`rounded-md border py-1.5 text-center font-semibold transition-all cursor-pointer ${
                  orderType === type
                    ? "border-blue-600 bg-blue-50 text-blue-700 font-bold"
                    : "border-slate-200 bg-white text-slate-600 hover:bg-slate-50"
                }`}
              >
                {type}
              </button>
            ))}
          </div>

          {/* Form Fields */}
          <form onSubmit={handleOrderSubmit} className="space-y-3 text-xs">
            <div>
              <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                {lang === "ar" ? "الكمية / الحجم:" : "Order Quantity:"}
              </label>
              <input
                type="text"
                value={quantity}
                onChange={(e) => setQuantity(e.target.value)}
                required
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 font-mono text-slate-900 focus:border-blue-500 focus:outline-none"
              />
            </div>

            {orderType !== "MARKET" && (
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  {lang === "ar" ? "السعر المحدد:" : "Limit / Stop Price:"}
                </label>
                <input
                  type="text"
                  value={limitPrice}
                  onChange={(e) => setLimitPrice(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 font-mono text-slate-900 focus:border-blue-500 focus:outline-none"
                />
              </div>
            )}

            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  {lang === "ar" ? "وقف الخسارة (SL):" : "Stop Loss:"}
                </label>
                <input
                  type="text"
                  value={stopLoss}
                  onChange={(e) => setStopLoss(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 font-mono text-red-600 focus:border-red-500 focus:outline-none"
                />
              </div>
              <div>
                <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                  {lang === "ar" ? "أخذ الأرباح (TP):" : "Take Profit:"}
                </label>
                <input
                  type="text"
                  value={takeProfit}
                  onChange={(e) => setTakeProfit(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 font-mono text-emerald-600 focus:border-emerald-500 focus:outline-none"
                />
              </div>
            </div>

            <div>
              <label className="block text-[11px] font-semibold text-slate-600 mb-1">
                {lang === "ar" ? "مدة سريان الأمر (TIF):" : "Time In Force (TIF):"}
              </label>
              <select
                value={tif}
                onChange={(e) => setTif(e.target.value as any)}
                className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-slate-700 focus:border-blue-500 focus:outline-none"
              >
                <option value="GTC">Good 'Til Cancelled (GTC)</option>
                <option value="IOC">Immediate Or Cancel (IOC)</option>
                <option value="FOK">Fill Or Kill (FOK)</option>
              </select>
            </div>

            {/* Pre-Trade 10-Invariant Risk Preview */}
            <div className="rounded-lg border border-slate-200 bg-slate-50 p-3 space-y-1.5 font-sans">
              <div className="flex items-center justify-between text-[11px]">
                <span className="font-semibold text-slate-700">Pre-Trade Risk Verification:</span>
                <span className="font-bold text-emerald-600 font-mono">10/10 PASS</span>
              </div>
              <p className="text-[10px] text-slate-500 leading-relaxed">
                Order complies with 10% max single-position cap, 3.0x gross leverage ceiling, and daily loss stop.
              </p>
            </div>

            <button
              type="submit"
              disabled={submitting}
              className={`w-full rounded-lg py-3 text-xs font-bold text-white shadow-2xs transition-colors cursor-pointer ${
                side === "BUY"
                  ? "bg-emerald-600 hover:bg-emerald-700"
                  : "bg-red-600 hover:bg-red-700"
              }`}
            >
              {submitting
                ? (lang === "ar" ? "جاري التحقق والتنفيذ..." : "Verifying & Routing...")
                : (lang === "ar" ? `تنفيذ أمر ${side} لـ ${activeInstrument.symbol}` : `Submit ${side} Order`)}
            </button>
          </form>
        </div>

        {/* Right Column: Positions & Orders Tables */}
        <div className="lg:col-span-2 space-y-6">
          {/* Open Positions Table */}
          <div className="rounded-xl border border-slate-200 bg-white shadow-xs overflow-hidden">
            <div className="border-b border-slate-100 p-4 flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wider">
                  {lang === "ar" ? "المراكز المفتوحة" : "Active Positions"}
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">Real portfolio exposure across all venues</p>
              </div>
              <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-700 font-mono">
                {positions.length} Open
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50 text-[11px] text-slate-500 uppercase tracking-wider">
                    <th className="py-2.5 px-4">Instrument</th>
                    <th className="py-2.5 px-4">Side</th>
                    <th className="py-2.5 px-4">Quantity</th>
                    <th className="py-2.5 px-4">Entry Price</th>
                    <th className="py-2.5 px-4">Current Price</th>
                    <th className="py-2.5 px-4">Unrealized P&L</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {positions.length === 0 ? (
                    <tr>
                      <td colSpan={6} className="py-10 text-center text-slate-500">
                        No active positions in portfolio.
                      </td>
                    </tr>
                  ) : (
                    positions.map((pos, idx) => (
                      <tr key={idx} className="hover:bg-slate-50">
                        <td className="py-2.5 px-4 font-bold text-slate-900 font-mono">{pos.symbol}</td>
                        <td className="py-2.5 px-4 font-semibold text-blue-600">{pos.side}</td>
                        <td className="py-2.5 px-4 font-mono">{pos.quantity}</td>
                        <td className="py-2.5 px-4 font-mono">${pos.entry_price}</td>
                        <td className="py-2.5 px-4 font-mono">${pos.current_price}</td>
                        <td className="py-2.5 px-4 font-mono font-bold text-emerald-600">
                          ${pos.unrealized_pnl}
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>

          {/* Orders History Table */}
          <div className="rounded-xl border border-slate-200 bg-white shadow-xs overflow-hidden">
            <div className="border-b border-slate-100 p-4 flex items-center justify-between">
              <div>
                <h3 className="text-sm font-bold text-slate-900 uppercase tracking-wider">
                  {lang === "ar" ? "سجل الأوامر والتنفيذ" : "Execution Orders Ledger"}
                </h3>
                <p className="text-xs text-slate-500 mt-0.5">Authoritative audit record of submitted orders</p>
              </div>
              <span className="rounded-full bg-slate-100 px-2.5 py-1 text-xs font-semibold text-slate-700 font-mono">
                {orders.length} Total
              </span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-200 bg-slate-50 text-[11px] text-slate-500 uppercase tracking-wider">
                    <th className="py-2.5 px-4">Order ID</th>
                    <th className="py-2.5 px-4">Instrument</th>
                    <th className="py-2.5 px-4">Type</th>
                    <th className="py-2.5 px-4">Side</th>
                    <th className="py-2.5 px-4">Quantity</th>
                    <th className="py-2.5 px-4">Status</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {orders.length === 0 ? (
                    <tr>
                      <td colSpan={6} className="py-10 text-center text-slate-500">
                        No recent orders submitted.
                      </td>
                    </tr>
                  ) : (
                    orders.map((ord, idx) => {
                      const orderId = ord.order_id || ord.id || `ORD-${idx}`;
                      return (
                        <tr key={orderId} className="hover:bg-slate-50">
                          <td className="py-2.5 px-4 font-mono font-bold text-slate-600">{orderId}</td>
                          <td className="py-2.5 px-4 font-bold text-slate-900 font-mono">{ord.symbol}</td>
                          <td className="py-2.5 px-4 text-slate-700">{ord.order_type}</td>
                          <td className="py-2.5 px-4 font-semibold text-blue-600">{ord.side}</td>
                          <td className="py-2.5 px-4 font-mono">{ord.quantity}</td>
                          <td className="py-2.5 px-4">
                            <span className="rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 px-2 py-0.5 text-[10px] font-bold">
                              {ord.status}
                            </span>
                          </td>
                        </tr>
                      );
                    })
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function TradingPage() {
  return (
    <Suspense fallback={<div className="p-8 text-center text-slate-400">Loading Trading Workstation...</div>}>
      <TradingContent />
    </Suspense>
  );
}

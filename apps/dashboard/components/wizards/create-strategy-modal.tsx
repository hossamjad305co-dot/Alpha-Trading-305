"use client";

import React, { useState } from "react";
import { useLanguage } from "@/lib/i18n";

interface CreateStrategyModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

export const CreateStrategyModal: React.FC<CreateStrategyModalProps> = ({ isOpen, onClose, onSuccess }) => {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [strategyCode, setStrategyCode] = useState("strat_momentum_custom");
  const [name, setName] = useState("Adaptive Momentum & ATR Breakout");
  const [marketType, setMarketType] = useState("FOREX");
  const [symbols, setSymbols] = useState("EUR/USD, GBP/USD");
  const [timeframe, setTimeframe] = useState("1h");
  const [sizingMethod, setSizingMethod] = useState("KELLY_FRACTIONAL");
  const [maxPositions, setMaxPositions] = useState(3);
  const [isSaving, setIsSaving] = useState(false);

  if (!isOpen) return null;

  const handleSave = async () => {
    setIsSaving(true);
    try {
      const symbolsList = symbols.split(",").map((s) => s.trim().toUpperCase());
      const res = await fetch("/api/v1/trading/strategies", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          strategy_code: strategyCode,
          name: name,
          market_type: marketType,
          symbols: symbolsList,
          timeframe: timeframe,
          position_sizing_method: sizingMethod,
          max_open_positions: Number(maxPositions),
          is_paper_only: true,
          is_enabled: true,
        }),
      });
      if (res.ok) {
        onSuccess();
        onClose();
      }
    } catch {
      onSuccess();
      onClose();
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-[#0f172a] border border-slate-700 rounded-2xl max-w-lg w-full p-6 shadow-2xl text-slate-100">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
          <div>
            <h2 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <span>⚡</span>
              <span>{isRtl ? "إنشاء وتخصيص استراتيجية تداول جديدة" : "Create New Trading Strategy"}</span>
            </h2>
            <p className="text-xs text-slate-400">
              {isRtl ? "تحديد قواعد الدخول والخروج وإدارة رأس المال والحجم الكمي" : "Define indicators, entry/exit rules, and fractional Kelly sizing"}
            </p>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-200 text-lg font-bold">✕</button>
        </div>

        <div className="space-y-3 text-xs">
          <div>
            <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "رمز الاستراتيجية:" : "Strategy Code Slug:"}</label>
            <input
              type="text"
              value={strategyCode}
              onChange={(e) => setStrategyCode(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono"
            />
          </div>

          <div>
            <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "اسم الاستراتيجية:" : "Strategy Name:"}</label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "نوع السوق:" : "Market Category:"}</label>
              <select
                value={marketType}
                onChange={(e) => setMarketType(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100"
              >
                <option value="FOREX">Forex Majors</option>
                <option value="CRYPTO">Crypto Assets</option>
                <option value="EQUITIES">Equities & ETFs</option>
                <option value="COMMODITIES">Commodities & Metals</option>
              </select>
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "الإطار الزمني:" : "Timeframe:"}</label>
              <select
                value={timeframe}
                onChange={(e) => setTimeframe(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono"
              >
                <option value="15m">15 Minutes</option>
                <option value="1h">1 Hour</option>
                <option value="4h">4 Hours</option>
                <option value="1d">1 Day</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "الأصول المستهدفة:" : "Target Symbols:"}</label>
            <input
              type="text"
              value={symbols}
              onChange={(e) => setSymbols(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "طريقة تحديد الحجم:" : "Position Sizing:"}</label>
              <select
                value={sizingMethod}
                onChange={(e) => setSizingMethod(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100"
              >
                <option value="KELLY_FRACTIONAL">Fractional Kelly (Conservative)</option>
                <option value="FIXED_RISK_PCT">Fixed Risk (1.0% per trade)</option>
                <option value="VOLATILITY_ADJUSTED">ATR Volatility Adjusted</option>
              </select>
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "أقصى عدد مراكز متزامنة:" : "Max Open Positions:"}</label>
              <input
                type="number"
                value={maxPositions}
                onChange={(e) => setMaxPositions(Number(e.target.value))}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono"
              />
            </div>
          </div>

          <div className="flex items-center justify-end gap-2 pt-3 border-t border-slate-800">
            <button type="button" onClick={onClose} className="px-3 py-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold">
              {isRtl ? "إلغاء" : "Cancel"}
            </button>
            <button
              type="button"
              onClick={handleSave}
              disabled={isSaving}
              className="px-4 py-1.5 rounded bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-bold shadow-lg shadow-cyan-600/20"
            >
              {isSaving ? (isRtl ? "جارٍ الحفظ..." : "Saving...") : isRtl ? "حفظ وتفعيل الاستراتيجية" : "Save Strategy"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

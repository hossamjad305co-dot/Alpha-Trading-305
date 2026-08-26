"use client";

import React, { useState } from "react";
import { useLanguage } from "@/lib/i18n";

interface AddBrokerModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

export const AddBrokerModal: React.FC<AddBrokerModalProps> = ({ isOpen, onClose, onSuccess }) => {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [brokerId, setBrokerId] = useState("alpaca_sandbox_custom");
  const [name, setName] = useState("Alpaca Paper Trading Account #2");
  const [brokerType, setBrokerType] = useState("ALPACA");
  const [endpoint, setEndpoint] = useState("https://paper-api.alpaca.markets/v2");
  const [accountNumber, setAccountNumber] = useState("PA94810293");
  const [maxPosition, setMaxPosition] = useState(10000.0);
  const [isSaving, setIsSaving] = useState(false);

  if (!isOpen) return null;

  const handleSave = async () => {
    setIsSaving(true);
    try {
      const res = await fetch("/api/v1/trading/brokers", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          broker_id: brokerId,
          name: name,
          broker_type: brokerType,
          environment: "PAPER",
          api_endpoint: endpoint,
          account_number: accountNumber,
          enabled_markets: ["EQUITIES", "FOREX", "CRYPTO"],
          max_position_size_usd: Number(maxPosition),
          max_daily_loss_usd: 500.0,
          rate_limit_per_min: 60,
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
              <span>🔌</span>
              <span>{isRtl ? "إضافة وسيط تجريبي جديد (Sandbox Broker)" : "Add Sandbox Broker Connection"}</span>
            </h2>
            <p className="text-xs text-slate-400">
              {isRtl ? "ربط حسابات Alpaca Paper أو Binance Testnet أو MT5 Demo" : "Connect paper accounts with locked sandbox-only safety"}
            </p>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-200 text-lg font-bold">✕</button>
        </div>

        <div className="space-y-3 text-xs">
          <div className="p-2.5 bg-cyan-950/40 border border-cyan-500/40 rounded-lg text-cyan-300 text-[11px] font-mono">
            🛡️ {isRtl ? "صمام الأمان التلقائي: التداول الحي مقفل ومحمي تماماً (PAPER ONLY)." : "Safety Invariant: Real money execution remains hard-locked."}
          </div>

          <div>
            <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "نوع الوسيط:" : "Broker Type:"}</label>
            <select
              value={brokerType}
              onChange={(e) => setBrokerType(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100"
            >
              <option value="ALPACA">Alpaca Securities (Paper Sandbox)</option>
              <option value="BINANCE">Binance Futures / Spot (Testnet)</option>
              <option value="METATRADER_5">MetaTrader 5 (Demo Bridge)</option>
              <option value="INTERACTIVE_BROKERS">Interactive Brokers (Paper TWS)</option>
              <option value="SIMULATOR">Internal Realistic Friction Simulator</option>
            </select>
          </div>

          <div>
            <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "اسم الوسيط:" : "Broker Display Name:"}</label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100"
            />
          </div>

          <div>
            <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "عنوان الـ API للوسيط:" : "Sandbox API Endpoint:"}</label>
            <input
              type="text"
              value={endpoint}
              onChange={(e) => setEndpoint(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "رقم الحساب التجريبي:" : "Account Number:"}</label>
              <input
                type="text"
                value={accountNumber}
                onChange={(e) => setAccountNumber(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono"
              />
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "أقصى حجم مركز ($):" : "Max Position Size ($):"}</label>
              <input
                type="number"
                value={maxPosition}
                onChange={(e) => setMaxPosition(Number(e.target.value))}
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
              {isSaving ? (isRtl ? "جارٍ الحفظ..." : "Saving...") : isRtl ? "حفظ وتفعيل الوسيط" : "Save Broker"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

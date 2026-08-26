"use client";

import React, { useState } from "react";
import { useLanguage } from "@/lib/i18n";

interface CreateRiskProfileModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

export const CreateRiskProfileModal: React.FC<CreateRiskProfileModalProps> = ({ isOpen, onClose, onSuccess }) => {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [profileCode, setProfileCode] = useState("risk_custom_v1");
  const [name, setName] = useState("Balanced Capital & Microstructure Risk Cap");
  const [maxCapital, setMaxCapital] = useState(50000.0);
  const [maxPositionSize, setMaxPositionSize] = useState(2500.0);
  const [maxDailyLoss, setMaxDailyLoss] = useState(200.0);
  const [maxDrawdownPct, setMaxDrawdownPct] = useState(3.5);
  const [maxLeverage, setMaxLeverage] = useState(1.0);
  const [isSaving, setIsSaving] = useState(false);

  if (!isOpen) return null;

  const handleSave = async () => {
    setIsSaving(true);
    try {
      const res = await fetch("/api/v1/trading/risk-profiles", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          profile_code: profileCode,
          name: name,
          max_capital_usd: Number(maxCapital),
          max_position_size_usd: Number(maxPositionSize),
          max_daily_loss_usd: Number(maxDailyLoss),
          max_drawdown_pct: Number(maxDrawdownPct),
          max_leverage: Number(maxLeverage),
          max_concurrent_positions: 4,
          max_correlated_exposure_pct: 20.0,
          max_orders_per_minute: 10,
          stale_data_threshold_sec: 60,
          min_ai_confidence: 0.70,
          is_active: true,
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
              <span>🛡️</span>
              <span>{isRtl ? "إنشاء بروفايل مخاطر مؤسسي جديد" : "Create Institutional Risk Profile"}</span>
            </h2>
            <p className="text-xs text-slate-400">
              {isRtl ? "تحديد حدود التراجع اليومي والرافعة المالية وصمامات الأمان" : "Define hard deterministic capital caps, daily loss limits & leverage"}
            </p>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-200 text-lg font-bold">✕</button>
        </div>

        <div className="space-y-3 text-xs">
          <div>
            <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "رمز البروفايل:" : "Profile Code Slug:"}</label>
            <input
              type="text"
              value={profileCode}
              onChange={(e) => setProfileCode(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono"
            />
          </div>

          <div>
            <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "اسم البروفايل:" : "Profile Name:"}</label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100"
            />
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "الحد الأقصى لرأس المال ($):" : "Max Capital Allocated ($):"}</label>
              <input
                type="number"
                value={maxCapital}
                onChange={(e) => setMaxCapital(Number(e.target.value))}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono"
              />
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "أقصى حجم للمركز الواحد ($):" : "Max Single Position ($):"}</label>
              <input
                type="number"
                value={maxPositionSize}
                onChange={(e) => setMaxPositionSize(Number(e.target.value))}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono"
              />
            </div>
          </div>

          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "حد الخسارة اليومية ($):" : "Daily Loss Breaker ($):"}</label>
              <input
                type="number"
                value={maxDailyLoss}
                onChange={(e) => setMaxDailyLoss(Number(e.target.value))}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono"
              />
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "أقصى تراجع كلي مسموح (%):" : "Max Total Drawdown (%):"}</label>
              <input
                type="number"
                value={maxDrawdownPct}
                onChange={(e) => setMaxDrawdownPct(Number(e.target.value))}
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
              {isSaving ? (isRtl ? "جارٍ الحفظ..." : "Saving...") : isRtl ? "حفظ بروفايل المخاطر" : "Save Risk Profile"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

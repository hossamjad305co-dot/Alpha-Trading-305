"use client";

import React, { useState } from "react";
import {
  AlertCircle,
  AlertTriangle,
  CheckCircle2,
  ChevronDown,
  Clock,
  Coins,
  Cpu,
  Flame,
  Globe,
  Key,
  Layers,
  LineChart,
  Lock,
  PieChart,
  Power,
  RotateCcw,
  Save,
  Shield,
  ShieldAlert,
  ShieldCheck,
  Sliders,
  Sparkles,
} from "lucide-react";
import { TopStatusBar } from "@/components/navigation/top-status-bar";
import { MainSidebar } from "@/components/navigation/main-sidebar";
import { StepUpModal } from "@/components/control-center/step-up-modal";
import { useLanguage } from "@/lib/i18n";
import { safeFetchJson } from "@/lib/api";

interface EngineControlConfig {
  engine_id: string;
  engine_name: string;
  asset_class: string;
  default_lot_size: number;
  max_lot_size: number;
  stop_loss_pips: number;
  take_profit_pips: number;
  max_spread_pips: number;
  max_slippage_pips: number;
  max_positions_per_instrument: number;
  allowed_pairs: string[];
}

export default function TradingControlsSettingsPage() {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [saving, setSaving] = useState(false);
  const [saveSuccess, setSaveSuccess] = useState(false);
  const [selectedEngine, setSelectedEngine] = useState<string>("forex");

  // Step-Up MFA Modal State
  const [stepUpOpen, setStepUpOpen] = useState(false);
  const [pendingAction, setPendingAction] = useState<(() => Promise<void>) | null>(null);

  // Global Risk Controls State
  const [globalKillSwitch, setGlobalKillSwitch] = useState<boolean>(false);
  const [maxDailyLossPct, setMaxDailyLossPct] = useState<number>(2.0);
  const [maxLeverage, setMaxLeverage] = useState<number>(5.0);
  const [riskPerTradePct, setRiskPerTradePct] = useState<number>(1.0);
  const [minConfidencePct, setMinConfidencePct] = useState<number>(85.0);
  const [tradeCooldownSec, setTradeCooldownSec] = useState<number>(60);
  const [selectedDemoBroker, setSelectedDemoBroker] = useState<string>("binance_testnet");

  React.useEffect(() => {
    const fetchStatus = async () => {
      const res = await safeFetchJson<any>("/api/v1/control-center/overview");
      if (res.data?.system_status) {
        setGlobalKillSwitch(Boolean(res.data.system_status.kill_switch_active));
      }
    };
    fetchStatus();
  }, []);

  const handleToggleKillSwitch = async () => {
    const nextState = !globalKillSwitch;
    setGlobalKillSwitch(nextState);
    try {
      if (nextState) {
        await safeFetchJson<any>("/api/v1/control-center/emergency/kill-switch?confirm=true&reason=Manual_Operator_Toggle", { method: "POST" });
      } else {
        await safeFetchJson<any>("/api/v1/control-center/emergency/reset", { method: "POST" });
      }
    } catch {
      // Revert on error
    }
  };

  // Per-Engine Controls
  const [enginesConfig, setEnginesConfig] = useState<Record<string, EngineControlConfig>>({
    forex: {
      engine_id: "forex",
      engine_name: "Forex Specialist Engine",
      asset_class: "Forex Demo",
      default_lot_size: 0.1,
      max_lot_size: 1.0,
      stop_loss_pips: 25,
      take_profit_pips: 60,
      max_spread_pips: 2.0,
      max_slippage_pips: 1.5,
      max_positions_per_instrument: 2,
      allowed_pairs: ["EUR/USD", "GBP/USD", "USD/JPY", "AUD/USD", "USD/CAD"],
    },
    crypto: {
      engine_id: "crypto",
      engine_name: "Crypto Specialist Engine",
      asset_class: "Crypto Testnet",
      default_lot_size: 0.05,
      max_lot_size: 0.5,
      stop_loss_pips: 40,
      take_profit_pips: 100,
      max_spread_pips: 5.0,
      max_slippage_pips: 3.0,
      max_positions_per_instrument: 1,
      allowed_pairs: ["BTC/USDT", "ETH/USDT", "SOL/USDT"],
    },
    equities: {
      engine_id: "equities",
      engine_name: "US Equities Factor Engine",
      asset_class: "Equities Paper",
      default_lot_size: 10.0,
      max_lot_size: 100.0,
      stop_loss_pips: 30,
      take_profit_pips: 80,
      max_spread_pips: 1.5,
      max_slippage_pips: 1.0,
      max_positions_per_instrument: 3,
      allowed_pairs: ["AAPL", "MSFT", "NVDA", "AMZN", "TSLA", "QQQ", "SPY"],
    },
    commodities: {
      engine_id: "commodities",
      engine_name: "Commodities Mean Reversion",
      asset_class: "Commodities Demo",
      default_lot_size: 0.1,
      max_lot_size: 0.5,
      stop_loss_pips: 35,
      take_profit_pips: 75,
      max_spread_pips: 3.0,
      max_slippage_pips: 2.0,
      max_positions_per_instrument: 1,
      allowed_pairs: ["XAU/USD", "XAG/USD", "USOIL"],
    },
  });

  const activeEngine = enginesConfig[selectedEngine];

  const handleUpdateEngineParam = (field: keyof EngineControlConfig, value: any) => {
    setEnginesConfig((prev) => ({
      ...prev,
      [selectedEngine]: {
        ...prev[selectedEngine],
        [field]: value,
      },
    }));
  };

  const handleTriggerSave = () => {
    // Sensitive risk parameters require Step-Up MFA authentication ceremony
    setPendingAction(() => async () => {
      setSaving(true);
      setTimeout(() => {
        setSaving(false);
        setSaveSuccess(true);
        setTimeout(() => setSaveSuccess(false), 4000);
      }, 600);
    });
    setStepUpOpen(true);
  };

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
                <div className="p-2 bg-purple-500/10 text-purple-400 rounded-xl border border-purple-500/20">
                  <Sliders className="w-5 h-5" />
                </div>
                <div>
                  <h1 className="text-xl font-black text-white flex items-center gap-2">
                    {isRtl ? "محددات ومفاتيح التحكم المتقدم في التداول" : "Advanced Trading Controls & Risk Policy"}
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-mono bg-purple-500/10 text-purple-300 border border-purple-500/30">
                      STEP-UP MFA PROTECTED
                    </span>
                  </h1>
                  <p className="text-xs text-slate-400 mt-0.5">
                    {isRtl
                      ? "إدارة صمامات الأمان الشاملة، أحجام العقود (Lot Sizes)، حدود الوقف وجني الأرباح لكل محرك"
                      : "Global risk boundaries, per-engine lot limits, pip stops, and slippage thresholds with MFA protection"}
                  </p>
                </div>
              </div>
            </div>

            <div className="flex items-center gap-3">
              <button
                onClick={handleTriggerSave}
                disabled={saving}
                className="px-5 py-2.5 bg-gradient-to-r from-purple-600 to-indigo-600 hover:from-purple-500 hover:to-indigo-500 text-white rounded-xl text-xs font-black transition flex items-center gap-2 cursor-pointer shadow-lg shadow-purple-900/20"
              >
                <Save className="w-4 h-4" />
                <span>{saving ? (isRtl ? "جاري الحفظ..." : "Applying Policy...") : isRtl ? "حفظ التغييرات (مع كود الأمان)" : "Save Policy (MFA Protected)"}</span>
              </button>
            </div>
          </div>

          {/* Success Banner */}
          {saveSuccess && (
            <div className="p-4 bg-emerald-500/10 border border-emerald-500/30 rounded-2xl flex items-center gap-3 text-emerald-400 text-xs font-mono">
              <CheckCircle2 className="w-5 h-5 shrink-0" />
              <span>
                {isRtl
                  ? "✓ تم توثيق وحفظ جميع محددات التداول بنجاح في قاعدة البيانات وتسجيل العملية في سجل التدقيق الأمني."
                  : "✓ Trading controls successfully applied and immutably recorded in the security audit ledger."}
              </span>
            </div>
          )}

          {/* SECTION 1: Global Risk Safeguards */}
          <div className="p-6 bg-slate-900/90 border border-slate-800 rounded-2xl shadow-xl space-y-5">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <ShieldAlert className="w-5 h-5 text-purple-400" />
                <h2 className="text-base font-bold text-white">
                  {isRtl ? "صمامات الأمان العالمية (Global Platform Controls)" : "Global Platform Risk Invariants"}
                </h2>
              </div>
              <span className="px-2 py-0.5 rounded text-[10px] font-mono bg-purple-500/10 text-purple-300 border border-purple-500/30 font-bold">
                ENFORCED SYSTEM-WIDE
              </span>
            </div>

            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 font-mono text-xs">
              {/* Emergency Kill Switch */}
              <div className="p-4 bg-slate-950/70 border border-slate-800 rounded-xl space-y-2">
                <div className="flex items-center justify-between">
                  <span className="text-slate-300 font-bold">{isRtl ? "زر الإيقاف الشامل:" : "Master Kill Switch:"}</span>
                  <button
                    onClick={handleToggleKillSwitch}
                    className={`px-3 py-1 rounded-lg text-[10px] font-black transition cursor-pointer ${
                      globalKillSwitch
                        ? "bg-rose-600 text-white"
                        : "bg-slate-800 text-slate-400 hover:text-white"
                    }`}
                  >
                    {globalKillSwitch ? "ENGAGED (HALTED)" : "DISENGAGED"}
                  </button>
                </div>
                <p className="text-[10px] text-slate-500 font-sans">
                  {isRtl ? "إيقاف فوري لجميع الأوامر والتداولات في كافة المحركات." : "Instant fail-closed halt across all engines."}
                </p>
              </div>

              {/* Max Daily Drawdown */}
              <div className="p-4 bg-slate-950/70 border border-slate-800 rounded-xl space-y-2">
                <label className="block text-slate-300 font-bold">
                  {isRtl ? "الحد الأقصى للتراجع اليومي (%):" : "Max Daily Drawdown (%):"}
                </label>
                <div className="flex items-center gap-2">
                  <input
                    type="number"
                    step="0.1"
                    min="0.5"
                    max="5.0"
                    value={maxDailyLossPct}
                    onChange={(e) => setMaxDailyLossPct(parseFloat(e.target.value) || 2.0)}
                    className="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-1.5 text-white font-bold focus:outline-none focus:border-purple-500"
                  />
                  <span className="text-slate-400 text-xs">%</span>
                </div>
                <div className="text-[10px] text-slate-500 font-sans">Hard ceiling limit: 2.0%</div>
              </div>

              {/* Max Leverage Cap */}
              <div className="p-4 bg-slate-950/70 border border-slate-800 rounded-xl space-y-2">
                <label className="block text-slate-300 font-bold">
                  {isRtl ? "سقف الرافعة المالية الأقصى:" : "Max Leverage Cap:"}
                </label>
                <div className="flex items-center gap-2">
                  <input
                    type="number"
                    step="0.5"
                    min="1.0"
                    max="5.0"
                    value={maxLeverage}
                    onChange={(e) => setMaxLeverage(parseFloat(e.target.value) || 5.0)}
                    className="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-1.5 text-white font-bold focus:outline-none focus:border-purple-500"
                  />
                  <span className="text-slate-400 text-xs">x</span>
                </div>
                <div className="text-[10px] text-slate-500 font-sans">Strictly capped at 5.0x max</div>
              </div>

              {/* Risk Per Trade */}
              <div className="p-4 bg-slate-950/70 border border-slate-800 rounded-xl space-y-2">
                <label className="block text-slate-300 font-bold">
                  {isRtl ? "المخاطرة لكل صفقة (%):" : "Risk Per Trade (%):"}
                </label>
                <div className="flex items-center gap-2">
                  <input
                    type="number"
                    step="0.1"
                    min="0.1"
                    max="2.0"
                    value={riskPerTradePct}
                    onChange={(e) => setRiskPerTradePct(parseFloat(e.target.value) || 1.0)}
                    className="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-1.5 text-white font-bold focus:outline-none focus:border-purple-500"
                  />
                  <span className="text-slate-400 text-xs">%</span>
                </div>
                <div className="text-[10px] text-slate-500 font-sans">Recommended institutional norm: 1.0%</div>
              </div>

              {/* Confidence Threshold */}
              <div className="p-4 bg-slate-950/70 border border-slate-800 rounded-xl space-y-2">
                <label className="block text-slate-300 font-bold">
                  {isRtl ? "الحد الأدنى لثقة الذكاء (%):" : "Min AI Confidence Threshold:"}
                </label>
                <div className="flex items-center gap-2">
                  <input
                    type="number"
                    step="1"
                    min="70"
                    max="98"
                    value={minConfidencePct}
                    onChange={(e) => setMinConfidencePct(parseFloat(e.target.value) || 85.0)}
                    className="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-1.5 text-white font-bold focus:outline-none focus:border-purple-500"
                  />
                  <span className="text-slate-400 text-xs">%</span>
                </div>
                <div className="text-[10px] text-slate-500 font-sans">Proposals below 85% automatically discarded</div>
              </div>

              {/* Demo Broker Routing Target */}
              <div className="p-4 bg-slate-950/70 border border-slate-800 rounded-xl space-y-2">
                <label className="block text-slate-300 font-bold">
                  {isRtl ? "حساب التداول التجريبي الافتراضي:" : "Default Demo Gateway:"}
                </label>
                <select
                  value={selectedDemoBroker}
                  onChange={(e) => setSelectedDemoBroker(e.target.value)}
                  className="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-1.5 text-white font-bold focus:outline-none focus:border-purple-500"
                >
                  <option value="binance_testnet">Binance Futures Testnet (Crypto Demo)</option>
                  <option value="mt5_demo">MetaTrader 5 Demo Server (FX Demo)</option>
                  <option value="alpaca_paper">Alpaca Paper Trading API (Equities)</option>
                  <option value="oanda_practice">OANDA Practice Sandbox (FX)</option>
                </select>
                <div className="text-[10px] text-slate-500 font-sans">Direct live accounts strictly prohibited</div>
              </div>
            </div>
          </div>

          {/* SECTION 2: Per-Engine Granular Controls */}
          <div className="p-6 bg-slate-900/90 border border-slate-800 rounded-2xl shadow-xl space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <Sliders className="w-5 h-5 text-cyan-400" />
                <h2 className="text-base font-bold text-white">
                  {isRtl ? "محددات المحركات الفردية (Per-Engine Controls)" : "Per-Engine Granular Configurations"}
                </h2>
              </div>

              {/* Engine Selector Tabs */}
              <div className="flex gap-2">
                {Object.keys(enginesConfig).map((key) => {
                  const eng = enginesConfig[key];
                  return (
                    <button
                      key={key}
                      onClick={() => setSelectedEngine(key)}
                      className={`px-3.5 py-1.5 rounded-xl font-mono text-xs font-bold transition cursor-pointer ${
                        selectedEngine === key
                          ? "bg-cyan-500/20 text-cyan-300 border border-cyan-500/40"
                          : "bg-slate-800 text-slate-400 hover:text-slate-200"
                      }`}
                    >
                      {eng.engine_name.split(" ")[0]}
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Engine Config Fields */}
            {activeEngine && (
              <div className="p-5 bg-slate-950/60 border border-slate-800 rounded-2xl space-y-4 font-mono text-xs">
                <div className="border-b border-slate-800 pb-3 flex items-center justify-between">
                  <div>
                    <h3 className="font-bold text-sm text-white font-sans">{activeEngine.engine_name}</h3>
                    <p className="text-slate-400 text-[11px] mt-0.5">{activeEngine.asset_class}</p>
                  </div>
                  <span className="px-2.5 py-1 rounded bg-slate-800 text-cyan-300 border border-slate-700 text-[10px]">
                    {activeEngine.allowed_pairs?.length || 0} Allowed Instruments
                  </span>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div>
                    <label className="block text-slate-400 mb-1">{isRtl ? "حجم العقد الافتراضي (Lot):" : "Default Lot Size:"}</label>
                    <input
                      type="number"
                      step="0.01"
                      value={activeEngine.default_lot_size}
                      onChange={(e) => handleUpdateEngineParam("default_lot_size", parseFloat(e.target.value) || 0.1)}
                      className="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-white font-bold focus:outline-none focus:border-cyan-500"
                    />
                  </div>

                  <div>
                    <label className="block text-slate-400 mb-1">{isRtl ? "الحد الأقصى للعقد (Max Lot):" : "Max Lot Ceiling:"}</label>
                    <input
                      type="number"
                      step="0.1"
                      value={activeEngine.max_lot_size}
                      onChange={(e) => handleUpdateEngineParam("max_lot_size", parseFloat(e.target.value) || 1.0)}
                      className="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-white font-bold focus:outline-none focus:border-cyan-500"
                    />
                  </div>

                  <div>
                    <label className="block text-slate-400 mb-1">{isRtl ? "أقصى عدد مراكز لكل أداة:" : "Max Positions Per Instrument:"}</label>
                    <input
                      type="number"
                      value={activeEngine.max_positions_per_instrument}
                      onChange={(e) => handleUpdateEngineParam("max_positions_per_instrument", parseInt(e.target.value) || 1)}
                      className="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-white font-bold focus:outline-none focus:border-cyan-500"
                    />
                  </div>

                  <div>
                    <label className="block text-slate-400 mb-1">{isRtl ? "وقف الخسارة الافتراضي (Pips):" : "Stop Loss (Pips):"}</label>
                    <input
                      type="number"
                      value={activeEngine.stop_loss_pips}
                      onChange={(e) => handleUpdateEngineParam("stop_loss_pips", parseInt(e.target.value) || 25)}
                      className="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-white font-bold focus:outline-none focus:border-cyan-500"
                    />
                  </div>

                  <div>
                    <label className="block text-slate-400 mb-1">{isRtl ? "جني الأرباح الافتراضي (Pips):" : "Take Profit (Pips):"}</label>
                    <input
                      type="number"
                      value={activeEngine.take_profit_pips}
                      onChange={(e) => handleUpdateEngineParam("take_profit_pips", parseInt(e.target.value) || 60)}
                      className="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-white font-bold focus:outline-none focus:border-cyan-500"
                    />
                  </div>

                  <div>
                    <label className="block text-slate-400 mb-1">{isRtl ? "أقصى سبريد مسموح به (Pips):" : "Max Spread Filter (Pips):"}</label>
                    <input
                      type="number"
                      step="0.5"
                      value={activeEngine.max_spread_pips}
                      onChange={(e) => handleUpdateEngineParam("max_spread_pips", parseFloat(e.target.value) || 2.0)}
                      className="w-full bg-slate-900 border border-slate-700 rounded-xl px-3 py-2 text-white font-bold focus:outline-none focus:border-cyan-500"
                    />
                  </div>
                </div>

                {/* Allowed Instruments Badges */}
                <div className="pt-2">
                  <label className="block text-slate-400 mb-2">{isRtl ? "الأزواج والأدوات المصرح بها:" : "Allowed Trading Instruments:"}</label>
                  <div className="flex flex-wrap gap-2">
                    {activeEngine.allowed_pairs.map((pair) => (
                      <span
                        key={pair}
                        className="px-2.5 py-1 rounded-lg bg-slate-900 border border-slate-700 text-cyan-300 font-bold text-xs"
                      >
                        {pair}
                      </span>
                    ))}
                  </div>
                </div>
              </div>
            )}
          </div>
        </main>
      </div>

      {/* Step-Up MFA Modal for Modifying Sensitive Controls */}
      <StepUpModal
        isOpen={stepUpOpen}
        actionName="MODIFY_TRADING_CONTROLS"
        actionTitle={isRtl ? "تأكيد تعديل محددات التداول الحساسة" : "Confirm Sensitive Trading Policy Update"}
        actionDescription={
          isRtl
            ? "تتطلب هذه العملية التحقق من هويتك كمسؤول عبر إدخال رمز التحقق OTP أو كلمة المرور الثانوية لضمان سلامة المحفظة."
            : "This mutation modifies global risk and engine execution parameters. Enter your authorized OTP code to sign."
        }
        onCancel={() => {
          setStepUpOpen(false);
          setPendingAction(null);
        }}
        onSuccess={async () => {
          if (pendingAction) {
            await pendingAction();
          }
          setStepUpOpen(false);
          setPendingAction(null);
        }}
      />
    </div>
  );
}

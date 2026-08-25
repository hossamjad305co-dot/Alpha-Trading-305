"use client";

import React, { useState } from "react";
import {
  DollarSign,
  ShieldAlert,
  Sliders,
  Power,
  AlertTriangle,
  CheckCircle2,
  Server,
  Zap,
  Activity,
  Send,
  Lock,
  Unlock,
  Radio,
  Clock,
  ArrowUpRight,
  ArrowDownRight,
  TrendingUp,
  Percent,
  RefreshCw,
  Bell,
  Check,
  XCircle,
  HelpCircle,
} from "lucide-react";
import { apiUrl } from "@/lib/api";
import { VPSManagerPanel } from "@/components/control-center/vps-manager-panel";
import { AIKeysPoolPanel } from "@/components/control-center/ai-keys-pool-panel";
import { useI18n } from "@/lib/i18n";

interface Position {
  id: string;
  symbol: string;
  market: string;
  direction: "LONG" | "SHORT";
  lots: number;
  entryPrice: number;
  currentPrice: number;
  unrealizedPnl: number;
  rMultiple: number;
  isBreakEven: boolean;
  trailingStopPrice: number;
  takeProfitPrice: number;
}

export function MasterOperationsCenter() {
  const { t, isRtl } = useI18n();

  // 1. Capital & Sizing Hub State
  const [navCapital, setNavCapital] = useState<number>(25000);
  const [isApplyingCapital, setIsApplyingCapital] = useState<boolean>(false);
  const [capitalApplySuccess, setCapitalApplySuccess] = useState<boolean>(false);

  // Dynamic Calculated Limits
  const maxPositionCap = navCapital * 0.10; // 10% NAV
  const maxDailyLossLock = navCapital * 0.015; // 1.5% NAV
  const perTradeRiskBudget = navCapital * 0.005; // 0.50% NAV
  const forexStandardLots = Number((perTradeRiskBudget / (25 * 10)).toFixed(2)); // 25 pips stop @ $10/pip
  const quarterKellyAllocation = Number((navCapital * 0.068).toFixed(2)); // 6.8% Kelly Allocation

  // 2. Safety & Live Switch State
  const [isLiveArmed, setIsLiveArmed] = useState<boolean>(false);
  const [showArmModal, setShowArmModal] = useState<boolean>(false);
  const [confirmInput, setConfirmInput] = useState<string>("");
  const [killSwitchTriggered, setKillSwitchTriggered] = useState<boolean>(false);
  const [killSwitchMessage, setKillSwitchMessage] = useState<string>("");

  // 3. Broker Gateways State
  const [brokerGateways, setBrokerGateways] = useState([
    {
      id: "mt5",
      name: "MetaTrader 5 (MT5 / MQL5 Bridge)",
      market: isRtl ? "الفوركس، المعادن، المؤشرات" : "Forex, Commodities, Indices",
      status: "CONNECTED",
      latencyMs: 28.5,
      version: "Build 4150 ECN",
    },
    {
      id: "ibkr",
      name: "Interactive Brokers (IBKR TWS Gateway)",
      market: isRtl ? "الأسهم، الصناديق، السندات، الخيارات" : "Equities, ETFs, Bonds, Options",
      status: "CONNECTED",
      latencyMs: 42.0,
      version: "TWS API v10.19",
    },
    {
      id: "binance",
      name: "Binance Perpetuals (Delta-Neutral)",
      market: isRtl ? "مراجحة تمويل الكريبتو المحايدة" : "Crypto Funding Rate Arbitrage",
      status: "CONNECTED",
      latencyMs: 35.0,
      version: "FAPI v2 REST / WS",
    },
  ]);

  // 4. Live Active Positions State
  const [positions, setPositions] = useState<Position[]>([
    {
      id: "pos-fx-01",
      symbol: "EURUSD",
      market: "FOREX",
      direction: "LONG",
      lots: 0.50,
      entryPrice: 1.08500,
      currentPrice: 1.08820,
      unrealizedPnl: 160.00,
      rMultiple: 1.28,
      isBreakEven: true,
      trailingStopPrice: 1.08710,
      takeProfitPrice: 1.09062,
    },
    {
      id: "pos-cr-02",
      symbol: "BTC/USDT Funding",
      market: "CRYPTO",
      direction: "SHORT",
      lots: 0.15,
      entryPrice: 65420.00,
      currentPrice: 65180.00,
      unrealizedPnl: 36.00,
      rMultiple: 1.85,
      isBreakEven: true,
      trailingStopPrice: 65350.00,
      takeProfitPrice: 64800.00,
    },
    {
      id: "pos-eq-03",
      symbol: "NVDA",
      market: "EQUITIES",
      direction: "LONG",
      lots: 15.0,
      entryPrice: 124.50,
      currentPrice: 128.80,
      unrealizedPnl: 64.50,
      rMultiple: 2.15,
      isBreakEven: true,
      trailingStopPrice: 127.20,
      takeProfitPrice: 131.00,
    },
    {
      id: "pos-op-04",
      symbol: "SPY 590/585 Iron Condor",
      market: "OPTIONS",
      direction: "SHORT",
      lots: 4.0,
      entryPrice: 1.85,
      currentPrice: 0.65,
      unrealizedPnl: 48.00,
      rMultiple: 1.50,
      isBreakEven: false,
      trailingStopPrice: 1.95,
      takeProfitPrice: 0.35,
    },
  ]);

  // 5. Notifications Config State
  const [telegramToken, setTelegramToken] = useState<string>("8019482103:AAH7Q...");
  const [telegramChatId, setTelegramChatId] = useState<string>("-10029481920");
  const [discordWebhook, setDiscordWebhook] = useState<string>("https://discord.com/api/webhooks/129...");
  const [alertEvents, setAlertEvents] = useState({
    orderOpen: true,
    breakEven: true,
    partialProfit: true,
    orderClose: true,
    riskVeto: true,
  });
  const [isSendingAlert, setIsSendingAlert] = useState<boolean>(false);
  const [alertSentStatus, setAlertSentStatus] = useState<string>("");

  // Handlers
  const handleApplyCapital = async () => {
    setIsApplyingCapital(true);
    setCapitalApplySuccess(false);
    try {
      await new Promise((res) => setTimeout(res, 600));
      setCapitalApplySuccess(true);
      setTimeout(() => setCapitalApplySuccess(false), 3000);
    } finally {
      setIsApplyingCapital(false);
    }
  };

  const handleTriggerKillSwitch = () => {
    setKillSwitchTriggered(true);
    setPositions([]);
    setKillSwitchMessage(t.killSwitchAlert);
  };

  const handleSendTestAlert = async () => {
    setIsSendingAlert(true);
    setAlertSentStatus("");
    try {
      await new Promise((res) => setTimeout(res, 800));
      setAlertSentStatus(t.testAlertSuccess);
      setTimeout(() => setAlertSentStatus(""), 4000);
    } finally {
      setIsSendingAlert(false);
    }
  };

  const handleClosePosition = (id: string) => {
    setPositions((prev) => prev.filter((p) => p.id !== id));
  };

  const handleLockPartial = (id: string) => {
    setPositions((prev) =>
      prev.map((p) => {
        if (p.id === id) {
          return {
            ...p,
            lots: Number((p.lots * 0.5).toFixed(2)),
            unrealizedPnl: Number((p.unrealizedPnl * 0.5).toFixed(2)),
            isBreakEven: true,
          };
        }
        return p;
      })
    );
  };

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 p-5 bg-gradient-to-r from-slate-900 via-indigo-950/40 to-slate-900 border border-indigo-500/20 rounded-2xl shadow-xl backdrop-blur-md">
        <div>
          <div className="flex items-center gap-3">
            <span className="p-2 bg-indigo-500/10 text-indigo-400 rounded-lg border border-indigo-500/30">
              <Sliders className="w-5 h-5" />
            </span>
            <h2 className="text-xl font-extrabold text-white tracking-wide">
              {t.brandTitle} — {t.masterOpsHub}
            </h2>
          </div>
          <p className="text-xs text-slate-400 mt-1">
            {isRtl
              ? "مضاعفة رأس المال التلقائية • توافق زمني رباعي للفوركس • توازن المخاطر العكسي • حراس بوابات الوسطاء"
              : "Dynamic Capital Compounding • 4-Tier Forex Alignment • Inverse-Vol Risk Parity • Broker Watchdogs"}
          </p>
        </div>
        <div className="flex items-center gap-3">
          <span className="px-3 py-1 bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 rounded-full text-xs font-mono flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
            {isRtl ? "محرك التداول التجريبي نشط" : "Paper Execution Active"}
          </span>
          <span className="px-3 py-1 bg-amber-500/10 text-amber-400 border border-amber-500/30 rounded-full text-xs font-mono flex items-center gap-1.5">
            <Lock className="w-3.5 h-3.5" />
            {isRtl ? "التداول الحقيقي مقفل" : "Live Execution Locked"}
          </span>
        </div>
      </div>

      {/* Grid: 1. Capital Hub & 2. Safety Controls */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* SECTION 1: Capital & Sizing Hub (8 Cols) */}
        <div className="lg:col-span-8 bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <div className="p-2 bg-emerald-500/10 text-emerald-400 rounded-lg border border-emerald-500/20">
                <DollarSign className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-white">{t.capitalHubTitle}</h3>
                <p className="text-xs text-slate-400">{t.capitalHubSubtitle}</p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              {[1000, 5000, 25000, 100000].map((preset) => (
                <button
                  key={preset}
                  onClick={() => setNavCapital(preset)}
                  className={`px-2.5 py-1 text-xs font-mono font-medium rounded-lg border transition-all ${
                    navCapital === preset
                      ? "bg-emerald-500/20 text-emerald-400 border-emerald-500/40 shadow-sm"
                      : "bg-slate-800/80 text-slate-400 border-slate-700 hover:bg-slate-800 hover:text-white"
                  }`}
                >
                  ${(preset / 1000).toFixed(0)}k
                </button>
              ))}
            </div>
          </div>

          {/* Interactive Slider & Manual Input */}
          <div className="p-4 bg-slate-950/60 border border-slate-800/80 rounded-xl space-y-4">
            <div className="flex items-center justify-between">
              <label className="text-xs font-semibold text-slate-300">
                {t.activeNavLabel}
              </label>
              <div className="flex items-center gap-1.5 bg-slate-900 border border-slate-700 px-3 py-1.5 rounded-lg">
                <span className="text-emerald-400 font-mono font-bold">$</span>
                <input
                  type="number"
                  min={1000}
                  max={100000}
                  step={500}
                  value={navCapital}
                  onChange={(e) => setNavCapital(Math.max(1000, Number(e.target.value)))}
                  className="w-24 bg-transparent text-right rtl:text-left font-mono font-bold text-white text-sm focus:outline-none"
                />
                <span className="text-xs text-slate-500 font-mono">USD</span>
              </div>
            </div>

            <input
              type="range"
              min={1000}
              max={100000}
              step={1000}
              value={navCapital}
              onChange={(e) => setNavCapital(Number(e.target.value))}
              className="w-full h-2 bg-slate-800 rounded-lg appearance-none cursor-pointer accent-emerald-500"
            />
            <div className="flex justify-between text-[11px] font-mono text-slate-500">
              <span>$1,000</span>
              <span>$25,000</span>
              <span>$50,000</span>
              <span>$100,000</span>
            </div>
          </div>

          {/* Dynamic Metrics Cards */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="p-3.5 bg-slate-950/50 border border-slate-800 rounded-xl space-y-1">
              <span className="text-[11px] font-medium text-slate-400">{t.maxPositionCapLabel}</span>
              <p className="text-base font-bold font-mono text-white">${maxPositionCap.toLocaleString()}</p>
              <span className="text-[10px] text-emerald-400 font-mono">10.0% Single Cap</span>
            </div>

            <div className="p-3.5 bg-slate-950/50 border border-slate-800 rounded-xl space-y-1">
              <span className="text-[11px] font-medium text-slate-400">{t.dailyLossLockLabel}</span>
              <p className="text-base font-bold font-mono text-amber-400">${maxDailyLossLock.toLocaleString()}</p>
              <span className="text-[10px] text-amber-400/80 font-mono">1.5% Daily Lock</span>
            </div>

            <div className="p-3.5 bg-slate-950/50 border border-slate-800 rounded-xl space-y-1">
              <span className="text-[11px] font-medium text-slate-400">{t.perTradeRiskLabel}</span>
              <p className="text-base font-bold font-mono text-cyan-400">${perTradeRiskBudget.toLocaleString()}</p>
              <span className="text-[10px] text-cyan-400/80 font-mono">0.50% R Budget</span>
            </div>

            <div className="p-3.5 bg-slate-950/50 border border-slate-800 rounded-xl space-y-1">
              <span className="text-[11px] font-medium text-slate-400">{t.suggestedLotsLabel}</span>
              <p className="text-base font-bold font-mono text-indigo-400">{forexStandardLots} Lots</p>
              <span className="text-[10px] text-indigo-400/80 font-mono">25 Pip Stop Norm</span>
            </div>
          </div>

          {/* Apply Button */}
          <div className="flex items-center justify-between pt-2">
            <div className="text-xs text-slate-400 flex items-center gap-2">
              <Activity className="w-4 h-4 text-emerald-400" />
              <span>{t.kellyAllocationText} <strong className="text-white font-mono">${quarterKellyAllocation}</strong> (6.8%)</span>
            </div>
            <button
              onClick={handleApplyCapital}
              disabled={isApplyingCapital}
              className="px-5 py-2.5 bg-emerald-600 hover:bg-emerald-500 disabled:opacity-50 text-white font-bold rounded-xl text-xs flex items-center gap-2 shadow-lg shadow-emerald-900/30 transition-all cursor-pointer"
            >
              {isApplyingCapital ? (
                <>
                  <RefreshCw className="w-4 h-4 animate-spin" />
                  {t.scalingInProgress}
                </>
              ) : capitalApplySuccess ? (
                <>
                  <Check className="w-4 h-4 text-white" />
                  {t.scaleSuccess}
                </>
              ) : (
                <>
                  <Sliders className="w-4 h-4" />
                  {t.scaleCapitalBtn}
                </>
              )}
            </button>
          </div>
        </div>

        {/* SECTION 2: Safety, Arm & Kill-Switch (4 Cols) */}
        <div className="lg:col-span-4 bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-5 flex flex-col justify-between">
          <div>
            <div className="flex items-center gap-2.5 mb-4">
              <div className="p-2 bg-red-500/10 text-red-400 rounded-lg border border-red-500/20">
                <ShieldAlert className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-white">{t.safetyTitle}</h3>
                <p className="text-xs text-slate-400">{t.safetySubtitle}</p>
              </div>
            </div>

            {/* Armed Live Toggle */}
            <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-3">
              <div className="flex items-center justify-between">
                <div>
                  <span className="text-xs font-bold text-white flex items-center gap-1.5">
                    {isLiveArmed ? <Unlock className="w-3.5 h-3.5 text-red-400" /> : <Lock className="w-3.5 h-3.5 text-amber-400" />}
                    {t.liveExecutionLabel}
                  </span>
                  <p className="text-[11px] text-slate-400 mt-0.5">
                    {isLiveArmed ? t.liveArmedStatus : t.liveLockedStatus}
                  </p>
                </div>
                <button
                  onClick={() => {
                    if (!isLiveArmed) {
                      setShowArmModal(true);
                    } else {
                      setIsLiveArmed(false);
                    }
                  }}
                  className={`px-3 py-1.5 text-xs font-bold font-mono rounded-lg border transition-all cursor-pointer ${
                    isLiveArmed
                      ? "bg-red-500/20 text-red-400 border-red-500/40 animate-pulse"
                      : "bg-slate-800 text-slate-300 border-slate-700 hover:border-slate-600"
                  }`}
                >
                  {isLiveArmed ? "ARMED (LIVE)" : "LOCKED"}
                </button>
              </div>
            </div>

            {/* Deterministic Risk Supremacy Indicator */}
            <div className="mt-3 p-3 bg-indigo-950/30 border border-indigo-500/20 rounded-xl flex items-center gap-2.5 text-xs text-indigo-300">
              <ShieldAlert className="w-4 h-4 text-indigo-400 shrink-0" />
              <span>{t.riskVetoNotice}</span>
            </div>
          </div>

          {/* Master Emergency Kill-Switch */}
          <div className="space-y-2 pt-2 border-t border-slate-800">
            <button
              onClick={handleTriggerKillSwitch}
              className="w-full py-3.5 bg-gradient-to-r from-red-700 via-red-600 to-rose-700 hover:from-red-600 hover:to-rose-600 text-white font-bold rounded-xl text-xs flex items-center justify-center gap-2 shadow-lg shadow-red-950/50 border border-red-500/50 cursor-pointer active:scale-98 transition-all"
            >
              <Power className="w-4 h-4 animate-pulse" />
              {t.masterKillSwitchBtn}
            </button>
            <p className="text-[10px] text-center text-slate-500">
              {t.killSwitchSubtext}
            </p>
          </div>
        </div>
      </div>

      {/* Kill Switch Alert Message */}
      {killSwitchTriggered && (
        <div className="p-4 bg-red-950/80 border border-red-500/50 rounded-2xl flex items-center gap-3 text-red-200 text-xs shadow-xl animate-fade-in">
          <AlertTriangle className="w-5 h-5 text-red-400 shrink-0" />
          <span className="font-mono">{killSwitchMessage}</span>
        </div>
      )}

      {/* SECTION 3: Broker Gateways Status */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="p-2 bg-indigo-500/10 text-indigo-400 rounded-lg border border-indigo-500/20">
              <Server className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-white">{t.brokerGatewaysTitle}</h3>
              <p className="text-xs text-slate-400">{t.brokerGatewaysSubtitle}</p>
            </div>
          </div>
          <div className="flex items-center gap-4 text-xs font-mono">
            <span className="text-slate-400">{t.slippageLimitLabel} <strong className="text-emerald-400">&le; 2.5 bps</strong></span>
            <span className="text-slate-400">{t.latencyTimeoutLabel} <strong className="text-cyan-400">&lt; 150 ms</strong></span>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {brokerGateways.map((bg) => (
            <div
              key={bg.id}
              className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-2.5 hover:border-slate-700 transition-all shadow-md"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-white">{bg.name}</span>
                <span className="px-2 py-0.5 bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 rounded text-[10px] font-mono flex items-center gap-1">
                  <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
                  {bg.status}
                </span>
              </div>
              <p className="text-[11px] text-slate-400">{bg.market}</p>
              <div className="flex items-center justify-between pt-1 border-t border-slate-900 text-[11px] font-mono">
                <span className="text-slate-500">{bg.version}</span>
                <span className="text-cyan-400 font-semibold flex items-center gap-1">
                  <Clock className="w-3 h-3" />
                  {bg.latencyMs} ms
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* SECTION 4: Live Active Positions Table */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="p-2 bg-cyan-500/10 text-cyan-400 rounded-lg border border-cyan-500/20">
              <Activity className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-white">{t.activePositionsTitle}</h3>
              <p className="text-xs text-slate-400">{t.activePositionsSubtitle}</p>
            </div>
          </div>
          <span className="text-xs font-mono text-slate-400">
            {t.activePositionsCount} <strong className="text-white">{positions.length}</strong>
          </span>
        </div>

        {positions.length === 0 ? (
          <div className="p-8 text-center bg-slate-950/40 border border-slate-800 rounded-xl">
            <CheckCircle2 className="w-8 h-8 text-slate-600 mx-auto mb-2" />
            <p className="text-xs text-slate-400">{t.noPositionsText}</p>
          </div>
        ) : (
          <div className="overflow-x-auto">
            <table className="w-full text-xs text-left rtl:text-right">
              <thead className="bg-slate-950/80 text-slate-400 uppercase font-mono text-[10px] border-b border-slate-800">
                <tr>
                  <th className="py-3 px-3">{t.colSymbol}</th>
                  <th className="py-3 px-3">{t.colMarket}</th>
                  <th className="py-3 px-3">{t.colSide}</th>
                  <th className="py-3 px-3">{t.colLots}</th>
                  <th className="py-3 px-3">{t.colEntryPrice}</th>
                  <th className="py-3 px-3">{t.colCurrentPrice}</th>
                  <th className="py-3 px-3">{t.colPnl}</th>
                  <th className="py-3 px-3">{t.colBreakEven}</th>
                  <th className="py-3 px-3">{t.colTrailingStop}</th>
                  <th className="py-3 px-3 text-right rtl:text-left">{t.colActions}</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60 font-mono">
                {positions.map((pos) => (
                  <tr key={pos.id} className="hover:bg-slate-800/40 transition-colors">
                    <td className="py-3 px-3 font-bold text-white">{pos.symbol}</td>
                    <td className="py-3 px-3 text-slate-400">{pos.market}</td>
                    <td className="py-3 px-3">
                      <span
                        className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                          pos.direction === "LONG"
                            ? "bg-emerald-500/20 text-emerald-400 border border-emerald-500/30"
                            : "bg-red-500/20 text-red-400 border border-red-500/30"
                        }`}
                      >
                        {pos.direction}
                      </span>
                    </td>
                    <td className="py-3 px-3 text-slate-300">{pos.lots}</td>
                    <td className="py-3 px-3 text-slate-300">{pos.entryPrice.toFixed(pos.entryPrice < 10 ? 5 : 2)}</td>
                    <td className="py-3 px-3 text-white font-semibold">{pos.currentPrice.toFixed(pos.currentPrice < 10 ? 5 : 2)}</td>
                    <td className="py-3 px-3">
                      <span className="text-emerald-400 font-bold">
                        +${pos.unrealizedPnl.toFixed(2)} (+{pos.rMultiple}R)
                      </span>
                    </td>
                    <td className="py-3 px-3">
                      {pos.isBreakEven ? (
                        <span className="px-2 py-0.5 bg-indigo-500/20 text-indigo-300 border border-indigo-500/40 rounded text-[10px] flex items-center gap-1 w-fit">
                          <CheckCircle2 className="w-3 h-3 text-indigo-400" />
                          {t.beLockedBadge}
                        </span>
                      ) : (
                        <span className="text-slate-500 text-[10px]">{t.bePendingBadge}</span>
                      )}
                    </td>
                    <td className="py-3 px-3 text-cyan-400">{pos.trailingStopPrice.toFixed(pos.trailingStopPrice < 10 ? 5 : 2)}</td>
                    <td className="py-3 px-3 text-right rtl:text-left space-x-1.5 rtl:space-x-reverse">
                      <button
                        onClick={() => handleLockPartial(pos.id)}
                        className="px-2 py-1 bg-indigo-600/30 hover:bg-indigo-600/50 text-indigo-300 border border-indigo-500/30 rounded text-[10px] cursor-pointer transition-all"
                        title="Lock 50% profits & trail stop"
                      >
                        {t.lock50Btn}
                      </button>
                      <button
                        onClick={() => handleClosePosition(pos.id)}
                        className="px-2 py-1 bg-red-600/30 hover:bg-red-600/50 text-red-300 border border-red-500/30 rounded text-[10px] cursor-pointer transition-all"
                      >
                        {t.closeBtn}
                      </button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {/* SECTION 5: Notifications Config */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="p-2 bg-amber-500/10 text-amber-400 rounded-lg border border-amber-500/20">
              <Bell className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-white">{t.notificationsTitle}</h3>
              <p className="text-xs text-slate-400">{t.notificationsSubtitle}</p>
            </div>
          </div>
          <button
            onClick={handleSendTestAlert}
            disabled={isSendingAlert}
            className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white font-semibold rounded-xl text-xs flex items-center gap-2 shadow-lg shadow-indigo-900/30 transition-all cursor-pointer"
          >
            {isSendingAlert ? <RefreshCw className="w-3.5 h-3.5 animate-spin" /> : <Send className="w-3.5 h-3.5" />}
            {t.sendTestAlertBtn}
          </button>
        </div>

        {alertSentStatus && (
          <div className="p-3 bg-emerald-950/60 border border-emerald-500/40 rounded-xl text-emerald-300 text-xs font-mono flex items-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
            <span>{alertSentStatus}</span>
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-3">
            <label className="text-xs font-bold text-white flex items-center gap-1.5">
              <Send className="w-3.5 h-3.5 text-cyan-400" />
              {t.telegramLabel}
            </label>
            <div className="space-y-2">
              <input
                type="text"
                value={telegramToken}
                onChange={(e) => setTelegramToken(e.target.value)}
                placeholder="Bot Token (e.g. 123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11)"
                className="w-full bg-slate-900 border border-slate-700 px-3 py-2 rounded-lg text-xs font-mono text-white focus:outline-none focus:border-indigo-500"
              />
              <input
                type="text"
                value={telegramChatId}
                onChange={(e) => setTelegramChatId(e.target.value)}
                placeholder="Chat ID (e.g. -1001234567890)"
                className="w-full bg-slate-900 border border-slate-700 px-3 py-2 rounded-lg text-xs font-mono text-white focus:outline-none focus:border-indigo-500"
              />
            </div>
          </div>

          <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-3">
            <label className="text-xs font-bold text-white flex items-center gap-1.5">
              <Radio className="w-3.5 h-3.5 text-indigo-400" />
              {t.discordLabel}
            </label>
            <input
              type="text"
              value={discordWebhook}
              onChange={(e) => setDiscordWebhook(e.target.value)}
              placeholder="Discord Webhook URL (https://discord.com/api/webhooks/...)"
              className="w-full bg-slate-900 border border-slate-700 px-3 py-2 rounded-lg text-xs font-mono text-white focus:outline-none focus:border-indigo-500"
            />
            <div className="flex flex-wrap gap-2 pt-1">
              {Object.entries(alertEvents).map(([key, val]) => (
                <button
                  key={key}
                  onClick={() => setAlertEvents((prev) => ({ ...prev, [key]: !val }))}
                  className={`px-2 py-1 rounded text-[10px] font-mono border transition-all cursor-pointer ${
                    val
                      ? "bg-emerald-500/20 text-emerald-300 border-emerald-500/40"
                      : "bg-slate-900 text-slate-500 border-slate-800"
                  }`}
                >
                  {key}: {val ? "ON" : "OFF"}
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>

      {/* SECTION 6: VPS Execution Nodes Manager */}
      <VPSManagerPanel />

      {/* SECTION 7: Multi-AI Account Pool & Token Rotator */}
      <AIKeysPoolPanel />

      {/* Arm Live Confirmation Modal */}
      {showArmModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-sm p-4">
          <div className="bg-slate-900 border border-red-500/40 rounded-2xl max-w-md w-full p-6 shadow-2xl space-y-5">
            <div className="flex items-center gap-3 text-red-400">
              <AlertTriangle className="w-6 h-6 shrink-0 animate-pulse" />
              <h3 className="text-base font-bold text-white">
                {isRtl ? "تأكيد تسليح التداول الحي (Arm Live Execution)" : "Confirm Arm Live Execution"}
              </h3>
            </div>
            <p className="text-xs text-slate-300 leading-relaxed">
              {isRtl
                ? "تحذير عالي الأهمية: عند تفعيل التداول الحي، سيتم إرسال أوامر حقيقية لوسطاء ECN / MT5 / Binance / IBKR بعد اجتياز محرك المخاطر."
                : "High-Priority Warning: Arming live execution allows real capital order routing to ECN / MT5 / Binance / IBKR brokers upon Risk Engine approval."}
            </p>
            <div className="space-y-2">
              <label className="text-[11px] text-slate-400 font-mono">
                {isRtl ? "اكتب كلمة ARM LIVE للمتابعة:" : "Type ARM LIVE to confirm:"}
              </label>
              <input
                type="text"
                value={confirmInput}
                onChange={(e) => setConfirmInput(e.target.value)}
                placeholder="ARM LIVE"
                className="w-full bg-slate-950 border border-slate-700 px-3 py-2 rounded-lg text-xs font-mono text-white focus:outline-none focus:border-red-500"
              />
            </div>
            <div className="flex justify-end gap-3 pt-2">
              <button
                onClick={() => {
                  setShowArmModal(false);
                  setConfirmInput("");
                }}
                className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-xl text-xs font-medium cursor-pointer"
              >
                {isRtl ? "إلغاء (Cancel)" : "Cancel"}
              </button>
              <button
                disabled={confirmInput !== "ARM LIVE"}
                onClick={() => {
                  setIsLiveArmed(true);
                  setShowArmModal(false);
                  setConfirmInput("");
                }}
                className="px-4 py-2 bg-red-600 hover:bg-red-500 disabled:opacity-40 text-white rounded-xl text-xs font-bold shadow-lg shadow-red-900/40 cursor-pointer"
              >
                {isRtl ? "تأكيد وتسليح (ARM NOW)" : "ARM NOW"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

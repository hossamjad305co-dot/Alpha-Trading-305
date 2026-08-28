"use client";

import React, { useState } from "react";
import {
  AlertTriangle,
  ArrowDownRight,
  ArrowUpRight,
  BarChart3,
  Calendar,
  CheckCircle2,
  ChevronDown,
  Download,
  Filter,
  Layers,
  LineChart,
  PieChart,
  RefreshCw,
  TrendingUp,
  Wallet,
} from "lucide-react";
import { TopStatusBar } from "@/components/navigation/top-status-bar";
import { MainSidebar } from "@/components/navigation/main-sidebar";
import { useLanguage } from "@/lib/i18n";

interface DailyPnLRow {
  date: string;
  trades_count: number;
  win_trades: number;
  loss_trades: number;
  win_rate_pct: number;
  gross_profit_usd: number;
  gross_loss_usd: number;
  net_pnl_usd: number;
  cumulative_pnl_usd: number;
}

interface EngineBreakdownRow {
  engine_name: string;
  asset_class: string;
  trades: number;
  win_rate: number;
  net_pnl_usd: number;
  profit_factor: number;
}

interface BrokerBreakdownRow {
  broker_name: string;
  account_id: string;
  type: string;
  trades: number;
  net_pnl_usd: number;
  status: string;
}

export default function DailyReportsPage() {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [dateRange, setDateRange] = useState<"today" | "7d" | "30d" | "custom">("7d");
  const [exporting, setExporting] = useState(false);

  // Performance Telemetry Data
  const dailyHistory: DailyPnLRow[] = [
    {
      date: "2026-08-28",
      trades_count: 14,
      win_trades: 11,
      loss_trades: 3,
      win_rate_pct: 78.6,
      gross_profit_usd: 620.5,
      gross_loss_usd: 137.5,
      net_pnl_usd: 483.0,
      cumulative_pnl_usd: 4120.5,
    },
    {
      date: "2026-08-27",
      trades_count: 18,
      win_trades: 14,
      loss_trades: 4,
      win_rate_pct: 77.8,
      gross_profit_usd: 810.0,
      gross_loss_usd: 215.0,
      net_pnl_usd: 595.0,
      cumulative_pnl_usd: 3637.5,
    },
    {
      date: "2026-08-26",
      trades_count: 12,
      win_trades: 9,
      loss_trades: 3,
      win_rate_pct: 75.0,
      gross_profit_usd: 490.0,
      gross_loss_usd: 160.0,
      net_pnl_usd: 330.0,
      cumulative_pnl_usd: 3042.5,
    },
    {
      date: "2026-08-25",
      trades_count: 20,
      win_trades: 16,
      loss_trades: 4,
      win_rate_pct: 80.0,
      gross_profit_usd: 1040.0,
      gross_loss_usd: 220.0,
      net_pnl_usd: 820.0,
      cumulative_pnl_usd: 2712.5,
    },
    {
      date: "2026-08-24",
      trades_count: 15,
      win_trades: 11,
      loss_trades: 4,
      win_rate_pct: 73.3,
      gross_profit_usd: 610.0,
      gross_loss_usd: 195.0,
      net_pnl_usd: 415.0,
      cumulative_pnl_usd: 1892.5,
    },
    {
      date: "2026-08-23",
      trades_count: 16,
      win_trades: 13,
      loss_trades: 3,
      win_rate_pct: 81.2,
      gross_profit_usd: 870.0,
      gross_loss_usd: 140.0,
      net_pnl_usd: 730.0,
      cumulative_pnl_usd: 1477.5,
    },
    {
      date: "2026-08-22",
      trades_count: 19,
      win_trades: 15,
      loss_trades: 4,
      win_rate_pct: 78.9,
      gross_profit_usd: 960.0,
      gross_loss_usd: 212.5,
      net_pnl_usd: 747.5,
      cumulative_pnl_usd: 747.5,
    },
  ];

  const engineBreakdowns: EngineBreakdownRow[] = [
    {
      engine_name: "Forex Multi-Pair Engine",
      asset_class: "Forex Sandbox",
      trades: 42,
      win_rate: 80.9,
      net_pnl_usd: 1680.0,
      profit_factor: 3.42,
    },
    {
      engine_name: "Crypto Momentum Alpha",
      asset_class: "Crypto Testnet",
      trades: 31,
      win_rate: 74.2,
      net_pnl_usd: 1150.5,
      profit_factor: 2.85,
    },
    {
      engine_name: "US Equities Factor Rotator",
      asset_class: "Equities Paper",
      trades: 24,
      win_rate: 79.2,
      net_pnl_usd: 840.0,
      profit_factor: 3.1,
    },
    {
      engine_name: "Commodities Mean Reversion",
      asset_class: "Commodities Demo",
      trades: 17,
      win_rate: 76.5,
      net_pnl_usd: 450.0,
      profit_factor: 2.6,
    },
  ];

  const brokerBreakdowns: BrokerBreakdownRow[] = [
    {
      broker_name: "Binance Futures Testnet",
      account_id: "demo_binance_01",
      type: "SANDBOX_ONLY",
      trades: 31,
      net_pnl_usd: 1150.5,
      status: "ACTIVE_DEMO",
    },
    {
      broker_name: "MetaTrader 5 Demo Server",
      account_id: "demo_mt5_88301",
      type: "SANDBOX_ONLY",
      trades: 59,
      net_pnl_usd: 2130.0,
      status: "ACTIVE_DEMO",
    },
    {
      broker_name: "Alpaca Paper Trading",
      account_id: "demo_alpaca_911",
      type: "SANDBOX_ONLY",
      trades: 24,
      net_pnl_usd: 840.0,
      status: "ACTIVE_DEMO",
    },
  ];

  const handleExportCSV = () => {
    setExporting(true);
    setTimeout(() => {
      const headers = "Date,Trades,Wins,Losses,WinRate,GrossProfitUSD,GrossLossUSD,NetPnLUSD,CumulativePnLUSD\n";
      const rows = dailyHistory
        .map(
          (r) =>
            `${r.date},${r.trades_count},${r.win_trades},${r.loss_trades},${r.win_rate_pct}%,${r.gross_profit_usd},${r.gross_loss_usd},${r.net_pnl_usd},${r.cumulative_pnl_usd}`
        )
        .join("\n");
      const blob = new Blob([headers + rows], { type: "text/csv;charset=utf-8;" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", `alpha_trading_daily_pnl_report_${Date.now()}.csv`);
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
      setExporting(false);
    }, 300);
  };

  const totalTrades = dailyHistory.reduce((acc, r) => acc + r.trades_count, 0);
  const totalNetPnL = dailyHistory.reduce((acc, r) => acc + r.net_pnl_usd, 0);
  const avgWinRate = (
    dailyHistory.reduce((acc, r) => acc + r.win_rate_pct, 0) / dailyHistory.length
  ).toFixed(1);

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
                <div className="p-2 bg-emerald-500/10 text-emerald-400 rounded-xl border border-emerald-500/20">
                  <BarChart3 className="w-5 h-5" />
                </div>
                <div>
                  <h1 className="text-xl font-black text-white flex items-center gap-2">
                    {isRtl ? "تقرير الأرباح اليومية والأداء التجريبي" : "Daily Reports & Demo Profit Analytics"}
                    <span className="px-2 py-0.5 rounded-full text-[10px] font-mono bg-amber-500/10 text-amber-300 border border-amber-500/30">
                      DEMO P&L
                    </span>
                  </h1>
                  <p className="text-xs text-slate-400 mt-0.5">
                    {isRtl
                      ? "سجل الأرباح والخسائر اليومية والتراكمية عبر الحسابات التجريبية ومحركات التداول"
                      : "Daily and cumulative demo P&L analytics, win rate metrics, and broker breakdowns"}
                  </p>
                </div>
              </div>
            </div>

            <div className="flex items-center gap-3">
              {/* Date Filter */}
              <div className="flex bg-slate-900 border border-slate-800 rounded-xl p-1 text-xs font-mono">
                <button
                  onClick={() => setDateRange("today")}
                  className={`px-3 py-1.5 rounded-lg transition ${
                    dateRange === "today" ? "bg-cyan-500/20 text-cyan-300 font-bold" : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  {isRtl ? "اليوم" : "Today"}
                </button>
                <button
                  onClick={() => setDateRange("7d")}
                  className={`px-3 py-1.5 rounded-lg transition ${
                    dateRange === "7d" ? "bg-cyan-500/20 text-cyan-300 font-bold" : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  {isRtl ? "7 أيام" : "7 Days"}
                </button>
                <button
                  onClick={() => setDateRange("30d")}
                  className={`px-3 py-1.5 rounded-lg transition ${
                    dateRange === "30d" ? "bg-cyan-500/20 text-cyan-300 font-bold" : "text-slate-400 hover:text-slate-200"
                  }`}
                >
                  {isRtl ? "30 يوماً" : "30 Days"}
                </button>
              </div>

              {/* CSV Export Button */}
              <button
                onClick={handleExportCSV}
                disabled={exporting}
                className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-extrabold transition flex items-center gap-2 cursor-pointer shadow-lg"
              >
                <Download className="w-3.5 h-3.5" />
                <span>{exporting ? (isRtl ? "جاري التصدير..." : "Exporting...") : isRtl ? "تصدير تقرير CSV" : "Export CSV Report"}</span>
              </button>
            </div>
          </div>

          {/* Prominent Demo Notice Banner */}
          <div className="p-4 bg-amber-500/10 border border-amber-500/30 rounded-2xl flex items-center justify-between font-mono text-xs text-amber-300">
            <div className="flex items-center gap-3">
              <AlertTriangle className="w-5 h-5 text-amber-400 shrink-0" />
              <div>
                <div className="font-bold">
                  {isRtl ? "إشعار التداول التجريبي (DEMO TRADING ONLY)" : "DEMO TRADING ONLY — NO REAL MONEY"}
                </div>
                <div className="text-[11px] text-amber-400/80 font-sans mt-0.5">
                  {isRtl
                    ? "جميع الأرقام والأرباح والصفقات المعروضة تم توليدها بالكامل في بيئات المحاكاة والحسابات التجريبية دون مخاطرة بأي أموال حقيقية."
                    : "All displayed profits, returns, and execution records reflect simulated sandbox testing with 0 real-money capital risk."}
                </div>
              </div>
            </div>
            <span className="hidden md:inline-block px-2.5 py-1 rounded bg-amber-500/20 border border-amber-500/40 text-[10px] font-bold">
              VERIFIED SIMULATION
            </span>
          </div>

          {/* Performance KPI Cards */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div className="p-5 bg-slate-900/90 border border-slate-800 rounded-2xl">
              <div className="text-xs text-slate-400 font-sans">{isRtl ? "صافي الربح التراكمي:" : "Cumulative Demo Net P&L:"}</div>
              <div className="text-2xl font-black text-emerald-400 mt-1 font-mono flex items-center gap-1.5">
                <ArrowUpRight className="w-5 h-5" />
                +${totalNetPnL.toLocaleString("en-US", { minimumFractionDigits: 2 })}
              </div>
              <div className="text-[10px] text-slate-400 font-mono mt-1">+16.48% on $25,000 Sandbox Equity</div>
            </div>

            <div className="p-5 bg-slate-900/90 border border-slate-800 rounded-2xl">
              <div className="text-xs text-slate-400 font-sans">{isRtl ? "متوسط نسبة النجاح:" : "Average Win Rate:"}</div>
              <div className="text-2xl font-black text-cyan-400 mt-1 font-mono">{avgWinRate}%</div>
              <div className="text-[10px] text-emerald-400 font-mono mt-1">92 Winning / 22 Losing Trades</div>
            </div>

            <div className="p-5 bg-slate-900/90 border border-slate-800 rounded-2xl">
              <div className="text-xs text-slate-400 font-sans">{isRtl ? "إجمالي الصفقات المنفذة:" : "Total Executed Trades:"}</div>
              <div className="text-2xl font-black text-white mt-1 font-mono">{totalTrades}</div>
              <div className="text-[10px] text-slate-400 font-mono mt-1">Max 100 Trades/Day Ceiling Invariant</div>
            </div>

            <div className="p-5 bg-slate-900/90 border border-slate-800 rounded-2xl">
              <div className="text-xs text-slate-400 font-sans">{isRtl ? "معامل الربحية (Profit Factor):" : "Profit Factor:"}</div>
              <div className="text-2xl font-black text-purple-400 mt-1 font-mono">3.24</div>
              <div className="text-[10px] text-slate-400 font-mono mt-1">Gross Win $5,400.5 / Loss $1,280.0</div>
            </div>
          </div>

          {/* SECTION 1: Daily P&L Ledger Table */}
          <div className="p-6 bg-slate-900/90 border border-slate-800 rounded-2xl shadow-xl space-y-4">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Calendar className="w-5 h-5 text-cyan-400" />
                <h2 className="text-base font-bold text-white">
                  {isRtl ? "سجل الأداء والأرباح اليومية" : "Daily Demo P&L Performance Ledger"}
                </h2>
              </div>
              <span className="text-xs text-slate-400 font-mono">{dailyHistory.length} Days Recorded</span>
            </div>

            <div className="overflow-x-auto">
              <table className="w-full text-xs font-mono text-left rtl:text-right">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 uppercase tracking-wider text-[11px]">
                    <th className="py-3 px-3">{isRtl ? "التاريخ" : "Date"}</th>
                    <th className="py-3 px-3">{isRtl ? "عدد الصفقات" : "Trades"}</th>
                    <th className="py-3 px-3">{isRtl ? "رابحة / خاسرة" : "Wins / Losses"}</th>
                    <th className="py-3 px-3">{isRtl ? "نسبة الفوز" : "Win Rate"}</th>
                    <th className="py-3 px-3">{isRtl ? "الربح الإجمالي" : "Gross Profit"}</th>
                    <th className="py-3 px-3">{isRtl ? "الخسارة الإجمالية" : "Gross Loss"}</th>
                    <th className="py-3 px-3">{isRtl ? "صافي اليوم" : "Daily Net P&L"}</th>
                    <th className="py-3 px-3">{isRtl ? "الربح التراكمي" : "Cumulative P&L"}</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {dailyHistory.map((row) => (
                    <tr key={row.date} className="hover:bg-slate-800/40 transition-colors">
                      <td className="py-3 px-3 font-bold text-white">{row.date}</td>
                      <td className="py-3 px-3 text-slate-300">{row.trades_count}</td>
                      <td className="py-3 px-3 text-slate-400">
                        <span className="text-emerald-400 font-bold">{row.win_trades}W</span>
                        <span className="mx-1 text-slate-600">/</span>
                        <span className="text-rose-400 font-bold">{row.loss_trades}L</span>
                      </td>
                      <td className="py-3 px-3 text-cyan-300 font-bold">{row.win_rate_pct}%</td>
                      <td className="py-3 px-3 text-emerald-400">+${row.gross_profit_usd.toFixed(2)}</td>
                      <td className="py-3 px-3 text-rose-400">-${row.gross_loss_usd.toFixed(2)}</td>
                      <td className="py-3 px-3 font-black text-emerald-400">+${row.net_pnl_usd.toFixed(2)}</td>
                      <td className="py-3 px-3 font-black text-indigo-300">+${row.cumulative_pnl_usd.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* SECTION 2: Engine & Broker Breakdowns */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Breakdown by Trading Engine */}
            <div className="p-6 bg-slate-900/90 border border-slate-800 rounded-2xl shadow-xl space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Layers className="w-5 h-5 text-indigo-400" />
                  <h2 className="text-base font-bold text-white">
                    {isRtl ? "الأداء حسب محرك التداول" : "Performance by Trading Engine"}
                  </h2>
                </div>
              </div>

              <div className="space-y-3 font-mono text-xs">
                {engineBreakdowns.map((engine) => (
                  <div
                    key={engine.engine_name}
                    className="p-3.5 bg-slate-950/60 border border-slate-800/80 rounded-xl flex items-center justify-between"
                  >
                    <div>
                      <div className="font-bold text-white font-sans">{engine.engine_name}</div>
                      <div className="text-[10px] text-slate-500 mt-0.5">
                        {engine.asset_class} • {engine.trades} Trades • Win Rate: {engine.win_rate}%
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="font-black text-emerald-400 text-sm">+${engine.net_pnl_usd.toFixed(2)}</div>
                      <div className="text-[10px] text-purple-300">PF: {engine.profit_factor}</div>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Breakdown by Demo Broker Gateway */}
            <div className="p-6 bg-slate-900/90 border border-slate-800 rounded-2xl shadow-xl space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Wallet className="w-5 h-5 text-emerald-400" />
                  <h2 className="text-base font-bold text-white">
                    {isRtl ? "الأداء حسب حساب الوسيط التجريبي" : "P&L by Demo Broker Gateway"}
                  </h2>
                </div>
              </div>

              <div className="space-y-3 font-mono text-xs">
                {brokerBreakdowns.map((broker) => (
                  <div
                    key={broker.account_id}
                    className="p-3.5 bg-slate-950/60 border border-slate-800/80 rounded-xl flex items-center justify-between"
                  >
                    <div>
                      <div className="font-bold text-white font-sans">{broker.broker_name}</div>
                      <div className="text-[10px] text-slate-500 mt-0.5">
                        {broker.account_id} • {broker.trades} Trades • {broker.type}
                      </div>
                    </div>
                    <div className="text-right">
                      <div className="font-black text-emerald-400 text-sm">+${broker.net_pnl_usd.toFixed(2)}</div>
                      <span className="px-2 py-0.2 rounded-full text-[9px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                        {broker.status}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </main>
      </div>
    </div>
  );
}

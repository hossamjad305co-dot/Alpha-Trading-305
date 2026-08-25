"use client";

import React, { useState } from "react";
import {
  Globe,
  Coins,
  BarChart3,
  Boxes,
  Flame,
  LineChart,
  Layers,
  Percent,
  Landmark,
  Building2,
  Leaf,
  Scale,
  PieChart,
  ArrowRight,
  Sliders,
  CheckCircle2,
  ChevronRight,
} from "lucide-react";
import { MarketControlPanel } from "./market-control-panel";
import { useI18n } from "@/lib/i18n";

export interface MarketItem {
  id: string;
  number: number;
  name: string;
  category: string;
  icon: any;
  riskBudget: number;
  confidence: number;
  targetRR: string;
  primaryModel: string;
  status: "ACTIVE" | "STANDBY" | "DISABLED";
}

const MARKETS_DATA: MarketItem[] = [
  { id: "FOREX", number: 1, name: "Forex", category: "Currencies & Majors", icon: Globe, riskBudget: 250, confidence: 80, targetRR: "1:2.25", primaryModel: "4-Tier MTF Quant", status: "ACTIVE" },
  { id: "CRYPTO", number: 2, name: "Crypto", category: "Funding Arbitrage & Majors", icon: Coins, riskBudget: 150, confidence: 85, targetRR: "1:2.50", primaryModel: "Delta-Neutral Engine", status: "ACTIVE" },
  { id: "EQUITIES", number: 3, name: "Equities / Stocks", category: "Global Equities", icon: BarChart3, riskBudget: 300, confidence: 75, targetRR: "1:2.00", primaryModel: "Fundamental & Momentum", status: "ACTIVE" },
  { id: "ETF", number: 4, name: "ETFs", category: "Index & Sector Baskets", icon: Boxes, riskBudget: 200, confidence: 78, targetRR: "1:2.00", primaryModel: "Sector Rotation", status: "ACTIVE" },
  { id: "COMMODITIES", number: 5, name: "Commodities", category: "Gold, Silver, Energy", icon: Flame, riskBudget: 200, confidence: 80, targetRR: "1:2.25", primaryModel: "Macro Trend", status: "ACTIVE" },
  { id: "INDICES", number: 6, name: "Indices", category: "S&P 500, Nasdaq, DAX", icon: LineChart, riskBudget: 250, confidence: 82, targetRR: "1:2.25", primaryModel: "Volatility Breakout", status: "ACTIVE" },
  { id: "FUTURES", number: 7, name: "Futures", category: "CME / Eurex Contracts", icon: Layers, riskBudget: 200, confidence: 80, targetRR: "1:2.50", primaryModel: "Basis & Roll Sizer", status: "ACTIVE" },
  { id: "OPTIONS", number: 8, name: "Options", category: "Defined-Risk Spreads", icon: Percent, riskBudget: 150, confidence: 85, targetRR: "1:1.85", primaryModel: "Options Greeks Quant", status: "ACTIVE" },
  { id: "BONDS", number: 9, name: "Bonds / Fixed Income", category: "US Treasuries & Yield", icon: Landmark, riskBudget: 150, confidence: 88, targetRR: "1:1.75", primaryModel: "Yield Curve Arbitrage", status: "ACTIVE" },
  { id: "REITS", number: 10, name: "REITs", category: "Real Estate & Dividend Flow", icon: Building2, riskBudget: 100, confidence: 78, targetRR: "1:2.00", primaryModel: "Income & Dividend", status: "ACTIVE" },
  { id: "CARBON_MARKETS", number: 11, name: "Carbon Markets", category: "EU ETS & Voluntary Offsets", icon: Leaf, riskBudget: 100, confidence: 75, targetRR: "1:2.50", primaryModel: "Carbon Policy Engine", status: "ACTIVE" },
  { id: "INTEREST_RATES", number: 12, name: "Interest Rate Products", category: "SOFR & Central Bank Futures", icon: Scale, riskBudget: 150, confidence: 82, targetRR: "1:2.00", primaryModel: "Rate Parity Engine", status: "ACTIVE" },
];

export function MarketsListView() {
  const { isRtl } = useI18n();
  const [selectedMarket, setSelectedMarket] = useState<string | null>(null);

  if (selectedMarket) {
    return (
      <div className="space-y-4">
        <button
          onClick={() => setSelectedMarket(null)}
          className="flex items-center gap-2 px-3 py-1.5 bg-slate-900 hover:bg-slate-800 text-slate-300 rounded-lg text-xs font-mono font-bold transition cursor-pointer border border-slate-800"
        >
          <span>{isRtl ? "← العودة إلى قائمة الأسواق الـ 12" : "← Back to 12 Markets Overview"}</span>
        </button>
        <MarketControlPanel marketId={selectedMarket} />
      </div>
    );
  }

  return (
    <div className="space-y-5">
      {/* Header */}
      <div className="p-4 bg-slate-900 border border-slate-800 rounded-xl">
        <h2 className="text-base font-bold text-white flex items-center gap-2">
          <Globe className="w-5 h-5 text-indigo-400" />
          {isRtl ? "محركات أسواق التداول المستقلة (12 Market Engines)" : "12 Independent Market Engines"}
        </h2>
        <p className="text-xs text-slate-400 mt-1">
          {isRtl
            ? "انقر على أي سوق لفتح لوحة التحكم الخاصة به وضبط ميزانية المخاطر، نسبة الهدف، وحساسية الأخبار."
            : "Select any market below to configure its risk parameters, execution mode, and AI model assignment."}
        </p>
      </div>

      {/* Clean Markets Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3 font-mono text-xs">
        {MARKETS_DATA.map((m) => {
          const Icon = m.icon;
          return (
            <div
              key={m.id}
              onClick={() => setSelectedMarket(m.id)}
              className="p-4 bg-slate-900 hover:bg-slate-800/80 border border-slate-800 hover:border-indigo-500/50 rounded-xl transition-all cursor-pointer space-y-2.5 shadow-sm group"
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                  <div className="p-2 rounded-lg bg-indigo-500/10 text-indigo-400 group-hover:text-indigo-300 border border-indigo-500/20">
                    <Icon className="w-4 h-4" />
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-white font-sans">{m.number}. {m.name}</h3>
                    <p className="text-[10px] text-slate-400">{m.category}</p>
                  </div>
                </div>
                <span className="px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 text-[10px] font-bold">
                  {m.status}
                </span>
              </div>

              <div className="pt-2 border-t border-slate-800/80 grid grid-cols-2 gap-2 text-[11px]">
                <div>
                  <span className="text-slate-500 block text-[10px]">RISK BUDGET</span>
                  <span className="text-white font-bold">${m.riskBudget}</span>
                </div>
                <div>
                  <span className="text-slate-500 block text-[10px]">TARGET R:R</span>
                  <span className="text-cyan-400 font-bold">{m.targetRR}</span>
                </div>
              </div>

              <div className="pt-1.5 flex items-center justify-between text-[11px] text-indigo-400 group-hover:text-indigo-300 font-sans font-bold">
                <span>{isRtl ? "تعديل إعدادات السوق" : "Configure Engine"}</span>
                <ChevronRight className="w-3.5 h-3.5 rtl:rotate-180" />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

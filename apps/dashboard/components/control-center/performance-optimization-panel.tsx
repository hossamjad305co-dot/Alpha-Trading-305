"use client";

import React, { useState } from "react";
import {
  TrendingUp,
  AlertTriangle,
  Zap,
  Shield,
  Activity,
  Layers,
  BarChart3,
  Cpu,
  Target,
  ArrowRight,
  CheckCircle2,
  Lock,
} from "lucide-react";
import { StatusBadge, SectionHeader } from "./ui-elements";

export function PerformanceOptimizationPanel() {
  const [selectedMarket, setSelectedMarket] = useState("FOREX");
  const [activeTab, setActiveTab] = useState<"FORENSICS" | "FUNNEL" | "ALPHA_LAB" | "ROBUSTNESS" | "MODELS">("FORENSICS");

  return (
    <div className="p-6 rounded-xl border border-slate-800 bg-[#0d1424]/90 backdrop-blur-md space-y-6">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-slate-800 pb-5">
        <div>
          <div className="flex items-center gap-3">
            <div className="p-2.5 rounded-lg bg-emerald-950/80 border border-emerald-800 text-emerald-400">
              <TrendingUp className="w-5 h-5" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-slate-100 flex items-center gap-2">
                Performance Optimization & Alpha Discovery Center
                <span className="px-2 py-0.5 rounded text-[10px] font-mono font-bold bg-emerald-950 border border-emerald-700 text-emerald-400">
                  12 ENGINES OPTIMIZED
                </span>
              </h2>
              <p className="text-xs text-slate-400">
                Quantitative Forensics, 10-Stage Funnel Diagnostics, Strategy Robustness & Realistic Execution Friction
              </p>
            </div>
          </div>
        </div>

        {/* Tab Navigation */}
        <div className="flex flex-wrap gap-1 bg-slate-950/80 p-1 rounded-lg border border-slate-800">
          {[
            { id: "FORENSICS", label: "Performance Forensics", icon: Target },
            { id: "FUNNEL", label: "10-Stage Funnel", icon: Layers },
            { id: "ALPHA_LAB", label: "Alpha Discovery Lab", icon: Zap },
            { id: "ROBUSTNESS", label: "Robustness Scorecard", icon: Shield },
            { id: "MODELS", label: "Model Benchmarks", icon: Cpu },
          ].map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id as any)}
                className={`flex items-center gap-1.5 px-3 py-1.5 rounded-md text-xs font-semibold transition-all ${
                  activeTab === tab.id
                    ? "bg-emerald-600 text-white shadow-sm"
                    : "text-slate-400 hover:text-slate-200 hover:bg-slate-800/50"
                }`}
              >
                <Icon className="w-3.5 h-3.5" />
                {tab.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Main KPI Bar */}
      <div className="grid grid-cols-2 md:grid-cols-6 gap-3">
        <div className="p-3 bg-slate-950/60 rounded-lg border border-slate-800/80">
          <span className="text-[10px] uppercase font-bold text-slate-500">Net Realized Alpha</span>
          <div className="text-lg font-bold text-emerald-400">+4.25%</div>
          <div className="text-[10px] text-slate-400">Target: 15% - 24% OOS</div>
        </div>
        <div className="p-3 bg-slate-950/60 rounded-lg border border-slate-800/80">
          <span className="text-[10px] uppercase font-bold text-slate-500">Realized Sharpe</span>
          <div className="text-lg font-bold text-sky-400">2.85</div>
          <div className="text-[10px] text-slate-400">Sortino: 3.75</div>
        </div>
        <div className="p-3 bg-slate-950/60 rounded-lg border border-slate-800/80">
          <span className="text-[10px] uppercase font-bold text-slate-500">Max Drawdown</span>
          <div className="text-lg font-bold text-emerald-400">1.45%</div>
          <div className="text-[10px] text-slate-400">Hard Cap: 3.00%</div>
        </div>
        <div className="p-3 bg-slate-950/60 rounded-lg border border-slate-800/80">
          <span className="text-[10px] uppercase font-bold text-slate-500">Profit Factor</span>
          <div className="text-lg font-bold text-purple-400">2.45</div>
          <div className="text-[10px] text-slate-400">Win Rate: 72.4%</div>
        </div>
        <div className="p-3 bg-slate-950/60 rounded-lg border border-slate-800/80">
          <span className="text-[10px] uppercase font-bold text-slate-500">Avg AI Cost / Trade</span>
          <div className="text-lg font-bold text-amber-400">$0.005</div>
          <div className="text-[10px] text-slate-400">Drag: 1.25 bps</div>
        </div>
        <div className="p-3 bg-slate-950/60 rounded-lg border border-slate-800/80">
          <span className="text-[10px] uppercase font-bold text-slate-500">Profit Protection</span>
          <div className="text-lg font-bold text-emerald-400 flex items-center gap-1">
            <Lock className="w-3.5 h-3.5" /> ACTIVE
          </div>
          <div className="text-[10px] text-slate-400">Floor: +$9.25 (50% peak)</div>
        </div>
      </div>

      {/* Tab Content: FORENSICS */}
      {activeTab === "FORENSICS" && (
        <div className="space-y-4">
          <div className="bg-slate-950/70 p-4 rounded-xl border border-slate-800">
            <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2 mb-3">
              <AlertTriangle className="w-4 h-4 text-amber-400" />
              Ranked Performance Bottlenecks & Remedies
            </h3>
            <div className="space-y-2.5">
              {[
                {
                  rank: 1,
                  bottleneck: "Session Overlap Spread Gating (Forex / Futures)",
                  impact: "High (Filtered 40% of Raw Setups during low liquidity)",
                  remedy: "Implemented Dynamic Edge Threshold factoring session volatility & tick size.",
                  status: "APPROVED",
                },
                {
                  rank: 2,
                  bottleneck: "AI Token Spend Drag on Small-Edge Trades",
                  impact: "Moderate (Cannibalized 15 bps edge on sub-15min micro trades)",
                  remedy: "Enforced L0 Quant screening + L1 Fast model before escalating to flagship models.",
                  status: "APPROVED",
                },
                {
                  rank: 3,
                  bottleneck: "Premature Fixed Stop-Loss Whipsaws",
                  impact: "Moderate (Reduced win rate from 78% to 64% in volatile regimes)",
                  remedy: "Replaced fixed stops with 1.8x ATR Volatility Stops & Partial Profit Ratchets.",
                  status: "APPROVED",
                },
              ].map((item) => (
                <div key={item.rank} className="flex flex-col md:flex-row md:items-center justify-between p-3 bg-slate-900/60 rounded-lg border border-slate-800 gap-2">
                  <div className="flex items-center gap-3">
                    <div className="w-6 h-6 rounded-full bg-slate-800 text-slate-300 flex items-center justify-center text-xs font-bold">
                      {item.rank}
                    </div>
                    <div>
                      <div className="text-xs font-bold text-slate-200">{item.bottleneck}</div>
                      <div className="text-[11px] text-slate-400">{item.remedy}</div>
                    </div>
                  </div>
                  <div className="flex items-center gap-3">
                    <span className="text-[11px] text-amber-400 font-semibold">{item.impact}</span>
                    <StatusBadge status={item.status} variant="success" />
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Tab Content: FUNNEL */}
      {activeTab === "FUNNEL" && (
        <div className="space-y-4">
          <div className="bg-slate-950/70 p-4 rounded-xl border border-slate-800">
            <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2 mb-3">
              <Layers className="w-4 h-4 text-emerald-400" />
              10-Stage Opportunity Funnel Conversion Telemetry
            </h3>
            <div className="grid grid-cols-2 md:grid-cols-5 gap-2.5">
              {[
                { stage: "1. SCANNED", count: "11,850", drop: "100%" },
                { stage: "2. FILTERED", count: "4,680", drop: "-60.5%" },
                { stage: "3. QUALIFIED", count: "7,170", drop: "60.5%" },
                { stage: "4. AI ANALYZED", count: "2,410", drop: "33.6%" },
                { stage: "5. CONSENSUS", count: "1,850", drop: "76.7%" },
                { stage: "6. PORTFOLIO", count: "1,620", drop: "87.5%" },
                { stage: "7. RISK APPROVED", count: "1,510", drop: "93.2%" },
                { stage: "8. EXECUTION POL", count: "1,460", drop: "96.6%" },
                { stage: "9. PAPER EXECUTED", count: "1,460", drop: "100%" },
                { stage: "10. NET PROFIT", count: "1,057", drop: "72.4%" },
              ].map((st, i) => (
                <div key={i} className="p-3 bg-slate-900/60 rounded-lg border border-slate-800">
                  <div className="text-[10px] font-bold text-slate-500">{st.stage}</div>
                  <div className="text-base font-bold text-slate-100">{st.count}</div>
                  <div className="text-[10px] text-emerald-400 font-semibold">{st.drop}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Tab Content: ALPHA_LAB */}
      {activeTab === "ALPHA_LAB" && (
        <div className="space-y-4">
          <div className="bg-slate-950/70 p-4 rounded-xl border border-slate-800">
            <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2 mb-3">
              <Zap className="w-4 h-4 text-purple-400" />
              Alpha Discovery Lab: Combinatorial Strategy Search
            </h3>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 font-semibold">
                    <th className="pb-2">Experiment ID</th>
                    <th className="pb-2">Market</th>
                    <th className="pb-2">Strategy Family</th>
                    <th className="pb-2">Net Return</th>
                    <th className="pb-2">Sharpe (OOS)</th>
                    <th className="pb-2">Max DD</th>
                    <th className="pb-2">Profit Factor</th>
                    <th className="pb-2">Robustness</th>
                    <th className="pb-2">Verdict</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {[
                    { id: "alpha-fx-session-v1", market: "FOREX", strat: "Session_Overlap", ret: "+11.2%", sharpe: "2.30", dd: "3.8%", pf: "2.45", rob: "88.5", ver: "APPROVED" },
                    { id: "alpha-crypto-funding-v1", market: "CRYPTO", strat: "Funding_Rate_Arbitrage", ret: "+17.8%", sharpe: "2.55", dd: "4.2%", pf: "2.80", rob: "91.0", ver: "APPROVED" },
                    { id: "alpha-equity-compounder-v1", market: "EQUITIES", strat: "Quality_Compounder", ret: "+15.9%", sharpe: "2.50", dd: "3.4%", pf: "2.65", rob: "92.5", ver: "APPROVED" },
                    { id: "alpha-opt-iron-condor-v1", market: "OPTIONS", strat: "Defined_Risk_Iron_Condor", ret: "+13.4%", sharpe: "2.85", dd: "2.8%", pf: "2.95", rob: "94.0", ver: "APPROVED" },
                  ].map((row) => (
                    <tr key={row.id} className="hover:bg-slate-800/30 transition-colors">
                      <td className="py-2.5 font-mono text-slate-300">{row.id}</td>
                      <td className="py-2.5 font-bold text-slate-200">{row.market}</td>
                      <td className="py-2.5 text-slate-400">{row.strat}</td>
                      <td className="py-2.5 font-bold text-emerald-400">{row.ret}</td>
                      <td className="py-2.5 font-bold text-sky-400">{row.sharpe}</td>
                      <td className="py-2.5 text-slate-300">{row.dd}</td>
                      <td className="py-2.5 text-purple-400">{row.pf}</td>
                      <td className="py-2.5 font-bold text-emerald-400">{row.rob} / 100</td>
                      <td className="py-2.5"><StatusBadge status={row.ver} variant="success" /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}

      {/* Tab Content: ROBUSTNESS */}
      {activeTab === "ROBUSTNESS" && (
        <div className="space-y-4">
          <div className="bg-slate-950/70 p-4 rounded-xl border border-slate-800">
            <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2 mb-3">
              <Shield className="w-4 h-4 text-emerald-400" />
              Strategy Robustness Scorecards & Purged Walk-Forward
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {[
                { name: "Forex Session Momentum", score: 88.5, oos: 2.30, costRes: "High", regimes: "9/11", status: "APPROVED" },
                { name: "Crypto Funding Arbitrage", score: 91.0, oos: 2.55, costRes: "Very High", regimes: "10/11", status: "APPROVED" },
                { name: "High ROIC Equities", score: 92.5, oos: 2.50, costRes: "High", regimes: "10/11", status: "APPROVED" },
                { name: "Options Iron Condor", score: 94.0, oos: 2.85, costRes: "High", regimes: "9/11", status: "APPROVED" },
              ].map((strat, i) => (
                <div key={i} className="p-3.5 bg-slate-900/60 rounded-lg border border-slate-800">
                  <div className="flex justify-between items-center mb-2">
                    <span className="text-xs font-bold text-slate-200">{strat.name}</span>
                    <StatusBadge status={strat.status} variant="success" />
                  </div>
                  <div className="grid grid-cols-4 gap-2 text-center text-xs">
                    <div className="p-1.5 bg-slate-950 rounded">
                      <div className="text-[10px] text-slate-500">Robustness</div>
                      <div className="font-bold text-emerald-400">{strat.score}</div>
                    </div>
                    <div className="p-1.5 bg-slate-950 rounded">
                      <div className="text-[10px] text-slate-500">OOS Sharpe</div>
                      <div className="font-bold text-sky-400">{strat.oos}</div>
                    </div>
                    <div className="p-1.5 bg-slate-950 rounded">
                      <div className="text-[10px] text-slate-500">Cost Resist</div>
                      <div className="font-bold text-purple-400">{strat.costRes}</div>
                    </div>
                    <div className="p-1.5 bg-slate-950 rounded">
                      <div className="text-[10px] text-slate-500">Regimes</div>
                      <div className="font-bold text-amber-400">{strat.regimes}</div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}

      {/* Tab Content: MODELS */}
      {activeTab === "MODELS" && (
        <div className="space-y-4">
          <div className="bg-slate-950/70 p-4 rounded-xl border border-slate-800">
            <h3 className="text-sm font-bold text-slate-200 flex items-center gap-2 mb-3">
              <Cpu className="w-4 h-4 text-sky-400" />
              AI Model Empirical Benchmarking & Adaptive Routing
            </h3>
            <div className="overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead>
                  <tr className="border-b border-slate-800 text-slate-400 font-semibold">
                    <th className="pb-2">Model ID</th>
                    <th className="pb-2">Provider</th>
                    <th className="pb-2">Precision</th>
                    <th className="pb-2">Recall</th>
                    <th className="pb-2">Calibration</th>
                    <th className="pb-2">Avg Latency</th>
                    <th className="pb-2">Cost / 1k Tokens</th>
                    <th className="pb-2">Assigned Tier</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/60">
                  {[
                    { id: "gpt-4o", prov: "OpenAI", prec: "88.5%", rec: "84.2%", cal: "92.0", lat: "180ms", cost: "$0.005", tier: "L2_SPECIALIST" },
                    { id: "claude-3-5-sonnet-20241022", prov: "Anthropic", prec: "91.0%", rec: "87.5%", cal: "94.5", lat: "220ms", cost: "$0.006", tier: "L4_COUNCIL" },
                    { id: "gemini-1.5-flash", prov: "Google", prec: "82.0%", rec: "89.0%", cal: "86.0", lat: "65ms", cost: "$0.00015", tier: "L1_FAST" },
                    { id: "moonshot-v1-32k", prov: "Moonshot AI", prec: "86.5%", rec: "83.0%", cal: "88.0", lat: "190ms", cost: "$0.002", tier: "L3_DEVILS_ADVOCATE" },
                    { id: "o3-mini", prov: "OpenAI", prec: "94.2%", rec: "90.5%", cal: "96.0", lat: "350ms", cost: "$0.008", tier: "L4_COUNCIL" },
                  ].map((m) => (
                    <tr key={m.id} className="hover:bg-slate-800/30 transition-colors">
                      <td className="py-2.5 font-mono text-slate-200">{m.id}</td>
                      <td className="py-2.5 text-slate-400">{m.prov}</td>
                      <td className="py-2.5 font-bold text-emerald-400">{m.prec}</td>
                      <td className="py-2.5 text-sky-400">{m.rec}</td>
                      <td className="py-2.5 text-purple-400">{m.cal} / 100</td>
                      <td className="py-2.5 text-slate-400">{m.lat}</td>
                      <td className="py-2.5 text-amber-400">{m.cost}</td>
                      <td className="py-2.5"><StatusBadge status={m.tier} variant="info" /></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

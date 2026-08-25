"use client";

import React from "react";
import {
  Radio,
  Clock,
  Zap,
  Activity,
  Layers,
  Database,
  CheckCircle2,
  AlertCircle,
  TrendingUp,
  Share2,
} from "lucide-react";
import { KpiCard, SectionHeader, StatusBadge } from "./ui-elements";

export interface RealTimeIntelligenceProps {
  dataSources: Array<{
    source_id: string;
    source_name: string;
    market: string;
    data_type: string;
    reliability_score: number;
    latency_ms: number;
    licensing_status: string;
    api_status: string;
    fallback_source?: string;
  }>;
  events: Array<{
    event_id: string;
    headline: string;
    source_id: string;
    priority: string;
    affected_markets: string[];
    source_timestamp: string;
    received_timestamp: string;
    data_latency_ms: number;
    processing_latency_ms: number;
    ai_latency_ms: number;
    total_internal_latency_ms: number;
  }>;
  latencies: {
    data_latency_ms: number;
    processing_latency_ms: number;
    ai_latency_ms: number;
    total_internal_latency_ms: number;
  };
  correlations: Array<{
    linkage_id: string;
    primary_market: string;
    secondary_market: string;
    correlation_coefficient: number;
    transmission_channel: string;
    current_regime: string;
    strength_score: number;
  }>;
}

export function RealTimeIntelligence({
  dataSources,
  events,
  latencies,
  correlations,
}: RealTimeIntelligenceProps) {
  const getPriorityBadge = (p: string) => {
    if (p.includes("P0")) return <span className="px-2 py-0.5 rounded bg-rose-950 text-rose-300 border border-rose-800 text-[10px] font-bold">P0 CRITICAL</span>;
    if (p.includes("P1")) return <span className="px-2 py-0.5 rounded bg-amber-950 text-amber-300 border border-amber-800 text-[10px] font-bold">P1 HIGH</span>;
    if (p.includes("P2")) return <span className="px-2 py-0.5 rounded bg-cyan-950 text-cyan-300 border border-cyan-800 text-[10px] font-bold">P2 MATERIAL</span>;
    return <span className="px-2 py-0.5 rounded bg-slate-900 text-slate-400 border border-slate-800 text-[10px]">NORMAL</span>;
  };

  return (
    <div className="space-y-6">
      <SectionHeader
        title="Real-Time Market Intelligence & Event Engine"
        subtitle="Event-driven news stream, sub-second propagation telemetry, data source health, and cross-market correlation matrix."
        icon={<Radio className="w-5 h-5 text-cyan-400" />}
        rightElement={
          <div className="flex items-center space-x-2">
            <span className="px-2.5 py-1 rounded bg-emerald-950/80 border border-emerald-700/60 text-emerald-300 font-mono text-xs font-bold flex items-center space-x-1.5">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
              <span>SUB-SECOND INTERNAL DISPATCH TARGET</span>
            </span>
          </div>
        }
      />

      {/* Top 4 Latency KPI Cards */}
      <div className="grid grid-cols-4 gap-3.5 font-mono">
        <KpiCard
          label="External Data Latency"
          value={`${latencies.data_latency_ms} ms`}
          subValue="Provider $\rightarrow$ System"
          subType="neutral"
          hint="Exchange/Vendor"
        />
        <KpiCard
          label="Processing & Dispatch"
          value={`${latencies.processing_latency_ms} ms`}
          subValue="Ingestion $\rightarrow$ Router"
          subType="positive"
          hint="Sub-10ms Target"
        />
        <KpiCard
          label="Specialist AI Latency"
          value={`${latencies.ai_latency_ms} ms`}
          subValue="Inference $\rightarrow$ Vote"
          subType="positive"
          hint="Model Scaled"
        />
        <KpiCard
          label="Total Internal Propagation"
          value={`${latencies.total_internal_latency_ms} ms`}
          subValue="Ingest $\rightarrow$ Paper Proposal"
          subType="positive"
          hint="Sub-Second"
        />
      </div>

      {/* Real-time Event Stream Table */}
      <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 font-mono shadow-sm">
        <div className="text-xs font-bold text-slate-300 uppercase tracking-wider flex items-center justify-between border-b border-slate-800 pb-2">
          <span>Real-Time Event Stream & Priority Classification (P0–P4)</span>
          <span className="text-cyan-400">Targeted Department Wakeups Only</span>
        </div>

        <table className="w-full text-left text-xs">
          <thead className="border-b border-slate-800 text-slate-400 bg-slate-950/40">
            <tr>
              <th className="py-2 px-3">Priority</th>
              <th className="py-2 px-3">Headline</th>
              <th className="py-2 px-3">Source</th>
              <th className="py-2 px-3">Affected Markets</th>
              <th className="py-2 px-3">Latencies (Ext / Ingest / AI)</th>
              <th className="py-2 px-3">Total Internal</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 text-slate-300">
            {events.map((evt) => (
              <tr key={evt.event_id}>
                <td className="py-2.5 px-3">{getPriorityBadge(evt.priority)}</td>
                <td className="py-2.5 px-3 font-bold text-white max-w-md">{evt.headline}</td>
                <td className="py-2.5 px-3 text-cyan-300 font-semibold">{evt.source_id}</td>
                <td className="py-2.5 px-3 text-purple-300">
                  {evt.affected_markets.join(", ")}
                </td>
                <td className="py-2.5 px-3 text-slate-400">
                  {evt.data_latency_ms}ms / {evt.processing_latency_ms}ms / {evt.ai_latency_ms}ms
                </td>
                <td className="py-2.5 px-3 font-bold text-emerald-400">{evt.total_internal_latency_ms} ms</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Data Source Registry & Cross-Market Correlation Matrix Grid */}
      <div className="grid grid-cols-2 gap-4 font-mono">
        {/* Data Source Registry */}
        <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 shadow-sm">
          <div className="text-xs font-bold text-slate-300 uppercase tracking-wider border-b border-slate-800 pb-2 flex items-center justify-between">
            <span>Authoritative Data Source Registry</span>
            <span className="text-slate-400 text-[10px]">14 Configured Feeds</span>
          </div>

          <div className="space-y-2 max-h-96 overflow-y-auto pr-1">
            {dataSources.map((s) => (
              <div key={s.source_id} className="p-2.5 rounded bg-slate-950/60 border border-slate-800 text-xs flex items-center justify-between">
                <div>
                  <div className="font-bold text-white">{s.source_name}</div>
                  <div className="text-slate-500 text-[10px]">Market: {s.market} | Type: {s.data_type} | Fallback: {s.fallback_source || "None"}</div>
                </div>
                <div className="text-right">
                  <div className="text-cyan-400 font-bold">{s.latency_ms} ms</div>
                  <div className="text-[10px] text-emerald-400 font-semibold">{s.api_status} ({s.reliability_score}%)</div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Cross-Market Correlation Matrix */}
        <div className="p-4 rounded-lg border border-slate-800 bg-[#0d1424]/90 space-y-3 shadow-sm">
          <div className="text-xs font-bold text-slate-300 uppercase tracking-wider border-b border-slate-800 pb-2 flex items-center justify-between">
            <span>Cross-Market Linkages Matrix</span>
            <span className="text-purple-400 text-[10px]">10 Linkages Tracked</span>
          </div>

          <div className="space-y-2 max-h-96 overflow-y-auto pr-1">
            {correlations.map((c) => (
              <div key={c.linkage_id} className="p-2.5 rounded bg-slate-950/60 border border-slate-800 text-xs space-y-1">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-cyan-300">{c.primary_market} ↔ {c.secondary_market}</span>
                  <span className="px-1.5 py-0.2 rounded bg-purple-950 text-purple-300 border border-purple-800 text-[10px] font-bold">
                    ρ = {c.correlation_coefficient} ({c.current_regime})
                  </span>
                </div>
                <p className="text-[10px] text-slate-400 leading-tight">{c.transmission_channel}</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}

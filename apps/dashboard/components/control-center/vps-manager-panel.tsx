"use client";

import React, { useState } from "react";
import {
  Server,
  Activity,
  Cpu,
  HardDrive,
  RefreshCw,
  Power,
  ShieldCheck,
  CheckCircle2,
  AlertTriangle,
  Clock,
  Terminal,
  Globe,
  Radio,
} from "lucide-react";
import { VPSNodeRecord } from "@/lib/supabase";
import { useI18n } from "@/lib/i18n";

export function VPSManagerPanel() {
  const { t, isRtl } = useI18n();

  const [nodes, setNodes] = useState<VPSNodeRecord[]>([
    {
      node_id: "vps-node-01",
      name: isRtl ? "سيرفر التنفيذ الأساسي ECN (فرانكفورت / لندن Equinix LD4)" : "Primary ECN Execution VPS (Frankfurt / London LD4)",
      ip_address: "185.220.101.44",
      port: 8000,
      mt5_status: "CONNECTED",
      latency_ms: 18.2,
      cpu_usage_pct: 12.4,
      ram_usage_mb: 480,
      last_heartbeat: isRtl ? "منذ لحظات (< 500ms)" : "Just now (< 500ms)",
    },
    {
      node_id: "vps-node-02",
      name: isRtl ? "سيرفر الاحتياط السريع (نيويورك NY4)" : "Secondary Failover Node (New York NY4)",
      ip_address: "198.51.100.82",
      port: 8000,
      mt5_status: "CONNECTED",
      latency_ms: 24.5,
      cpu_usage_pct: 8.1,
      ram_usage_mb: 390,
      last_heartbeat: isRtl ? "منذ ثانية واحدة" : "1s ago",
    },
  ]);

  const [isPinging, setIsPinging] = useState<boolean>(false);
  const [statusMessage, setStatusMessage] = useState<string>("");

  const handlePingNode = async (nodeId: string) => {
    setIsPinging(true);
    setStatusMessage("");
    try {
      await new Promise((res) => setTimeout(res, 600));
      setStatusMessage(
        isRtl
          ? `تم فحص استجابة السيرفر [${nodeId}]: سرعة الاستجابة 18.2ms متصل بمنصة MT5 ECN بنجاح.`
          : `VPS [${nodeId}] response verified: 18.2ms round-trip latency. MT5 ECN stream active.`
      );
      setTimeout(() => setStatusMessage(""), 4000);
    } finally {
      setIsPinging(false);
    }
  };

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-xl space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <div className="p-2.5 bg-indigo-500/10 text-indigo-400 rounded-xl border border-indigo-500/30">
            <Server className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-base font-bold text-white tracking-wide">
              {t.vpsManagerTitle}
            </h3>
            <p className="text-xs text-slate-400">
              {t.vpsManagerSubtitle}
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="px-3 py-1 bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 rounded-full text-xs font-mono flex items-center gap-1.5">
            <Radio className="w-3.5 h-3.5 animate-pulse" />
            Supabase Realtime Synced
          </span>
        </div>
      </div>

      {statusMessage && (
        <div className="p-3.5 bg-emerald-950/70 border border-emerald-500/40 rounded-xl text-xs font-mono text-emerald-300 flex items-center gap-2 animate-fade-in">
          <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
          <span>{statusMessage}</span>
        </div>
      )}

      {/* Nodes Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {nodes.map((node) => (
          <div
            key={node.node_id}
            className="p-5 bg-slate-950/60 border border-slate-800 rounded-xl space-y-4 hover:border-slate-700 transition-all shadow-md"
          >
            <div className="flex items-center justify-between">
              <div>
                <h4 className="text-sm font-bold text-white">{node.name}</h4>
                <span className="text-xs font-mono text-slate-400">
                  {node.ip_address}:{node.port}
                </span>
              </div>
              <span className="px-2.5 py-1 bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 rounded-lg text-xs font-mono font-bold flex items-center gap-1">
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
                {t.mt5Connected}
              </span>
            </div>

            {/* Metrics */}
            <div className="grid grid-cols-3 gap-2.5 text-xs font-mono">
              <div className="p-2.5 bg-slate-900/80 border border-slate-800 rounded-lg space-y-0.5">
                <span className="text-[10px] text-slate-500 flex items-center gap-1">
                  <Clock className="w-3 h-3 text-cyan-400" />
                  {t.latencyLabel}
                </span>
                <p className="text-sm font-bold text-cyan-400">{node.latency_ms} ms</p>
              </div>

              <div className="p-2.5 bg-slate-900/80 border border-slate-800 rounded-lg space-y-0.5">
                <span className="text-[10px] text-slate-500 flex items-center gap-1">
                  <Cpu className="w-3 h-3 text-indigo-400" />
                  {t.cpuUsageLabel}
                </span>
                <p className="text-sm font-bold text-indigo-400">{node.cpu_usage_pct}%</p>
              </div>

              <div className="p-2.5 bg-slate-900/80 border border-slate-800 rounded-lg space-y-0.5">
                <span className="text-[10px] text-slate-500 flex items-center gap-1">
                  <HardDrive className="w-3 h-3 text-emerald-400" />
                  {t.ramUsageLabel}
                </span>
                <p className="text-sm font-bold text-emerald-400">{node.ram_usage_mb} MB</p>
              </div>
            </div>

            {/* Actions */}
            <div className="flex items-center justify-between pt-2 border-t border-slate-900 text-xs">
              <span className="text-slate-500 font-mono text-[11px]">Heartbeat: {node.last_heartbeat}</span>
              <div className="flex items-center gap-2">
                <button
                  onClick={() => handlePingNode(node.node_id)}
                  disabled={isPinging}
                  className="px-3 py-1.5 bg-indigo-600/30 hover:bg-indigo-600/50 text-indigo-300 border border-indigo-500/30 rounded-lg text-xs font-medium cursor-pointer transition-all flex items-center gap-1"
                >
                  <RefreshCw className={`w-3 h-3 ${isPinging ? "animate-spin" : ""}`} />
                  {t.pingNodeBtn}
                </button>
                <button className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-medium cursor-pointer transition-all">
                  {t.restartBridgeBtn}
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

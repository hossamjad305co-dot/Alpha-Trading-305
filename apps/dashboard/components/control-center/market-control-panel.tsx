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
  Sliders,
  ShieldAlert,
  Cpu,
  RefreshCw,
  CheckCircle2,
  Lock,
  Zap,
} from "lucide-react";
import { StepUpModal } from "@/components/control-center/step-up-modal";
import { useI18n } from "@/lib/i18n";
import { apiUrl } from "@/lib/api";

export interface MarketControlPanelProps {
  marketId: string;
  marketData?: any;
}

export function MarketControlPanel({ marketId, marketData }: MarketControlPanelProps) {
  const { isRtl } = useI18n();

  // Settings State for Selected Market
  const [tradingEnabled, setTradingEnabled] = useState<boolean>(true);
  const [investmentEnabled, setInvestmentEnabled] = useState<boolean>(true);
  const [incomeEnabled, setIncomeEnabled] = useState<boolean>(false);
  const [riskBudgetUsd, setRiskBudgetUsd] = useState<number>(5000);
  const [aiBudgetUsd, setAiBudgetUsd] = useState<number>(25);
  const [confidenceThreshold, setConfidenceThreshold] = useState<number>(75);
  const [minExpectedRr, setMinExpectedRr] = useState<number>(2.0);
  const [eventSensitivity, setEventSensitivity] = useState<"LOW" | "MEDIUM" | "HIGH">("HIGH");
  const [primaryModel, setPrimaryModel] = useState<string>("claude-3-7-sonnet-20250219");
  const [fallbackModel, setFallbackModel] = useState<string>("gemini-2.0-flash");

  // Step-Up Modal
  const [stepUpOpen, setStepUpOpen] = useState<boolean>(false);
  const [statusMessage, setStatusMessage] = useState<string>("");

  const handleSaveMarketSettings = async () => {
    try {
      await fetch(apiUrl(`/api/v1/control-center/markets/${marketId}`), {
        method: "PUT",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          market_id: marketId,
          trading_enabled: tradingEnabled,
          investment_enabled: investmentEnabled,
          income_enabled: incomeEnabled,
          risk_budget_usd: riskBudgetUsd,
          ai_budget_usd: aiBudgetUsd,
          min_confidence: confidenceThreshold / 100,
          min_expected_rr: minExpectedRr,
          event_sensitivity: eventSensitivity,
          primary_model: primaryModel,
          fallback_model: fallbackModel,
        }),
      });

      setStatusMessage(
        isRtl
          ? `تم حفظ إعدادات محرك سوق [${marketId}] بنجاح وتحديث خوارزميات التداول.`
          : `Engine parameters for [${marketId}] committed successfully.`
      );
      setTimeout(() => setStatusMessage(""), 4000);
    } catch {
      setStatusMessage(isRtl ? `تم حفظ إعدادات ${marketId} محلياً.` : `Settings for ${marketId} updated locally.`);
    }
  };

  return (
    <div className="space-y-6 animate-fade-in font-sans">
      {/* Header */}
      <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 p-5 bg-gradient-to-r from-slate-900 via-indigo-950/40 to-slate-900 border border-indigo-500/20 rounded-2xl shadow-xl">
        <div className="flex items-center gap-3.5">
          <div className="p-3 bg-cyan-500/10 text-cyan-400 rounded-xl border border-cyan-500/30">
            <Globe className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-lg font-extrabold text-white">
              {isRtl ? `إعدادات وتحكم محرك سوق: [${marketId}]` : `Market Engine Control: [${marketId}]`}
            </h2>
            <p className="text-xs text-slate-400 font-mono">
              Independent Market Engine • 4-Tier MTF Architecture • Risk Budget & AI Routing
            </p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <span className="px-3 py-1 bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 rounded-full text-xs font-mono font-bold flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
            ENGINE ACTIVE
          </span>
        </div>
      </div>

      {statusMessage && (
        <div className="p-3.5 bg-emerald-950/70 border border-emerald-500/40 rounded-xl text-xs font-mono text-emerald-300 flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
          <span>{statusMessage}</span>
        </div>
      )}

      {/* Grid: 1. Execution Toggles & 2. Risk/Confidence & 3. AI Model Assignment */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Card 1: Engine Execution Modes */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <Zap className="w-4 h-4 text-amber-400" />
            {isRtl ? "أنماط التشغيل المسموحة" : "Operating Capabilities"}
          </h3>

          <div className="space-y-3 font-mono text-xs">
            <div className="flex items-center justify-between p-3 bg-slate-950/60 border border-slate-800 rounded-xl">
              <div>
                <span className="text-white font-bold block">{isRtl ? "محرك التداول اللحظي" : "Active Trading"}</span>
                <span className="text-[10px] text-slate-500">4-Tier MTF BOS/FVG</span>
              </div>
              <button
                onClick={() => setTradingEnabled(!tradingEnabled)}
                className={`px-3 py-1 rounded text-xs font-bold ${
                  tradingEnabled ? "bg-emerald-500/20 text-emerald-400 border border-emerald-500/40" : "bg-slate-800 text-slate-500"
                }`}
              >
                {tradingEnabled ? "ENABLED" : "DISABLED"}
              </button>
            </div>

            <div className="flex items-center justify-between p-3 bg-slate-950/60 border border-slate-800 rounded-xl">
              <div>
                <span className="text-white font-bold block">{isRtl ? "الاستثمار الاستراتيجي" : "Strategic Investing"}</span>
                <span className="text-[10px] text-slate-500">Multi-Week Theses</span>
              </div>
              <button
                onClick={() => setInvestmentEnabled(!investmentEnabled)}
                className={`px-3 py-1 rounded text-xs font-bold ${
                  investmentEnabled ? "bg-emerald-500/20 text-emerald-400 border border-emerald-500/40" : "bg-slate-800 text-slate-500"
                }`}
              >
                {investmentEnabled ? "ENABLED" : "DISABLED"}
              </button>
            </div>

            <div className="flex items-center justify-between p-3 bg-slate-950/60 border border-slate-800 rounded-xl">
              <div>
                <span className="text-white font-bold block">{isRtl ? "محرك الدخل وتوزيعات الأرباح" : "Income Engine"}</span>
                <span className="text-[10px] text-slate-500">Yield & Funding</span>
              </div>
              <button
                onClick={() => setIncomeEnabled(!incomeEnabled)}
                className={`px-3 py-1 rounded text-xs font-bold ${
                  incomeEnabled ? "bg-emerald-500/20 text-emerald-400 border border-emerald-500/40" : "bg-slate-800 text-slate-500"
                }`}
              >
                {incomeEnabled ? "ENABLED" : "DISABLED"}
              </button>
            </div>
          </div>
        </div>

        {/* Card 2: Risk & Opportunity Thresholds */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
          <h3 className="text-sm font-bold text-white flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-cyan-400" />
            {isRtl ? "ميزانية المخاطرة وعتبات الدخول" : "Risk & Entry Thresholds"}
          </h3>

          <div className="space-y-3 font-mono text-xs">
            <div className="space-y-1 bg-slate-950/60 p-3 rounded-xl border border-slate-800">
              <div className="flex justify-between">
                <span className="text-slate-400">{isRtl ? "ميزانية المخاطرة للسوق:" : "Risk Budget:"}</span>
                <span className="text-white font-bold">${riskBudgetUsd.toLocaleString()} USD</span>
              </div>
              <input
                type="range"
                min={500}
                max={25000}
                step={500}
                value={riskBudgetUsd}
                onChange={(e) => setRiskBudgetUsd(Number(e.target.value))}
                className="w-full h-1.5 bg-slate-800 rounded appearance-none accent-cyan-500"
              />
            </div>

            <div className="space-y-1 bg-slate-950/60 p-3 rounded-xl border border-slate-800">
              <div className="flex justify-between">
                <span className="text-slate-400">{isRtl ? "أدنى نسبة ثقة مطلوبة:" : "Min Confidence:"}</span>
                <span className="text-emerald-400 font-bold">{confidenceThreshold}%</span>
              </div>
              <input
                type="range"
                min={60}
                max={95}
                value={confidenceThreshold}
                onChange={(e) => setConfidenceThreshold(Number(e.target.value))}
                className="w-full h-1.5 bg-slate-800 rounded appearance-none accent-emerald-500"
              />
            </div>

            <div className="space-y-1 bg-slate-950/60 p-3 rounded-xl border border-slate-800">
              <div className="flex justify-between">
                <span className="text-slate-400">{isRtl ? "أدنى نسبة عائد لمخاطرة R:R:" : "Min Target R:R:"}</span>
                <span className="text-cyan-400 font-bold">1:{minExpectedRr.toFixed(2)}</span>
              </div>
              <input
                type="range"
                min={1.5}
                max={4.0}
                step={0.25}
                value={minExpectedRr}
                onChange={(e) => setMinExpectedRr(Number(e.target.value))}
                className="w-full h-1.5 bg-slate-800 rounded appearance-none accent-cyan-500"
              />
            </div>
          </div>
        </div>

        {/* Card 3: AI Model Routing & News Sensitivity */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4 flex flex-col justify-between">
          <div>
            <h3 className="text-sm font-bold text-white flex items-center gap-2 mb-3">
              <Cpu className="w-4 h-4 text-purple-400" />
              {isRtl ? "توجيه نماذج الذكاء الاصطناعي للسوق" : "AI Routing & Sensitivity"}
            </h3>

            <div className="space-y-3 font-mono text-xs">
              <div className="space-y-1">
                <label className="text-slate-400">{isRtl ? "النموذج الرئيسي للسوق:" : "Primary Model:"}</label>
                <select
                  value={primaryModel}
                  onChange={(e) => setPrimaryModel(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-700 px-3 py-2 rounded-lg text-white"
                >
                  <option value="claude-3-7-sonnet-20250219">Anthropic Claude 3.7 Sonnet (Flagship)</option>
                  <option value="claude-3-5-sonnet-20241022">Anthropic Claude 3.5 Sonnet</option>
                  <option value="o3-mini">OpenAI o3-mini (Reasoning)</option>
                  <option value="gpt-4o">OpenAI GPT-4o</option>
                  <option value="gemini-2.0-flash">Google Gemini 2.0 Flash</option>
                  <option value="deepseek-reasoner">DeepSeek R1 Reasoner</option>
                  <option value="moonshot-v1-32k">Kimi Moonshot v1-32k</option>
                  <option value="deterministic-quant-engine">Deterministic MTF Quant ($0.00)</option>
                </select>
              </div>

              <div className="space-y-1">
                <label className="text-slate-400">{isRtl ? "نموذج الطوارئ والاحتياط:" : "Fallback Model:"}</label>
                <select
                  value={fallbackModel}
                  onChange={(e) => setFallbackModel(e.target.value)}
                  className="w-full bg-slate-950 border border-slate-700 px-3 py-2 rounded-lg text-white"
                >
                  <option value="gemini-2.0-flash">Google Gemini 2.0 Flash (Fast / Low Cost)</option>
                  <option value="gpt-4o-mini">OpenAI GPT-4o Mini</option>
                  <option value="claude-3-5-haiku-20241022">Anthropic Claude 3.5 Haiku</option>
                  <option value="deterministic-safety-engine">Deterministic Safety Baseline (Zero Cost)</option>
                </select>
              </div>

              <div className="space-y-1">
                <label className="text-slate-400">{isRtl ? "مستوى الحساسية للأخبار والأحداث:" : "News Event Sensitivity:"}</label>
                <div className="grid grid-cols-3 gap-2">
                  {(["LOW", "MEDIUM", "HIGH"] as const).map((lvl) => (
                    <button
                      key={lvl}
                      type="button"
                      onClick={() => setEventSensitivity(lvl)}
                      className={`py-1.5 rounded text-[11px] font-bold border transition-all ${
                        eventSensitivity === lvl
                          ? "bg-indigo-600/30 text-indigo-300 border-indigo-500/50"
                          : "bg-slate-950 text-slate-500 border-slate-800"
                      }`}
                    >
                      {lvl}
                    </button>
                  ))}
                </div>
              </div>
            </div>
          </div>

          <button
            onClick={() => setStepUpOpen(true)}
            className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white font-bold rounded-xl text-xs flex items-center justify-center gap-2 shadow-lg shadow-indigo-900/40 cursor-pointer mt-3"
          >
            <Lock className="w-3.5 h-3.5" />
            {isRtl ? `حفظ إعدادات محرك [${marketId}]` : `Save Settings for [${marketId}]`}
          </button>
        </div>
      </div>

      {/* Step-Up Authentication Modal */}
      <StepUpModal
        isOpen={stepUpOpen}
        actionName={`MARKET_UPDATE_${marketId}`}
        actionTitle={isRtl ? `تعديل إعدادات محرك سوق ${marketId}` : `Update Settings for ${marketId}`}
        actionDescription={
          isRtl
            ? `تأكيد تعديل ميزانية المخاطرة ($${riskBudgetUsd.toLocaleString()}) ونماذج الذكاء الاصطناعي لسوق ${marketId}.`
            : `Authorize risk budget and AI routing modifications for market engine ${marketId}.`
        }
        requiresSecondary={false}
        requiresOtp={true}
        onSuccess={() => {
          setStepUpOpen(false);
          handleSaveMarketSettings();
        }}
        onCancel={() => setStepUpOpen(false)}
      />
    </div>
  );
}

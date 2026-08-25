"use client";

import React, { useState } from "react";
import { ShieldAlert, Lock, Key, CheckCircle2, XCircle, RefreshCw, AlertTriangle } from "lucide-react";
import { securityApi, StepUpAuthPayload } from "@/lib/security-api";
import { useI18n } from "@/lib/i18n";

export interface StepUpModalProps {
  isOpen: boolean;
  actionName: string;
  actionTitle: string;
  actionDescription: string;
  requiresSecondary?: boolean;
  requiresOtp?: boolean;
  onSuccess: () => void;
  onCancel: () => void;
}

export function StepUpModal({
  isOpen,
  actionName,
  actionTitle,
  actionDescription,
  requiresSecondary = false,
  requiresOtp = true,
  onSuccess,
  onCancel,
}: StepUpModalProps) {
  const { isRtl } = useI18n();

  const [password, setPassword] = useState("");
  const [otpCode, setOtpCode] = useState("");
  const [isVerifying, setIsVerifying] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");

  if (!isOpen) return null;

  const handleVerifyAndProceed = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!password) {
      setErrorMsg(isRtl ? "يرجى إدخال كلمة المرور المطلوبة للتحقق" : "Password is required for verification");
      return;
    }

    setIsVerifying(true);
    setErrorMsg("");

    try {
      const payload: StepUpAuthPayload = {
        action_name: actionName,
        password,
        otp_code: otpCode || undefined,
        is_secondary: requiresSecondary,
      };

      const res = await securityApi.verifyStepUp(payload);
      if (res.error || !res.data) {
        setErrorMsg(res.error || (isRtl ? "فشل التحقق المشدد: كلمة المرور أو رمز OTP غير صحيح" : "Step-up verification failed"));
      } else {
        // Success
        setPassword("");
        setOtpCode("");
        onSuccess();
      }
    } finally {
      setIsVerifying(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/80 backdrop-blur-md p-4 animate-fade-in">
      <div className="bg-slate-900 border border-indigo-500/40 rounded-2xl max-w-md w-full p-6 shadow-2xl space-y-5">
        {/* Modal Header */}
        <div className="flex items-center gap-3">
          <div className="p-2.5 bg-indigo-500/10 text-indigo-400 rounded-xl border border-indigo-500/30">
            <ShieldAlert className="w-6 h-6 text-indigo-400 animate-pulse" />
          </div>
          <div>
            <h3 className="text-base font-bold text-white tracking-wide">
              {isRtl ? "تأكيد التحقق الأمني المشدد (Step-Up MFA)" : "Step-Up Security Authorization"}
            </h3>
            <p className="text-xs text-slate-400 font-mono">{actionTitle}</p>
          </div>
        </div>

        <p className="text-xs text-slate-300 leading-relaxed bg-slate-950/60 p-3 rounded-xl border border-slate-800">
          {actionDescription}
        </p>

        {errorMsg && (
          <div className="p-3 bg-red-950/70 border border-red-500/40 rounded-xl text-xs font-mono text-red-300 flex items-center gap-2">
            <XCircle className="w-4 h-4 text-red-400 shrink-0" />
            <span>{errorMsg}</span>
          </div>
        )}

        <form onSubmit={handleVerifyAndProceed} className="space-y-4 text-xs font-mono">
          {/* Password Input */}
          <div className="space-y-1.5">
            <label className="text-slate-300 flex items-center gap-1.5">
              <Lock className="w-3.5 h-3.5 text-indigo-400" />
              {requiresSecondary
                ? isRtl
                  ? "كلمة المرور الثانوية المستقلة:"
                  : "Secondary Security Key:"
                : isRtl
                ? "كلمة المرور الرئيسية:"
                : "Primary Password:"}
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••••••"
              required
              className="w-full bg-slate-950 border border-slate-700 px-3 py-2.5 rounded-lg text-white font-mono text-xs focus:outline-none focus:border-indigo-500"
            />
          </div>

          {/* OTP Code Input */}
          {requiresOtp && (
            <div className="space-y-1.5">
              <label className="text-slate-300 flex items-center gap-1.5">
                <Key className="w-3.5 h-3.5 text-cyan-400" />
                {isRtl ? "رمز التحقق الثنائي (6-Digit OTP Code):" : "6-Digit OTP Code:"}
              </label>
              <input
                type="text"
                maxLength={6}
                value={otpCode}
                onChange={(e) => setOtpCode(e.target.value)}
                placeholder="123456"
                className="w-full bg-slate-950 border border-slate-700 px-3 py-2.5 rounded-lg text-white font-mono text-xs focus:outline-none focus:border-cyan-500 tracking-widest text-center"
              />
              <span className="text-[10px] text-slate-500 block">
                {isRtl
                  ? "أدخل الرمز من تطبيق Authenticator أو رسالة التحقق النشطة"
                  : "Enter active code from your Authenticator App or OTP channel"}
              </span>
            </div>
          )}

          {/* Action Buttons */}
          <div className="flex justify-end gap-3 pt-3 border-t border-slate-800">
            <button
              type="button"
              onClick={onCancel}
              className="px-4 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-xl text-xs font-medium cursor-pointer"
            >
              {isRtl ? "إلغاء العملية" : "Cancel"}
            </button>
            <button
              type="submit"
              disabled={isVerifying}
              className="px-5 py-2 bg-indigo-600 hover:bg-indigo-500 disabled:opacity-50 text-white rounded-xl text-xs font-bold shadow-lg shadow-indigo-900/40 cursor-pointer flex items-center gap-2"
            >
              {isVerifying && <RefreshCw className="w-3.5 h-3.5 animate-spin" />}
              {isRtl ? "تحقق ومتابعة التنفيذ" : "Authorize & Proceed"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}

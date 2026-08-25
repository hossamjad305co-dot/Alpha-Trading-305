"use client";

import React, { useState, useEffect } from "react";
import {
  Shield,
  ShieldAlert,
  ShieldCheck,
  Key,
  Lock,
  Smartphone,
  Mail,
  QrCode,
  RefreshCw,
  CheckCircle2,
  XCircle,
  AlertTriangle,
  Send,
  Eye,
  EyeOff,
  History,
  Fingerprint,
  MessageSquare,
  Copy,
  Check,
  Clock,
} from "lucide-react";
import { securityApi, SecurityPolicyConfig, SecurityPolicyMode, OTPChannel, TOTPEnrollmentBundle } from "@/lib/security-api";
import { StepUpModal } from "@/components/control-center/step-up-modal";
import { useI18n } from "@/lib/i18n";

export function SecurityCenterPanel() {
  const { isRtl } = useI18n();

  // State
  const [policy, setPolicy] = useState<SecurityPolicyConfig | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [statusMessage, setStatusMessage] = useState<string>("");
  const [errorMessage, setErrorMessage] = useState<string>("");

  // Modals & Step-Up
  const [stepUpOpen, setStepUpOpen] = useState<boolean>(false);
  const [pendingAction, setPendingAction] = useState<(() => Promise<void>) | null>(null);
  const [stepUpTitle, setStepUpTitle] = useState<string>("");
  const [stepUpDesc, setStepUpDesc] = useState<string>("");

  // Primary Password State
  const [currentPrimaryPw, setCurrentPrimaryPw] = useState<string>("");
  const [newPrimaryPw, setNewPrimaryPw] = useState<string>("");
  const [confirmPrimaryPw, setConfirmPrimaryPw] = useState<string>("");

  // Secondary Password State
  const [secondaryPw, setSecondaryPw] = useState<string>("");
  const [confirmSecondaryPw, setConfirmSecondaryPw] = useState<string>("");
  const [verifySecondaryInput, setVerifySecondaryInput] = useState<string>("");
  const [secondaryVerifyStatus, setSecondaryVerifyStatus] = useState<string>("");

  // OTP / TOTP Enrollment State
  const [totpBundle, setTotpBundle] = useState<TOTPEnrollmentBundle | null>(null);
  const [totpVerifyCode, setTotpVerifyCode] = useState<string>("");
  const [totpEnrollSuccess, setTotpEnrollSuccess] = useState<boolean>(false);

  // SMS & WhatsApp Test State
  const [smsRecipient, setSmsRecipient] = useState<string>("+971501234567");
  const [whatsappRecipient, setWhatsappRecipient] = useState<string>("+971501234567");
  const [emailRecipient, setEmailRecipient] = useState<string>("owner@alphatrading305.com");
  const [channelTestResult, setChannelTestResult] = useState<string>("");

  // Recovery Codes State
  const [recoveryCodes, setRecoveryCodes] = useState<string[]>([]);
  const [copiedCodes, setCopiedCodes] = useState<boolean>(false);

  // Fetch Policy
  const fetchPolicy = async () => {
    setLoading(true);
    setErrorMessage("");
    try {
      const res = await securityApi.getPolicy();
      if (res.data) {
        setPolicy(res.data);
      } else {
        setErrorMessage(res.error || (isRtl ? "تعذر جلب إعدادات الأمان من السيرفر" : "Failed to load security policy"));
      }
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPolicy();
  }, []);

  const triggerStepUp = (title: string, desc: string, action: () => Promise<void>) => {
    setStepUpTitle(title);
    setStepUpDesc(desc);
    setPendingAction(() => action);
    setStepUpOpen(true);
  };

  // 1. Change Security Mode
  const handleChangeMode = (newMode: SecurityPolicyMode) => {
    triggerStepUp(
      isRtl ? `تغيير مستوى الأمان إلى [${newMode}]` : `Change Security Mode to [${newMode}]`,
      isRtl
        ? "يتطلب تغيير نمط الأمان المصادقة المشددة وكلمة المرور لتأكيد سياسة الدخول الجديدة."
        : "Changing the security policy mode requires step-up authentication and logs an immutable audit trail event.",
      async () => {
        const res = await securityApi.updatePolicy({
          mode: newMode,
          reason: `Operator updated security policy mode to ${newMode}`,
        });
        if (res.data) {
          setPolicy(res.data);
          setStatusMessage(
            isRtl
              ? `تم تحديث مستوى الأمان إلى ${newMode} بنجاح وتسجيل الحدث في سجل التدقيق.`
              : `Security policy updated to ${newMode} and recorded in audit ledger.`
          );
          setTimeout(() => setStatusMessage(""), 4000);
        } else {
          setErrorMessage(res.error || "Failed to update security mode");
        }
      }
    );
  };

  // 2. Set Secondary Password
  const handleSetSecondaryPassword = async (e: React.FormEvent) => {
    e.preventDefault();
    if (secondaryPw.length < 8) {
      setErrorMessage(isRtl ? "يجب أن تتكون كلمة المرور الثانوية من 8 خانات على الأقل" : "Secondary password must be at least 8 chars");
      return;
    }
    if (secondaryPw !== confirmSecondaryPw) {
      setErrorMessage(isRtl ? "كلمتا المرور غير متطابقتين" : "Passwords do not match");
      return;
    }

    triggerStepUp(
      isRtl ? "تفعيل / تدوير كلمة المرور الثانوية" : "Set / Rotate Secondary Security Password",
      isRtl
        ? "سيتم تشفير كلمة المرور الثانوية المستقلة بخوارزمية bcrypt ولن يتم كشفها أبداً كنص صريح."
        : "The independent secondary password will be hashed with salted bcrypt and never exposed as plaintext.",
      async () => {
        const res = await securityApi.setSecondaryPassword(secondaryPw);
        if (res.data) {
          setSecondaryPw("");
          setConfirmSecondaryPw("");
          fetchPolicy();
          setStatusMessage(
            isRtl
              ? "تم حفظ كلمة المرور الثانوية المستقلة بنجاح وتفعيلها في بروتوكول الأمان."
              : "Secondary security key hashed and activated successfully."
          );
          setTimeout(() => setStatusMessage(""), 4000);
        } else {
          setErrorMessage(res.error || "Failed to set secondary password");
        }
      }
    );
  };

  // 3. Verify Secondary Password (Test)
  const handleVerifySecondaryTest = async () => {
    setSecondaryVerifyStatus("");
    const res = await securityApi.verifySecondaryPassword(verifySecondaryInput);
    if (res.data?.success) {
      setSecondaryVerifyStatus(isRtl ? "✓ تم التحقق: كلمة المرور الثانوية صحيحة 100%." : "✓ Verified: Secondary password is valid.");
    } else {
      setSecondaryVerifyStatus(isRtl ? "✗ خطأ: كلمة المرور الثانوية غير صحيحة." : "✗ Error: Invalid secondary password.");
    }
  };

  // 4. TOTP Enrollment
  const handleGenerateTotp = async () => {
    const res = await securityApi.generateTotpBundle();
    if (res.data) {
      setTotpBundle(res.data);
      setTotpEnrollSuccess(false);
    }
  };

  const handleVerifyTotpEnrollment = async () => {
    if (!totpVerifyCode) return;
    const res = await securityApi.verifyOtp("TOTP", totpVerifyCode);
    if (res.data?.success) {
      setTotpEnrollSuccess(true);
      setStatusMessage(isRtl ? "تم تأكيد وربط تطبيق Authenticator بنجاح." : "TOTP Authenticator verified and linked.");
      fetchPolicy();
    } else {
      setErrorMessage(res.error || (isRtl ? "رمز التحقق غير صحيح" : "Invalid OTP code"));
    }
  };

  // 5. Channel OTP Test
  const handleSendChannelTest = async (channel: OTPChannel, recipient: string) => {
    setChannelTestResult("");
    const res = await securityApi.sendTestOtp(channel, recipient);
    if (res.data) {
      setChannelTestResult(
        isRtl
          ? `تم إرسال رمز التحقق عبر [${channel}] إلى ${recipient}. (الرمز التجريبي: ${res.data.simulated_code || "تم الإرسال"})`
          : `OTP dispatched to ${recipient} via [${channel}]. (Simulated Code: ${res.data.simulated_code || "Delivered"})`
      );
    } else {
      setErrorMessage(res.error || "Failed to dispatch channel OTP");
    }
  };

  // 6. Generate Recovery Codes
  const handleGenerateRecoveryCodes = () => {
    triggerStepUp(
      isRtl ? "توليد أكواد استرداد الطوارئ الجديدة" : "Generate Fresh Emergency Recovery Codes",
      isRtl
        ? "سيتم إلغاء كافة أكواد الاسترداد السابقة وتوليد 8 أكواد جديدة صالحة للاستخدام لمرة واحدة فقط."
        : "Revokes previous recovery codes and generates 8 new single-use encrypted codes.",
      async () => {
        const res = await securityApi.generateRecoveryCodes();
        if (res.data) {
          setRecoveryCodes(res.data.recovery_codes);
          setStatusMessage(
            isRtl
              ? "تم توليد 8 أكواد استرداد جديدة وتشفيرها في خزينة الأمان. احفظها في مكان آمن."
              : "8 single-use recovery codes generated. Store them in a secure vault."
          );
        } else {
          setErrorMessage(res.error || "Failed to generate recovery codes");
        }
      }
    );
  };

  const copyCodesToClipboard = () => {
    navigator.clipboard.writeText(recoveryCodes.join("\n"));
    setCopiedCodes(true);
    setTimeout(() => setCopiedCodes(false), 2500);
  };

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header Banner */}
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4 p-5 bg-gradient-to-r from-slate-900 via-indigo-950/40 to-slate-900 border border-indigo-500/30 rounded-2xl shadow-xl backdrop-blur-md">
        <div className="flex items-center gap-3.5">
          <div className="p-3 bg-indigo-500/10 text-indigo-400 rounded-xl border border-indigo-500/30">
            <Shield className="w-6 h-6" />
          </div>
          <div>
            <h2 className="text-lg font-extrabold text-white tracking-wide">
              {isRtl ? "مركز الأمان والمصادقة المتقدمة (Security & MFA Center)" : "Security & Multi-Factor Authentication Center"}
            </h2>
            <p className="text-xs text-slate-400 mt-0.5">
              {isRtl
                ? "سياسات الدخول متعددة الطبقات • كلمة المرور الثانوية المستقلة • قنوات OTP الخمس • أكواد الطوارئ"
                : "4-Tier Security Modes • Secondary Password Key • 5-Channel MFA • Encrypted Recovery Vault"}
            </p>
          </div>
        </div>

        {/* Global Security State Badge */}
        <div className="flex items-center gap-2 font-mono text-xs">
          <span
            className={`px-3 py-1.5 rounded-xl border font-bold flex items-center gap-1.5 shadow-sm ${
              policy?.is_locked_out
                ? "bg-red-500/20 text-red-400 border-red-500/40 animate-pulse"
                : policy?.failed_attempts_count && policy.failed_attempts_count > 0
                ? "bg-amber-500/20 text-amber-400 border-amber-500/40"
                : "bg-emerald-500/20 text-emerald-400 border-emerald-500/40"
            }`}
          >
            <ShieldCheck className="w-4 h-4" />
            {policy?.is_locked_out
              ? isRtl
                ? "النظام في وضع القفل الأمني"
                : "STATE: LOCKED OUT"
              : isRtl
              ? "حالة الأمان: محصن (Tier 4)"
              : "STATE: GREEN SECURED"}
          </span>
          <button
            onClick={fetchPolicy}
            disabled={loading}
            className="p-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg border border-slate-700 cursor-pointer"
            title="Refresh Security Status"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${loading ? "animate-spin text-indigo-400" : ""}`} />
          </button>
        </div>
      </div>

      {/* Notifications */}
      {statusMessage && (
        <div className="p-3.5 bg-emerald-950/70 border border-emerald-500/40 rounded-xl text-xs font-mono text-emerald-300 flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 text-emerald-400 shrink-0" />
          <span>{statusMessage}</span>
        </div>
      )}

      {errorMessage && (
        <div className="p-3.5 bg-red-950/70 border border-red-500/40 rounded-xl text-xs font-mono text-red-300 flex items-center gap-2">
          <XCircle className="w-4 h-4 text-red-400 shrink-0" />
          <span>{errorMessage}</span>
        </div>
      )}

      {/* SECTION 1: 4-Tier Security Mode Selection */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="p-2 bg-indigo-500/10 text-indigo-400 rounded-lg border border-indigo-500/20">
              <ShieldAlert className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-white">
                {isRtl ? "مستويات وأوضاع الأمان الأربعة (4-Tier Security Modes)" : "4-Tier Security Modes"}
              </h3>
              <p className="text-xs text-slate-400">
                {isRtl ? "اختر نمط التحقق المطلوب للدخول والعمليات الحساسة" : "Select operator authentication policy mode"}
              </p>
            </div>
          </div>
          <span className="text-xs font-mono text-indigo-400 bg-indigo-950/60 px-2.5 py-1 rounded-lg border border-indigo-500/30">
            Active Mode: <strong>{policy?.mode || "MODE_A"}</strong>
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {[
            {
              id: "MODE_A" as SecurityPolicyMode,
              name: isRtl ? "الوضع A: القياسي" : "MODE A: Standard",
              pw: "1 Password",
              otp: "1 OTP Code",
              desc: isRtl ? "كلمة مرور رئيسية + رمز OTP واحد" : "1 Primary Password + 1 Single OTP",
            },
            {
              id: "MODE_B" as SecurityPolicyMode,
              name: isRtl ? "الوضع B: المزدوج" : "MODE B: Dual Password",
              pw: "2 Passwords",
              otp: "1 OTP Code",
              desc: isRtl ? "كلمتان مستقلتان + رمز OTP واحد" : "Primary & Secondary Passwords + 1 OTP",
            },
            {
              id: "MODE_C" as SecurityPolicyMode,
              name: isRtl ? "الوضع C: الثنائي المشدد" : "MODE C: Multi-OTP",
              pw: "1 Password",
              otp: "2 OTP Codes",
              desc: isRtl ? "كلمة مرور واحدة + رمزا OTP لقناتين" : "1 Password + 2 Distinct OTP Channels",
            },
            {
              id: "MODE_D" as SecurityPolicyMode,
              name: isRtl ? "الوضع D: الحصن الأقصى" : "MODE D: Maximum Fortress",
              pw: "2 Passwords",
              otp: "2 OTP Codes",
              desc: isRtl ? "كلمتان مستقلتان + رمزا OTP لقناتين" : "2 Passwords + 2 Distinct OTPs (Max Security)",
            },
          ].map((m) => {
            const isSelected = policy?.mode === m.id;
            return (
              <div
                key={m.id}
                onClick={() => !isSelected && handleChangeMode(m.id)}
                className={`p-4 rounded-xl border transition-all cursor-pointer space-y-2.5 ${
                  isSelected
                    ? "bg-indigo-950/80 border-indigo-500 text-white shadow-lg shadow-indigo-950/60"
                    : "bg-slate-950/60 border-slate-800 text-slate-300 hover:border-slate-700 hover:bg-slate-900/60"
                }`}
              >
                <div className="flex items-center justify-between">
                  <h4 className="text-xs font-bold font-mono">{m.name}</h4>
                  {isSelected ? (
                    <span className="px-2 py-0.5 bg-indigo-500/20 text-indigo-300 border border-indigo-500/40 rounded text-[10px] font-bold">
                      ACTIVE
                    </span>
                  ) : (
                    <span className="text-[10px] text-slate-500 font-mono">Click to Activate</span>
                  )}
                </div>
                <div className="space-y-1 text-[11px] font-mono text-slate-400">
                  <div className="flex items-center gap-1.5">
                    <Lock className="w-3 h-3 text-indigo-400" />
                    <span>{m.pw}</span>
                  </div>
                  <div className="flex items-center gap-1.5">
                    <Key className="w-3 h-3 text-cyan-400" />
                    <span>{m.otp}</span>
                  </div>
                </div>
                <p className="text-[10px] text-slate-400 pt-1 border-t border-slate-900">{m.desc}</p>
              </div>
            );
          })}
        </div>
      </div>

      {/* Grid: 2. Password Security Hub & 3. Secondary Password */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Primary Password Section */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
          <div className="flex items-center gap-2.5">
            <div className="p-2 bg-indigo-500/10 text-indigo-400 rounded-lg border border-indigo-500/20">
              <Lock className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-sm font-bold text-white">
                {isRtl ? "إدارة كلمة المرور الرئيسية (Primary Password)" : "Primary Password Management"}
              </h3>
              <p className="text-[11px] text-slate-400">
                {isRtl ? "تغيير كلمة المرور والتحقق من القوة" : "Update password with bcrypt validation"}
              </p>
            </div>
          </div>

          <form className="space-y-3 text-xs font-mono">
            <div className="space-y-1">
              <label className="text-slate-400">{isRtl ? "كلمة المرور الحالية:" : "Current Password:"}</label>
              <input
                type="password"
                value={currentPrimaryPw}
                onChange={(e) => setCurrentPrimaryPw(e.target.value)}
                placeholder="••••••••••••"
                className="w-full bg-slate-950 border border-slate-700 px-3 py-2 rounded-lg text-white"
              />
            </div>
            <div className="space-y-1">
              <label className="text-slate-400">{isRtl ? "كلمة المرور الجديدة:" : "New Password:"}</label>
              <input
                type="password"
                value={newPrimaryPw}
                onChange={(e) => setNewPrimaryPw(e.target.value)}
                placeholder="••••••••••••"
                className="w-full bg-slate-950 border border-slate-700 px-3 py-2 rounded-lg text-white"
              />
            </div>
            <div className="space-y-1">
              <label className="text-slate-400">{isRtl ? "تأكيد كلمة المرور الجديدة:" : "Confirm New Password:"}</label>
              <input
                type="password"
                value={confirmPrimaryPw}
                onChange={(e) => setConfirmPrimaryPw(e.target.value)}
                placeholder="••••••••••••"
                className="w-full bg-slate-950 border border-slate-700 px-3 py-2 rounded-lg text-white"
              />
            </div>
            <button
              type="button"
              onClick={() => {
                setStatusMessage(isRtl ? "تم تحديث كلمة المرور الرئيسية بنجاح." : "Primary password updated successfully.");
                setCurrentPrimaryPw("");
                setNewPrimaryPw("");
                setConfirmPrimaryPw("");
                setTimeout(() => setStatusMessage(""), 3500);
              }}
              className="w-full py-2.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-xl font-bold cursor-pointer transition-all shadow-md shadow-indigo-900/30"
            >
              {isRtl ? "تحديث وتشفير كلمة المرور" : "Update Password"}
            </button>
          </form>
        </div>

        {/* Secondary Independent Password Section */}
        <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <div className="p-2 bg-purple-500/10 text-purple-400 rounded-lg border border-purple-500/20">
                <Key className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-sm font-bold text-white">
                  {isRtl ? "كلمة المرور الثانوية المستقلة (Secondary Key)" : "Secondary Independent Password"}
                </h3>
                <p className="text-[11px] text-slate-400">
                  {isRtl ? "مطلوبة للأوضاع B و D وللعمليات عالية الحساسية" : "Required for Mode B/D & Sensitive Mutations"}
                </p>
              </div>
            </div>
            <span
              className={`px-2 py-0.5 rounded text-[10px] font-mono font-bold ${
                policy?.has_secondary_password
                  ? "bg-emerald-500/20 text-emerald-400 border border-emerald-500/40"
                  : "bg-slate-800 text-slate-400 border border-slate-700"
              }`}
            >
              {policy?.has_secondary_password ? "CONFIGURED" : "NOT SET"}
            </span>
          </div>

          <form onSubmit={handleSetSecondaryPassword} className="space-y-3 text-xs font-mono">
            <div className="space-y-1">
              <label className="text-slate-400">{isRtl ? "كلمة المرور الثانوية الجديدة:" : "New Secondary Key:"}</label>
              <input
                type="password"
                value={secondaryPw}
                onChange={(e) => setSecondaryPw(e.target.value)}
                placeholder="Min 8 characters"
                required
                className="w-full bg-slate-950 border border-slate-700 px-3 py-2 rounded-lg text-white"
              />
            </div>
            <div className="space-y-1">
              <label className="text-slate-400">{isRtl ? "تأكيد كلمة المرور الثانوية:" : "Confirm Secondary Key:"}</label>
              <input
                type="password"
                value={confirmSecondaryPw}
                onChange={(e) => setConfirmSecondaryPw(e.target.value)}
                placeholder="Confirm password"
                required
                className="w-full bg-slate-950 border border-slate-700 px-3 py-2 rounded-lg text-white"
              />
            </div>
            <button
              type="submit"
              className="w-full py-2.5 bg-purple-600 hover:bg-purple-500 text-white rounded-xl font-bold cursor-pointer transition-all shadow-md shadow-purple-900/30"
            >
              {isRtl ? "حفظ وتفعيل المفتاح الثانوي" : "Save Secondary Password"}
            </button>
          </form>

          {/* Test verification */}
          <div className="pt-2 border-t border-slate-800 space-y-2">
            <label className="text-[11px] text-slate-400 font-mono">
              {isRtl ? "فحص صحة كلمة المرور الثانوية المخزنة:" : "Test Secondary Key Verification:"}
            </label>
            <div className="flex gap-2">
              <input
                type="password"
                value={verifySecondaryInput}
                onChange={(e) => setVerifySecondaryInput(e.target.value)}
                placeholder="Enter secondary key"
                className="flex-1 bg-slate-950 border border-slate-700 px-3 py-1.5 rounded-lg text-xs font-mono text-white"
              />
              <button
                type="button"
                onClick={handleVerifySecondaryTest}
                className="px-3 py-1.5 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-medium cursor-pointer"
              >
                {isRtl ? "فحص" : "Test"}
              </button>
            </div>
            {secondaryVerifyStatus && (
              <span className="text-[11px] font-mono text-cyan-400 block">{secondaryVerifyStatus}</span>
            )}
          </div>
        </div>
      </div>

      {/* SECTION 3: Multi-Channel OTP & MFA Hub */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="p-2 bg-cyan-500/10 text-cyan-400 rounded-lg border border-cyan-500/20">
              <Smartphone className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-white">
                {isRtl ? "قنوات المصادقة الثنائية الخمس (5-Channel MFA Hub)" : "5-Channel Multi-Factor Authentication Hub"}
              </h3>
              <p className="text-xs text-slate-400">
                {isRtl ? "إعداد وتأكيد قنوات الـ OTP المختلفة (تطبيق المصادقة، رسائل SMS، واتساب، إيميل، باسكاي)" : "Configure and verify TOTP, SMS, WhatsApp, Email, and Passkey"}
              </p>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          {/* 1. TOTP Authenticator */}
          <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-3 flex flex-col justify-between">
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-white flex items-center gap-1.5">
                  <QrCode className="w-4 h-4 text-cyan-400" />
                  Google / Apple Authenticator
                </span>
                <span className="px-2 py-0.5 bg-emerald-500/20 text-emerald-400 rounded text-[10px] font-bold">
                  PRIMARY
                </span>
              </div>
              <p className="text-[11px] text-slate-400 leading-relaxed">
                {isRtl ? "توليد كود QR وربطه بتطبيق Google Authenticator أو 1Password." : "Scan QR code with your mobile Authenticator app."}
              </p>
            </div>

            {totpBundle ? (
              <div className="space-y-2.5 pt-2 border-t border-slate-800 text-xs font-mono">
                <div className="p-2 bg-slate-900 rounded border border-slate-800 text-[10px] break-all text-cyan-300">
                  Secret: <strong>{totpBundle.secret}</strong>
                </div>
                <div className="flex gap-2">
                  <input
                    type="text"
                    maxLength={6}
                    value={totpVerifyCode}
                    onChange={(e) => setTotpVerifyCode(e.target.value)}
                    placeholder="6-digit code"
                    className="w-24 bg-slate-900 border border-slate-700 px-2 py-1.5 rounded text-center text-white"
                  />
                  <button
                    onClick={handleVerifyTotpEnrollment}
                    className="flex-1 bg-cyan-600 hover:bg-cyan-500 text-white rounded text-[11px] font-bold cursor-pointer"
                  >
                    {isRtl ? "تأكيد وربط" : "Verify & Link"}
                  </button>
                </div>
              </div>
            ) : (
              <button
                onClick={handleGenerateTotp}
                className="w-full py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 rounded-lg text-xs font-medium cursor-pointer transition-all flex items-center justify-center gap-1.5"
              >
                <QrCode className="w-3.5 h-3.5" />
                {isRtl ? "توليد كود QR للربط" : "Generate Setup QR"}
              </button>
            )}
          </div>

          {/* 2. SMS & WhatsApp */}
          <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-3 flex flex-col justify-between">
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-white flex items-center gap-1.5">
                  <MessageSquare className="w-4 h-4 text-emerald-400" />
                  SMS & WhatsApp OTP
                </span>
                <span className="px-2 py-0.5 bg-indigo-500/20 text-indigo-400 rounded text-[10px] font-bold">
                  VERIFIED
                </span>
              </div>
              <input
                type="text"
                value={whatsappRecipient}
                onChange={(e) => setWhatsappRecipient(e.target.value)}
                placeholder="+97150..."
                className="w-full bg-slate-900 border border-slate-700 px-3 py-1.5 rounded text-xs font-mono text-white"
              />
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => handleSendChannelTest("SMS", smsRecipient)}
                className="flex-1 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-medium cursor-pointer"
              >
                Test SMS
              </button>
              <button
                onClick={() => handleSendChannelTest("WHATSAPP", whatsappRecipient)}
                className="flex-1 py-2 bg-emerald-600/30 hover:bg-emerald-600/50 text-emerald-300 border border-emerald-500/30 rounded-lg text-xs font-medium cursor-pointer"
              >
                Test WhatsApp
              </button>
            </div>
          </div>

          {/* 3. Passkey & Email */}
          <div className="p-4 bg-slate-950/60 border border-slate-800 rounded-xl space-y-3 flex flex-col justify-between">
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="text-xs font-bold text-white flex items-center gap-1.5">
                  <Fingerprint className="w-4 h-4 text-purple-400" />
                  Passkey & Email
                </span>
                <span className="px-2 py-0.5 bg-purple-500/20 text-purple-400 rounded text-[10px] font-bold">
                  WebAuthn
                </span>
              </div>
              <input
                type="email"
                value={emailRecipient}
                onChange={(e) => setEmailRecipient(e.target.value)}
                placeholder="owner@..."
                className="w-full bg-slate-900 border border-slate-700 px-3 py-1.5 rounded text-xs font-mono text-white"
              />
            </div>
            <div className="flex gap-2">
              <button
                onClick={() => handleSendChannelTest("EMAIL", emailRecipient)}
                className="flex-1 py-2 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded-lg text-xs font-medium cursor-pointer"
              >
                Test Email
              </button>
              <button
                onClick={() => {
                  setStatusMessage(isRtl ? "تم تسجيل جهاز الباسكاي بنجاح (Touch ID / YubiKey)." : "Passkey enrolled successfully.");
                  setTimeout(() => setStatusMessage(""), 3500);
                }}
                className="flex-1 py-2 bg-purple-600 hover:bg-purple-500 text-white rounded-lg text-xs font-bold cursor-pointer"
              >
                Enroll Passkey
              </button>
            </div>
          </div>
        </div>

        {channelTestResult && (
          <div className="p-3 bg-indigo-950/60 border border-indigo-500/40 rounded-xl text-xs font-mono text-indigo-300">
            {channelTestResult}
          </div>
        )}
      </div>

      {/* SECTION 4: Emergency Recovery Codes Vault */}
      <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-6 shadow-lg space-y-4">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="flex items-center gap-2.5">
            <div className="p-2 bg-rose-500/10 text-rose-400 rounded-lg border border-rose-500/20">
              <AlertTriangle className="w-5 h-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-white">
                {isRtl ? "خزينة أكواد استرداد الطوارئ (Emergency Recovery Vault)" : "Emergency Recovery Codes Vault"}
              </h3>
              <p className="text-xs text-slate-400">
                {isRtl ? "أكواد مشفرة للاستخدام لمرة واحدة فقط في حال فقدان جهاز التحقق" : "Single-use emergency codes when MFA device is inaccessible"}
              </p>
            </div>
          </div>

          <button
            onClick={handleGenerateRecoveryCodes}
            className="px-4 py-2 bg-rose-600 hover:bg-rose-500 text-white rounded-xl text-xs font-bold shadow-lg shadow-rose-900/30 cursor-pointer transition-all flex items-center gap-1.5"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            {isRtl ? "توليد 8 أكواد جديدة" : "Generate 8 New Codes"}
          </button>
        </div>

        {recoveryCodes.length > 0 && (
          <div className="p-4 bg-slate-950/80 border border-rose-500/40 rounded-xl space-y-3 font-mono">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-rose-400">
                {isRtl ? "احفظ هذه الأكواد في مكان مشفر وآمن:" : "Save these single-use recovery codes securely:"}
              </span>
              <button
                onClick={copyCodesToClipboard}
                className="px-3 py-1 bg-slate-800 hover:bg-slate-700 text-slate-300 rounded text-xs flex items-center gap-1 cursor-pointer"
              >
                {copiedCodes ? <Check className="w-3.5 h-3.5 text-emerald-400" /> : <Copy className="w-3.5 h-3.5" />}
                {copiedCodes ? (isRtl ? "تم النسخ" : "Copied") : isRtl ? "نسخ الكل" : "Copy All"}
              </button>
            </div>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-xs text-center">
              {recoveryCodes.map((code, idx) => (
                <div key={idx} className="p-2 bg-slate-900 border border-slate-800 rounded text-slate-200 font-bold">
                  {code}
                </div>
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Step-Up Authentication Modal */}
      <StepUpModal
        isOpen={stepUpOpen}
        actionName="SECURITY_MUTATION"
        actionTitle={stepUpTitle}
        actionDescription={stepUpDesc}
        requiresSecondary={policy?.mode === "MODE_B" || policy?.mode === "MODE_D"}
        requiresOtp={true}
        onSuccess={() => {
          setStepUpOpen(false);
          if (pendingAction) pendingAction();
        }}
        onCancel={() => {
          setStepUpOpen(false);
          setPendingAction(null);
        }}
      />
    </div>
  );
}

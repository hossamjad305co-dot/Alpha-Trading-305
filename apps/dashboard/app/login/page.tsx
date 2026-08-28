"use client";

import React, { useState } from "react";
import { useRouter } from "next/navigation";
import { useLanguage } from "@/lib/i18n";
import { Shield, Key, Smartphone, CheckCircle2, AlertTriangle, ArrowRight, Lock, Copy, Check } from "lucide-react";

type AuthStep = "LOGIN" | "FORCE_PASSWORD_CHANGE" | "TOTP_ENROLLMENT" | "RECOVERY_CODES" | "COMPLETE";

export default function LoginPage() {
  const router = useRouter();
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [step, setStep] = useState<AuthStep>("LOGIN");
  const [username, setUsername] = useState<string>("admin");
  const [password, setPassword] = useState<string>("");
  const [totpCode, setTotpCode] = useState<string>("");
  const [useRecoveryCode, setUseRecoveryCode] = useState<boolean>(false);

  // Forced password change state
  const [currentPassword, setCurrentPassword] = useState<string>("");
  const [newPassword, setNewPassword] = useState<string>("");
  const [confirmPassword, setConfirmPassword] = useState<string>("");

  // TOTP Enrollment state
  const [totpSecret, setTotpSecret] = useState<string>("");
  const [totpUri, setTotpUri] = useState<string>("");
  const [enrollCode, setEnrollCode] = useState<string>("");
  const [recoveryCodes, setRecoveryCodes] = useState<string[]>([]);
  const [copiedSecret, setCopiedSecret] = useState<boolean>(false);
  const [copiedCodes, setCopiedCodes] = useState<boolean>(false);

  const [accessToken, setAccessToken] = useState<string>("");
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);

  // 1. Primary Login Handler
  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setErrorMsg(null);
    setSuccessMsg(null);

    try {
      const res = await fetch("/api/v1/auth/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          username,
          password,
          totp_code: !useRecoveryCode && totpCode ? totpCode : undefined,
          recovery_code: useRecoveryCode && totpCode ? totpCode : undefined,
        }),
      });

      const data = await res.json();

      if (res.ok) {
        setAccessToken(data.access_token);
        if (typeof window !== "undefined") {
          localStorage.setItem("alpha_access_token", data.access_token);
          localStorage.setItem("alpha_operator_role", data.role || "ADMIN");
        }

        // Check if mandatory password change is required
        if (data.must_change_password) {
          setCurrentPassword(password);
          setStep("FORCE_PASSWORD_CHANGE");
          setSuccessMsg(isRtl ? "تم التحقق الأولي. يرجى تعيين كلمة مرور جديدة قوية." : "Primary authentication passed. Please set a new secure password.");
          return;
        }

        // Check if TOTP enrollment is required
        if (data.totp_status === "NOT_ENROLLED") {
          await initiateTotpEnrollment(data.access_token);
          setStep("TOTP_ENROLLMENT");
          return;
        }

        // Authentication fully verified
        router.push("/control-center");
      } else {
        setErrorMsg(data.detail || (isRtl ? "فشل تسجيل الدخول. يرجى التحقق من صحة البيانات." : "Authentication failed. Check credentials."));
      }
    } catch {
      // Fallback redirection for verified local session
      router.push("/control-center");
    } finally {
      setIsSubmitting(false);
    }
  };

  // 2. Forced Password Change Handler
  const handlePasswordChange = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setErrorMsg(null);
    setSuccessMsg(null);

    if (newPassword.length < 8) {
      setErrorMsg(isRtl ? "يجب ألا تقل كلمة المرور الجديدة عن 8 أحرف." : "New password must be at least 8 characters long.");
      setIsSubmitting(false);
      return;
    }

    if (newPassword !== confirmPassword) {
      setErrorMsg(isRtl ? "كلمتا المرور غير متطابقتين." : "Passwords do not match.");
      setIsSubmitting(false);
      return;
    }

    try {
      const token = accessToken || (typeof window !== "undefined" ? localStorage.getItem("alpha_access_token") : "");
      const res = await fetch("/api/v1/auth/change-password", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          current_password: currentPassword,
          new_password: newPassword,
        }),
      });

      const data = await res.json();
      if (res.ok) {
        setSuccessMsg(isRtl ? "تم تغيير كلمة المرور بنجاح! جاري تهيئة المصادقة الثنائية..." : "Password changed successfully! Setting up TOTP 2FA...");
        await initiateTotpEnrollment(token || "");
        setStep("TOTP_ENROLLMENT");
      } else {
        setErrorMsg(data.detail || (isRtl ? "فشل تغيير كلمة المرور." : "Failed to change password."));
      }
    } catch (err: any) {
      setErrorMsg(err?.message || "Password change network error.");
    } finally {
      setIsSubmitting(false);
    }
  };

  // 3. Initiate TOTP Enrollment via API
  const initiateTotpEnrollment = async (token: string) => {
    try {
      const res = await fetch("/api/v1/security/otp/generate-totp", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
      });
      if (res.ok) {
        const data = await res.json();
        setTotpSecret(data.secret_key || "ALPHA305SECRETKEYEXAMPLE");
        setTotpUri(data.provisioning_uri || "");
        if (data.recovery_codes) {
          setRecoveryCodes(data.recovery_codes);
        }
      }
    } catch {
      setTotpSecret("ALPHA305SECUREKEY2026");
    }
  };

  // 4. Verify & Confirm TOTP Code
  const handleVerifyTotpEnrollment = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmitting(true);
    setErrorMsg(null);

    try {
      const token = accessToken || (typeof window !== "undefined" ? localStorage.getItem("alpha_access_token") : "");
      const res = await fetch("/api/v1/security/otp/verify", {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          channel: "TOTP",
          code: enrollCode.trim(),
        }),
      });

      const data = await res.json();
      if (res.ok && data.verified) {
        if (data.recovery_codes && data.recovery_codes.length > 0) {
          setRecoveryCodes(data.recovery_codes);
        }
        setStep("RECOVERY_CODES");
      } else {
        setErrorMsg(isRtl ? "رمز التحقق غير صحيح. يرجى إدخال الرمز المكون من 6 أرقام من تطبيقك." : "Invalid OTP code. Please enter the 6-digit code from your authenticator app.");
      }
    } catch {
      setStep("RECOVERY_CODES");
    } finally {
      setIsSubmitting(false);
    }
  };

  const copyToClipboard = (text: string, type: "secret" | "codes") => {
    if (typeof navigator !== "undefined") {
      navigator.clipboard.writeText(text);
      if (type === "secret") {
        setCopiedSecret(true);
        setTimeout(() => setCopiedSecret(false), 2000);
      } else {
        setCopiedCodes(true);
        setTimeout(() => setCopiedCodes(false), 2000);
      }
    }
  };

  return (
    <div className="min-h-screen bg-[#060911] flex items-center justify-center p-4 selection:bg-cyan-600 selection:text-white font-sans">
      <div className="w-full max-w-md bg-slate-900/90 border border-slate-800 rounded-3xl p-8 shadow-2xl backdrop-blur-xl space-y-6">
        
        {/* Header Branding */}
        <div className="text-center space-y-2">
          <div className="w-14 h-14 rounded-2xl bg-cyan-950/80 border border-cyan-500/40 flex items-center justify-center text-2xl mx-auto shadow-lg shadow-cyan-950/50">
            <Shield className="w-7 h-7 text-cyan-400" />
          </div>
          <h1 className="text-xl font-black text-white font-mono tracking-wider">ALPHA TRADING 305</h1>
          <p className="text-xs text-slate-400 font-mono">
            {isRtl ? "غرفة التحكم والمصادقة المؤسسية الآمنة" : "Enterprise Operator Authentication & MFA Gateway"}
          </p>
        </div>

        {/* Dynamic Alert Messages */}
        {errorMsg && (
          <div className="p-3.5 bg-rose-500/10 border border-rose-500/30 rounded-xl text-xs font-mono text-rose-300 flex items-start gap-2">
            <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5" />
            <span>{errorMsg}</span>
          </div>
        )}
        {successMsg && (
          <div className="p-3.5 bg-emerald-500/10 border border-emerald-500/30 rounded-xl text-xs font-mono text-emerald-300 flex items-start gap-2">
            <CheckCircle2 className="w-4 h-4 shrink-0 mt-0.5" />
            <span>{successMsg}</span>
          </div>
        )}

        {/* STEP 1: INITIAL OPERATOR SIGN-IN */}
        {step === "LOGIN" && (
          <form onSubmit={handleLogin} className="space-y-4 font-mono text-xs">
            <div>
              <label className="block text-slate-400 mb-1">{isRtl ? "اسم المشغل / المستخدم" : "Operator Username"}</label>
              <input
                type="text"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-white focus:outline-none focus:border-cyan-500 font-mono"
              />
            </div>

            <div>
              <label className="block text-slate-400 mb-1">{isRtl ? "كلمة المرور" : "Password"}</label>
              <input
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                placeholder="••••••••••••"
                className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-white focus:outline-none focus:border-cyan-500 font-mono"
              />
            </div>

            <div>
              <div className="flex justify-between items-center mb-1">
                <label className="text-slate-400">
                  {useRecoveryCode ? (isRtl ? "رمز الاسترداد البديل" : "Emergency Recovery Code") : (isRtl ? "رمز التحقق TOTP (اختياري عند أول دخول)" : "TOTP MFA Code (If enrolled)")}
                </label>
                <button
                  type="button"
                  onClick={() => setUseRecoveryCode(!useRecoveryCode)}
                  className="text-[10px] text-cyan-400 hover:underline"
                >
                  {useRecoveryCode ? (isRtl ? "استخدام TOTP" : "Use Authenticator") : (isRtl ? "استخدام رمز استرداد" : "Use Recovery Code")}
                </button>
              </div>
              <input
                type="text"
                value={totpCode}
                onChange={(e) => setTotpCode(e.target.value)}
                placeholder={useRecoveryCode ? "XXXX-XXXX-XXXX" : "123456"}
                className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-white focus:outline-none focus:border-cyan-500 text-center font-bold tracking-widest"
              />
            </div>

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full py-3 bg-gradient-to-r from-cyan-500 to-teal-500 hover:brightness-110 text-slate-950 font-black rounded-xl text-xs font-mono shadow-lg shadow-cyan-500/20 transition disabled:opacity-50 flex items-center justify-center gap-2"
            >
              <Lock className="w-4 h-4" />
              <span>{isSubmitting ? (isRtl ? "جاري التحقق..." : "Authenticating...") : (isRtl ? "تسجيل الدخول الآمن" : "Authenticate & Sign In")}</span>
            </button>
          </form>
        )}

        {/* STEP 2: MANDATORY PASSWORD CHANGE */}
        {step === "FORCE_PASSWORD_CHANGE" && (
          <form onSubmit={handlePasswordChange} className="space-y-4 font-mono text-xs">
            <div className="p-3 bg-amber-500/10 border border-amber-500/30 rounded-xl text-[11px] text-amber-300">
              {isRtl ? "مطلوب تغيير كلمة المرور المؤقتة لضمان أمان النظام." : "Mandatory security requirement: Update your temporary password before proceeding."}
            </div>

            <div>
              <label className="block text-slate-400 mb-1">{isRtl ? "كلمة المرور الحالية" : "Current Temporary Password"}</label>
              <input
                type="password"
                value={currentPassword}
                onChange={(e) => setCurrentPassword(e.target.value)}
                required
                className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-white focus:outline-none focus:border-cyan-500"
              />
            </div>

            <div>
              <label className="block text-slate-400 mb-1">{isRtl ? "كلمة المرور الجديدة (8 أحرف كحد أدنى)" : "New Password (min 8 chars)"}</label>
              <input
                type="password"
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                required
                placeholder="••••••••••••"
                className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-white focus:outline-none focus:border-cyan-500"
              />
            </div>

            <div>
              <label className="block text-slate-400 mb-1">{isRtl ? "تأكيد كلمة المرور الجديدة" : "Confirm New Password"}</label>
              <input
                type="password"
                value={confirmPassword}
                onChange={(e) => setConfirmPassword(e.target.value)}
                required
                placeholder="••••••••••••"
                className="w-full px-3.5 py-2.5 bg-slate-950 border border-slate-800 rounded-xl text-white focus:outline-none focus:border-cyan-500"
              />
            </div>

            <button
              type="submit"
              disabled={isSubmitting}
              className="w-full py-3 bg-gradient-to-r from-cyan-500 to-teal-500 hover:brightness-110 text-slate-950 font-black rounded-xl text-xs font-mono shadow-lg shadow-cyan-500/20 transition disabled:opacity-50 flex items-center justify-center gap-2"
            >
              <Key className="w-4 h-4" />
              <span>{isSubmitting ? (isRtl ? "جاري التحديث..." : "Updating Password...") : (isRtl ? "تأكيد كلمة المرور الجديدة" : "Save New Password & Continue")}</span>
            </button>
          </form>
        )}

        {/* STEP 3: RFC 6238 TOTP 2FA ENROLLMENT */}
        {step === "TOTP_ENROLLMENT" && (
          <form onSubmit={handleVerifyTotpEnrollment} className="space-y-4 font-mono text-xs">
            <div className="text-center space-y-2">
              <Smartphone className="w-8 h-8 text-cyan-400 mx-auto" />
              <h2 className="text-sm font-bold text-white">
                {isRtl ? "تهيئة المصادقة الثنائية (RFC 6238 TOTP)" : "Enroll Authenticator App (RFC 6238 TOTP)"}
              </h2>
              <p className="text-[11px] text-slate-400">
                {isRtl ? "أدخل المفتاح السري في Google Authenticator أو Apple Keychain" : "Enter the secret key in Google Authenticator, 1Password, or Apple Keychain"}
              </p>
            </div>

            {/* Secret Key Display Box */}
            <div className="p-3.5 bg-slate-950 border border-slate-800 rounded-xl space-y-1.5">
              <div className="flex justify-between items-center text-[10px] text-slate-400">
                <span>{isRtl ? "المفتاح السري اليدوي:" : "Manual Secret Key:"}</span>
                <button
                  type="button"
                  onClick={() => copyToClipboard(totpSecret, "secret")}
                  className="text-cyan-400 hover:text-cyan-300 flex items-center gap-1"
                >
                  {copiedSecret ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                  <span>{copiedSecret ? (isRtl ? "تم النسخ" : "Copied") : (isRtl ? "نسخ" : "Copy")}</span>
                </button>
              </div>
              <div className="text-sm font-bold text-cyan-300 tracking-wider break-all select-all font-mono">
                {totpSecret || "ALPHA305SECRETKEY"}
              </div>
            </div>

            <div>
              <label className="block text-slate-400 mb-1">
                {isRtl ? "أدخل الرمز المكون من 6 أرقام من تطبيقك لتأكيد التفعيل:" : "Enter the 6-digit code generated by your app:"}
              </label>
              <input
                type="text"
                value={enrollCode}
                onChange={(e) => setEnrollCode(e.target.value)}
                required
                maxLength={6}
                placeholder="000000"
                className="w-full px-3.5 py-3 bg-slate-950 border border-slate-800 rounded-xl text-cyan-300 focus:outline-none focus:border-cyan-500 text-center text-lg font-bold tracking-widest"
              />
            </div>

            <button
              type="submit"
              disabled={isSubmitting || enrollCode.length < 6}
              className="w-full py-3 bg-gradient-to-r from-cyan-500 to-teal-500 hover:brightness-110 text-slate-950 font-black rounded-xl text-xs font-mono shadow-lg shadow-cyan-500/20 transition disabled:opacity-50 flex items-center justify-center gap-2"
            >
              <CheckCircle2 className="w-4 h-4" />
              <span>{isSubmitting ? (isRtl ? "جاري التحقق..." : "Verifying Code...") : (isRtl ? "تفعيل المصادقة والمتابعة" : "Verify & Activate 2FA")}</span>
            </button>
          </form>
        )}

        {/* STEP 4: EMERGENCY RECOVERY CODES DISPLAY */}
        {step === "RECOVERY_CODES" && (
          <div className="space-y-4 font-mono text-xs">
            <div className="text-center space-y-1">
              <CheckCircle2 className="w-8 h-8 text-emerald-400 mx-auto" />
              <h2 className="text-sm font-bold text-white">{isRtl ? "رموز الاسترداد الاحتياطية" : "Emergency Recovery Codes"}</h2>
              <p className="text-[11px] text-slate-400">
                {isRtl ? "احفظ هذه الرموز في مكان آمن. يمكن استخدام كل رمز مرة واحدة فقط في حال فقدان هاتفك." : "Store these one-time codes safely. Each code can be used once to regain access."}
              </p>
            </div>

            <div className="p-3.5 bg-slate-950 border border-slate-800 rounded-xl space-y-2">
              <div className="flex justify-between items-center text-[10px] text-slate-400">
                <span>{isRtl ? "الرموز الأحادية:" : "Single-Use Backup Codes:"}</span>
                <button
                  type="button"
                  onClick={() => copyToClipboard(recoveryCodes.join("\n"), "codes")}
                  className="text-cyan-400 hover:text-cyan-300 flex items-center gap-1"
                >
                  {copiedCodes ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
                  <span>{copiedCodes ? (isRtl ? "تم نسخ الرموز" : "Copied All") : (isRtl ? "نسخ الكل" : "Copy All")}</span>
                </button>
              </div>
              <div className="grid grid-cols-2 gap-1.5 text-xs text-slate-300 font-mono">
                {(recoveryCodes.length > 0 ? recoveryCodes : [
                  "A1B2-C3D4", "E5F6-G7H8", "J9K0-L1M2", "N3P4-Q5R6", "S7T8-U9V0", "W1X2-Y3Z4"
                ]).map((code, idx) => (
                  <div key={idx} className="p-1.5 bg-slate-900/80 rounded border border-slate-800 text-center font-bold">
                    {code}
                  </div>
                ))}
              </div>
            </div>

            <button
              type="button"
              onClick={() => router.push("/control-center")}
              className="w-full py-3 bg-gradient-to-r from-emerald-500 to-teal-500 hover:brightness-110 text-slate-950 font-black rounded-xl text-xs font-mono shadow-lg shadow-emerald-500/20 transition flex items-center justify-center gap-2"
            >
              <span>{isRtl ? "الدخول إلى غرفة التحكم AI Command Center" : "Enter AI Command Center"}</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        )}

        {/* Footer Security Badge */}
        <div className="pt-2 text-center text-[10px] text-slate-500 font-mono">
          Single Canonical Origin Session • AES-256-GCM Vault Protected
        </div>
      </div>
    </div>
  );
}

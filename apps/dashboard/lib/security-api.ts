/**
 * Alpha Trading 305 - Client-side Security & MFA API Client
 *
 * Provides typed methods to interact with /api/v1/security/* endpoints:
 * - 4-Tier Security Policies (Mode A, B, C, D)
 * - Secondary Password configuration & verification
 * - Multi-channel OTP enrollment & dispatch (TOTP, SMS, WhatsApp, Email, Passkey)
 * - Emergency Recovery Codes
 * - Step-up authentication tokens for sensitive operations
 */

import { apiUrl, safeFetchJson } from "./api";

export type SecurityPolicyMode = "MODE_A" | "MODE_B" | "MODE_C" | "MODE_D";
export type OTPChannel = "TOTP" | "SMS" | "WHATSAPP" | "EMAIL" | "PASSKEY";

export interface SecurityPolicyConfig {
  mode: SecurityPolicyMode;
  password_count_required: number;
  otp_count_required: number;
  has_secondary_password: boolean;
  enabled_otp_channels: OTPChannel[];
  primary_otp_channel: OTPChannel;
  secondary_otp_channel?: OTPChannel | null;
  otp_expiration_seconds: number;
  max_failed_attempts: number;
  lockout_duration_minutes: number;
  last_mode_change_timestamp?: string | null;
  failed_attempts_count: number;
  is_locked_out: boolean;
  lockout_remaining_seconds: number;
}

export interface TOTPEnrollmentBundle {
  secret: string;
  provisioning_uri: string;
  issuer: string;
  account_name: string;
  qr_code_svg?: string;
}

export interface StepUpAuthPayload {
  action_name: string;
  password: string;
  otp_code?: string;
  is_secondary?: boolean;
}

export const securityApi = {
  // 1. Policy
  async getPolicy() {
    return safeFetchJson<SecurityPolicyConfig>("/api/v1/security/policy");
  },

  async updatePolicy(payload: {
    mode: SecurityPolicyMode;
    enabled_channels?: OTPChannel[];
    primary_channel?: OTPChannel;
    secondary_channel?: OTPChannel;
    reason?: string;
  }) {
    return safeFetchJson<SecurityPolicyConfig>("/api/v1/security/policy", {
      method: "PUT",
      body: JSON.stringify(payload),
    });
  },

  // 2. Secondary Password
  async setSecondaryPassword(newSecondaryPassword: string, currentPrimaryPassword?: string) {
    return safeFetchJson<{ status: string; has_secondary_password: boolean; message: string }>(
      "/api/v1/security/password-secondary/set",
      {
        method: "POST",
        body: JSON.stringify({
          new_secondary_password: newSecondaryPassword,
          current_primary_password: currentPrimaryPassword,
        }),
      }
    );
  },

  async verifySecondaryPassword(secondaryPassword: string) {
    return safeFetchJson<{ status: string; success: boolean }>(
      "/api/v1/security/password-secondary/verify",
      {
        method: "POST",
        body: JSON.stringify({ secondary_password: secondaryPassword }),
      }
    );
  },

  // 3. OTP & MFA
  async generateTotpBundle() {
    return safeFetchJson<TOTPEnrollmentBundle>("/api/v1/security/otp/generate-totp", {
      method: "POST",
    });
  },

  async sendTestOtp(channel: OTPChannel, recipient?: string) {
    return safeFetchJson<{ status: string; channel: string; expires_in_seconds: number; simulated_code?: string }>(
      "/api/v1/security/otp/send-test",
      {
        method: "POST",
        body: JSON.stringify({ channel, recipient }),
      }
    );
  },

  async verifyOtp(channel: OTPChannel, code: string) {
    return safeFetchJson<{ status: string; channel: string; success: boolean }>(
      "/api/v1/security/otp/verify",
      {
        method: "POST",
        body: JSON.stringify({ channel, code }),
      }
    );
  },

  // 4. Recovery Codes
  async generateRecoveryCodes() {
    return safeFetchJson<{ status: string; recovery_codes: string[]; count: number; warning: string }>(
      "/api/v1/security/recovery-codes/generate",
      {
        method: "POST",
      }
    );
  },

  async verifyRecoveryCode(recoveryCode: string) {
    return safeFetchJson<{ status: string; success: boolean; message: string }>(
      "/api/v1/security/recovery-codes/verify",
      {
        method: "POST",
        body: JSON.stringify({ recovery_code: recoveryCode }),
      }
    );
  },

  // 5. Step-Up Authentication
  async verifyStepUp(payload: StepUpAuthPayload) {
    return safeFetchJson<{ status: string; action_name: string; security_mode: string; message: string }>(
      "/api/v1/security/step-up/verify",
      {
        method: "POST",
        body: JSON.stringify(payload),
      }
    );
  },
};

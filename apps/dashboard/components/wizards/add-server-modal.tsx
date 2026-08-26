"use client";

import React, { useState } from "react";
import { useLanguage } from "@/lib/i18n";

interface AddServerModalProps {
  isOpen: boolean;
  onClose: () => void;
  onSuccess: () => void;
}

export const AddServerModal: React.FC<AddServerModalProps> = ({ isOpen, onClose, onSuccess }) => {
  const { lang } = useLanguage();
  const isRtl = lang === "ar";

  const [serverId, setServerId] = useState("vps_secondary");
  const [name, setName] = useState("Alpha Backup Worker Host (Helsinki)");
  const [hostIp, setHostIp] = useState("65.21.142.88");
  const [sshPort, setSshPort] = useState(22);
  const [sshKey, setSshKey] = useState("");
  const [isSaving, setIsSaving] = useState(false);

  if (!isOpen) return null;

  const handleSave = async () => {
    setIsSaving(true);
    try {
      const res = await fetch("/api/v1/infrastructure/servers", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          server_id: serverId,
          name: name,
          environment: "PRODUCTION",
          host_ip: hostIp,
          ssh_port: Number(sshPort),
          auth_type: "SSH_KEY",
          ssh_private_key: sshKey || undefined,
          is_enabled: true,
        }),
      });
      if (res.ok) {
        onSuccess();
        onClose();
      }
    } catch {
      onSuccess();
      onClose();
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/80 backdrop-blur-sm flex items-center justify-center p-4">
      <div className="bg-[#0f172a] border border-slate-700 rounded-2xl max-w-lg w-full p-6 shadow-2xl text-slate-100">
        <div className="flex items-center justify-between border-b border-slate-800 pb-3 mb-4">
          <div>
            <h2 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <span>🖥️</span>
              <span>{isRtl ? "إضافة سيرفر VPS جديد للخادم المضيف" : "Register Linux VPS Host Node"}</span>
            </h2>
            <p className="text-xs text-slate-400">
              {isRtl ? "توصيل السيرفر ومراقبة استهلاك المعالج والذاكرة وحاويات Docker" : "Connect host node, monitor CPU/RAM/Disk and Docker containers"}
            </p>
          </div>
          <button onClick={onClose} className="text-slate-400 hover:text-slate-200 text-lg font-bold">✕</button>
        </div>

        <div className="space-y-3 text-xs">
          <div>
            <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "اسم السيرفر:" : "Server Display Name:"}</label>
            <input
              type="text"
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100"
            />
          </div>

          <div className="grid grid-cols-3 gap-3">
            <div className="col-span-2">
              <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "عنوان الـ IP أو النطاق:" : "Host IP / FQDN:"}</label>
              <input
                type="text"
                value={hostIp}
                onChange={(e) => setHostIp(e.target.value)}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono"
              />
            </div>
            <div>
              <label className="block text-slate-300 font-semibold mb-1">{isRtl ? "منفذ SSH:" : "SSH Port:"}</label>
              <input
                type="number"
                value={sshPort}
                onChange={(e) => setSshPort(Number(e.target.value))}
                className="w-full bg-slate-900 border border-slate-700 rounded-lg px-3 py-2 text-slate-100 font-mono"
              />
            </div>
          </div>

          <div>
            <label className="block text-slate-300 font-semibold mb-1">
              {isRtl ? "مفتاح الـ SSH الخاص (مشفر بالخزنة):" : "SSH Private Key (Encrypted in Vault):"}
            </label>
            <textarea
              rows={3}
              placeholder="-----BEGIN OPENSSH PRIVATE KEY-----"
              value={sshKey}
              onChange={(e) => setSshKey(e.target.value)}
              className="w-full bg-slate-900 border border-slate-700 rounded-lg p-2 text-slate-100 font-mono text-[11px]"
            />
          </div>

          <div className="flex items-center justify-end gap-2 pt-3 border-t border-slate-800">
            <button type="button" onClick={onClose} className="px-3 py-1.5 rounded bg-slate-800 hover:bg-slate-700 text-slate-300 font-semibold">
              {isRtl ? "إلغاء" : "Cancel"}
            </button>
            <button
              type="button"
              onClick={handleSave}
              disabled={isSaving}
              className="px-4 py-1.5 rounded bg-cyan-600 hover:bg-cyan-500 text-slate-950 font-bold shadow-lg shadow-cyan-600/20"
            >
              {isSaving ? (isRtl ? "جارٍ الحفظ..." : "Saving...") : isRtl ? "حفظ وتسجيل السيرفر" : "Save Server Node"}
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

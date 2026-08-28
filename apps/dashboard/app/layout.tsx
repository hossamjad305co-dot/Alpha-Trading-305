import type { Metadata } from "next";
import "./globals.css";
import { LanguageProvider } from "@/lib/i18n";

export const metadata: Metadata = {
  title: "ALPHA TRADING 305 — Owner Control Center",
  description: "Institutional Trading, Investment, Risk & Security Operations",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="ar" dir="rtl" className="dark">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;700&family=Inter:wght@400;500;600;700&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="bg-[#090d16] text-slate-100 min-h-screen font-sans selection:bg-indigo-600 selection:text-white">
        <LanguageProvider>
          {/* Permanent Demo Safeguard Banner */}
          <div className="w-full bg-amber-500/10 border-b border-amber-500/20 px-4 py-1.5 flex items-center justify-between text-[11px] font-mono font-bold text-amber-300 z-50">
            <div className="flex items-center gap-2">
              <span className="inline-block w-2 h-2 rounded-full bg-amber-400 animate-pulse" />
              <span>DEMO TRADING ONLY — NO REAL MONEY</span>
            </div>
            <div className="hidden md:flex items-center gap-2 text-slate-400 text-[10px]">
              <span>ENV: VPS-IMMUTABLE-PROD</span>
              <span>•</span>
              <span>MODE: SANDBOX_SIMULATION</span>
              <span>•</span>
              <span>LIVE_GATES: LOCKED</span>
            </div>
            <div className="flex items-center gap-2">
              <span>تداول تجريبي فقط — بدون أموال حقيقية</span>
            </div>
          </div>
          {children}
        </LanguageProvider>
      </body>
    </html>
  );
}

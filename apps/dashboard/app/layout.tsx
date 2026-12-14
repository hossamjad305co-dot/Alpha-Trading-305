import type { Metadata } from "next";
import "./globals.css";
import { LanguageProvider } from "@/lib/i18n";

export const metadata: Metadata = {
  metadataBase: new URL("https://dashboard-sigma-seven-93.vercel.app"),
  title: "ALPHA TRADING 305 — Quantitative Risk Governance & Owner Control Center",
  description:
    "Institutional quantitative risk governance platform enforcing 8 pre-trade safety gates, an 85% capital allocation ceiling, MetaTrader 5 IPC bridge, and isolated double-entry P&L ledgers.",
  alternates: {
    canonical: "/",
  },
  robots: {
    index: true,
    follow: true,
  },
  openGraph: {
    type: "website",
    siteName: "ALPHA TRADING 305",
    locale: "ar_PS",
    alternateLocale: ["en_US"],
    url: "https://dashboard-sigma-seven-93.vercel.app",
    title: "ALPHA TRADING 305 — Owner Control Center",
    description:
      "Quantitative risk governance engine with 8 pre-trade safety gates, 85% capital cap, MetaTrader 5 IPC execution bridge, and isolated live/demo double-entry ledgers.",
    images: [
      {
        url: "/og-image.jpg",
        width: 1200,
        height: 630,
        type: "image/jpeg",
        alt: "ALPHA TRADING 305 — Owner Control Center",
      },
    ],
  },
  twitter: {
    card: "summary_large_image",
    title: "ALPHA TRADING 305 — Owner Control Center",
    description:
      "Institutional risk governance with 8 pre-trade safety gates, 85% capital ceiling & MT5 IPC bridge.",
    images: ["/og-image.jpg"],
  },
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
          {children}
        </LanguageProvider>
      </body>
    </html>
  );
}

import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Alpha Trading 305 | Institutional AI Financial Terminal",
  description: "AI Financial Research, Quantitative Decision & Deterministic Risk Management Platform",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className="dark">
      <body className="bg-[#090d16] text-slate-100 min-h-screen">
        {children}
      </body>
    </html>
  );
}

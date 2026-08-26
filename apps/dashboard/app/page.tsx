"use client";

import React, { useEffect } from "react";
import { useRouter } from "next/navigation";
import OverviewPage from "./overview/page";

export default function RootHomePage() {
  const router = useRouter();

  useEffect(() => {
    try {
      router.replace("/overview");
    } catch {
      // Fallback
    }
  }, [router]);

  return <OverviewPage />;
}

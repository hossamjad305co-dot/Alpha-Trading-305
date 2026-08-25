"use client";

import React, { useEffect } from "react";
import { useRouter } from "next/navigation";
import ControlCenterPage from "./control-center/page";

export default function RootHomePage() {
  const router = useRouter();

  useEffect(() => {
    // Attempt smooth background routing if accessed via standard navigation
    try {
      router.replace("/control-center");
    } catch {
      // Fallback
    }
  }, [router]);

  // Render ControlCenterPage directly so root / immediately displays the complete Master Control Center
  return <ControlCenterPage />;
}

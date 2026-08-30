"use client";

import React, { createContext, useContext, useState, useEffect, ReactNode } from "react";

export type DisplayDensity = "comfortable" | "compact";
export type ThemeMode = "light" | "dark";

export interface PreferencesState {
  density: DisplayDensity;
  theme: ThemeMode;
  sidebarCollapsed: boolean;
  tableDensity: DisplayDensity;
  dashboardWidgets: {
    telemetryOverview: boolean;
    marketEngines: boolean;
    brokerConnectivity: boolean;
    opportunitiesQueue: boolean;
    riskSummary: boolean;
  };
  setDensity: (density: DisplayDensity) => void;
  setTheme: (theme: ThemeMode) => void;
  setSidebarCollapsed: (collapsed: boolean) => void;
  toggleSidebar: () => void;
  setTableDensity: (density: DisplayDensity) => void;
  setWidgetVisibility: (widgetKey: keyof PreferencesState["dashboardWidgets"], visible: boolean) => void;
  resetPreferences: () => void;
}

const defaultDashboardWidgets = {
  telemetryOverview: true,
  marketEngines: true,
  brokerConnectivity: true,
  opportunitiesQueue: true,
  riskSummary: true,
};

const defaultPreferences: PreferencesState = {
  density: "comfortable",
  theme: "light",
  sidebarCollapsed: false,
  tableDensity: "comfortable",
  dashboardWidgets: defaultDashboardWidgets,
  setDensity: () => {},
  setTheme: () => {},
  setSidebarCollapsed: () => {},
  toggleSidebar: () => {},
  setTableDensity: () => {},
  setWidgetVisibility: () => {},
  resetPreferences: () => {},
};

const PreferencesContext = createContext<PreferencesState>(defaultPreferences);

const STORAGE_KEY = "alpha_trading_305_user_preferences_v1";

export function PreferencesProvider({ children }: { children: ReactNode }) {
  const [density, setDensityState] = useState<DisplayDensity>("comfortable");
  const [theme, setThemeState] = useState<ThemeMode>("light");
  const [sidebarCollapsed, setSidebarCollapsedState] = useState<boolean>(false);
  const [tableDensity, setTableDensityState] = useState<DisplayDensity>("comfortable");
  const [dashboardWidgets, setDashboardWidgetsState] = useState(defaultDashboardWidgets);

  // Load from localStorage on mount
  useEffect(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (saved) {
        const parsed = JSON.parse(saved);
        if (parsed.density) setDensityState(parsed.density);
        if (parsed.theme) setThemeState(parsed.theme);
        if (typeof parsed.sidebarCollapsed === "boolean") setSidebarCollapsedState(parsed.sidebarCollapsed);
        if (parsed.tableDensity) setTableDensityState(parsed.tableDensity);
        if (parsed.dashboardWidgets) {
          setDashboardWidgetsState({ ...defaultDashboardWidgets, ...parsed.dashboardWidgets });
        }
      }
    } catch (e) {
      console.warn("Could not load preferences from localStorage", e);
    }
  }, []);

  // Save to localStorage on change
  const persist = (data: Partial<PreferencesState>) => {
    try {
      const current = {
        density,
        theme,
        sidebarCollapsed,
        tableDensity,
        dashboardWidgets,
        ...data,
      };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(current));
    } catch (e) {
      console.warn("Could not save preferences to localStorage", e);
    }
  };

  const setDensity = (newDensity: DisplayDensity) => {
    setDensityState(newDensity);
    persist({ density: newDensity });
  };

  const setTheme = (newTheme: ThemeMode) => {
    setThemeState(newTheme);
    persist({ theme: newTheme });
  };

  const setSidebarCollapsed = (collapsed: boolean) => {
    setSidebarCollapsedState(collapsed);
    persist({ sidebarCollapsed: collapsed });
  };

  const toggleSidebar = () => {
    setSidebarCollapsedState((prev) => {
      const next = !prev;
      persist({ sidebarCollapsed: next });
      return next;
    });
  };

  const setTableDensity = (newDensity: DisplayDensity) => {
    setTableDensityState(newDensity);
    persist({ tableDensity: newDensity });
  };

  const setWidgetVisibility = (
    widgetKey: keyof PreferencesState["dashboardWidgets"],
    visible: boolean
  ) => {
    setDashboardWidgetsState((prev) => {
      const next = { ...prev, [widgetKey]: visible };
      persist({ dashboardWidgets: next });
      return next;
    });
  };

  const resetPreferences = () => {
    setDensityState("comfortable");
    setThemeState("light");
    setSidebarCollapsedState(false);
    setTableDensityState("comfortable");
    setDashboardWidgetsState(defaultDashboardWidgets);
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch (e) {}
  };

  return (
    <PreferencesContext.Provider
      value={{
        density,
        theme,
        sidebarCollapsed,
        tableDensity,
        dashboardWidgets,
        setDensity,
        setTheme,
        setSidebarCollapsed,
        toggleSidebar,
        setTableDensity,
        setWidgetVisibility,
        resetPreferences,
      }}
    >
      <div
        className={`${density === "compact" ? "density-compact text-[13px]" : "density-comfortable text-sm"} ${
          theme === "dark" ? "theme-dark" : "theme-light"
        }`}
      >
        {children}
      </div>
    </PreferencesContext.Provider>
  );
}

export function usePreferences() {
  return useContext(PreferencesContext);
}

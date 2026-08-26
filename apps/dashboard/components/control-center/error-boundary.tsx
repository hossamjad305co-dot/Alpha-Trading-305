"use client";

import React, { Component, ErrorInfo, ReactNode } from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";

interface Props {
  children: ReactNode;
  fallbackTitle?: string;
  fallbackSubtitle?: string;
}

interface State {
  hasError: boolean;
  error: Error | null;
}

export class ErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false,
    error: null,
  };

  public static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }

  public componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error("ErrorBoundary caught an unhandled client error:", error, errorInfo);
  }

  private handleReset = () => {
    this.setState({ hasError: false, error: null });
  };

  public render() {
    if (this.state.hasError) {
      return (
        <div className="p-6 bg-slate-900/90 border border-rose-900/40 rounded-xl space-y-4 font-mono text-xs">
          <div className="flex items-center gap-2.5 text-rose-400 font-bold text-sm">
            <AlertTriangle className="w-5 h-5 text-rose-500" />
            <span>{this.props.fallbackTitle || "Application Component Error (Recovered)"}</span>
          </div>
          <p className="text-slate-400 text-xs font-sans">
            {this.props.fallbackSubtitle ||
              "An unexpected error occurred in this view. The system caught the error safely to prevent application-wide disruption."}
          </p>
          {this.state.error && (
            <div className="p-3 bg-slate-950 rounded-lg border border-slate-800 text-[11px] text-rose-300 overflow-x-auto">
              <code>{this.state.error.message || String(this.state.error)}</code>
            </div>
          )}
          <div>
            <button
              onClick={this.handleReset}
              className="px-3.5 py-1.5 bg-indigo-600 hover:bg-indigo-500 text-white rounded-lg font-bold flex items-center gap-1.5 cursor-pointer transition-colors"
            >
              <RefreshCw className="w-3.5 h-3.5" />
              <span>Retry / Recover Component</span>
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}

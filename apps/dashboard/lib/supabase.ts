/**
 * Alpha Trading 305 - Supabase Realtime WebSocket Client Configuration
 *
 * Facilitates bidirectional real-time synchronization between Vercel Dashboard and VPS Execution Nodes.
 */

import { createClient, SupabaseClient } from "@supabase/supabase-js";

const supabaseUrl = process.env.NEXT_PUBLIC_SUPABASE_URL || "https://your-project.supabase.co";
const supabaseAnonKey = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY || "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.dummy";

export const isSupabaseConfigured = (): boolean => {
  return (
    Boolean(process.env.NEXT_PUBLIC_SUPABASE_URL) &&
    Boolean(process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY) &&
    !process.env.NEXT_PUBLIC_SUPABASE_URL?.includes("your-project")
  );
};

export const supabase: SupabaseClient = createClient(supabaseUrl, supabaseAnonKey, {
  realtime: {
    params: {
      eventsPerSecond: 10,
    },
  },
});

export interface BotConfigRecord {
  id?: string;
  nav_capital_usd: number;
  is_live_armed: boolean;
  zero_token_quant_mode: boolean;
  max_daily_loss_usd: number;
  max_single_position_usd: number;
  updated_at?: string;
}

export interface ActivePositionRecord {
  id: string;
  symbol: string;
  market: string;
  direction: "LONG" | "SHORT";
  lots: number;
  entry_price: number;
  current_price: number;
  unrealized_pnl: number;
  r_multiple: number;
  is_break_even: boolean;
  trailing_stop: number;
  take_profit: number;
  updated_at?: string;
}

export interface VPSNodeRecord {
  node_id: string;
  name: string;
  ip_address: string;
  port: number;
  mt5_status: "CONNECTED" | "DISCONNECTED" | "ERROR";
  latency_ms: number;
  cpu_usage_pct: number;
  ram_usage_mb: number;
  last_heartbeat: string;
}

export interface AIKeyRecord {
  id: string;
  provider: "GEMINI_FREE" | "GROQ_FREE" | "DEEPSEEK" | "OPENAI" | "MOONSHOT_KIMI";
  key_alias: string;
  masked_key: string;
  status: "ACTIVE" | "COOLDOWN" | "RATE_LIMITED";
  requests_today: number;
  daily_limit: number;
  priority: number;
}

/**
 * Alpha Trading 305 - Centralized Institutional API Client
 *
 * Provides typed, robust, fail-safe communications with FastAPI backend:
 * - Deterministic error boundaries
 * - Safe response extraction
 * - Zero simulated/fake responses
 * - Automatic Authorization header injection
 */

import { apiUrl, safeFetchJson } from "./api";

// Telemetry & Overview Types
export interface OverviewTelemetry {
  status_bar: {
    total_agents: number;
    active_agents: number;
    idle_agents: number;
    market_engines: number;
    open_positions: number;
    daily_pnl_usd: number;
    daily_pnl_pct: number;
    risk_invariants_status: string;
    kill_switch_active: boolean;
    backend_status: string;
    timestamp: string;
  };
  live_metrics: {
    total_equity_usd: number;
    cash_balance_usd: number;
    margin_used_usd: number;
    margin_available_usd: number;
    gross_leverage: number;
    net_exposure_usd: number;
    var_95_daily_pct: number;
    max_drawdown_pct: number;
  };
  brokers?: BrokerHealthInfo[];
}

export interface MarketEngine {
  id: string;
  name: string;
  asset_class: string;
  is_active: boolean;
  status: "ONLINE" | "STANDBY" | "OFFLINE" | "READY";
  assigned_agents_count?: number;
  active_symbols_count?: number;
  primary_broker?: string;
}

export interface DetailedMarketEngine {
  market_id: string;
  market_name: string;
  is_enabled: boolean;
  config: {
    market_id: string;
    market_name: string;
    is_enabled: boolean;
    allocated_capital_usd?: number;
    max_capital_usd?: number;
    max_position_size_usd?: number;
    max_exposure_usd?: number;
    risk_per_trade_pct?: number;
    min_lot?: number;
    default_lot?: number;
    max_lot?: number;
    max_concurrent_positions?: number;
    max_leverage?: number;
    max_spread_bps?: number;
    min_expected_r_multiple?: number;
    min_confidence_pct?: number;
    stop_loss_required?: boolean;
    take_profit_required?: boolean;
    permitted_instruments?: string[];
    active_strategies?: string[];
    allowed_brokers?: string[];
    trading_sessions?: string[];
    preferred_model_id?: string;
  };
  metrics: {
    market_id: string;
    opportunities_scanned_today: number;
    qualified_setups_today: number;
    friction_rejections_today: number;
    risk_rejections_today: number;
    active_positions_count: number;
    win_rate_pct: number;
    profit_factor: number;
    net_pnl_usd: number;
    total_ai_spend_usd: number;
    average_latency_ms: number;
    consensus_rate_pct: number;
    last_decision_timestamp: string;
  };
}

export interface BrokerHealthInfo {
  broker: string;
  status: "READY" | "CONNECTED" | "STANDBY_OFFLINE" | "ERROR";
  environment: string;
  server?: string;
  login?: string | number;
  device_id?: string;
  latency_ms?: number;
  is_bridge_online?: boolean;
  cpu_pct?: number;
  ram_mb?: number;
  account_type?: string;
}

export interface LocalLlmTelemetry {
  model_name: string;
  status: "ONLINE" | "STANDBY" | "OFFLINE" | "INITIALIZING";
  backend: string;
  base_url: string;
  latency_ms: number;
  tokens_per_sec: number;
  queue_depth: number;
  gpu_memory_used_mb: number;
  total_inferences: number;
  api_cost_saved_usd: number;
  last_inference_timestamp?: string;
}

export interface AgentRecord {
  id?: string;
  numeric_id: number;
  agent_code: string;
  name: string;
  role: string;
  department_id: string;
  department_name: string;
  layer: string;
  asset_class: string;
  is_active: boolean;
  assigned_engine: string;
  assigned_broker: string;
  primary_strategy: string;
  risk_profile: string;
  system_prompt?: string;
  prompt_version?: string;
  upstream_agents?: string[];
  downstream_agents?: string[];
}

export interface TopologyData {
  total_agents: number;
  active_agents: number;
  departments_count: number;
  layers: string[];
  nodes: AgentRecord[];
  edges: Array<{
    source: string;
    target: string;
    flow_type: string;
    bandwidth?: string;
  }>;
  system_overview?: {
    total_edges: number;
    active_agents: number;
    idle_agents: number;
  };
}

export interface PromptVersionRecord {
  version: string;
  prompt: string;
  updated_at: string;
  updated_by: string;
  changelog: string;
}

export interface TradeOpportunity {
  id: string;
  symbol: string;
  direction: "BUY" | "SELL" | "HOLD";
  side?: string;
  confidence_pct: number;
  time_horizon: string;
  entry_price?: number;
  stop_loss?: number;
  take_profit?: number;
  risk_reward_ratio?: number;
  status: string;
  thesis_summary?: string;
  consensus_score?: number;
  risk_verdict?: string;
  timestamp: string;
  agent_code?: string;
  agent_id?: string;
  department?: string;
  primary_broker?: string;
  expected_return_pct?: number;
  signal_factors?: Record<string, number>;
}

export interface DialecticConsensus {
  consensus_id: string;
  topic: string;
  status: string;
  consensus_score: number;
  supporting_agents: string[];
  opposing_agents: string[];
  neutral_agents: string[];
  dialectic_synthesis: string;
  timestamp: string;
}

export interface PaperPosition {
  id?: string;
  position_id: string;
  symbol: string;
  side: "BUY" | "SELL" | "LONG" | "SHORT";
  quantity: number;
  entry_price: number;
  current_price: number;
  unrealized_pnl: number;
  unrealized_pnl_pct: number;
  stop_loss?: number;
  take_profit?: number;
  strategy_id?: string;
  broker: string;
  opened_at: string;
}

export interface PaperOrder {
  id?: string;
  order_id: string;
  client_order_id?: string;
  symbol: string;
  side: "BUY" | "SELL";
  quantity: number;
  order_type: "MARKET" | "LIMIT" | "STOP";
  price?: number;
  status: "PENDING" | "FILLED" | "CANCELLED" | "REJECTED";
  fill_price?: number;
  broker: string;
  created_at: string;
}

export interface OperationsTelemetry {
  events: Array<{
    id: string;
    timestamp: string;
    event_type: "RISK_CHECK" | "PROPOSAL" | "APPROVAL" | "REJECTION" | "EXECUTION" | "FILL" | "BROKER_EVENT";
    description: string;
    details?: Record<string, any>;
    level: "INFO" | "WARNING" | "CRITICAL" | "SUCCESS";
  }>;
}

// ----------------------------------------------------------------------------
// Typed API Services
// ----------------------------------------------------------------------------

export const ApiClient = {
  // Command Center Telemetry
  async getOverviewTelemetry(): Promise<OverviewTelemetry | null> {
    const res = await safeFetchJson<OverviewTelemetry>("/api/v1/dashboard/overview-telemetry");
    return res.data;
  },

  async getMarketEngines(): Promise<MarketEngine[]> {
    const res = await safeFetchJson<{ engines: MarketEngine[] } | MarketEngine[]>("/api/v1/markets/engines");
    if (!res.data) return [];
    return Array.isArray(res.data) ? res.data : res.data.engines || [];
  },

  async getDetailedMarketEngines(): Promise<DetailedMarketEngine[]> {
    const res = await safeFetchJson<DetailedMarketEngine[]>("/api/v1/control-center/market-engines");
    if (!res.data) return [];
    return Array.isArray(res.data) ? res.data : [];
  },

  async getSingleMarketEngine(engineId: string): Promise<DetailedMarketEngine | null> {
    const res = await safeFetchJson<DetailedMarketEngine>(`/api/v1/control-center/market-engines/${encodeURIComponent(engineId)}`);
    return res.data;
  },

  async updateMarketEngineConfig(engineId: string, payload: Partial<DetailedMarketEngine["config"]>): Promise<{ status: string; market_id: string; updated_config: any }> {
    const res = await safeFetchJson<{ status: string; market_id: string; updated_config: any }>(
      `/api/v1/control-center/market-engines/${encodeURIComponent(engineId)}/config`,
      {
        method: "POST",
        body: JSON.stringify(payload),
      }
    );
    return res.data || { status: "ERROR", market_id: engineId, updated_config: null };
  },

  async getBrokersHealth(): Promise<Record<string, BrokerHealthInfo>> {
    const res = await safeFetchJson<Record<string, BrokerHealthInfo>>("/api/v1/brokers/health");
    return res.data || {};
  },

  async getLocalLlmStatus(): Promise<LocalLlmTelemetry | null> {
    const res = await safeFetchJson<LocalLlmTelemetry>("/api/v1/local-llm/status");
    return res.data;
  },

  // Orchestration & Agents
  async getAgents(): Promise<AgentRecord[]> {
    const res = await safeFetchJson<{ agents: AgentRecord[] } | AgentRecord[]>("/api/v1/agents");
    if (!res.data) return [];
    return Array.isArray(res.data) ? res.data : res.data.agents || [];
  },

  async listAgents(): Promise<{ agents: AgentRecord[] }> {
    const agents = await this.getAgents();
    return { agents };
  },

  async getTopology(): Promise<TopologyData | null> {
    const res = await safeFetchJson<TopologyData>("/api/v1/agents/topology");
    return res.data;
  },

  async getAgentTopology(): Promise<TopologyData | null> {
    return this.getTopology();
  },

  async getAgentPrompt(agentCode: string): Promise<{ prompt: string; system_prompt?: string; version: string; updated_at: string; changelog?: string } | null> {
    const res = await safeFetchJson<{ prompt: string; system_prompt?: string; version: string; updated_at: string; changelog?: string }>(
      `/api/v1/agents/${encodeURIComponent(agentCode)}/prompt`
    );
    if (res.data) {
      if (!res.data.system_prompt && res.data.prompt) {
        res.data.system_prompt = res.data.prompt;
      }
    }
    return res.data;
  },

  async updateAgentPrompt(agentCode: string, prompt: string, changelog: string): Promise<{ success: boolean; version: string; message: string }> {
    const res = await safeFetchJson<{ success: boolean; version: string; message: string }>(
      `/api/v1/agents/${encodeURIComponent(agentCode)}/prompt`,
      {
        method: "PUT",
        body: JSON.stringify({ prompt, changelog, operator: "OPERATOR_CONSOLE" }),
      }
    );
    return res.data || { success: false, version: "v1", message: res.error || "Failed to update prompt" };
  },

  async getPromptHistory(agentCode: string): Promise<PromptVersionRecord[]> {
    const res = await safeFetchJson<{ versions: PromptVersionRecord[] } | PromptVersionRecord[]>(
      `/api/v1/agents/${encodeURIComponent(agentCode)}/prompts/history`
    );
    if (!res.data) return [];
    return Array.isArray(res.data) ? res.data : res.data.versions || [];
  },

  async rollbackPrompt(agentCode: string, targetVersion: string): Promise<{ success: boolean; message: string }> {
    const res = await safeFetchJson<{ success: boolean; message: string }>(
      `/api/v1/agents/${encodeURIComponent(agentCode)}/prompts/rollback`,
      {
        method: "POST",
        body: JSON.stringify({ target_version: targetVersion, operator: "OPERATOR_CONSOLE" }),
      }
    );
    return res.data || { success: false, message: res.error || "Failed to rollback prompt" };
  },

  async toggleAgent(agentCode: string, is_active?: boolean): Promise<{ success: boolean; is_active: boolean }> {
    const res = await safeFetchJson<{ success: boolean; is_active: boolean }>(
      `/api/v1/agents/${encodeURIComponent(agentCode)}/toggle`,
      {
        method: "POST",
        body: typeof is_active === "boolean" ? JSON.stringify({ is_active }) : undefined,
      }
    );
    return res.data || { success: false, is_active: false };
  },

  // Intelligence & Dialectic Consensus
  async getOpportunities(): Promise<TradeOpportunity[]> {
    const res = await safeFetchJson<{ opportunities: TradeOpportunity[] } | TradeOpportunity[]>("/api/v1/trading/opportunities");
    if (!res.data) return [];
    return Array.isArray(res.data) ? res.data : res.data.opportunities || [];
  },

  async getActiveConsensus(): Promise<DialecticConsensus[]> {
    const res = await safeFetchJson<{ consensus: DialecticConsensus[] } | DialecticConsensus[]>("/api/v1/research/consensus/active");
    if (!res.data) return [];
    return Array.isArray(res.data) ? res.data : res.data.consensus || [];
  },

  async getLatestDebate(): Promise<any> {
    const res = await safeFetchJson<any>("/api/v1/research/debate/latest");
    return res.data;
  },

  // Live Trading Operations
  async getPaperPositions(): Promise<PaperPosition[]> {
    const res = await safeFetchJson<{ positions: PaperPosition[] } | PaperPosition[]>("/api/v1/paper/positions");
    if (!res.data) return [];
    return Array.isArray(res.data) ? res.data : res.data.positions || [];
  },

  async getPaperOrders(): Promise<PaperOrder[]> {
    const res = await safeFetchJson<{ orders: PaperOrder[] } | PaperOrder[]>("/api/v1/paper/orders");
    if (!res.data) return [];
    return Array.isArray(res.data) ? res.data : res.data.orders || [];
  },

  async submitPaperOrder(payload: any): Promise<{ success: boolean; order?: PaperOrder; message?: string }> {
    const res = await safeFetchJson<{ success: boolean; order?: PaperOrder; message?: string }>("/api/v1/paper/orders", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    return res.data || { success: false, message: res.error || "Failed to submit paper order" };
  },

  async getOperationsTelemetry(): Promise<OperationsTelemetry> {
    const res = await safeFetchJson<OperationsTelemetry>("/api/v1/trading/operations/telemetry");
    return res.data || { events: [] };
  },

  // Emergency & Circuit Breaker Controls
  async tripKillSwitch(reason: string): Promise<{ success: boolean; message: string; status: any }> {
    const res = await safeFetchJson<{ status: string; message: string; kill_switch_active: boolean }>("/api/v1/control-center/emergency/kill-switch?actor=OPERATOR_ADMIN", {
      method: "POST",
      body: JSON.stringify({ confirm: true, reason }),
    });
    return {
      success: !!res.data?.kill_switch_active,
      message: res.data?.message || res.error || "Failed to trigger Kill Switch",
      status: res.data?.status || null,
    };
  },

  async deactivateKillSwitch(reason: string): Promise<{ success: boolean; message: string; status: any }> {
    const res = await safeFetchJson<{ status: string; message: string; kill_switch_active: boolean }>("/api/v1/control-center/emergency/reset?actor=SUPER_ADMIN", {
      method: "POST",
      body: JSON.stringify({ reason }),
    });
    return {
      success: res.data?.kill_switch_active === false,
      message: res.data?.message || res.error || "Failed to reset Kill Switch",
      status: res.data?.status || null,
    };
  },

  async flattenPositions(): Promise<{ success: boolean; flattened_count: number; message: string }> {
    const res = await safeFetchJson<{ success: boolean; flattened_count: number; message: string }>("/api/v1/paper/flatten", {
      method: "POST",
    });
    return res.data || { success: false, flattened_count: 0, message: res.error || "Failed to flatten positions" };
  },

  async resetPaperLedger(): Promise<{ success: boolean; message: string }> {
    const res = await safeFetchJson<{ success: boolean; message: string }>("/api/v1/paper/reset", {
      method: "POST",
    });
    return res.data || { success: false, message: res.error || "Failed to reset paper ledger" };
  },
};

export const apiClient = ApiClient;
export type PositionRecord = PaperPosition;
export type OrderRecord = PaperOrder;
export default ApiClient;


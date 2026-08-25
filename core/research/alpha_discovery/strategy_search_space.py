"""Alpha Trading 305 - Strategy Search Space Universe.

Defines the combinatorial search parameters, feature dimensions, entry/exit rules,
and position sizing profiles across all 12 Independent Market Engines.
"""

from typing import Dict, List
from pydantic import BaseModel, Field


class StrategySearchDimension(BaseModel):
    market_id: str
    strategy_families: List[str]
    candidate_features: List[str]
    entry_rules: List[str]
    exit_rules: List[str]
    position_sizing_profiles: List[str]


def get_default_strategy_search_spaces() -> Dict[str, StrategySearchDimension]:
    """Retrieve defined search dimensions for all 12 market engines."""
    return {
        "FOREX": StrategySearchDimension(
            market_id="FOREX",
            strategy_families=["Momentum", "Trend", "Breakout", "Mean_Reversion", "Carry", "Session_Overlap", "Macro_Differential"],
            candidate_features=["Spread_Bps", "Session_Volume", "ATR_Pip", "Rate_Differential", "Currency_Correlation", "Order_Flow_Imbalance"],
            entry_rules=["London_NY_Breakout", "EMA_Cross_Pullback", "Carry_Support_Bounce", "Session_High_Low_Break"],
            exit_rules=["Fixed_Pip_Stop", "ATR_Trailing_Stop", "Time_Decay_Exit", "Partial_Take_Profit_Ratchet"],
            position_sizing_profiles=["Fixed_Fractional_2Pct", "ATR_Vol_Targeting", "Edge_Confidence_Weighted"],
        ),
        "CRYPTO": StrategySearchDimension(
            market_id="CRYPTO",
            strategy_families=["Momentum", "Trend", "Funding_Rate_Arbitrage", "Basis_Spread", "On_Chain_Accumulation", "Liquidation_Cascade"],
            candidate_features=["Funding_8h", "Open_Interest_Delta", "Liquidation_Volume_1h", "Exchange_Netflow", "Orderbook_Depth_Imbalance"],
            entry_rules=["Funding_Extreme_Reversal", "Liquidation_Exhaustion_Bounce", "OnChain_Whale_Accumulation_Breakout"],
            exit_rules=["ATR_Vol_Stop_2.5Pct", "Funding_Normalized_Exit", "Dynamic_Trailing_Stop"],
            position_sizing_profiles=["Vol_Targeting_Crypto", "Confidence_Weighted"],
        ),
        "EQUITIES": StrategySearchDimension(
            market_id="EQUITIES",
            strategy_families=["Quality_Compounder", "Dividend_Aristocrat", "DCF_Value", "Earnings_Momentum", "Dark_Pool_Breakout", "Sector_Rotation"],
            candidate_features=["ROIC_Pct", "FCF_Yield_Pct", "Debt_To_EBITDA", "Moat_Score", "Consensus_Revision_Delta", "Block_Volume_Ratio"],
            entry_rules=["Quality_ROIC_Pullback", "Earnings_Guidance_Surprise", "Dark_Pool_Accumulation_Breakout"],
            exit_rules=["Thesis_Health_Invalidation", "Fundamental_Fair_Value_Trim", "ATR_Volatility_Stop"],
            position_sizing_profiles=["Quality_Moat_Weighted", "Fixed_Fractional"],
        ),
        "ETF": StrategySearchDimension(
            market_id="ETF",
            strategy_families=["Sector_Rotation", "Factor_Momentum", "Quality_Tilt", "Macro_Allocation"],
            candidate_features=["Creation_Redemption_Flow", "Constituent_Overlap", "Tracking_Error_Bps", "Factor_ZScore"],
            entry_rules=["Sector_Breadth_Inflow", "Factor_Momentum_Breakout"],
            exit_rules=["Rebalancing_Cycle_Exit", "Tracking_Error_Spike_Exit"],
            position_sizing_profiles=["Risk_Parity_ETF", "Equal_Weight"],
        ),
        "COMMODITIES": StrategySearchDimension(
            market_id="COMMODITIES",
            strategy_families=["Term_Structure_Roll", "Supply_Demand_Deficit", "DXY_Inverse_Momentum", "Inventory_Shock"],
            candidate_features=["Futures_Curve_Slope", "EIA_Inventory_Delta", "DXY_10d_Correlation", "TIPS_Real_Yield"],
            entry_rules=["Prompt_Backwardation_Continuation", "Inventory_Draw_Surprise"],
            exit_rules=["Contango_Inversion_Exit", "ATR_Trailing_Stop"],
            position_sizing_profiles=["Commodity_Vol_Targeting"],
        ),
        "INDICES": StrategySearchDimension(
            market_id="INDICES",
            strategy_families=["Breadth_Momentum", "VIX_Term_Structure", "SKEW_Tail_Hedge", "Intraday_Pivot_Mean_Reversion"],
            candidate_features=["Advance_Decline_Ratio", "McClellan_Oscillator", "VIX_Contango_Ratio", "SKEW_Index"],
            entry_rules=["Breadth_Expansion_Breakout", "VIX_Spike_Mean_Reversion"],
            exit_rules=["Breadth_Exhaustion_Exit", "Trailing_Stop_0.8Pct"],
            position_sizing_profiles=["Index_Beta_Adjusted"],
        ),
        "FUTURES": StrategySearchDimension(
            market_id="FUTURES",
            strategy_families=["Basis_Cash_And_Carry", "COT_Speculative_Reversal", "CVD_Order_Flow", "Rollover_Spread"],
            candidate_features=["Spot_Futures_Basis_Bps", "COT_Commercial_Net", "CVD_1h_Delta", "Volume_POC_Distance"],
            entry_rules=["Basis_Mispricing_Extreme", "COT_Commercial_Capitulation"],
            exit_rules=["Basis_Convergence_Exit", "Contract_Rollover_Exit"],
            position_sizing_profiles=["Margin_Bounded_Sizing"],
        ),
        "OPTIONS": StrategySearchDimension(
            market_id="OPTIONS",
            strategy_families=["Defined_Risk_Iron_Condor", "Vertical_Debit_Credit", "Calendar_Spread", "IV_Skew_Mean_Reversion"],
            candidate_features=["IV_Rank", "IV_Percentile", "Delta", "Gamma", "Vega", "Theta", "Put_Call_Ratio"],
            entry_rules=["High_IV_Rank_Credit_Spread", "Skew_Exhaustion_Vertical"],
            exit_rules=["50Pct_Max_Profit_Take", "21_DTE_Time_Decay_Exit", "Wing_Stop_Loss"],
            position_sizing_profiles=["Defined_Max_Loss_10Pct_NAV"],
        ),
        "BONDS": StrategySearchDimension(
            market_id="BONDS",
            strategy_families=["Curve_Steepener_2Y10Y", "Duration_Carry", "OAS_Credit_Spread", "Auction_Tail_Absorption"],
            candidate_features=["Curve_Slope_2Y10Y_Bps", "Modified_Duration", "Convexity", "OAS_Bps", "Auction_Bid_To_Cover"],
            entry_rules=["FOMC_Easing_Curve_Steepener", "OAS_Widening_Mean_Reversion"],
            exit_rules=["DV01_Risk_Threshold_Exit", "Duration_Target_Exit"],
            position_sizing_profiles=["DV01_Neutral_Sizing"],
        ),
        "REITS": StrategySearchDimension(
            market_id="REITS",
            strategy_families=["NAV_Discount_Arbitrage", "AFFO_Distribution_Growth", "Triple_Net_Defensive", "Cap_Rate_Compression"],
            candidate_features=["NAV_Discount_Pct", "AFFO_Yield_Pct", "Occupancy_Pct", "WALE_Years", "Debt_Maturity_Wall_2Y"],
            entry_rules=["Deep_NAV_Discount_Quality_Occupancy", "AFFO_Growth_Surprise"],
            exit_rules=["NAV_Parity_Trim", "Dividend_Cut_Risk_Exit"],
            position_sizing_profiles=["Real_Estate_Income_Weighted"],
        ),
        "CARBON_MARKETS": StrategySearchDimension(
            market_id="CARBON_MARKETS",
            strategy_families=["Clean_Spark_Fuel_Switching", "EEX_Auction_Demand", "CBAM_Regulatory_Cycle", "EUA_Futures_Term"],
            candidate_features=["Clean_Spark_Spread_EUR", "EEX_Bid_Cover_Ratio", "Industrial_Output_PMI", "EUA_Dec_Spread"],
            entry_rules=["Fuel_Switching_Parity_Trigger", "Auction_Demand_Surge"],
            exit_rules=["Parity_Resolution_Exit", "Compliance_Deadline_Exit"],
            position_sizing_profiles=["Carbon_Vol_Weighted"],
        ),
        "INTEREST_RATES": StrategySearchDimension(
            market_id="INTEREST_RATES",
            strategy_families=["SOFR_Forward_Butterfly", "FOMC_Meeting_Straddle", "OIS_Basis_Arbitrage", "Breakeven_Inflation_Trend"],
            candidate_features=["SOFR_Fixing_Pct", "FOMC_Cut_Prob_Pct", "OIS_SOFR_Basis_Bps", "5y5y_Forward_Inflation"],
            entry_rules=["SOFR_Pack_Fly_Mispricing", "FOMC_Probability_Dislocation"],
            exit_rules=["Policy_Date_Exit", "Basis_Convergence_Exit"],
            position_sizing_profiles=["Rate_Fly_Duration_Neutral"],
        ),
    }

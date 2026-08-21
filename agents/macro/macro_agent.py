"""Alpha Trading 305 - Specialized Macro, Fundamental, Technical, and News Agents."""

import json
from typing import Any, Dict, List, Optional
from agents.base.base_agent import BaseAgent
from core.domain.entities import AgentRole, StructuredAgentOutput


class MacroAgent(BaseAgent):
    """Analyzes global macroeconomic factors, monetary policy, yield curves, and inflation."""

    def __init__(self):
        super().__init__(
            role=AgentRole.MACRO,
            system_instructions=(
                "You are an elite institutional Global Macro Strategist at a tier-1 quantitative fund. "
                "Analyze interest rate differentials, central bank guidance, Treasury yield curve slope (10Y-2Y), "
                "CPI/PCE inflation trends, liquidity conditions (Fed balance sheet, reverse repo), and GDP growth. "
                "Output your strict quantitative score (0-100) and confidence (0.0-1.0)."
            ),
        )

    async def analyze(
        self,
        symbol: str,
        market_context: Dict[str, Any],
        news_context: Optional[List[Dict[str, Any]]] = None,
        macro_context: Optional[Dict[str, Any]] = None,
    ) -> StructuredAgentOutput:
        prompt = (
            f"Asset: {symbol}\n"
            f"Macroeconomic Indicators: {json.dumps(macro_context or {})}\n"
            f"Market Context: {json.dumps(market_context)}\n"
            "Assess current macroeconomic regime, monetary policy stance, and liquidity impact on this asset."
        )
        out = await self._execute_llm(prompt)
        out.asset = symbol
        return out


class FundamentalAgent(BaseAgent):
    """Analyzes financial statements, earnings quality, DCF valuations, and balance sheet health."""

    def __init__(self):
        super().__init__(
            role=AgentRole.FUNDAMENTAL,
            system_instructions=(
                "You are a Senior Equity Research Fundamental Analyst. "
                "Evaluate revenue growth rate, gross/operating margins, Free Cash Flow (FCF) yield, "
                "Return on Invested Capital (ROIC), debt-to-equity leverage, and forward P/E multiples relative to sector."
            ),
        )

    async def analyze(
        self,
        symbol: str,
        market_context: Dict[str, Any],
        news_context: Optional[List[Dict[str, Any]]] = None,
        macro_context: Optional[Dict[str, Any]] = None,
    ) -> StructuredAgentOutput:
        prompt = (
            f"Asset: {symbol}\n"
            f"Financial & Market Data: {json.dumps(market_context)}\n"
            "Conduct fundamental valuation and earnings durability analysis."
        )
        out = await self._execute_llm(prompt)
        out.asset = symbol
        return out


class TechnicalAgent(BaseAgent):
    """Analyzes multi-timeframe price action, moving averages, momentum, and volume profile."""

    def __init__(self):
        super().__init__(
            role=AgentRole.TECHNICAL,
            system_instructions=(
                "You are a Quantitative Technical Market Analyst. "
                "Evaluate trend structure (SMA20, SMA50, SMA200), momentum oscillators (RSI, MACD), "
                "volatility bounds (Bollinger Bands, ATR), and Volume Weighted Average Price (VWAP)."
            ),
        )

    async def analyze(
        self,
        symbol: str,
        market_context: Dict[str, Any],
        news_context: Optional[List[Dict[str, Any]]] = None,
        macro_context: Optional[Dict[str, Any]] = None,
    ) -> StructuredAgentOutput:
        indicators = market_context.get("indicators", {})
        prompt = (
            f"Asset: {symbol}\n"
            f"Technical Indicators: {json.dumps(indicators)}\n"
            f"Current Price & Range: {json.dumps({k: v for k, v in market_context.items() if k != 'indicators'})}\n"
            "Evaluate breakout probability, support/resistance levels, and technical trend strength."
        )
        out = await self._execute_llm(prompt)
        out.asset = symbol
        return out


class NewsAgent(BaseAgent):
    """Analyzes breaking news, catalyst timelines, and entity sentiment."""

    def __init__(self):
        super().__init__(
            role=AgentRole.NEWS,
            system_instructions=(
                "You are an NLP Financial News & Catalyst Analyst. "
                "Evaluate breaking headlines, corporate disclosures, regulatory actions, and geopolitical developments. "
                "Focus on factual catalysts, source reliability, and asymmetric impact."
            ),
        )

    async def analyze(
        self,
        symbol: str,
        market_context: Dict[str, Any],
        news_context: Optional[List[Dict[str, Any]]] = None,
        macro_context: Optional[Dict[str, Any]] = None,
    ) -> StructuredAgentOutput:
        prompt = (
            f"Asset: {symbol}\n"
            f"Recent Ingested News: {json.dumps(news_context or [])}\n"
            "Identify primary catalytic drivers, event risks, and factual sentiment impact."
        )
        out = await self._execute_llm(prompt)
        out.asset = symbol
        return out

"""Unit tests for Qdrant Vector Memory and Post-Trade Forensic Autopsy."""

import pytest
from ai.memory.qdrant_memory import QdrantVectorMemory
from execution.autopsy.trade_autopsy import MistakeCategory, PostTradeAutopsyEngine


def test_qdrant_vector_memory_storage_and_semantic_retrieval():
    """Verify vector memory stores items and executes cosine similarity search."""
    memory = QdrantVectorMemory(embedding_dim=32)

    memory.store_memory(
        memory_id="mem-01",
        symbol="AAPL",
        strategy_id="STRAT-MOM-01",
        market_regime="BULL_TRENDING",
        trade_pnl=550.0,
        trade_pnl_pct=5.5,
        lesson_learned="Momentum breakout with expanding volume was highly profitable",
        mistake_category="EXECUTION_FLAWLESS",
    )

    memory.store_memory(
        memory_id="mem-02",
        symbol="TSLA",
        strategy_id="STRAT-MEANREV-01",
        market_regime="HIGH_VOLATILITY",
        trade_pnl=-320.0,
        trade_pnl_pct=-3.2,
        lesson_learned="Mean reversion failed during sharp regime transition into high volatility",
        mistake_category="REGIME_MISMATCH",
    )

    assert memory.count() == 2

    # Query for similar high volatility failure
    results = memory.search_similar("high volatility regime mismatch mean reversion", top_k=2)
    assert len(results) == 2
    assert results[0]["memory_id"] == "mem-02"
    assert results[0]["mistake_category"] == "REGIME_MISMATCH"


def test_post_trade_autopsy_classification_and_memory_sync():
    """Verify PostTradeAutopsyEngine classifies trade results and automatically syncs to memory."""
    memory = QdrantVectorMemory(embedding_dim=32)
    engine = PostTradeAutopsyEngine(memory_store=memory)

    # 1. Winning trade with flawless execution
    win_report = engine.analyze_trade(
        symbol="NVDA",
        strategy_id="STRAT-MOM-01",
        entry_price=120.0,
        exit_price=132.0,
        quantity=50.0,
        side="BUY",
        intended_regime="BULL_TRENDING",
        actual_regime="BULL_TRENDING",
    )
    assert win_report.mistake_category == MistakeCategory.EXECUTION_FLAWLESS
    assert win_report.realized_pnl > 0.0
    assert win_report.thesis_validated is True

    # 2. Losing trade due to regime mismatch
    loss_report = engine.analyze_trade(
        symbol="AAPL",
        strategy_id="STRAT-MEANREV-01",
        entry_price=220.0,
        exit_price=212.0,
        quantity=50.0,
        side="BUY",
        intended_regime="SIDEWAYS_LOW_VOL",
        actual_regime="BEAR_TRENDING",
    )
    assert loss_report.mistake_category == MistakeCategory.REGIME_MISMATCH
    assert loss_report.regime_matched is False

    # Verify both autopsies are persisted in vector memory
    assert memory.count() == 2

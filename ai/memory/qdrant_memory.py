"""Alpha Trading 305 - Qdrant Episodic Vector Memory.

Stores and retrieves historical trade autopsies, episodic memory, market regimes,
and tactical lessons learned.

CRITICAL INVARIANT:
Vector memory is an informational tool for AI agents and post-mortems.
Retrieved memory MUST NEVER override deterministic risk engine constraints or kill switches.
"""

from datetime import datetime, timezone
import math
from typing import Any, Dict, List, Optional
import numpy as np
from pydantic import BaseModel, Field


class MemoryItem(BaseModel):
    """Canonical vector memory item."""
    memory_id: str
    symbol: str
    strategy_id: str
    market_regime: str
    trade_pnl: float
    trade_pnl_pct: float
    lesson_learned: str
    mistake_category: str
    embedding: List[float] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class QdrantVectorMemory:
    """Episodic vector memory engine with cosine similarity retrieval."""

    def __init__(self, embedding_dim: int = 64):
        self.embedding_dim = embedding_dim
        self.memories: Dict[str, MemoryItem] = {}

    def _generate_deterministic_embedding(self, text: str) -> List[float]:
        """Generate deterministic bag-of-words hashing vector for semantic similarity."""
        import hashlib
        vec = np.zeros(self.embedding_dim, dtype=np.float32)
        words = text.lower().replace("_", " ").replace("-", " ").split()
        for word in words:
            if len(word) < 2:
                continue
            # Hash word to a fixed bucket
            h = int(hashlib.md5(word.encode("utf-8")).hexdigest()[:8], 16)
            bucket = h % self.embedding_dim
            vec[bucket] += 1.0

        # Normalize to unit vector
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        return vec.tolist()

    def store_memory(
        self,
        memory_id: str,
        symbol: str,
        strategy_id: str,
        market_regime: str,
        trade_pnl: float,
        trade_pnl_pct: float,
        lesson_learned: str,
        mistake_category: str = "NONE",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> MemoryItem:
        """Store episodic trade experience or autopsy into vector memory."""
        combined_text = f"{symbol} {strategy_id} {market_regime} {mistake_category} {lesson_learned}"
        embedding = self._generate_deterministic_embedding(combined_text)

        item = MemoryItem(
            memory_id=memory_id,
            symbol=symbol,
            strategy_id=strategy_id,
            market_regime=market_regime,
            trade_pnl=trade_pnl,
            trade_pnl_pct=trade_pnl_pct,
            lesson_learned=lesson_learned,
            mistake_category=mistake_category,
            embedding=embedding,
            metadata=metadata or {},
        )
        self.memories[memory_id] = item
        return item

    def search_similar(
        self,
        query_text: str,
        top_k: int = 3,
        symbol_filter: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """Search top-k most relevant historical trade memories via cosine similarity."""
        if not self.memories:
            return []

        q_vec = np.array(self._generate_deterministic_embedding(query_text), dtype=np.float32)
        results = []

        for item in self.memories.values():
            if symbol_filter and item.symbol != symbol_filter:
                continue

            item_vec = np.array(item.embedding, dtype=np.float32)
            similarity = float(np.dot(q_vec, item_vec))

            results.append({
                "memory_id": item.memory_id,
                "symbol": item.symbol,
                "similarity_score": round(similarity, 4),
                "strategy_id": item.strategy_id,
                "market_regime": item.market_regime,
                "trade_pnl_pct": item.trade_pnl_pct,
                "mistake_category": item.mistake_category,
                "lesson_learned": item.lesson_learned,
            })

        results.sort(key=lambda x: x["similarity_score"], reverse=True)
        return results[:top_k]

    def count(self) -> int:
        return len(self.memories)


# Global Vector Memory Singleton
vector_memory = QdrantVectorMemory()

"""Alpha Trading 305 - Database Seeding Script.

Initializes baseline accounts, strategies, assets, and risk limit configurations.
"""

import asyncio
import logging
from core.database.models import (
    Account,
    Asset,
    Base,
    RiskLimit,
    Strategy,
    User,
)
from core.database.session import async_engine, async_session_factory
from core.security.auth import get_password_hash

logger = logging.getLogger("alpha.database.seed")


async def seed_database():
    """Seed initial records into database."""
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with async_session_factory() as session:
        async with session.begin():
            # 1. Admin Operator User
            admin_user = User(
                username="admin",
                email="admin@alphatrading305.internal",
                hashed_password=get_password_hash("Alpha305SecurePass!"),
                role="admin",
                is_active=True,
            )
            session.add(admin_user)
            await session.flush()

            # 2. Master Paper Trading Account
            master_account = Account(
                user_id=admin_user.id,
                account_name="Master Quantitative Paper Portfolio",
                account_number="ACC-PAPER-305-MASTER",
                account_type="PAPER",
                currency="USD",
                cash_balance=100000.0,
                total_equity=100000.0,
                margin_available=100000.0,
                status="ACTIVE",
            )
            session.add(master_account)
            await session.flush()

            # 3. Master Risk Limit Configuration
            risk_limit = RiskLimit(
                account_id=master_account.id,
                max_daily_drawdown_pct=0.04,
                max_total_drawdown_pct=0.12,
                max_gross_leverage=2.0,
                max_single_position_pct=0.10,
                max_crypto_exposure_pct=0.25,
                max_sector_exposure_pct=0.35,
                max_order_adv_pct=0.02,
                is_active=True,
            )
            session.add(risk_limit)

            # 4. Standard Quantitative Strategies
            strategies = [
                Strategy(
                    strategy_code="STRAT-MOM-01",
                    name="Multi-Timeframe Momentum & Breakout",
                    category="QUANT",
                    description="SuperTrend, MACD, and EMA momentum breakout strategy",
                    status="AUTHORIZED",
                    risk_tier="MEDIUM",
                    max_allocation_pct=25.0,
                ),
                Strategy(
                    strategy_code="STRAT-MEANREV-01",
                    name="Statistical Mean Reversion & RSI Extremes",
                    category="QUANT",
                    description="Bollinger Bands and RSI overbought/oversold reversal strategy",
                    status="AUTHORIZED",
                    risk_tier="LOW",
                    max_allocation_pct=20.0,
                ),
                Strategy(
                    strategy_code="STRAT-AI-CONSENSUS-01",
                    name="Multi-Agent AI Debate & Synthesis",
                    category="AI_HYBRID",
                    description="Consensus debate weighted by Brier calibration and macro regimes",
                    status="AUTHORIZED",
                    risk_tier="MEDIUM",
                    max_allocation_pct=15.0,
                ),
            ]
            session.add_all(strategies)

            # 5. Core Asset Registry
            assets = [
                Asset(symbol="AAPL", name="Apple Inc.", asset_class="EQUITY", sector="Technology"),
                Asset(symbol="NVDA", name="NVIDIA Corporation", asset_class="EQUITY", sector="Technology"),
                Asset(symbol="MSFT", name="Microsoft Corporation", asset_class="EQUITY", sector="Technology"),
                Asset(symbol="SPY", name="SPDR S&P 500 ETF Trust", asset_class="ETF", sector="Index ETF"),
                Asset(symbol="BTC/USDT", name="Bitcoin Tether", asset_class="CRYPTO", sector="Cryptocurrency"),
                Asset(symbol="ETH/USDT", name="Ethereum Tether", asset_class="CRYPTO", sector="Cryptocurrency"),
                Asset(symbol="EUR/USD", name="Euro / US Dollar", asset_class="FX", sector="Foreign Exchange"),
            ]
            session.add_all(assets)

    print("✅ Database successfully initialized and seeded with baseline accounts and strategies.")


if __name__ == "__main__":
    asyncio.run(seed_database())

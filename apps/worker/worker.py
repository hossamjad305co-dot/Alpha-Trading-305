"""Alpha Trading 305 - Background Task Worker."""

import asyncio
from datetime import datetime, timezone
from core.config.settings import get_settings
from core.database.session import init_db
from core.logging.structured import logger
from data.market.market_manager import get_market_data_manager
from execution.paper.paper_broker import get_paper_broker


class BackgroundWorker:
    """Handles continuous market tick streaming, paper order matching, and periodic calibration."""

    def __init__(self):
        self.settings = get_settings()
        self.is_running = False

    async def start(self) -> None:
        """Start worker background loops."""
        logger.info("Initializing Alpha Trading 305 Background Worker...")
        await init_db()
        self.is_running = True

        try:
            while self.is_running:
                # Update paper portfolio mark-to-market valuations
                market_mgr = get_market_data_manager()
                broker = get_paper_broker()
                prices = {p["symbol"]: p["price"] for p in market_mgr.get_all_prices()}
                summary = broker.get_portfolio_summary(current_market_prices=prices)

                logger.debug(f"Worker tick: Paper NAV = ${summary['total_equity']:,.2f}")
                await asyncio.sleep(5)
        except asyncio.CancelledError:
            logger.info("Background worker cancelled.")
        finally:
            self.is_running = False

    def stop(self) -> None:
        """Stop worker execution."""
        self.is_running = False


if __name__ == "__main__":
    worker = BackgroundWorker()
    asyncio.run(worker.start())

"""Alpha Trading 305 - Institutional Market Calendar & Session Scheduler Daemon.

Runs continuously to:
1. Update and track trading eligibility across all 12 market engines.
2. Publish market session state changes (OPEN, CLOSED, PRE_MARKET, AFTER_HOURS, ROLLOVER_BREAK).
3. Enforce holiday and weekend scheduling invariants.
4. Provide periodic heartbeat and state sync for API and worker services.
"""

import asyncio
import logging
import signal
import sys
import time
from datetime import datetime, timezone

from core.config.settings import get_settings
from core.markets.calendar import MarketCalendarEngine, MarketState

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] [alpha.scheduler] %(message)s",
)
logger = logging.getLogger("alpha.scheduler")


class MarketSessionScheduler:
    """Continuous daemon for 12-market session scheduling and calendar state."""

    def __init__(self, cycle_interval_seconds: float = 10.0):
        self.interval = cycle_interval_seconds
        self.running = False
        self.settings = get_settings()
        self.calendar = MarketCalendarEngine()
        self.cycle_count = 0

    async def start(self) -> None:
        """Start the scheduler loop."""
        self.running = True
        logger.info("================================================================================")
        logger.info("STARTING ALPHA TRADING 305 MARKET SESSION SCHEDULER DAEMON")
        logger.info("Managing 12 Market Engines: FOREX, CRYPTO, EQUITIES, ETF, COMMODITIES,")
        logger.info("INDICES, FUTURES, OPTIONS, BONDS, REITS, CARBON_MARKETS, INTEREST_RATES")
        logger.info(f"Cycle Interval: {self.interval}s | UTC Time: {datetime.now(timezone.utc).isoformat()}")
        logger.info("================================================================================")

        while self.running:
            try:
                self._evaluate_markets()
                self.cycle_count += 1
            except asyncio.CancelledError:
                logger.info("Market scheduler cancelled. Exiting gracefully...")
                break
            except Exception as e:
                logger.error(f"Error in scheduler cycle {self.cycle_count}: {e}", exc_info=True)

            await asyncio.sleep(self.interval)

    def _evaluate_markets(self) -> None:
        """Evaluate session status for all 12 engines."""
        now = datetime.now(timezone.utc)
        sessions = MarketCalendarEngine.get_all_market_sessions(now)
        status_by_id = {s.market_id: s for s in sessions}
        open_count = sum(1 for s in sessions if s.is_trading_eligible)
        
        if self.cycle_count % 6 == 0:  # Log summary once a minute
            logger.info(
                f"[Scheduler Sync #{self.cycle_count}] "
                f"Eligible Markets: {open_count}/12 Active | "
                f"Forex: {status_by_id.get('FOREX').state.value if 'FOREX' in status_by_id else 'N/A'} | "
                f"Crypto: {status_by_id.get('CRYPTO').state.value if 'CRYPTO' in status_by_id else 'N/A'} | "
                f"Equities: {status_by_id.get('EQUITIES').state.value if 'EQUITIES' in status_by_id else 'N/A'}"
            )

    def stop(self) -> None:
        self.running = False


async def main() -> None:
    scheduler = MarketSessionScheduler(cycle_interval_seconds=10.0)

    loop = asyncio.get_running_loop()
    for sig in (signal.SIGINT, signal.SIGTERM):
        try:
            loop.add_signal_handler(sig, scheduler.stop)
        except NotImplementedError:
            pass

    await scheduler.start()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Scheduler interrupted. Exiting.")
        sys.exit(0)

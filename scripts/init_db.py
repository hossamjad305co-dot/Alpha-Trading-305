"""Alpha Trading 305 - Database Initialization Script."""

import asyncio
from core.database.session import init_db
from core.logging.structured import logger


async def main():
    logger.info("Initializing Alpha Trading 305 database schema...")
    await init_db()
    logger.info("Database tables successfully created.")


if __name__ == "__main__":
    asyncio.run(main())

"""Alpha Trading 305 - Master FastAPI Application Entrypoint."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apps.api.routers import (
    auth,
    brokers,
    control_center,
    credentials,
    integrations,
    learning,
    market,
    paper,
    quant,
    research,
    risk,
    security,
    strategies,
    system,
    ai_platform,
    market_platform,
    infrastructure_platform,
    trading_platform,
    dashboard_platform,
    connectors_platform,
    local_llm,
    agents_management,
    mt5_bridge,
)

from core.cache.redis_client import get_cache
from core.config.settings import get_settings
from core.database.session import init_db
from core.logging.structured import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown lifecycle management."""
    settings = get_settings()
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION} in {settings.APP_ENV} mode")

    # Initialize database tables
    try:
        await init_db()
        logger.info("Database schema initialized successfully")
    except Exception as e:
        logger.warning(f"Database initialization deferred or skipped: {e}")

    # Connect cache client
    cache = get_cache()
    await cache.connect()
    logger.info(f"Cache subsystem initialized (Redis online: {cache.is_redis_online})")

    yield

    logger.info("Shutting down Alpha Trading 305")


def create_app() -> FastAPI:
    """Create and configure FastAPI application instance."""
    settings = get_settings()

    app = FastAPI(
        title="Alpha Trading 305 (AIFOS-V1) API",
        description=(
            "Institutional AI-Powered Financial Research, Quantitative Decision, "
            "Deterministic Risk Management, Backtesting & Paper Trading Platform."
        ),
        version=settings.APP_VERSION,
        docs_url="/docs",
        redoc_url="/redoc",
        lifespan=lifespan,
    )

    # CORS configuration for frontend dashboard
    cors_origins = [o.strip() for o in settings.CORS_ORIGINS.split(",") if o.strip()]
    app.add_middleware(
        CORSMiddleware,
        allow_origins=cors_origins if cors_origins else ["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Mount API Routers under /api/v1
    api_v1 = "/api/v1"
    app.include_router(auth.router, prefix=api_v1)
    app.include_router(security.router, prefix=api_v1)
    app.include_router(brokers.router, prefix=api_v1)
    app.include_router(control_center.router, prefix=api_v1)
    app.include_router(credentials.router, prefix=api_v1)
    app.include_router(market.router, prefix=api_v1)
    app.include_router(research.router, prefix=api_v1)
    app.include_router(quant.router, prefix=api_v1)
    app.include_router(strategies.router, prefix=api_v1)
    app.include_router(paper.router, prefix=api_v1)
    app.include_router(risk.router, prefix=api_v1)
    app.include_router(learning.router, prefix=api_v1)
    app.include_router(integrations.router, prefix=api_v1)
    app.include_router(system.router, prefix=api_v1)
    app.include_router(ai_platform.router, prefix=api_v1)
    app.include_router(market_platform.router, prefix=api_v1)
    app.include_router(infrastructure_platform.router, prefix=api_v1)
    app.include_router(trading_platform.router, prefix=api_v1)
    app.include_router(dashboard_platform.router, prefix=api_v1)
    app.include_router(connectors_platform.router, prefix=api_v1)
    app.include_router(local_llm.router, prefix=api_v1)
    app.include_router(agents_management.router, prefix=api_v1)
    app.include_router(mt5_bridge.router, prefix=api_v1)



    # Direct health & root endpoints
    @app.get("/")
    async def root():
        return {
            "name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "status": "online",
            "docs": "/docs",
            "dashboard": f"http://localhost:{settings.DASHBOARD_PORT}",
        }

    @app.get("/health")
    async def health():
        return await system.health_check()

    @app.get("/ready")
    async def ready():
        return await system.readiness_check()

    return app


app = create_app()

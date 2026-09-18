"""
Main FastAPI application entry point.
"""

import utils.session
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.endpoints import router
from app.core.logging import setup_logging, get_logger
from app.core.config import config_manager
from app import __version__

# Setup logging
setup_logging(
    log_level=config_manager.settings.log_level,
    log_file="logs/app.log" if config_manager.settings.app_env == "production" else None
)

logger = get_logger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Resume to Job-Description Fit Scorer",
    description=(
        "AI-powered system for evaluating resume-job fit. "
        "Extracts criteria from job descriptions and scores resumes "
        "with detailed per-criterion analysis and calibrated scoring."
    ),
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(router, tags=["scoring"])


@app.on_event("startup")
async def startup_event():
    """Application startup event."""
    logger.info("=" * 60)
    logger.info(f"Resume Scorer API v{__version__} starting up")
    logger.info(f"Environment: {config_manager.settings.app_env}")
    logger.info(f"Model: {config_manager.settings.llm_model}")
    logger.info(f"LLM Provider: {config_manager.settings.llm_provider}")
    logger.info(f"Log level: {config_manager.settings.log_level}")
    logger.info("=" * 60)
    logger.info("")
    logger.info("📚 API Documentation: http://127.0.0.1:8000/docs")
    logger.info("")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event."""
    logger.info("Resume Scorer API shutting down")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler for unhandled errors."""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "An unexpected error occurred. Please try again.",
            "detail": str(exc) if config_manager.settings.app_env == "development" else None
        }
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=config_manager.settings.app_env == "development",
        log_level=config_manager.settings.log_level.lower()
    )

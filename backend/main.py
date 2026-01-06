"""
FastAPI application for SSSP.
"""

import sys
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from api import synoptics, ingestion
try:
    from api import screenshots
except ImportError:
    screenshots = None

load_dotenv()

app = FastAPI(
    title="SSSP API",
    description="Smart Synoptic Systems Platform API for Boeing 787",
    version="1.0.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure properly in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(synoptics.router)
app.include_router(ingestion.router)
if screenshots:
    app.include_router(screenshots.router)


@app.get("/")
def root():
    """Root endpoint."""
    endpoints = {
        "synoptics": "/synoptics/list",
        "ingestion": "/ingestion/status"
    }
    if screenshots:
        endpoints["screenshots"] = "/screenshots/capture"
    return {
        "status": "SSSP API v1.0.0",
        "health": "ok",
        "endpoints": endpoints
    }


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


@app.on_event("startup")
async def startup_event():
    """Initialize services on startup."""
    try:
        from libs.screenshot_service import get_screenshot_service
        await get_screenshot_service()
    except Exception as e:
        print(f"Warning: Failed to initialize screenshot service: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup services on shutdown."""
    try:
        from libs.screenshot_service import close_screenshot_service
        await close_screenshot_service()
    except Exception as e:
        print(f"Warning: Failed to close screenshot service: {e}")

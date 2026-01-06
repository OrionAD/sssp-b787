"""
Ingestion API endpoints.
"""

import os
import sys
from pathlib import Path
from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from libs.asset_ingestion import run_ingestion as run_asset_ingestion
from libs.content_ingestion import run_content_ingestion
from libs.models import (
    AssetIngestionRequest,
    ContentIngestionRequest,
    IngestionStats,
    IngestionStatusResponse
)

load_dotenv()

router = APIRouter(prefix="/ingestion", tags=["ingestion"])


@router.post("/assets/start", response_model=IngestionStats)
async def start_asset_ingestion(request: AssetIngestionRequest):
    """
    Start asset ingestion (SVGs and photos).
    
    Args:
        request: Ingestion request parameters
        
    Returns:
        Ingestion statistics
    """
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        raise HTTPException(
            status_code=500,
            detail="DATABASE_URL environment variable not set"
        )
    
    try:
        stats = await run_asset_ingestion(
            database_url=database_url,
            ata_chapter_filter=request.ata_chapter_filter,
            limit_svgs=request.limit_svgs,
            limit_photos=request.limit_photos
        )
        
        return IngestionStats(**stats)
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ingestion failed: {str(e)}"
        )


@router.post("/content/start", response_model=IngestionStats)
async def start_content_ingestion(request: ContentIngestionRequest):
    """
    Start content block ingestion.
    
    Args:
        request: Ingestion request parameters
        
    Returns:
        Ingestion statistics
    """
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        raise HTTPException(
            status_code=500,
            detail="DATABASE_URL environment variable not set"
        )
    
    try:
        stats = await run_content_ingestion(
            database_url=database_url,
            ata_chapter_filter=request.ata_chapter_filter,
            limit=request.limit
        )
        
        # Get additional counts
        import asyncpg
        conn = await asyncpg.connect(database_url)
        try:
            synoptics_count = await conn.fetchval("SELECT COUNT(*) FROM synoptics")
            photos_count = await conn.fetchval("SELECT COUNT(*) FROM photos")
            components_count = await conn.fetchval("SELECT COUNT(*) FROM components")
            systems_count = await conn.fetchval("SELECT COUNT(*) FROM systems")
        finally:
            await conn.close()
        
        return IngestionStats(
            synoptics=synoptics_count,
            photos=photos_count,
            content_blocks=stats['content_blocks'],
            components=components_count,
            systems=systems_count
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Content ingestion failed: {str(e)}"
        )


@router.get("/status", response_model=IngestionStatusResponse)
async def get_ingestion_status():
    """
    Get current ingestion status (counts of ingested data).
    
    Returns:
        Current ingestion statistics
    """
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        raise HTTPException(
            status_code=500,
            detail="DATABASE_URL environment variable not set"
        )
    
    try:
        import asyncpg
        conn = await asyncpg.connect(database_url)
        
        try:
            synoptics_count = await conn.fetchval("SELECT COUNT(*) FROM synoptics")
            photos_count = await conn.fetchval("SELECT COUNT(*) FROM photos")
            content_blocks_count = await conn.fetchval("SELECT COUNT(*) FROM content_blocks")
            components_count = await conn.fetchval("SELECT COUNT(*) FROM components")
            systems_count = await conn.fetchval("SELECT COUNT(*) FROM systems")
        finally:
            await conn.close()
        
        return IngestionStatusResponse(
            counts=IngestionStats(
                synoptics=synoptics_count,
                photos=photos_count,
                content_blocks=content_blocks_count,
                components=components_count,
                systems=systems_count
            )
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get ingestion status: {str(e)}"
        )

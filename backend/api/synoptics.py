"""
Synoptic API endpoints.
"""

import os
import sys
from pathlib import Path
from typing import Optional
import asyncpg
from fastapi import APIRouter, HTTPException, Query
from dotenv import load_dotenv

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from libs.models import SynopticListResponse, SynopticWithSystem, SynopticWithSVG, System

load_dotenv()

router = APIRouter(prefix="/synoptics", tags=["synoptics"])


@router.get("/list", response_model=SynopticListResponse)
async def list_synoptics(
    ata_chapter: Optional[str] = Query(None, description="Filter by ATA chapter"),
    limit: int = Query(50, ge=1, le=100, description="Number of results per page"),
    offset: int = Query(0, ge=0, description="Number of results to skip")
):
    """
    List synoptics with pagination and filtering.
    
    Args:
        ata_chapter: Filter by ATA chapter (e.g., '21')
        limit: Number of results per page
        offset: Number of results to skip
        
    Returns:
        List of synoptics with pagination info
    """
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        raise HTTPException(
            status_code=500,
            detail="DATABASE_URL environment variable not set"
        )
    
    conn = await asyncpg.connect(database_url)
    
    try:
        # Build query
        where_clause = ""
        params = [limit, offset]
        param_index = 3
        
        if ata_chapter:
            where_clause = "WHERE sys.ata_chapter_id = $3"
            params.append(ata_chapter)
            param_index = 4
        
        query = f"""
            SELECT
                s.id, s.synoptic_id, s.title, s.sheet_number, s.dm_code,
                s.svg_storage_key, s.version,
                sys.id as system_id, sys.name as system_name,
                sys.ata_chapter_id, sys.system_id as system_system_id
            FROM synoptics s
            JOIN systems sys ON s.system_id = sys.id
            {where_clause}
            ORDER BY sys.ata_chapter_id, s.synoptic_id
            LIMIT $1 OFFSET $2
        """
        
        rows = await conn.fetch(query, *params)
        
        # Get total count
        count_query = f"""
            SELECT COUNT(*) FROM synoptics s
            JOIN systems sys ON s.system_id = sys.id
            {where_clause}
        """
        count_params = params[2:] if ata_chapter else []
        total = await conn.fetchval(count_query, *count_params)
        
        # Build response
        synoptics = []
        for row in rows:
            system = System(
                id=row['system_id'],
                aircraft_id='B787',  # Default, could be fetched
                ata_chapter_id=row['ata_chapter_id'],
                system_id=row['system_system_id'],
                name=row['system_name'],
                description=None,
                metadata={}
            )
            
            synoptic = SynopticWithSystem(
                id=row['id'],
                system_id=row['system_id'],
                dm_code=row['dm_code'],
                synoptic_id=row['synoptic_id'],
                title=row['title'],
                description=None,
                svg_storage_key=row['svg_storage_key'],
                svg_size_bytes=None,
                sheet_number=row['sheet_number'],
                version=row['version'],
                version_history=[],
                metadata={},
                system=system
            )
            synoptics.append(synoptic)
        
        return SynopticListResponse(synoptics=synoptics, total=total)
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list synoptics: {str(e)}"
        )
    
    finally:
        await conn.close()


@router.get("/{synoptic_id}", response_model=SynopticWithSVG)
async def get_synoptic(synoptic_id: str):
    """
    Get synoptic with SVG content.
    
    Args:
        synoptic_id: Synoptic ID (UUID) or synoptic_id string
        
    Returns:
        Synoptic data with SVG content
    """
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        raise HTTPException(
            status_code=500,
            detail="DATABASE_URL environment variable not set"
        )
    
    conn = await asyncpg.connect(database_url)
    
    try:
        # Try to fetch by UUID first, then by synoptic_id
        query = """
            SELECT
                s.id, s.synoptic_id, s.title, s.description,
                s.svg_storage_key, s.sheet_number, s.dm_code, s.version,
                s.svg_size_bytes, s.version_history,
                sys.id as system_id, sys.name as system_name,
                sys.ata_chapter_id, sys.system_id as system_system_id
            FROM synoptics s
            JOIN systems sys ON s.system_id = sys.id
            WHERE s.id::text = $1 OR s.synoptic_id = $1
            LIMIT 1
        """
        
        row = await conn.fetchrow(query, synoptic_id)
        
        if not row:
            raise HTTPException(
                status_code=404,
                detail=f"Synoptic {synoptic_id} not found"
            )
        
        # Fetch SVG from storage
        svg_content = ""
        storage_key = row['svg_storage_key']
        
        try:
            import databutton as db
            if db:
                svg_content = db.storage.text.get(storage_key)
            else:
                # Fallback: try to read from local file system
                # This is for development/testing
                assets_dir = os.path.join(
                    os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                    'assets', 'synoptic', 'cleaned'
                )
                # Try to find SVG file
                import glob
                svg_files = glob.glob(f"{assets_dir}/*{row['dm_code']}*.svg")
                if svg_files:
                    with open(svg_files[0], 'r', encoding='utf-8') as f:
                        svg_content = f.read()
        except Exception as e:
            print(f"Warning: Could not fetch SVG from storage: {e}")
            svg_content = f"<!-- SVG not available: {storage_key} -->"
        
        # Build system object
        system = System(
            id=row['system_id'],
            aircraft_id='B787',
            ata_chapter_id=row['ata_chapter_id'],
            system_id=row['system_system_id'],
            name=row['system_name'],
            description=None,
            metadata={}
        )
        
        # Build synoptic response
        synoptic = SynopticWithSVG(
            id=row['id'],
            system_id=row['system_id'],
            dm_code=row['dm_code'],
            synoptic_id=row['synoptic_id'],
            title=row['title'],
            description=row['description'],
            svg_storage_key=storage_key,
            svg_size_bytes=row['svg_size_bytes'],
            sheet_number=row['sheet_number'],
            version=row['version'],
            version_history=row['version_history'] or [],
            metadata={},
            system=system,
            svg_content=svg_content
        )
        
        return synoptic
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get synoptic: {str(e)}"
        )
    
    finally:
        await conn.close()

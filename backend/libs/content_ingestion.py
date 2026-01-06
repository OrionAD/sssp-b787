"""
Content block ingestion module.
"""

import os
import json
from pathlib import Path
from typing import Optional, Dict
import asyncpg


async def get_or_create_system_for_content(
    conn: asyncpg.Connection,
    aircraft_id: str,
    ata_chapter: str,
    sub_ata: Optional[str] = None
) -> Optional[str]:
    """
    Get or create a system record for content block.
    
    Args:
        conn: Database connection
        aircraft_id: Aircraft ID
        ata_chapter: ATA chapter ID
        sub_ata: Sub-ATA ID (optional)
        
    Returns:
        System UUID or None
    """
    # Create system_id from ATA and sub-ATA
    if sub_ata:
        system_id_str = f"{ata_chapter}-{sub_ata}"
    else:
        system_id_str = ata_chapter
    
    # Check if system exists
    existing = await conn.fetchrow("""
        SELECT id FROM systems
        WHERE aircraft_id = $1 AND system_id = $2
    """, aircraft_id, system_id_str)
    
    if existing:
        return str(existing['id'])
    
    # Get ATA chapter title
    ata_info = await conn.fetchrow("""
        SELECT title FROM ata_chapters WHERE id = $1
    """, ata_chapter)
    
    if not ata_info:
        return None
    
    system_name = f"{ata_info['title']}"
    if sub_ata:
        system_name += f" - {sub_ata}"
    
    # Create system
    system_uuid = await conn.fetchval("""
        INSERT INTO systems (aircraft_id, ata_chapter_id, system_id, name)
        VALUES ($1, $2, $3, $4)
        ON CONFLICT (aircraft_id, system_id) DO UPDATE SET
            name = EXCLUDED.name
        RETURNING id
    """, aircraft_id, ata_chapter, system_id_str, system_name)
    
    return str(system_uuid)


async def ingest_content_blocks(
    conn: asyncpg.Connection,
    content_dir: Path,
    aircraft_id: str = 'B787',
    ata_chapter_filter: Optional[str] = None,
    limit: Optional[int] = None
) -> Dict[str, int]:
    """
    Ingest content block JSON files.
    
    Args:
        conn: Database connection
        content_dir: Path to content-blocks directory
        aircraft_id: Aircraft ID (default: B787)
        ata_chapter_filter: Filter by ATA chapter
        limit: Limit number of content blocks to ingest
        
    Returns:
        Statistics dictionary
    """
    stats = {'content_blocks': 0}
    
    if not content_dir.exists():
        print(f"Content directory not found: {content_dir}")
        return stats
    
    # Find all JSON files
    json_files = list(content_dir.glob('*.json'))
    
    # Filter by ATA chapter if specified
    if ata_chapter_filter:
        json_files = [
            f for f in json_files
            if f.name.startswith(f'dme-81205-b1102-b787-a-{ata_chapter_filter}-')
        ]
    
    # Apply limit
    if limit:
        json_files = json_files[:limit]
    
    print(f"Processing {len(json_files)} content block files...")
    
    for json_file in json_files:
        try:
            # Read content block
            with open(json_file, 'r', encoding='utf-8') as f:
                content_data = json.load(f)
            
            content_block_id = content_data.get('id', '')
            ata_chapter = content_data.get('ata', '')
            sub_ata = content_data.get('subAta', '')
            mode = content_data.get('mode', '')
            content_type = content_data.get('type', '')
            raw_text = content_data.get('content', {}).get('rawText', '')
            source_dme = content_data.get('source', {}).get('dme', '')
            task_code = content_data.get('source', {}).get('taskCode', '')
            status = content_data.get('status', 'draft')
            engineering_review = content_data.get('review', {}).get('engineering', False)
            ui_review = content_data.get('review', {}).get('ui', False)
            
            # Skip if ATA filter doesn't match
            if ata_chapter_filter and ata_chapter != ata_chapter_filter:
                continue
            
            # Validate mode
            valid_modes = ['understand', 'operate', 'maintain', 'explore']
            if mode not in valid_modes:
                print(f"Warning: Invalid mode '{mode}' in {content_block_id}, skipping")
                continue
            
            # Get or create system
            system_uuid = await get_or_create_system_for_content(
                conn, aircraft_id, ata_chapter, sub_ata
            )
            
            if not system_uuid:
                print(f"Warning: Could not get/create system for {ata_chapter}-{sub_ata}")
                continue
            
            # Insert content block
            await conn.execute("""
                INSERT INTO content_blocks (
                    content_block_id, system_id, mode, content_type,
                    raw_text, source_dme, task_code, status,
                    engineering_review, ui_review, metadata
                )
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11)
                ON CONFLICT (content_block_id) DO UPDATE SET
                    system_id = EXCLUDED.system_id,
                    mode = EXCLUDED.mode,
                    content_type = EXCLUDED.content_type,
                    raw_text = EXCLUDED.raw_text,
                    source_dme = EXCLUDED.source_dme,
                    task_code = EXCLUDED.task_code,
                    status = EXCLUDED.status,
                    engineering_review = EXCLUDED.engineering_review,
                    ui_review = EXCLUDED.ui_review,
                    updated_at = NOW()
            """, content_block_id, system_uuid, mode, content_type,
                raw_text, source_dme, task_code, status,
                engineering_review, ui_review, json.dumps({}))
            
            stats['content_blocks'] += 1
            
        except json.JSONDecodeError as e:
            print(f"Error: Invalid JSON in {json_file}: {e}")
            continue
        except Exception as e:
            print(f"Error processing {json_file}: {e}")
            continue
    
    return stats


async def run_content_ingestion(
    database_url: str,
    content_dir: Optional[str] = None,
    ata_chapter_filter: Optional[str] = None,
    limit: Optional[int] = None
) -> Dict[str, int]:
    """
    Run content block ingestion.
    
    Args:
        database_url: PostgreSQL connection string
        content_dir: Path to content-blocks directory
        ata_chapter_filter: Filter by ATA chapter
        limit: Limit number of content blocks
        
    Returns:
        Statistics dictionary
    """
    if content_dir is None:
        content_dir = Path(__file__).parent.parent.parent / 'text content' / 'content-blocks'
    else:
        content_dir = Path(content_dir)
    
    conn = await asyncpg.connect(database_url)
    
    try:
        stats = await ingest_content_blocks(
            conn, content_dir, ata_chapter_filter=ata_chapter_filter, limit=limit
        )
        
        return stats
    
    finally:
        await conn.close()

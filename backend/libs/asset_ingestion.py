"""
Asset ingestion module for SVGs and photos.
"""

import os
import re
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Optional, Dict, List, Tuple
import asyncpg
from datetime import datetime

try:
    import databutton as db
except ImportError:
    db = None


def parse_svg_filename(filename: str) -> Optional[Dict[str, str]]:
    """
    Parse SVG filename to extract metadata.
    
    Format: icn-b787-a-004056-a-81205-{sequence}-a-{ata}-1.svg
    Example: icn-b787-a-004056-a-81205-00190-a-07-1.svg
    
    Args:
        filename: SVG filename
        
    Returns:
        Dictionary with parsed metadata or None if parsing fails
    """
    # Remove extension
    base = filename.replace('.svg', '').replace('.SVG', '')
    
    # Pattern: icn-b787-a-004056-a-81205-{seq}-a-{ata}-1
    pattern = r'icn-b787-a-(\d+)-a-(\d+)-(\d+)-a-(\d+)-1'
    match = re.match(pattern, base.lower())
    
    if not match:
        return None
    
    doc_code, dmc_code, sequence, ata_chapter = match.groups()
    
    return {
        'doc_code': doc_code,
        'dmc_code': f'A-{dmc_code}',
        'sequence': sequence,
        'ata_chapter': ata_chapter,
        'synoptic_id': sequence
    }


def extract_svg_metadata(svg_path: Path) -> Dict:
    """
    Extract metadata from SVG file.
    
    Args:
        svg_path: Path to SVG file
        
    Returns:
        Dictionary with SVG metadata
    """
    metadata = {
        'title': '',
        'description': '',
        'components': [],
        'sheet_number': None
    }
    
    try:
        tree = ET.parse(svg_path)
        root = tree.getroot()
        
        # Extract title from metadata/catalog
        catalog = root.find('.//{http://www.boeing.com/2012/svgCatalog}catalog')
        if catalog is not None:
            # Try to get title from first synptRef
            first_ref = catalog.find('.//{http://www.boeing.com/2012/svgCatalog}synptRef')
            if first_ref is not None:
                metadata['title'] = first_ref.get('title', '')
            
            # Extract components (LRU and REF elements)
            for ref in catalog.findall('.//{http://www.boeing.com/2012/svgCatalog}synptRef'):
                ref_id = ref.get('refId', '')
                ref_type = ref.get('apsType', '')
                ref_title = ref.get('title', '')
                
                if ref_id:
                    metadata['components'].append({
                        'id': ref_id,
                        'type': ref_type,
                        'name': ref_title
                    })
        
        # Extract sheet number from viewBox or other attributes
        viewbox = root.get('viewBox', '')
        if viewbox:
            metadata['sheet_number'] = '1'  # Default, can be extracted from filename
        
    except Exception as e:
        print(f"Warning: Could not parse SVG metadata from {svg_path}: {e}")
    
    return metadata


async def ingest_svgs(
    conn: asyncpg.Connection,
    assets_dir: Path,
    aircraft_id: str = 'B787',
    ata_chapter_filter: Optional[str] = None,
    limit: Optional[int] = None
) -> Dict[str, int]:
    """
    Ingest SVG synoptic files.
    
    Args:
        conn: Database connection
        assets_dir: Path to assets directory
        aircraft_id: Aircraft ID (default: B787)
        ata_chapter_filter: Filter by ATA chapter (e.g., '21')
        limit: Limit number of SVGs to ingest
        
    Returns:
        Statistics dictionary
    """
    svg_dir = assets_dir / 'synoptic' / 'cleaned'
    stats = {
        'synoptics': 0,
        'components': 0,
        'systems_created': 0
    }
    
    if not svg_dir.exists():
        print(f"SVG directory not found: {svg_dir}")
        return stats
    
    svg_files = list(svg_dir.glob('*.svg')) + list(svg_dir.glob('*.SVG'))
    
    # Filter by ATA chapter if specified
    if ata_chapter_filter:
        svg_files = [
            f for f in svg_files
            if parse_svg_filename(f.name) and
            parse_svg_filename(f.name)['ata_chapter'] == ata_chapter_filter
        ]
    
    # Apply limit
    if limit:
        svg_files = svg_files[:limit]
    
    print(f"Processing {len(svg_files)} SVG files...")
    
    for svg_file in svg_files:
        try:
            # Parse filename
            parsed = parse_svg_filename(svg_file.name)
            if not parsed:
                print(f"Warning: Could not parse filename: {svg_file.name}")
                continue
            
            ata_chapter = parsed['ata_chapter']
            dm_code = parsed['dmc_code']
            synoptic_id = parsed['synoptic_id']
            
            # Get or create system
            system_id = await get_or_create_system(
                conn, aircraft_id, ata_chapter, parsed['sequence']
            )
            
            if system_id is None:
                print(f"Warning: Could not get/create system for {ata_chapter}-{parsed['sequence']}")
                continue
            
            # Extract SVG metadata
            svg_metadata = extract_svg_metadata(svg_file)
            title = svg_metadata['title'] or f"Synoptic {synoptic_id}"
            
            # Read SVG content
            with open(svg_file, 'r', encoding='utf-8') as f:
                svg_content = f.read()
            
            # Upload to storage
            storage_key = f"synoptics/{dm_code}-{synoptic_id}.svg"
            if db:
                try:
                    db.storage.text.put(storage_key, svg_content)
                except Exception as e:
                    print(f"Warning: Could not upload to storage: {e}")
            
            # Insert synoptic
            synoptic_uuid = await conn.fetchval("""
                INSERT INTO synoptics (
                    system_id, dm_code, synoptic_id, title, description,
                    svg_storage_key, svg_size_bytes, sheet_number, version
                )
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
                ON CONFLICT (dm_code) DO UPDATE SET
                    title = EXCLUDED.title,
                    description = EXCLUDED.description,
                    svg_storage_key = EXCLUDED.svg_storage_key,
                    svg_size_bytes = EXCLUDED.svg_size_bytes,
                    updated_at = NOW()
                RETURNING id
            """, system_id, dm_code, synoptic_id, title,
                svg_metadata.get('description'), storage_key,
                len(svg_content.encode('utf-8')), svg_metadata.get('sheet_number'), '1')
            
            stats['synoptics'] += 1
            
            # Insert components
            for component in svg_metadata['components']:
                await conn.execute("""
                    INSERT INTO components (
                        id, synoptic_id, type, name, description
                    )
                    VALUES ($1, $2, $3, $4, $5)
                    ON CONFLICT (id) DO UPDATE SET
                        synoptic_id = EXCLUDED.synoptic_id,
                        type = EXCLUDED.type,
                        name = EXCLUDED.name,
                        updated_at = NOW()
                """, component['id'], synoptic_uuid, component['type'],
                    component['name'], component.get('description'))
                stats['components'] += 1
            
        except Exception as e:
            print(f"Error processing {svg_file.name}: {e}")
            continue
    
    return stats


async def get_or_create_system(
    conn: asyncpg.Connection,
    aircraft_id: str,
    ata_chapter: str,
    sequence: str
) -> Optional[str]:
    """
    Get or create a system record.
    
    Args:
        conn: Database connection
        aircraft_id: Aircraft ID
        ata_chapter: ATA chapter ID
        sequence: Sequence number (used to create system_id like '21-61')
        
    Returns:
        System UUID or None
    """
    # Try to derive system_id from sequence or use generic
    # For now, use ATA chapter as system_id (can be improved)
    system_id_str = f"{ata_chapter}-{sequence[:2]}" if len(sequence) >= 2 else ata_chapter
    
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
    if len(sequence) >= 2:
        system_name += f" - System {system_id_str}"
    
    # Create system
    system_uuid = await conn.fetchval("""
        INSERT INTO systems (aircraft_id, ata_chapter_id, system_id, name)
        VALUES ($1, $2, $3, $4)
        ON CONFLICT (aircraft_id, system_id) DO UPDATE SET
            name = EXCLUDED.name
        RETURNING id
    """, aircraft_id, ata_chapter, system_id_str, system_name)
    
    return str(system_uuid)


async def ingest_photos(
    conn: asyncpg.Connection,
    assets_dir: Path,
    aircraft_id: str = 'B787',
    ata_chapter_filter: Optional[str] = None,
    limit: Optional[int] = None
) -> Dict[str, int]:
    """
    Ingest photo files and metadata.
    
    Args:
        conn: Database connection
        assets_dir: Path to assets directory
        aircraft_id: Aircraft ID (default: B787)
        ata_chapter_filter: Filter by ATA chapter
        limit: Limit number of photos to ingest
        
    Returns:
        Statistics dictionary
    """
    photos_dir = assets_dir / 'photos'
    stats = {'photos': 0}
    
    if not photos_dir.exists():
        print(f"Photos directory not found: {photos_dir}")
        return stats
    
    # Find all photo JSON files
    photo_json_files = list(photos_dir.rglob('*.json'))
    
    # Filter by ATA chapter if specified
    if ata_chapter_filter:
        photo_json_files = [
            f for f in photo_json_files
            if f.parent.name.startswith(f'ata-{ata_chapter_filter}') or
            f.parent.parent.name.startswith(f'ata-{ata_chapter_filter}')
        ]
    
    # Apply limit
    if limit:
        photo_json_files = photo_json_files[:limit]
    
    print(f"Processing {len(photo_json_files)} photo files...")
    
    for json_file in photo_json_files:
        try:
            # Read photo metadata
            with open(json_file, 'r', encoding='utf-8') as f:
                photo_data = json.load(f)
            
            ata_chapter = photo_data.get('ata', '')
            sub_ata = photo_data.get('subAta', '')
            
            # Skip if ATA filter doesn't match
            if ata_chapter_filter and ata_chapter != ata_chapter_filter:
                continue
            
            # Get system
            system_id_str = f"{ata_chapter}-{sub_ata}" if sub_ata else ata_chapter
            system = await conn.fetchrow("""
                SELECT id FROM systems
                WHERE aircraft_id = $1 AND system_id = $2
                LIMIT 1
            """, aircraft_id, system_id_str)
            
            if not system:
                # Create system if it doesn't exist
                system_uuid = await get_or_create_system(
                    conn, aircraft_id, ata_chapter, sub_ata or '00'
                )
            else:
                system_uuid = str(system['id'])
            
            if not system_uuid:
                continue
            
            # Find corresponding webp file
            photo_id = photo_data.get('id', '')
            webp_file = json_file.parent / f"{photo_id}.webp"
            
            if not webp_file.exists():
                print(f"Warning: WebP file not found for {photo_id}")
                continue
            
            # Upload to storage
            storage_key = f"photos/{ata_chapter}/{photo_id}.webp"
            if db:
                try:
                    with open(webp_file, 'rb') as f:
                        photo_data_bytes = f.read()
                    db.storage.binary.put(storage_key, photo_data_bytes)
                except Exception as e:
                    print(f"Warning: Could not upload photo to storage: {e}")
            
            # Insert photo record
            await conn.execute("""
                INSERT INTO photos (
                    system_id, storage_key, filename, ata_chapter, sub_ata,
                    description, file_size_bytes, mime_type
                )
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                ON CONFLICT DO NOTHING
            """, system_uuid, storage_key, webp_file.name, ata_chapter,
                sub_ata, photo_data.get('component', {}).get('name', ''),
                webp_file.stat().st_size, 'image/webp')
            
            stats['photos'] += 1
            
        except Exception as e:
            print(f"Error processing photo {json_file}: {e}")
            continue
    
    return stats


async def run_ingestion(
    database_url: str,
    assets_dir: Optional[str] = None,
    ata_chapter_filter: Optional[str] = None,
    limit_svgs: Optional[int] = None,
    limit_photos: Optional[int] = None
) -> Dict[str, int]:
    """
    Run complete asset ingestion.
    
    Args:
        database_url: PostgreSQL connection string
        assets_dir: Path to assets directory (default: ../assets)
        ata_chapter_filter: Filter by ATA chapter
        limit_svgs: Limit number of SVGs
        limit_photos: Limit number of photos
        
    Returns:
        Combined statistics
    """
    if assets_dir is None:
        assets_dir = Path(__file__).parent.parent.parent / 'assets'
    else:
        assets_dir = Path(assets_dir)
    
    conn = await asyncpg.connect(database_url)
    
    try:
        # Ingest SVGs
        svg_stats = await ingest_svgs(
            conn, assets_dir, ata_chapter_filter=ata_chapter_filter, limit=limit_svgs
        )
        
        # Ingest photos
        photo_stats = await ingest_photos(
            conn, assets_dir, ata_chapter_filter=ata_chapter_filter, limit=limit_photos
        )
        
        # Get system count
        system_count = await conn.fetchval("""
            SELECT COUNT(DISTINCT id) FROM systems
        """)
        
        return {
            'synoptics': svg_stats['synoptics'],
            'photos': photo_stats['photos'],
            'components': svg_stats['components'],
            'systems': system_count
        }
    
    finally:
        await conn.close()

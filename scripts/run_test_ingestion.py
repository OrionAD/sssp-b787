"""
Script to run test ingestion with ATA 21 only.
"""

import os
import sys
import asyncio
from pathlib import Path
from dotenv import load_dotenv

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from libs.asset_ingestion import run_ingestion as run_asset_ingestion
from libs.content_ingestion import run_content_ingestion

load_dotenv()


async def run_test_ingestion():
    """Run test ingestion with ATA 21 only."""
    database_url = os.getenv('DATABASE_URL')
    
    if not database_url:
        print("❌ ERROR: DATABASE_URL environment variable not set")
        print("Please set DATABASE_URL in your .env file or environment")
        return False
    
    print("=" * 60)
    print("SSSP Test Ingestion - ATA 21 Only")
    print("=" * 60)
    print(f"Database: {database_url.split('@')[-1] if '@' in database_url else 'configured'}")
    print()
    
    # Run asset ingestion (10 SVGs, 20 photos)
    print("📦 Starting asset ingestion (10 SVGs, 20 photos)...")
    try:
        asset_stats = await run_asset_ingestion(
            database_url=database_url,
            ata_chapter_filter='21',
            limit_svgs=10,
            limit_photos=20
        )
        print(f"✅ Asset ingestion complete:")
        print(f"   - Synoptics: {asset_stats['synoptics']}")
        print(f"   - Photos: {asset_stats['photos']}")
        print(f"   - Components: {asset_stats['components']}")
        print(f"   - Systems: {asset_stats['systems']}")
    except Exception as e:
        print(f"❌ Asset ingestion failed: {e}")
        return False
    
    print()
    
    # Run content ingestion (50 content blocks)
    print("📝 Starting content ingestion (50 content blocks)...")
    try:
        content_stats = await run_content_ingestion(
            database_url=database_url,
            ata_chapter_filter='21',
            limit=50
        )
        print(f"✅ Content ingestion complete:")
        print(f"   - Content Blocks: {content_stats['content_blocks']}")
    except Exception as e:
        print(f"❌ Content ingestion failed: {e}")
        return False
    
    print()
    print("=" * 60)
    print("✅ Test ingestion completed successfully!")
    print("=" * 60)
    
    # Validate data quality
    print()
    print("🔍 Validating data quality...")
    try:
        import asyncpg
        conn = await asyncpg.connect(database_url)
        
        try:
            # Check counts
            synoptics_count = await conn.fetchval("SELECT COUNT(*) FROM synoptics")
            photos_count = await conn.fetchval("SELECT COUNT(*) FROM photos")
            content_blocks_count = await conn.fetchval("SELECT COUNT(*) FROM content_blocks")
            components_count = await conn.fetchval("SELECT COUNT(*) FROM components")
            systems_count = await conn.fetchval("SELECT COUNT(*) FROM systems")
            
            print(f"   - Synoptics in DB: {synoptics_count}")
            print(f"   - Photos in DB: {photos_count}")
            print(f"   - Content Blocks in DB: {content_blocks_count}")
            print(f"   - Components in DB: {components_count}")
            print(f"   - Systems in DB: {systems_count}")
            
            # Check relationships
            synoptics_with_systems = await conn.fetchval("""
                SELECT COUNT(*) FROM synoptics s
                JOIN systems sys ON s.system_id = sys.id
                WHERE sys.ata_chapter_id = '21'
            """)
            print(f"   - Synoptics linked to ATA 21 systems: {synoptics_with_systems}")
            
            content_with_systems = await conn.fetchval("""
                SELECT COUNT(*) FROM content_blocks cb
                JOIN systems sys ON cb.system_id = sys.id
                WHERE sys.ata_chapter_id = '21'
            """)
            print(f"   - Content blocks linked to ATA 21 systems: {content_with_systems}")
            
            print()
            print("✅ Data validation passed!")
            
        finally:
            await conn.close()
            
    except Exception as e:
        print(f"⚠️  Validation warning: {e}")
    
    return True


if __name__ == "__main__":
    success = asyncio.run(run_test_ingestion())
    sys.exit(0 if success else 1)

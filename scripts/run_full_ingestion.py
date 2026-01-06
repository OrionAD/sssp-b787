"""
Script to run full ingestion of all content.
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


async def run_full_ingestion():
    """Run full ingestion of all content."""
    database_url = os.getenv('DATABASE_URL')
    
    if not database_url:
        print("❌ ERROR: DATABASE_URL environment variable not set")
        print("Please set DATABASE_URL in your .env file or environment")
        return False
    
    print("=" * 60)
    print("SSSP Full Ingestion - All Content")
    print("=" * 60)
    print(f"Database: {database_url.split('@')[-1] if '@' in database_url else 'configured'}")
    print()
    print("⚠️  WARNING: This will ingest all 322 SVGs and 3,626 content blocks")
    print("   This may take a significant amount of time.")
    print()
    
    response = input("Continue? (yes/no): ")
    if response.lower() not in ['yes', 'y']:
        print("Ingestion cancelled.")
        return False
    
    print()
    
    # Run asset ingestion (all SVGs and photos)
    print("📦 Starting full asset ingestion...")
    print("   This may take 10-30 minutes depending on file sizes...")
    try:
        asset_stats = await run_asset_ingestion(
            database_url=database_url,
            ata_chapter_filter=None,  # No filter - all content
            limit_svgs=None,  # No limit
            limit_photos=None  # No limit
        )
        print(f"✅ Asset ingestion complete:")
        print(f"   - Synoptics: {asset_stats['synoptics']}")
        print(f"   - Photos: {asset_stats['photos']}")
        print(f"   - Components: {asset_stats['components']}")
        print(f"   - Systems: {asset_stats['systems']}")
    except Exception as e:
        print(f"❌ Asset ingestion failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print()
    
    # Run content ingestion (all content blocks)
    print("📝 Starting full content ingestion...")
    print("   This may take 5-15 minutes...")
    try:
        content_stats = await run_content_ingestion(
            database_url=database_url,
            ata_chapter_filter=None,  # No filter - all content
            limit=None  # No limit
        )
        print(f"✅ Content ingestion complete:")
        print(f"   - Content Blocks: {content_stats['content_blocks']}")
    except Exception as e:
        print(f"❌ Content ingestion failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    print()
    print("=" * 60)
    print("✅ Full ingestion completed successfully!")
    print("=" * 60)
    
    # Final validation
    print()
    print("🔍 Final validation...")
    try:
        import asyncpg
        conn = await asyncpg.connect(database_url)
        
        try:
            synoptics_count = await conn.fetchval("SELECT COUNT(*) FROM synoptics")
            photos_count = await conn.fetchval("SELECT COUNT(*) FROM photos")
            content_blocks_count = await conn.fetchval("SELECT COUNT(*) FROM content_blocks")
            components_count = await conn.fetchval("SELECT COUNT(*) FROM components")
            systems_count = await conn.fetchval("SELECT COUNT(*) FROM systems")
            
            print(f"   - Total Synoptics: {synoptics_count} (expected: ~322)")
            print(f"   - Total Photos: {photos_count} (expected: ~2,850)")
            print(f"   - Total Content Blocks: {content_blocks_count} (expected: ~3,626)")
            print(f"   - Total Components: {components_count}")
            print(f"   - Total Systems: {systems_count}")
            
            print()
            print("✅ Ingestion validation complete!")
            
        finally:
            await conn.close()
            
    except Exception as e:
        print(f"⚠️  Validation warning: {e}")
    
    return True


if __name__ == "__main__":
    success = asyncio.run(run_full_ingestion())
    sys.exit(0 if success else 1)

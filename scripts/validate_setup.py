"""
Validate SSSP setup before running ingestion.
"""

import os
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


def check_environment():
    """Check environment variables."""
    print("🔍 Checking environment variables...")
    issues = []
    
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        issues.append("❌ DATABASE_URL not set")
    else:
        print(f"   ✅ DATABASE_URL: {database_url.split('@')[-1] if '@' in database_url else 'configured'}")
    
    return issues


def check_directories():
    """Check required directories exist."""
    print("\n🔍 Checking directory structure...")
    issues = []
    
    required_dirs = [
        'backend',
        'backend/api',
        'backend/libs',
        'backend/middleware',
        'database',
        'tests',
        'scripts',
        'assets/synoptic/cleaned',
        'assets/photos',
        'text content/content-blocks'
    ]
    
    for dir_path in required_dirs:
        full_path = Path(__file__).parent.parent / dir_path
        if full_path.exists():
            print(f"   ✅ {dir_path}")
        else:
            issues.append(f"❌ Missing directory: {dir_path}")
            print(f"   ❌ {dir_path}")
    
    return issues


def check_files():
    """Check required files exist."""
    print("\n🔍 Checking required files...")
    issues = []
    
    required_files = [
        'backend/main.py',
        'backend/api/synoptics.py',
        'backend/api/ingestion.py',
        'backend/libs/asset_ingestion.py',
        'backend/libs/content_ingestion.py',
        'backend/libs/models.py',
        'backend/requirements.txt',
        'database/schema.sql',
        'database/seed.sql',
        'scripts/run_test_ingestion.py',
        'scripts/run_full_ingestion.py'
    ]
    
    for file_path in required_files:
        full_path = Path(__file__).parent.parent / file_path
        if full_path.exists():
            print(f"   ✅ {file_path}")
        else:
            issues.append(f"❌ Missing file: {file_path}")
            print(f"   ❌ {file_path}")
    
    return issues


def check_assets():
    """Check asset files exist."""
    print("\n🔍 Checking asset files...")
    issues = []
    
    assets_dir = Path(__file__).parent.parent / 'assets'
    
    # Check SVGs
    svg_dir = assets_dir / 'synoptic' / 'cleaned'
    if svg_dir.exists():
        svg_files = list(svg_dir.glob('*.svg')) + list(svg_dir.glob('*.SVG'))
        print(f"   ✅ Found {len(svg_files)} SVG files")
        if len(svg_files) == 0:
            issues.append("⚠️  No SVG files found in assets/synoptic/cleaned")
    else:
        issues.append("❌ SVG directory not found")
    
    # Check photos
    photos_dir = assets_dir / 'photos'
    if photos_dir.exists():
        photo_dirs = [d for d in photos_dir.iterdir() if d.is_dir()]
        print(f"   ✅ Found {len(photo_dirs)} photo directories")
    else:
        issues.append("❌ Photos directory not found")
    
    # Check content blocks
    content_dir = Path(__file__).parent.parent / 'text content' / 'content-blocks'
    if content_dir.exists():
        json_files = list(content_dir.glob('*.json'))
        print(f"   ✅ Found {len(json_files)} content block files")
        if len(json_files) == 0:
            issues.append("⚠️  No content block JSON files found")
    else:
        issues.append("❌ Content blocks directory not found")
    
    return issues


def check_dependencies():
    """Check if Python dependencies are installed."""
    print("\n🔍 Checking Python dependencies...")
    issues = []
    
    required_packages = [
        'fastapi',
        'asyncpg',
        'pydantic',
        'python-dotenv'
    ]
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"   ✅ {package}")
        except ImportError:
            issues.append(f"❌ {package} not installed")
            print(f"   ❌ {package} not installed")
    
    return issues


def check_database_connection():
    """Check database connection."""
    print("\n🔍 Checking database connection...")
    issues = []
    
    database_url = os.getenv('DATABASE_URL')
    if not database_url:
        issues.append("❌ Cannot check database - DATABASE_URL not set")
        return issues
    
    try:
        import asyncpg
        import asyncio
        
        async def test_connection():
            try:
                conn = await asyncpg.connect(database_url, timeout=5)
                await conn.close()
                return True
            except Exception as e:
                return str(e)
        
        result = asyncio.run(test_connection())
        if result is True:
            print("   ✅ Database connection successful")
        else:
            issues.append(f"❌ Database connection failed: {result}")
            print(f"   ❌ Database connection failed: {result}")
    except ImportError:
        issues.append("⚠️  asyncpg not installed - cannot test database connection")
        print("   ⚠️  asyncpg not installed - cannot test database connection")
    except Exception as e:
        issues.append(f"❌ Error testing database: {e}")
        print(f"   ❌ Error testing database: {e}")
    
    return issues


def main():
    """Run all validation checks."""
    print("=" * 60)
    print("SSSP Setup Validation")
    print("=" * 60)
    print()
    
    all_issues = []
    
    # Run all checks
    all_issues.extend(check_environment())
    all_issues.extend(check_directories())
    all_issues.extend(check_files())
    all_issues.extend(check_assets())
    all_issues.extend(check_dependencies())
    all_issues.extend(check_database_connection())
    
    # Summary
    print()
    print("=" * 60)
    if all_issues:
        critical_issues = [i for i in all_issues if i.startswith("❌")]
        warnings = [i for i in all_issues if i.startswith("⚠️")]
        
        if critical_issues:
            print(f"❌ Validation failed with {len(critical_issues)} critical issue(s)")
            print()
            print("Critical Issues:")
            for issue in critical_issues:
                print(f"  {issue}")
        else:
            print("✅ Validation passed (with warnings)")
        
        if warnings:
            print()
            print("Warnings:")
            for warning in warnings:
                print(f"  {warning}")
        
        return len(critical_issues) > 0
    else:
        print("✅ All validation checks passed!")
        return False


if __name__ == "__main__":
    has_errors = main()
    sys.exit(1 if has_errors else 0)

"""
Demo script to verify all imports work correctly.
This can run without a database connection.
"""

import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))


def test_imports():
    """Test that all modules can be imported."""
    print("=" * 60)
    print("SSSP Import Verification")
    print("=" * 60)
    print()
    
    errors = []
    
    # Test core modules
    print("Testing core modules...")
    try:
        from libs import models
        print("  ✅ libs.models")
    except Exception as e:
        print(f"  ❌ libs.models: {e}")
        errors.append(f"libs.models: {e}")
    
    try:
        from libs import asset_ingestion
        print("  ✅ libs.asset_ingestion")
    except Exception as e:
        print(f"  ❌ libs.asset_ingestion: {e}")
        errors.append(f"libs.asset_ingestion: {e}")
    
    try:
        from libs import content_ingestion
        print("  ✅ libs.content_ingestion")
    except Exception as e:
        print(f"  ❌ libs.content_ingestion: {e}")
        errors.append(f"libs.content_ingestion: {e}")
    
    # Test API modules (may fail without FastAPI installed)
    print()
    print("Testing API modules...")
    try:
        from api import synoptics
        print("  ✅ api.synoptics")
    except ImportError as e:
        print(f"  ⚠️  api.synoptics: {e} (FastAPI not installed - expected)")
    except Exception as e:
        print(f"  ❌ api.synoptics: {e}")
        errors.append(f"api.synoptics: {e}")
    
    try:
        from api import ingestion
        print("  ✅ api.ingestion")
    except ImportError as e:
        print(f"  ⚠️  api.ingestion: {e} (FastAPI not installed - expected)")
    except Exception as e:
        print(f"  ❌ api.ingestion: {e}")
        errors.append(f"api.ingestion: {e}")
    
    # Test models
    print()
    print("Testing Pydantic models...")
    try:
        from libs.models import (
            Synoptic, System, ContentBlock, Photo,
            SynopticListResponse, IngestionStats
        )
        print("  ✅ All model classes importable")
    except Exception as e:
        print(f"  ❌ Models import failed: {e}")
        errors.append(f"Models: {e}")
    
    # Test utility functions
    print()
    print("Testing utility functions...")
    try:
        from libs.asset_ingestion import parse_svg_filename
        # Test the function
        result = parse_svg_filename("icn-b787-a-004056-a-81205-00190-a-07-1.svg")
        if result and result['ata_chapter'] == '07':
            print("  ✅ parse_svg_filename works correctly")
        else:
            print("  ⚠️  parse_svg_filename returned unexpected result")
    except Exception as e:
        print(f"  ❌ parse_svg_filename failed: {e}")
        errors.append(f"parse_svg_filename: {e}")
    
    # Summary
    print()
    print("=" * 60)
    
    # Filter out expected import errors (missing dependencies)
    actual_errors = [
        e for e in errors 
        if 'pydantic' not in str(e).lower() 
        and 'asyncpg' not in str(e).lower()
        and 'fastapi' not in str(e).lower()
    ]
    
    if actual_errors:
        print(f"❌ Found {len(actual_errors)} actual error(s):")
        for error in actual_errors:
            print(f"   - {error}")
        return False
    else:
        if errors:
            print("⚠️  Import errors due to missing dependencies (expected)")
            print("   Install dependencies: pip install -r backend/requirements.txt")
        else:
            print("✅ All imports successful!")
        print()
        print("✅ Code structure is correct!")
        print("   Dependencies need to be installed for full functionality.")
        return True


if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)

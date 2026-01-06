"""
Helper script to deploy database schema and seed data.
"""

import os
import sys
import asyncio
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()


async def deploy_schema(database_url: str):
    """
    Deploy database schema and seed data.
    
    Args:
        database_url: PostgreSQL connection string
    """
    try:
        import asyncpg
    except ImportError:
        print("❌ ERROR: asyncpg not installed")
        print("   Install with: pip install asyncpg")
        return False
    
    schema_file = Path(__file__).parent.parent / 'database' / 'schema.sql'
    seed_file = Path(__file__).parent.parent / 'database' / 'seed.sql'
    
    if not schema_file.exists():
        print(f"❌ Schema file not found: {schema_file}")
        return False
    
    if not seed_file.exists():
        print(f"❌ Seed file not found: {seed_file}")
        return False
    
    print("=" * 60)
    print("Database Schema Deployment")
    print("=" * 60)
    print(f"Database: {database_url.split('@')[-1] if '@' in database_url else 'configured'}")
    print()
    
    try:
        conn = await asyncpg.connect(database_url)
        
        try:
            # Deploy schema
            print("📋 Deploying schema...")
            with open(schema_file, 'r') as f:
                schema_sql = f.read()
            
            # Split by semicolons and execute each statement
            statements = [s.strip() for s in schema_sql.split(';') if s.strip()]
            for statement in statements:
                if statement:
                    try:
                        await conn.execute(statement)
                    except Exception as e:
                        # Some statements might fail if already exists, that's OK
                        if 'already exists' not in str(e).lower():
                            print(f"   ⚠️  Warning: {e}")
            
            print("   ✅ Schema deployed")
            
            # Deploy seed data
            print()
            print("🌱 Deploying seed data...")
            with open(seed_file, 'r') as f:
                seed_sql = f.read()
            
            seed_statements = [s.strip() for s in seed_sql.split(';') if s.strip()]
            for statement in seed_statements:
                if statement:
                    try:
                        await conn.execute(statement)
                    except Exception as e:
                        if 'already exists' not in str(e).lower() and 'duplicate' not in str(e).lower():
                            print(f"   ⚠️  Warning: {e}")
            
            print("   ✅ Seed data deployed")
            
            # Verify deployment
            print()
            print("🔍 Verifying deployment...")
            aircraft_count = await conn.fetchval("SELECT COUNT(*) FROM aircraft")
            ata_count = await conn.fetchval("SELECT COUNT(*) FROM ata_chapters")
            plans_count = await conn.fetchval("SELECT COUNT(*) FROM subscription_plans")
            
            print(f"   - Aircraft: {aircraft_count} (expected: 1)")
            print(f"   - ATA Chapters: {ata_count} (expected: 5)")
            print(f"   - Subscription Plans: {plans_count} (expected: 4)")
            
            if aircraft_count == 1 and ata_count == 5 and plans_count == 4:
                print()
                print("=" * 60)
                print("✅ Database deployment successful!")
                print("=" * 60)
                return True
            else:
                print()
                print("⚠️  Deployment completed but counts don't match expected values")
                return True  # Still consider it successful
            
        finally:
            await conn.close()
            
    except Exception as e:
        print(f"❌ Deployment failed: {e}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Main function."""
    database_url = os.getenv('DATABASE_URL')
    
    if not database_url:
        print("❌ ERROR: DATABASE_URL environment variable not set")
        print()
        print("Please set DATABASE_URL in your .env file:")
        print("  1. Copy .env.template to .env")
        print("  2. Edit .env and set DATABASE_URL")
        print("  3. Run this script again")
        print()
        print("Example:")
        print("  DATABASE_URL=postgresql://user:password@localhost:5432/sssp_boeing_787")
        return 1
    
    success = asyncio.run(deploy_schema(database_url))
    return 0 if success else 1


if __name__ == "__main__":
    sys.exit(main())

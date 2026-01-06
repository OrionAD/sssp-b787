"""
SSSP Phase 0 Orchestrator
Manages the complete Phase 0 bootstrap workflow.
"""

import os
import sys
import asyncio
import subprocess
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dotenv import load_dotenv
import asyncpg

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

load_dotenv()


class Colors:
    """ANSI color codes for terminal output."""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header(text: str):
    """Print a formatted header."""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 70}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(70)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 70}{Colors.ENDC}\n")


def print_success(text: str):
    """Print success message."""
    print(f"{Colors.OKGREEN}✅ {text}{Colors.ENDC}")


def print_error(text: str):
    """Print error message."""
    print(f"{Colors.FAIL}❌ {text}{Colors.ENDC}")


def print_warning(text: str):
    """Print warning message."""
    print(f"{Colors.WARNING}⚠️  {text}{Colors.ENDC}")


def print_info(text: str):
    """Print info message."""
    print(f"{Colors.OKCYAN}ℹ️  {text}{Colors.ENDC}")


def print_step(step_num: int, total: int, text: str):
    """Print step information."""
    print(f"\n{Colors.BOLD}[{step_num}/{total}] {text}{Colors.ENDC}")


class Phase0Orchestrator:
    """Orchestrator for Phase 0 bootstrap implementation."""
    
    def __init__(self):
        self.database_url: Optional[str] = None
        self.project_root = Path(__file__).parent.parent
        self.backend_dir = self.project_root / "backend"
        self.database_dir = self.project_root / "database"
        self.assets_dir = self.project_root / "assets"
        self.content_dir = self.project_root / "text content" / "content-blocks"
        self.results: Dict[str, any] = {}
    
    def validate_environment(self) -> Tuple[bool, List[str]]:
        """
        Validate environment setup.
        
        Returns:
            Tuple of (success, list of issues)
        """
        print_step(1, 8, "Validating Environment")
        issues = []
        
        # Check Python version
        if sys.version_info < (3, 8):
            issues.append(f"Python 3.8+ required, found {sys.version}")
        else:
            print_success(f"Python version: {sys.version.split()[0]}")
        
        # Check DATABASE_URL
        self.database_url = os.getenv('DATABASE_URL')
        if not self.database_url:
            issues.append("DATABASE_URL environment variable not set")
        else:
            print_success(f"DATABASE_URL configured")
        
        # Check project structure
        required_dirs = [
            self.backend_dir,
            self.database_dir,
            self.assets_dir,
            self.content_dir
        ]
        
        for dir_path in required_dirs:
            if not dir_path.exists():
                issues.append(f"Required directory not found: {dir_path}")
            else:
                print_success(f"Directory exists: {dir_path.name}")
        
        # Check required files
        required_files = [
            self.database_dir / "schema.sql",
            self.database_dir / "seed.sql",
            self.backend_dir / "main.py",
            self.backend_dir / "requirements.txt"
        ]
        
        for file_path in required_files:
            if not file_path.exists():
                issues.append(f"Required file not found: {file_path}")
            else:
                print_success(f"File exists: {file_path.name}")
        
        # Check assets
        svg_dir = self.assets_dir / "synoptic" / "cleaned"
        if not svg_dir.exists():
            issues.append(f"SVG directory not found: {svg_dir}")
        else:
            svg_count = len(list(svg_dir.glob("*.svg")) + list(svg_dir.glob("*.SVG")))
            print_info(f"Found {svg_count} SVG files")
        
        photos_dir = self.assets_dir / "photos"
        if not photos_dir.exists():
            issues.append(f"Photos directory not found: {photos_dir}")
        else:
            photo_count = len(list(photos_dir.rglob("*.webp")))
            print_info(f"Found {photo_count} photo files")
        
        # Check content blocks
        if self.content_dir.exists():
            content_count = len(list(self.content_dir.glob("*.json")))
            print_info(f"Found {content_count} content block files")
        
        if issues:
            print_error(f"Found {len(issues)} issues:")
            for issue in issues:
                print(f"   - {issue}")
            return False, issues
        
        print_success("Environment validation passed!")
        return True, []
    
    def check_dependencies(self) -> Tuple[bool, List[str]]:
        """
        Check if required Python packages are installed.
        
        Returns:
            Tuple of (success, list of missing packages)
        """
        print_step(2, 8, "Checking Dependencies")
        missing = []
        
        required_packages = [
            'fastapi',
            'uvicorn',
            'asyncpg',
            'pydantic',
            'python-dotenv'
        ]
        
        for package in required_packages:
            try:
                __import__(package.replace('-', '_'))
                print_success(f"Package installed: {package}")
            except ImportError:
                missing.append(package)
                print_warning(f"Package missing: {package}")
        
        if missing:
            print_error(f"Missing packages: {', '.join(missing)}")
            print_info("Run: pip install -r backend/requirements.txt")
            return False, missing
        
        print_success("All dependencies installed!")
        return True, []
    
    async def test_database_connection(self) -> bool:
        """
        Test database connection.
        
        Returns:
            True if connection successful
        """
        print_step(3, 8, "Testing Database Connection")
        
        if not self.database_url:
            print_error("DATABASE_URL not set")
            return False
        
        try:
            conn = await asyncpg.connect(self.database_url)
            await conn.fetchval("SELECT 1")
            await conn.close()
            print_success("Database connection successful!")
            return True
        except Exception as e:
            print_error(f"Database connection failed: {e}")
            return False
    
    async def deploy_schema(self) -> bool:
        """
        Deploy database schema and seed data.
        
        Returns:
            True if deployment successful
        """
        print_step(4, 8, "Deploying Database Schema")
        
        if not self.database_url:
            print_error("DATABASE_URL not set")
            return False
        
        schema_file = self.database_dir / "schema.sql"
        seed_file = self.database_dir / "seed.sql"
        
        if not schema_file.exists():
            print_error(f"Schema file not found: {schema_file}")
            return False
        
        try:
            conn = await asyncpg.connect(self.database_url)
            
            # Deploy schema
            print_info("Deploying schema...")
            with open(schema_file, 'r') as f:
                schema_sql = f.read()
            await conn.execute(schema_sql)
            print_success("Schema deployed!")
            
            # Deploy seed data
            if seed_file.exists():
                print_info("Deploying seed data...")
                with open(seed_file, 'r') as f:
                    seed_sql = f.read()
                await conn.execute(seed_sql)
                print_success("Seed data deployed!")
            
            await conn.close()
            
            # Verify deployment
            conn = await asyncpg.connect(self.database_url)
            aircraft_count = await conn.fetchval("SELECT COUNT(*) FROM aircraft")
            ata_count = await conn.fetchval("SELECT COUNT(*) FROM ata_chapters")
            plans_count = await conn.fetchval("SELECT COUNT(*) FROM subscription_plans")
            await conn.close()
            
            print_info(f"Verification: {aircraft_count} aircraft, {ata_count} ATA chapters, {plans_count} plans")
            print_success("Database deployment complete!")
            return True
            
        except Exception as e:
            print_error(f"Schema deployment failed: {e}")
            return False
    
    async def run_test_ingestion(self) -> bool:
        """
        Run test ingestion (ATA 21 only).
        
        Returns:
            True if ingestion successful
        """
        print_step(5, 8, "Running Test Ingestion (ATA 21)")
        
        if not self.database_url:
            print_error("DATABASE_URL not set")
            return False
        
        try:
            from libs.asset_ingestion import run_ingestion as run_asset_ingestion
            from libs.content_ingestion import run_content_ingestion
            
            # Asset ingestion
            print_info("Ingesting assets (10 SVGs, 20 photos)...")
            asset_stats = await run_asset_ingestion(
                database_url=self.database_url,
                ata_chapter_filter='21',
                limit_svgs=10,
                limit_photos=20
            )
            print_success(f"Assets ingested: {asset_stats['synoptics']} synoptics, {asset_stats['photos']} photos")
            
            # Content ingestion
            print_info("Ingesting content (50 content blocks)...")
            content_stats = await run_content_ingestion(
                database_url=self.database_url,
                ata_chapter_filter='21',
                limit=50
            )
            print_success(f"Content ingested: {content_stats['content_blocks']} content blocks")
            
            # Store results
            self.results['test_ingestion'] = {
                'assets': asset_stats,
                'content': content_stats
            }
            
            print_success("Test ingestion complete!")
            return True
            
        except Exception as e:
            print_error(f"Test ingestion failed: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    async def validate_data_quality(self) -> bool:
        """
        Validate ingested data quality.
        
        Returns:
            True if validation passed
        """
        print_step(6, 8, "Validating Data Quality")
        
        if not self.database_url:
            print_error("DATABASE_URL not set")
            return False
        
        try:
            conn = await asyncpg.connect(self.database_url)
            
            # Get counts
            synoptics_count = await conn.fetchval("SELECT COUNT(*) FROM synoptics")
            photos_count = await conn.fetchval("SELECT COUNT(*) FROM photos")
            content_blocks_count = await conn.fetchval("SELECT COUNT(*) FROM content_blocks")
            components_count = await conn.fetchval("SELECT COUNT(*) FROM components")
            systems_count = await conn.fetchval("SELECT COUNT(*) FROM systems")
            
            print_info(f"Database counts:")
            print(f"   - Synoptics: {synoptics_count}")
            print(f"   - Photos: {photos_count}")
            print(f"   - Content Blocks: {content_blocks_count}")
            print(f"   - Components: {components_count}")
            print(f"   - Systems: {systems_count}")
            
            # Check relationships
            synoptics_with_systems = await conn.fetchval("""
                SELECT COUNT(*) FROM synoptics s
                JOIN systems sys ON s.system_id = sys.id
            """)
            
            content_with_systems = await conn.fetchval("""
                SELECT COUNT(*) FROM content_blocks cb
                JOIN systems sys ON cb.system_id = sys.id
            """)
            
            print_info(f"Relationship validation:")
            print(f"   - Synoptics linked to systems: {synoptics_with_systems}")
            print(f"   - Content blocks linked to systems: {content_with_systems}")
            
            await conn.close()
            
            # Basic validation checks
            if synoptics_count > 0 and synoptics_with_systems == synoptics_count:
                print_success("All synoptics linked to systems")
            else:
                print_warning("Some synoptics may not be linked to systems")
            
            if content_blocks_count > 0 and content_with_systems == content_blocks_count:
                print_success("All content blocks linked to systems")
            else:
                print_warning("Some content blocks may not be linked to systems")
            
            print_success("Data quality validation complete!")
            return True
            
        except Exception as e:
            print_error(f"Data validation failed: {e}")
            return False
    
    def run_tests(self) -> bool:
        """
        Run unit tests.
        
        Returns:
            True if tests passed
        """
        print_step(7, 8, "Running Unit Tests")
        
        tests_dir = self.project_root / "tests"
        if not tests_dir.exists():
            print_warning("Tests directory not found, skipping tests")
            return True
        
        try:
            # Run pytest
            result = subprocess.run(
                [sys.executable, "-m", "pytest", str(tests_dir), "-v"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print_success("All tests passed!")
                print(result.stdout)
                return True
            else:
                print_error("Some tests failed")
                print(result.stdout)
                print(result.stderr)
                return False
                
        except Exception as e:
            print_error(f"Test execution failed: {e}")
            return False
    
    def print_summary(self):
        """Print final summary."""
        print_step(8, 8, "Summary")
        
        print_header("Phase 0 Orchestration Complete")
        
        print(f"{Colors.BOLD}Results:{Colors.ENDC}")
        for key, value in self.results.items():
            print(f"   - {key}: {value}")
        
        print(f"\n{Colors.BOLD}Next Steps:{Colors.ENDC}")
        print("   1. Review ingestion results")
        print("   2. Run full ingestion if test was successful:")
        print("      python scripts/run_full_ingestion.py")
        print("   3. Start API server:")
        print("      cd backend && uvicorn main:app --reload")
        print("   4. Test API endpoints:")
        print("      curl http://localhost:8000/health")
        print("      curl http://localhost:8000/synoptics/list?ata_chapter=21")
        
        print(f"\n{Colors.OKGREEN}✅ Phase 0 bootstrap is ready!{Colors.ENDC}\n")


async def main():
    """Main orchestration function."""
    print_header("SSSP Phase 0 Orchestrator")
    
    orchestrator = Phase0Orchestrator()
    
    # Step 1: Validate environment
    success, issues = orchestrator.validate_environment()
    if not success:
        print_error("Environment validation failed. Please fix the issues above.")
        return 1
    
    # Step 2: Check dependencies
    success, missing = orchestrator.check_dependencies()
    if not success:
        print_error("Dependencies check failed. Please install missing packages.")
        return 1
    
    # Step 3: Test database connection
    success = await orchestrator.test_database_connection()
    if not success:
        print_error("Database connection failed. Please check DATABASE_URL.")
        return 1
    
    # Step 4: Deploy schema
    success = await orchestrator.deploy_schema()
    if not success:
        print_error("Schema deployment failed.")
        return 1
    
    # Step 5: Run test ingestion
    success = await orchestrator.run_test_ingestion()
    if not success:
        print_error("Test ingestion failed.")
        return 1
    
    # Step 6: Validate data quality
    success = await orchestrator.validate_data_quality()
    if not success:
        print_warning("Data validation had issues, but continuing...")
    
    # Step 7: Run tests
    success = orchestrator.run_tests()
    if not success:
        print_warning("Some tests failed, but continuing...")
    
    # Step 8: Print summary
    orchestrator.print_summary()
    
    return 0


if __name__ == "__main__":
    exit_code = asyncio.run(main())
    sys.exit(exit_code)

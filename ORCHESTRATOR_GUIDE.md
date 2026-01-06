# SSSP Phase 0 Orchestrator Guide

## Overview

The orchestrator script (`scripts/orchestrator.py`) automates the complete Phase 0 bootstrap workflow, handling all setup, validation, ingestion, and testing steps.

## Usage

### Basic Usage

```bash
# 1. Set up environment
cp .env.example .env
# Edit .env and set DATABASE_URL

# 2. Install dependencies
cd backend
pip install -r requirements.txt
cd ..

# 3. Run orchestrator
python scripts/orchestrator.py
```

### What the Orchestrator Does

The orchestrator performs 8 sequential steps:

1. **Environment Validation**
   - Checks Python version (3.8+)
   - Verifies DATABASE_URL is set
   - Validates project structure (directories, files)
   - Counts available assets (SVGs, photos, content blocks)

2. **Dependency Check**
   - Verifies required Python packages are installed
   - Checks: fastapi, uvicorn, asyncpg, pydantic, python-dotenv

3. **Database Connection Test**
   - Tests connection to PostgreSQL database
   - Verifies DATABASE_URL is correct

4. **Schema Deployment**
   - Deploys database schema (schema.sql)
   - Loads seed data (seed.sql)
   - Verifies deployment (counts aircraft, ATA chapters, plans)

5. **Test Ingestion**
   - Ingests 10 SVGs from ATA 21
   - Ingests 20 photos from ATA 21
   - Ingests 50 content blocks from ATA 21
   - Creates systems and components as needed

6. **Data Quality Validation**
   - Counts ingested records
   - Validates relationships (synoptics→systems, content→systems)
   - Reports any issues

7. **Unit Tests**
   - Runs pytest on all test files
   - Reports test results

8. **Summary**
   - Prints final results
   - Provides next steps

## Output

The orchestrator provides color-coded output:

- ✅ **Green**: Success
- ⚠️ **Yellow**: Warning (non-fatal)
- ❌ **Red**: Error (fatal)
- ℹ️ **Cyan**: Information

## Exit Codes

- `0`: Success - All steps completed
- `1`: Failure - One or more steps failed

## Troubleshooting

### Environment Validation Fails

**Issue**: Missing directories or files
**Solution**: Ensure you're running from the project root and all files are present

**Issue**: DATABASE_URL not set
**Solution**: Create `.env` file with `DATABASE_URL=postgresql://...`

### Dependency Check Fails

**Issue**: Missing Python packages
**Solution**: 
```bash
cd backend
pip install -r requirements.txt
```

### Database Connection Fails

**Issue**: Cannot connect to database
**Solution**: 
- Verify DATABASE_URL is correct
- Check database is running
- Verify network/firewall settings
- For Riff/Databutton: Use the provided DATABASE_URL

### Schema Deployment Fails

**Issue**: SQL errors during deployment
**Solution**:
- Check database permissions
- Verify schema.sql and seed.sql are valid
- Check for existing tables (may need to drop first)

### Ingestion Fails

**Issue**: Assets not found
**Solution**: Verify `assets/` directory exists with SVGs and photos

**Issue**: Content blocks not found
**Solution**: Verify `text content/content-blocks/` directory exists

### Tests Fail

**Issue**: Unit tests failing
**Solution**: Review test output for specific failures. Tests may fail if database is not properly set up.

## Next Steps After Orchestrator

After successful orchestration:

1. **Review Results**: Check the summary output for ingestion statistics

2. **Run Full Ingestion** (optional):
   ```bash
   python scripts/run_full_ingestion.py
   ```

3. **Start API Server**:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

4. **Test API Endpoints**:
   ```bash
   curl http://localhost:8000/health
   curl http://localhost:8000/synoptics/list?ata_chapter=21
   curl http://localhost:8000/ingestion/status
   ```

## Advanced Usage

### Running Individual Steps

If you need to run steps individually, you can modify the orchestrator or use the individual scripts:

```bash
# Test database connection
python -c "import asyncpg, os, asyncio; asyncio.run(asyncpg.connect(os.getenv('DATABASE_URL')))"

# Deploy schema manually
psql $DATABASE_URL < database/schema.sql
psql $DATABASE_URL < database/seed.sql

# Run test ingestion
python scripts/run_test_ingestion.py

# Run tests
pytest tests/
```

### Custom Configuration

The orchestrator uses environment variables from `.env`:
- `DATABASE_URL`: Required - PostgreSQL connection string

## Integration with CI/CD

The orchestrator can be used in CI/CD pipelines:

```yaml
# Example GitHub Actions
- name: Run Phase 0 Orchestrator
  run: |
    python scripts/orchestrator.py
  env:
    DATABASE_URL: ${{ secrets.DATABASE_URL }}
```

## See Also

- `QUICK_START.md` - Detailed setup guide
- `IMPLEMENTATION_STATUS.md` - Current status
- `sssp_bootstrap_implementation_60b2d1b3.plan.md` - Phase 0 plan

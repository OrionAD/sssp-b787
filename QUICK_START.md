# SSSP Quick Start Guide

## Prerequisites

- Python 3.8+
- PostgreSQL database (or Riff/Databutton with PostgreSQL)
- Access to B787 content assets

## Step 1: Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

Or if using a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Step 2: Configure Environment

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` and set:
```
DATABASE_URL=postgresql://user:password@host:port/database
```

For Riff/Databutton, the DATABASE_URL will be provided by the platform.

## Step 3: Deploy Database Schema

```bash
# Using psql command line
psql $DATABASE_URL < database/schema.sql
psql $DATABASE_URL < database/seed.sql

# Or using Python
python3 -c "
import asyncpg
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

async def deploy_schema():
    conn = await asyncpg.connect(os.getenv('DATABASE_URL'))
    with open('database/schema.sql', 'r') as f:
        await conn.execute(f.read())
    with open('database/seed.sql', 'r') as f:
        await conn.execute(f.read())
    await conn.close()
    print('Schema deployed successfully!')

asyncio.run(deploy_schema())
"
```

## Step 4: Validate Setup

```bash
python3 scripts/validate_setup.py
```

This will check:
- Environment variables
- Directory structure
- Required files
- Asset files
- Python dependencies
- Database connection

## Step 5: Run Test Ingestion

Start with a small test to verify everything works:

```bash
python3 scripts/run_test_ingestion.py
```

This will ingest:
- 10 SVGs from ATA 21
- 20 photos from ATA 21
- 50 content blocks from ATA 21

## Step 6: Run Full Ingestion

After test ingestion succeeds, run the full ingestion:

```bash
python3 scripts/run_full_ingestion.py
```

This will ingest all content:
- ~322 SVGs
- ~2,850 photos
- ~3,626 content blocks

**Note**: This may take 30-60 minutes depending on file sizes and network speed.

## Step 7: Start API Server

```bash
cd backend
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### Test the API

```bash
# Health check
curl http://localhost:8000/health

# List synoptics
curl http://localhost:8000/synoptics/list?ata_chapter=21&limit=10

# Get ingestion status
curl http://localhost:8000/ingestion/status
```

## Troubleshooting

### Database Connection Issues

- Verify DATABASE_URL is correct
- Check database is accessible
- Ensure PostgreSQL is running
- Check firewall/network settings

### Import Errors

- Make sure you're in the correct directory
- Verify virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

### Ingestion Errors

- Check asset files exist in `assets/` directory
- Verify content blocks exist in `text content/content-blocks/`
- Check database has enough space
- Review error messages for specific issues

### Storage Issues (Riff/Databutton)

- Verify databutton package is installed
- Check storage permissions
- Ensure storage keys are correct

## Next Steps

After Phase 0 is complete:
1. **Phase 1**: Implement authentication and multi-tenancy
2. **Phase 2**: Build Next.js frontend
3. **Phase 3**: Create interactive synoptic viewer
4. **Phase 4**: Production deployment and optimization

## Getting Help

- Check `IMPLEMENTATION_STATUS.md` for current status
- Review `sssp_implementation_plan_v2.txt` for detailed plan
- Check API documentation at `http://localhost:8000/docs` (when server is running)

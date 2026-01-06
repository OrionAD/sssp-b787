# Smart Synoptic Systems Platform (SSSP) - Boeing 787

A microservices-based platform for managing Boeing 787 technical documentation, including synoptic diagrams, content blocks, and system photos.

## Project Status

**Phase 0: Bootstrap** - In Progress

## Architecture

- **Backend**: Python/FastAPI on Riff/Databutton
- **Database**: PostgreSQL with Row-Level Security (RLS)
- **Storage**: Riff/Databutton storage for SVGs and photos
- **Frontend**: Next.js (Phase 2)

## Project Structure

```
sssp-boeing-787/
├── backend/           # FastAPI backend
├── database/          # Database schemas and migrations
├── tests/             # Unit and integration tests
├── scripts/           # Utility scripts
└── assets/            # B787 content assets (SVGs, photos)
```

## Quick Start (Orchestrator)

The easiest way to set up Phase 0 is using the orchestrator script:

```bash
# 1. Configure environment
cp .env.example .env
# Edit .env and set DATABASE_URL

# 2. Install dependencies
cd backend
pip install -r requirements.txt
cd ..

# 3. Run orchestrator (does everything automatically)
python scripts/orchestrator.py
```

The orchestrator will:
- ✅ Validate environment and dependencies
- ✅ Test database connection
- ✅ Deploy database schema and seed data
- ✅ Run test ingestion (ATA 21)
- ✅ Validate data quality
- ✅ Run unit tests
- ✅ Print summary and next steps

## Manual Setup

If you prefer to set up manually:

1. Install dependencies:
```bash
cd backend
pip install -r requirements.txt
```

2. Configure environment:
```bash
cp .env.example .env
# Edit .env with your configuration
# Required: DATABASE_URL (PostgreSQL connection string)
```

3. Deploy database schema:
```bash
psql $DATABASE_URL < database/schema.sql
psql $DATABASE_URL < database/seed.sql
```

4. Run ingestion:

**Option A: Using Python scripts (Recommended)**
```bash
# Test ingestion with ATA 21 only (10 SVGs, 20 photos, 50 content blocks)
python scripts/run_test_ingestion.py

# Full ingestion (all 322 SVGs, 3,626 content blocks)
python scripts/run_full_ingestion.py
```

**Option B: Using API endpoints**
```bash
# Start the API server
cd backend
uvicorn main:app --reload

# In another terminal, run test ingestion
curl -X POST http://localhost:8000/ingestion/assets/start \
  -H "Content-Type: application/json" \
  -d '{"ata_chapter_filter": "21", "limit_svgs": 10, "limit_photos": 20}'

curl -X POST http://localhost:8000/ingestion/content/start \
  -H "Content-Type: application/json" \
  -d '{"ata_chapter_filter": "21", "limit": 50}'

# Check ingestion status
curl http://localhost:8000/ingestion/status
```

## Development

### Running the API Server

```bash
cd backend
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### API Endpoints

- `GET /` - Root endpoint with API info
- `GET /health` - Health check
- `GET /synoptics/list` - List synoptics (with pagination)
- `GET /synoptics/{id}` - Get synoptic with SVG content
- `POST /ingestion/assets/start` - Start asset ingestion
- `POST /ingestion/content/start` - Start content ingestion
- `GET /ingestion/status` - Get ingestion statistics

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio

# Run all tests
pytest tests/

# Run specific test file
pytest tests/test_api.py
pytest tests/test_ingestion.py
```

## Content Statistics

- **SVG Files**: 322 synoptic diagrams
- **Content Blocks**: 3,626 JSON files
- **Photos**: 2,850+ system photos
- **ATA Systems**: 189+ across 40+ chapters

## Scripts

- `scripts/orchestrator.py` - Complete Phase 0 orchestration (recommended)
- `scripts/run_test_ingestion.py` - Test ingestion (ATA 21 only)
- `scripts/run_full_ingestion.py` - Full ingestion (all content)
- `scripts/validate_setup.py` - Validate environment setup
- `scripts/upload_archive.py` - Upload B787 archive to Riff storage

## Documentation

- `sssp_implementation_plan_v2.txt` - Complete implementation plan
- `QUICK_START.md` - Detailed quick start guide
- `IMPLEMENTATION_STATUS.md` - Current implementation status
- `sssp_bootstrap_implementation_60b2d1b3.plan.md` - Phase 0 bootstrap plan

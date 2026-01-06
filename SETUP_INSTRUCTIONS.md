# SSSP Setup Instructions

## Step 1: Install Python Dependencies

### Option A: Using pip (if available)
```bash
cd backend
pip install -r requirements.txt
```

### Option B: Using python3 -m pip
```bash
cd backend
python3 -m pip install -r requirements.txt
```

### Option C: Install pip first (Ubuntu/Debian)
```bash
sudo apt update
sudo apt install python3-pip
cd backend
pip3 install -r requirements.txt
```

### Option D: Using virtual environment (Recommended)
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
cd backend
pip install -r requirements.txt
```

## Step 2: Configure Environment Variables

1. **Create .env file**:
```bash
cp .env.template .env
```

2. **Edit .env and set DATABASE_URL**:
```bash
nano .env  # or use your preferred editor
```

Set the DATABASE_URL:
```
DATABASE_URL=postgresql://user:password@host:port/database
```

**Examples:**
- Local PostgreSQL: `postgresql://postgres:password@localhost:5432/sssp_boeing_787`
- Riff/Databutton: Use the connection string provided by the platform
- Remote: `postgresql://user:pass@example.com:5432/sssp_boeing_787`

## Step 3: Deploy Database Schema

### Option A: Using Python script (Recommended)
```bash
python3 scripts/setup_database.py
```

This script will:
- Deploy the schema
- Load seed data
- Verify the deployment

### Option B: Using psql command line
```bash
psql $DATABASE_URL < database/schema.sql
psql $DATABASE_URL < database/seed.sql
```

### Option C: Manual deployment
1. Connect to your database
2. Run the contents of `database/schema.sql`
3. Run the contents of `database/seed.sql`

## Step 4: Verify Setup

Run the validation script:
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

Once the database is set up:
```bash
python3 scripts/run_test_ingestion.py
```

This will ingest:
- 10 SVGs from ATA 21
- 20 photos from ATA 21
- 50 content blocks from ATA 21

## Troubleshooting

### pip not found
```bash
# Install pip
sudo apt install python3-pip  # Ubuntu/Debian
# or
python3 -m ensurepip --upgrade
```

### Database connection failed
- Verify DATABASE_URL format is correct
- Check database is running
- Verify network/firewall settings
- Test connection: `psql $DATABASE_URL -c "SELECT 1;"`

### Import errors
- Make sure virtual environment is activated (if using one)
- Reinstall dependencies: `pip install -r backend/requirements.txt`
- Check Python version: `python3 --version` (should be 3.8+)

### Permission errors
- Check file permissions
- Use sudo if needed (for system-wide installs)
- Consider using virtual environment

## Next Steps

After successful setup:
1. Run full ingestion: `python3 scripts/run_full_ingestion.py`
2. Start API server: `cd backend && uvicorn main:app --reload`
3. Test API endpoints: `curl http://localhost:8000/health`

## Getting Help

- Check `QUICK_START.md` for detailed setup
- Review `DEPLOYMENT_CHECKLIST.md` for deployment steps
- See `README.md` for project overview

# SSSP Deployment Status

**Date**: January 6, 2025  
**Status**: Ready for Manual Setup

---

## Current Situation

### ✅ Completed
- All code implementation complete
- All files created and validated
- Helper scripts created
- Documentation complete

### ⚠️ System Requirements
- **pip not installed**: Python package manager needs to be installed
- **Database not configured**: DATABASE_URL needs to be set
- **Dependencies not installed**: Need to install Python packages

---

## Step-by-Step Deployment Guide

### Step 1: Install pip (Python Package Manager)

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3-pip
```

**Verify installation:**
```bash
pip3 --version
# or
python3 -m pip --version
```

### Step 2: Install Python Dependencies

Once pip is installed:
```bash
cd /home/orion/Desktop/1/backend
pip3 install -r requirements.txt
```

**Or using virtual environment (Recommended):**
```bash
cd /home/orion/Desktop/1
python3 -m venv venv
source venv/bin/activate
cd backend
pip install -r requirements.txt
```

### Step 3: Configure Environment Variables

1. **Create .env file:**
```bash
cd /home/orion/Desktop/1
cat > .env << 'EOF'
# Database Connection
DATABASE_URL=postgresql://user:password@localhost:5432/sssp_boeing_787

# Storage (for Riff/Databutton)
STORAGE_BUCKET=b787-content

# Stack Auth (Phase 1 - optional for now)
STACK_AUTH_PROJECT_ID=
STACK_AUTH_SECRET_KEY=

# Stripe (Phase 1 - optional for now)
STRIPE_SECRET_KEY=
STRIPE_WEBHOOK_SECRET=

# Redis (Phase 4 - optional for now)
REDIS_URL=redis://localhost:6379/0

# API
API_URL=http://localhost:8000
EOF
```

2. **Edit .env and set your actual DATABASE_URL:**
```bash
nano .env
# Replace the DATABASE_URL with your actual PostgreSQL connection string
```

**DATABASE_URL Format:**
```
postgresql://username:password@host:port/database_name
```

**Examples:**
- Local: `postgresql://postgres:mypassword@localhost:5432/sssp_boeing_787`
- Remote: `postgresql://user:pass@db.example.com:5432/sssp_boeing_787`
- Riff/Databutton: Use the connection string provided by the platform

### Step 4: Deploy Database Schema

**Option A: Using Python script (Recommended)**
```bash
cd /home/orion/Desktop/1
python3 scripts/setup_database.py
```

**Option B: Using psql**
```bash
export DATABASE_URL="postgresql://user:password@host:port/database"
psql $DATABASE_URL < database/schema.sql
psql $DATABASE_URL < database/seed.sql
```

**Option C: Manual SQL execution**
1. Connect to your PostgreSQL database
2. Copy and paste contents of `database/schema.sql`
3. Execute
4. Copy and paste contents of `database/seed.sql`
5. Execute

### Step 5: Verify Setup

```bash
cd /home/orion/Desktop/1
python3 scripts/validate_setup.py
```

This will check:
- ✅ Environment variables
- ✅ Directory structure
- ✅ Required files
- ✅ Asset files
- ✅ Python dependencies
- ✅ Database connection

### Step 6: Run Test Ingestion

```bash
cd /home/orion/Desktop/1
python3 scripts/run_test_ingestion.py
```

Expected output:
- 10 SVGs ingested
- 20 photos ingested
- 50 content blocks ingested
- Data validation passed

---

## Quick Command Reference

```bash
# 1. Install pip
sudo apt install python3-pip

# 2. Install dependencies
cd /home/orion/Desktop/1/backend
pip3 install -r requirements.txt

# 3. Create .env file (edit with your DATABASE_URL)
cd /home/orion/Desktop/1
nano .env

# 4. Deploy database
python3 scripts/setup_database.py

# 5. Validate setup
python3 scripts/validate_setup.py

# 6. Run test ingestion
python3 scripts/run_test_ingestion.py

# 7. Start API server
cd backend
uvicorn main:app --reload
```

---

## Troubleshooting

### pip not found
```bash
# Install pip
sudo apt update
sudo apt install python3-pip

# Or try
python3 -m ensurepip --upgrade
```

### Database connection failed
- Verify DATABASE_URL is correct
- Check PostgreSQL is running: `sudo systemctl status postgresql`
- Test connection: `psql $DATABASE_URL -c "SELECT 1;"`
- Check firewall/network settings

### Import errors after installing dependencies
- Activate virtual environment if using one: `source venv/bin/activate`
- Reinstall: `pip3 install --upgrade -r backend/requirements.txt`
- Check Python version: `python3 --version` (should be 3.8+)

### Permission errors
- Use `sudo` for system-wide installs (not recommended)
- Better: Use virtual environment
- Check file permissions: `ls -la .env`

---

## Files Created for Deployment

1. **scripts/setup_database.py** - Automated database deployment
2. **.env.template** - Environment variable template
3. **SETUP_INSTRUCTIONS.md** - Detailed setup guide
4. **DEPLOYMENT_STATUS.md** - This file

---

## Next Steps After Setup

1. **Run full ingestion** (after test succeeds):
   ```bash
   python3 scripts/run_full_ingestion.py
   ```

2. **Start API server**:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

3. **Test API**:
   ```bash
   curl http://localhost:8000/health
   curl http://localhost:8000/synoptics/list?limit=5
   ```

---

## Status Summary

| Step | Status | Notes |
|------|--------|-------|
| Code Implementation | ✅ Complete | All files ready |
| pip Installation | ⏳ Pending | Needs: `sudo apt install python3-pip` |
| Dependencies | ⏳ Pending | Needs: pip installation first |
| .env Configuration | ⏳ Pending | Needs: DATABASE_URL |
| Database Schema | ⏳ Pending | Needs: DATABASE_URL + dependencies |
| Test Ingestion | ⏳ Pending | Needs: All above steps |

---

**Ready to proceed once pip is installed and DATABASE_URL is configured!**

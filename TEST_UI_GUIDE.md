# SSSP Test UI Guide

## Quick Start

### 1. Start the API Server

The FastAPI server is already running in the background. If you need to restart it:

```bash
cd /home/orion/Desktop/1
source venv/bin/activate
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The server will be available at: `http://localhost:8000`

### 2. Open the Test UI

Open the test UI in your browser:

```bash
# On Linux
xdg-open test_ui.html

# Or manually navigate to:
file:///home/orion/Desktop/1/test_ui.html
```

### 3. Test the UI

The test UI has three main tabs:

#### Health Check Tab
- **Check Health**: Tests the `/health` endpoint
- **Get API Info**: Tests the root `/` endpoint
- Automatically checks health on page load

#### Synoptics Tab
- **List Synoptics**: Browse synoptic diagrams
  - Optional ATA Chapter filter
  - Configurable limit (1-100)
  - Click "View Details" on any synoptic to see full details and SVG
- Displays synoptics as cards with system information

#### Ingestion Tab
- **Get Status**: View current ingestion statistics
  - Shows counts for synoptics, photos, content blocks, components, and systems
- **Start Asset Ingestion**: Ingest SVG and photo assets
  - Optional ATA Chapter filter
  - Configurable limits for SVGs and photos
- **Start Content Ingestion**: Ingest content blocks
  - Optional ATA Chapter filter
  - Configurable limit for content blocks

## API Endpoints

### Health & Info
- `GET /` - API information
- `GET /health` - Health check

### Synoptics
- `GET /synoptics/list?ata_chapter=21&limit=10&offset=0` - List synoptics
- `GET /synoptics/{synoptic_id}` - Get synoptic with SVG content

### Ingestion
- `GET /ingestion/status` - Get ingestion statistics
- `POST /ingestion/assets/start` - Start asset ingestion
- `POST /ingestion/content/start` - Start content ingestion

## Testing Workflow

1. **Check API Health**
   - Open the Health Check tab
   - Click "Check Health" - should show "healthy"
   - Click "Get API Info" - should show API version and endpoints

2. **Check Ingestion Status**
   - Open the Ingestion tab
   - Click "Get Status" - shows current data counts

3. **Browse Synoptics**
   - Open the Synoptics tab
   - Optionally filter by ATA chapter (e.g., "21")
   - Click "List Synoptics" - shows available synoptic diagrams
   - Click "View Details" on any synoptic to see the SVG diagram

4. **Test Ingestion** (if database is configured)
   - Open the Ingestion tab
   - Set ATA chapter filter (e.g., "21")
   - Set limits (e.g., 10 SVGs, 20 photos)
   - Click "Start Asset Ingestion"
   - Wait for completion
   - Click "Get Status" to see updated counts

## Troubleshooting

### Server Not Running
```bash
# Check if server is running
ps aux | grep uvicorn

# Restart server
cd /home/orion/Desktop/1/backend
source ../venv/bin/activate
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### CORS Errors
The server is configured with CORS middleware allowing all origins. If you see CORS errors:
- Check that the server is running
- Verify the API URL in the test UI matches the server URL

### Database Connection Errors
If you see database connection errors:
- Check that `DATABASE_URL` is set in `.env` file
- Verify database is accessible
- Run database setup: `python scripts/setup_database.py`

### SVG Not Displaying
- SVGs are loaded from storage or local filesystem
- Check that SVG files exist in `assets/synoptic/cleaned/`
- Verify `svg_storage_key` is set correctly in database

## Features

- ✅ Modern, responsive UI design
- ✅ Real-time API testing
- ✅ Visual synoptic browser
- ✅ SVG diagram viewer
- ✅ Ingestion status dashboard
- ✅ Error handling and status messages
- ✅ Configurable API URL

## Next Steps

After testing the UI:
1. Verify all endpoints work correctly
2. Test with actual data (run ingestion if needed)
3. Check SVG rendering in the viewer
4. Validate ingestion statistics

For production deployment, see `DEPLOYMENT_CHECKLIST.md`.

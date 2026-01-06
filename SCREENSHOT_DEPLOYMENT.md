# Screenshot Agent Deployment Guide

This guide covers deployment of the screenshot-taking agent for capturing all frontend events in the SSSP application.

## Overview

The screenshot agent consists of:
- **Backend Service**: FastAPI endpoints for screenshot capture using Playwright
- **Event Agent**: Background worker that processes frontend events from a queue
- **Frontend Client**: TypeScript client that captures events and sends them to the backend
- **Next.js Integration**: API routes and layout integration for automatic event capture

## Architecture

```
Frontend (Next.js)
    ↓ (captures events)
Screenshot Client (TypeScript)
    ↓ (sends to API)
FastAPI Backend
    ↓ (processes queue)
Event Agent (Background Worker)
    ↓ (captures screenshots)
Playwright Browser
    ↓ (saves screenshots)
Storage (Filesystem/S3)
```

## Prerequisites

1. **Python 3.8+** with virtual environment
2. **Node.js 18+** for frontend
3. **Playwright** browsers (installed via setup script)
4. **PostgreSQL** (optional, for screenshot storage)

## Installation

### 1. Backend Setup

```bash
# Activate virtual environment
source venv/bin/activate  # or venv_linux/bin/activate

# Install dependencies
pip install -r backend/requirements.txt

# Install Playwright browsers
python scripts/setup_screenshot_service.py
```

### 2. Database Setup (Optional)

If using database storage for screenshots:

```bash
# Run screenshot schema
psql -U postgres -d sssp -f database/schema_screenshots.sql
```

### 3. Frontend Setup

```bash
# Install frontend dependencies (if not already done)
cd frontend
npm install

# Set environment variable
echo "NEXT_PUBLIC_API_URL=http://localhost:8000/api/screenshots" >> .env.local
```

## Configuration

### Environment Variables

**Backend (.env):**
```bash
# Database (optional)
DATABASE_URL=postgresql://user:password@localhost/sssp

# Screenshot storage
SCREENSHOT_OUTPUT_DIR=/tmp/sssp_screenshots
SCREENSHOT_STORAGE_TYPE=filesystem  # or 's3', 'database'

# Event agent
EVENT_AGENT_ENABLED=true
EVENT_AGENT_QUEUE_SIZE=1000
EVENT_AGENT_FLUSH_INTERVAL=5000
```

**Frontend (.env.local):**
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000/api/screenshots
BACKEND_URL=http://localhost:8000
```

## Deployment Steps

### 1. Start Backend Server

```bash
# Development
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# Production (with gunicorn)
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### 2. Start Frontend Server

```bash
cd frontend
npm run dev  # Development
npm run build && npm start  # Production
```

### 3. Verify Installation

```bash
# Test screenshot endpoint
curl -X POST http://localhost:8000/screenshots/capture \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com",
    "event_type": "test",
    "wait_time": 2000
  }'
```

## Usage

### Automatic Event Capture

The frontend automatically captures:
- **Navigation events**: Route changes, browser navigation
- **Form submissions**: All form submit events
- **Custom clicks**: Elements with `data-screenshot` attribute
- **Custom events**: Events dispatched with `screenshot:capture` type

### Manual Capture

```typescript
import { getScreenshotClient } from '@/lib/screenshot-client';

const client = getScreenshotClient();

// Capture a specific event
await client.captureEvent('button_click', {
  buttonId: 'submit-btn',
  formId: 'contact-form'
}, {
  selector: '.form-container',
  waitTime: 1500
});
```

### API Endpoints

**Capture Screenshot:**
```bash
POST /screenshots/capture
{
  "url": "https://example.com",
  "event_type": "click",
  "event_data": {...},
  "selector": ".target-element",
  "wait_time": 1000
}
```

**Batch Capture:**
```bash
POST /screenshots/capture/batch
{
  "events": [
    {"url": "...", "event_type": "..."},
    ...
  ]
}
```

**Get Screenshot:**
```bash
GET /screenshots/{screenshot_id}
```

**List Screenshots:**
```bash
GET /screenshots/?limit=50&offset=0
```

## Monitoring

### Agent Statistics

The event agent tracks:
- `processed`: Number of successfully processed events
- `failed`: Number of failed captures
- `dropped`: Number of events dropped due to queue full
- `queue_size`: Current queue size

### Logs

Screenshot service logs:
- Successful captures
- Failed captures with error messages
- Queue status
- Agent start/stop events

## Production Considerations

### 1. Resource Management

- **Browser instances**: Limit concurrent browser instances
- **Memory**: Playwright browsers consume significant memory
- **Storage**: Implement cleanup for old screenshots

### 2. Performance

- **Queue processing**: Adjust batch size and flush interval
- **Async processing**: Use background tasks for non-blocking captures
- **CDN**: Serve screenshots from CDN for better performance

### 3. Security

- **URL validation**: Validate URLs before capturing
- **Rate limiting**: Implement rate limits on screenshot endpoints
- **Authentication**: Add authentication for screenshot endpoints
- **CORS**: Configure CORS properly for production

### 4. Storage

**Filesystem:**
- Suitable for development
- Limited scalability
- Requires cleanup scripts

**S3/Cloud Storage:**
- Scalable
- Better for production
- Requires AWS credentials

**Database:**
- Good for metadata
- Store base64 for small screenshots
- Use storage keys for large files

## Troubleshooting

### Playwright Installation Issues

```bash
# Reinstall browsers
python -m playwright install chromium --force

# Check installation
python -m playwright --version
```

### Browser Launch Failures

- Check system dependencies (libnss3, libatk, etc.)
- Verify headless mode works: `playwright codegen`
- Check available memory

### Screenshot Failures

- Verify URL is accessible
- Check selector exists on page
- Increase wait_time if page loads slowly
- Check network connectivity

### Queue Full Errors

- Increase `max_queue_size` in EventAgent
- Process queue more frequently
- Add more worker instances

## Testing

```bash
# Run backend tests
pytest tests/test_screenshots.py

# Test screenshot service
python -c "
from backend.libs.screenshot_service import ScreenshotService, ScreenshotRequest
import asyncio

async def test():
    service = ScreenshotService()
    await service.initialize()
    result = await service.capture(ScreenshotRequest(
        url='https://example.com',
        event_type='test'
    ))
    print(result)
    await service.close()

asyncio.run(test())
"
```

## Next Steps

1. **Add authentication** to screenshot endpoints
2. **Implement storage cleanup** for old screenshots
3. **Add monitoring dashboard** for agent statistics
4. **Optimize browser instances** with connection pooling
5. **Add screenshot compression** for storage efficiency

## Support

For issues or questions:
- Check logs in `/tmp/sssp_screenshots/`
- Review agent statistics via API
- Test with simple URLs first
- Verify Playwright installation

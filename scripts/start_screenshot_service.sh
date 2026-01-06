#!/bin/bash
# Quick start script for screenshot service

set -e

echo "Starting Screenshot Service..."
echo "================================"

# Check if virtual environment exists
if [ ! -d "venv" ] && [ ! -d "venv_linux" ]; then
    echo "Error: Virtual environment not found"
    echo "Please create one first: python -m venv venv_linux"
    exit 1
fi

# Activate virtual environment
if [ -d "venv_linux" ]; then
    source venv_linux/bin/activate
elif [ -d "venv" ]; then
    source venv/bin/activate
fi

# Check if Playwright is installed
if ! python -c "import playwright" 2>/dev/null; then
    echo "Installing Playwright..."
    pip install playwright
    python -m playwright install chromium
fi

# Check if dependencies are installed
if ! python -c "import fastapi" 2>/dev/null; then
    echo "Installing dependencies..."
    pip install -r backend/requirements.txt
fi

# Create screenshot output directory
mkdir -p /tmp/sssp_screenshots

# Start FastAPI server
echo ""
echo "Starting FastAPI server on http://localhost:8000"
echo "Screenshot endpoints available at:"
echo "  - POST /screenshots/capture"
echo "  - GET /screenshots/"
echo "  - GET /screenshots/{id}"
echo ""
echo "Press Ctrl+C to stop"
echo ""

cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000

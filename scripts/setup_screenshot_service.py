#!/usr/bin/env python3
"""
Setup script for screenshot service.

Installs Playwright browsers and verifies setup.
"""

import subprocess
import sys
from pathlib import Path


def install_playwright_browsers():
    """Install Playwright browsers."""
    print("Installing Playwright browsers...")
    try:
        subprocess.run(
            [sys.executable, "-m", "playwright", "install", "chromium"],
            check=True,
            capture_output=True
        )
        print("✓ Playwright browsers installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install Playwright browsers: {e}")
        print(f"  stdout: {e.stdout.decode()}")
        print(f"  stderr: {e.stderr.decode()}")
        return False


def verify_playwright():
    """Verify Playwright installation."""
    print("Verifying Playwright installation...")
    try:
        from playwright.async_api import async_playwright
        print("✓ Playwright module imported successfully")
        return True
    except ImportError as e:
        print(f"✗ Failed to import Playwright: {e}")
        print("  Install with: pip install playwright")
        return False


def main():
    """Main setup function."""
    print("=" * 60)
    print("Screenshot Service Setup")
    print("=" * 60)
    
    # Verify Playwright module
    if not verify_playwright():
        sys.exit(1)
    
    # Install browsers
    if not install_playwright_browsers():
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("Setup completed successfully!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Start the FastAPI server: uvicorn backend.main:app --reload")
    print("2. Initialize screenshot capture in your frontend")
    print("3. Test with: curl -X POST http://localhost:8000/screenshots/capture")


if __name__ == "__main__":
    main()

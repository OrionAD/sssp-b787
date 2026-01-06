"""
Screenshot service for capturing frontend events.

This module provides functionality to take screenshots of web pages
using Playwright browser automation.
"""

import asyncio
import base64
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any
from urllib.parse import urlparse

try:
    from playwright.async_api import async_playwright, Browser, Page, BrowserContext
except ImportError:
    async_playwright = None
    Browser = None
    Page = None
    BrowserContext = None

from pydantic import BaseModel, Field


class ScreenshotRequest(BaseModel):
    """Request model for screenshot capture."""
    
    url: str = Field(..., description="URL to capture")
    event_type: str = Field(..., description="Type of frontend event (click, navigation, form_submit, etc.)")
    event_data: Optional[Dict[str, Any]] = Field(None, description="Additional event metadata")
    selector: Optional[str] = Field(None, description="CSS selector to wait for before screenshot")
    wait_time: int = Field(1000, description="Wait time in milliseconds before capture")
    viewport_width: int = Field(1920, description="Viewport width in pixels")
    viewport_height: int = Field(1080, description="Viewport height in pixels")
    full_page: bool = Field(False, description="Capture full page or viewport only")


class ScreenshotResult(BaseModel):
    """Result model for screenshot capture."""
    
    success: bool
    screenshot_path: Optional[str] = None
    screenshot_base64: Optional[str] = None
    error: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[Dict[str, Any]] = None


class ScreenshotService:
    """
    Service for taking screenshots of web pages.
    
    Uses Playwright for browser automation and screenshot capture.
    """
    
    def __init__(self, headless: bool = True):
        """
        Initialize screenshot service.
        
        Args:
            headless (bool): Run browser in headless mode.
        """
        self.headless = headless
        self.browser: Optional[Browser] = None
        self.context: Optional[BrowserContext] = None
        self.playwright = None
        
    async def initialize(self):
        """Initialize Playwright browser instance."""
        if async_playwright is None:
            raise ImportError(
                "Playwright not installed. Install with: pip install playwright && playwright install"
            )
        
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=self.headless)
        self.context = await self.browser.new_context(
            viewport={"width": 1920, "height": 1080}
        )
    
    async def close(self):
        """Close browser and cleanup resources."""
        if self.context:
            await self.context.close()
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
    
    async def capture(
        self,
        request: ScreenshotRequest,
        output_dir: Optional[Path] = None,
        return_base64: bool = True
    ) -> ScreenshotResult:
        """
        Capture screenshot of a web page.
        
        Args:
            request: Screenshot request parameters.
            output_dir: Directory to save screenshot file (optional).
            return_base64: Whether to return base64-encoded image.
            
        Returns:
            ScreenshotResult with screenshot data or error.
        """
        if not self.browser:
            await self.initialize()
        
        page: Optional[Page] = None
        
        try:
            # Create new page
            page = await self.context.new_page()
            
            # Set viewport
            await page.set_viewport_size({
                "width": request.viewport_width,
                "height": request.viewport_height
            })
            
            # Navigate to URL
            await page.goto(request.url, wait_until="networkidle", timeout=30000)
            
            # Wait for selector if provided
            if request.selector:
                await page.wait_for_selector(request.selector, timeout=10000)
            
            # Wait additional time if specified
            if request.wait_time > 0:
                await asyncio.sleep(request.wait_time / 1000.0)
            
            # Capture screenshot
            screenshot_bytes = await page.screenshot(
                full_page=request.full_page,
                type="png"
            )
            
            # Prepare result
            result = ScreenshotResult(
                success=True,
                metadata={
                    "url": request.url,
                    "event_type": request.event_type,
                    "event_data": request.event_data,
                    "viewport": {
                        "width": request.viewport_width,
                        "height": request.viewport_height
                    },
                    "full_page": request.full_page
                }
            )
            
            # Save to file if output_dir provided
            if output_dir:
                output_dir.mkdir(parents=True, exist_ok=True)
                timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S_%f")
                safe_url = urlparse(request.url).path.replace("/", "_")[:50]
                filename = f"screenshot_{request.event_type}_{safe_url}_{timestamp}.png"
                filepath = output_dir / filename
                filepath.write_bytes(screenshot_bytes)
                result.screenshot_path = str(filepath)
            
            # Encode as base64 if requested
            if return_base64:
                result.screenshot_base64 = base64.b64encode(screenshot_bytes).decode("utf-8")
            
            return result
            
        except Exception as e:
            return ScreenshotResult(
                success=False,
                error=str(e),
                metadata={
                    "url": request.url,
                    "event_type": request.event_type
                }
            )
        finally:
            if page:
                await page.close()
    
    async def capture_multiple(
        self,
        requests: list[ScreenshotRequest],
        output_dir: Optional[Path] = None
    ) -> list[ScreenshotResult]:
        """
        Capture multiple screenshots in sequence.
        
        Args:
            requests: List of screenshot requests.
            output_dir: Directory to save screenshot files.
            
        Returns:
            List of ScreenshotResult objects.
        """
        results = []
        for request in requests:
            result = await self.capture(request, output_dir)
            results.append(result)
            # Small delay between captures
            await asyncio.sleep(0.5)
        return results


# Global service instance
_screenshot_service: Optional[ScreenshotService] = None


async def get_screenshot_service() -> ScreenshotService:
    """
    Get or create global screenshot service instance.
    
    Returns:
        ScreenshotService instance.
    """
    global _screenshot_service
    if _screenshot_service is None:
        _screenshot_service = ScreenshotService(headless=True)
        await _screenshot_service.initialize()
    return _screenshot_service


async def close_screenshot_service():
    """Close global screenshot service."""
    global _screenshot_service
    if _screenshot_service:
        await _screenshot_service.close()
        _screenshot_service = None

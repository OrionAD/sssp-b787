"""
Unit tests for screenshot service.
"""

import pytest
import asyncio
from pathlib import Path
from backend.libs.screenshot_service import (
    ScreenshotService,
    ScreenshotRequest,
    ScreenshotResult
)


@pytest.mark.asyncio
async def test_screenshot_service_initialization():
    """Test screenshot service can be initialized."""
    service = ScreenshotService(headless=True)
    try:
        await service.initialize()
        assert service.browser is not None
        assert service.context is not None
    finally:
        await service.close()


@pytest.mark.asyncio
async def test_screenshot_capture_success():
    """Test successful screenshot capture."""
    service = ScreenshotService(headless=True)
    try:
        await service.initialize()
        
        request = ScreenshotRequest(
            url="https://example.com",
            event_type="test",
            wait_time=2000
        )
        
        result = await service.capture(request, return_base64=True)
        
        assert result.success is True
        assert result.screenshot_base64 is not None
        assert len(result.screenshot_base64) > 0
        assert result.error is None
    finally:
        await service.close()


@pytest.mark.asyncio
async def test_screenshot_capture_with_file_output():
    """Test screenshot capture with file output."""
    service = ScreenshotService(headless=True)
    output_dir = Path("/tmp/test_screenshots")
    
    try:
        await service.initialize()
        
        request = ScreenshotRequest(
            url="https://example.com",
            event_type="test",
            wait_time=2000
        )
        
        result = await service.capture(
            request,
            output_dir=output_dir,
            return_base64=False
        )
        
        assert result.success is True
        assert result.screenshot_path is not None
        assert Path(result.screenshot_path).exists()
        
        # Cleanup
        if result.screenshot_path:
            Path(result.screenshot_path).unlink()
    finally:
        await service.close()


@pytest.mark.asyncio
async def test_screenshot_capture_invalid_url():
    """Test screenshot capture with invalid URL."""
    service = ScreenshotService(headless=True)
    
    try:
        await service.initialize()
        
        request = ScreenshotRequest(
            url="https://invalid-url-that-does-not-exist-12345.com",
            event_type="test",
            wait_time=1000
        )
        
        result = await service.capture(request)
        
        # Should fail gracefully
        assert result.success is False
        assert result.error is not None
    finally:
        await service.close()


@pytest.mark.asyncio
async def test_screenshot_capture_multiple():
    """Test capturing multiple screenshots."""
    service = ScreenshotService(headless=True)
    
    try:
        await service.initialize()
        
        requests = [
            ScreenshotRequest(
                url="https://example.com",
                event_type="test1",
                wait_time=1000
            ),
            ScreenshotRequest(
                url="https://example.com",
                event_type="test2",
                wait_time=1000
            )
        ]
        
        results = await service.capture_multiple(requests)
        
        assert len(results) == 2
        assert all(r.success for r in results)
    finally:
        await service.close()


@pytest.mark.asyncio
async def test_screenshot_request_validation():
    """Test ScreenshotRequest model validation."""
    # Valid request
    request = ScreenshotRequest(
        url="https://example.com",
        event_type="click"
    )
    assert request.url == "https://example.com"
    assert request.event_type == "click"
    assert request.wait_time == 1000  # Default
    
    # Request with custom options
    request2 = ScreenshotRequest(
        url="https://example.com",
        event_type="navigation",
        wait_time=3000,
        viewport_width=1280,
        viewport_height=720,
        full_page=True
    )
    assert request2.wait_time == 3000
    assert request2.viewport_width == 1280
    assert request2.full_page is True

"""
Example usage of screenshot service.

This script demonstrates how to use the screenshot service
to capture screenshots of web pages.
"""

import asyncio
from pathlib import Path
from backend.libs.screenshot_service import (
    ScreenshotService,
    ScreenshotRequest
)


async def example_single_screenshot():
    """Example: Capture a single screenshot."""
    print("Example 1: Single Screenshot")
    print("-" * 40)
    
    service = ScreenshotService(headless=True)
    
    try:
        await service.initialize()
        
        request = ScreenshotRequest(
            url="https://example.com",
            event_type="page_load",
            wait_time=2000,
            full_page=False
        )
        
        result = await service.capture(
            request,
            output_dir=Path("/tmp/sssp_screenshots"),
            return_base64=True
        )
        
        if result.success:
            print(f"✓ Screenshot captured successfully")
            print(f"  Path: {result.screenshot_path}")
            print(f"  Base64 length: {len(result.screenshot_base64)} characters")
        else:
            print(f"✗ Screenshot failed: {result.error}")
            
    finally:
        await service.close()


async def example_multiple_screenshots():
    """Example: Capture multiple screenshots."""
    print("\nExample 2: Multiple Screenshots")
    print("-" * 40)
    
    service = ScreenshotService(headless=True)
    
    try:
        await service.initialize()
        
        requests = [
            ScreenshotRequest(
                url="https://example.com",
                event_type="navigation",
                wait_time=1000
            ),
            ScreenshotRequest(
                url="https://httpbin.org/html",
                event_type="content_load",
                wait_time=1500
            )
        ]
        
        results = await service.capture_multiple(
            requests,
            output_dir=Path("/tmp/sssp_screenshots")
        )
        
        for i, result in enumerate(results, 1):
            if result.success:
                print(f"✓ Screenshot {i} captured: {result.screenshot_path}")
            else:
                print(f"✗ Screenshot {i} failed: {result.error}")
                
    finally:
        await service.close()


async def example_with_selector():
    """Example: Capture screenshot after waiting for selector."""
    print("\nExample 3: Screenshot with Selector")
    print("-" * 40)
    
    service = ScreenshotService(headless=True)
    
    try:
        await service.initialize()
        
        request = ScreenshotRequest(
            url="https://example.com",
            event_type="element_visible",
            selector="h1",  # Wait for h1 element
            wait_time=1000,
            full_page=True
        )
        
        result = await service.capture(
            request,
            output_dir=Path("/tmp/sssp_screenshots"),
            return_base64=False
        )
        
        if result.success:
            print(f"✓ Screenshot captured after selector appeared")
            print(f"  Path: {result.screenshot_path}")
        else:
            print(f"✗ Screenshot failed: {result.error}")
            
    finally:
        await service.close()


async def example_api_usage():
    """Example: Using screenshot service via API simulation."""
    print("\nExample 4: API Usage Simulation")
    print("-" * 40)
    
    # Simulate API request
    api_request = {
        "url": "https://example.com",
        "event_type": "button_click",
        "event_data": {
            "button_id": "submit-btn",
            "form_id": "contact-form"
        },
        "wait_time": 2000,
        "viewport_width": 1920,
        "viewport_height": 1080
    }
    
    service = ScreenshotService(headless=True)
    
    try:
        await service.initialize()
        
        request = ScreenshotRequest(**api_request)
        result = await service.capture(
            request,
            output_dir=Path("/tmp/sssp_screenshots"),
            return_base64=True
        )
        
        # Simulate API response
        api_response = {
            "success": result.success,
            "screenshot_id": "screenshot_12345",
            "screenshot_base64": result.screenshot_base64,
            "timestamp": result.timestamp.isoformat()
        }
        
        print(f"✓ API response prepared")
        print(f"  Success: {api_response['success']}")
        print(f"  Screenshot ID: {api_response['screenshot_id']}")
        print(f"  Base64 present: {api_response['screenshot_base64'] is not None}")
        
    finally:
        await service.close()


async def main():
    """Run all examples."""
    print("=" * 60)
    print("Screenshot Service Usage Examples")
    print("=" * 60)
    
    await example_single_screenshot()
    await example_multiple_screenshots()
    await example_with_selector()
    await example_api_usage()
    
    print("\n" + "=" * 60)
    print("Examples completed!")
    print("=" * 60)
    print("\nScreenshots saved to: /tmp/sssp_screenshots/")


if __name__ == "__main__":
    asyncio.run(main())

"""
API endpoints for screenshot capture and event tracking.
"""

import asyncio
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from pydantic import BaseModel, Field

from libs.screenshot_service import (
    ScreenshotRequest,
    ScreenshotResult,
    get_screenshot_service,
    ScreenshotService
)


router = APIRouter(prefix="/screenshots", tags=["screenshots"])


class ScreenshotEventRequest(BaseModel):
    """Request model for frontend event screenshot."""
    
    url: str = Field(..., description="URL where event occurred")
    event_type: str = Field(..., description="Event type (click, navigation, form_submit, etc.)")
    event_data: Optional[dict] = Field(None, description="Event metadata")
    selector: Optional[str] = Field(None, description="CSS selector to wait for")
    wait_time: int = Field(1000, description="Wait time in ms before capture")
    viewport_width: int = Field(1920, description="Viewport width")
    viewport_height: int = Field(1080, description="Viewport height")
    full_page: bool = Field(False, description="Capture full page")


class ScreenshotEventResponse(BaseModel):
    """Response model for screenshot event."""
    
    success: bool
    screenshot_id: Optional[str] = None
    screenshot_path: Optional[str] = None
    screenshot_base64: Optional[str] = None
    error: Optional[str] = None
    timestamp: datetime


class ScreenshotBatchRequest(BaseModel):
    """Request model for batch screenshot capture."""
    
    events: List[ScreenshotEventRequest]


# Storage for screenshot results (in production, use database)
_screenshot_storage: dict = {}


@router.post("/capture", response_model=ScreenshotEventResponse)
async def capture_screenshot(
    request: ScreenshotEventRequest,
    background_tasks: BackgroundTasks,
    service: ScreenshotService = Depends(get_screenshot_service)
):
    """
    Capture screenshot for a frontend event.
    
    This endpoint captures a screenshot when a frontend event occurs.
    The screenshot is saved and returned as base64 or file path.
    """
    try:
        # Convert to ScreenshotRequest
        screenshot_request = ScreenshotRequest(
            url=request.url,
            event_type=request.event_type,
            event_data=request.event_data,
            selector=request.selector,
            wait_time=request.wait_time,
            viewport_width=request.viewport_width,
            viewport_height=request.viewport_height,
            full_page=request.full_page
        )
        
        # Determine output directory
        output_dir = Path("/tmp/sssp_screenshots")
        
        # Capture screenshot
        result = await service.capture(
            screenshot_request,
            output_dir=output_dir,
            return_base64=True
        )
        
        if not result.success:
            raise HTTPException(status_code=500, detail=result.error)
        
        # Generate screenshot ID
        screenshot_id = f"screenshot_{datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')}"
        
        # Store result
        _screenshot_storage[screenshot_id] = {
            "result": result,
            "request": request.dict(),
            "timestamp": datetime.utcnow()
        }
        
        return ScreenshotEventResponse(
            success=True,
            screenshot_id=screenshot_id,
            screenshot_path=result.screenshot_path,
            screenshot_base64=result.screenshot_base64,
            timestamp=result.timestamp
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/capture/batch", response_model=List[ScreenshotEventResponse])
async def capture_screenshots_batch(
    request: ScreenshotBatchRequest,
    service: ScreenshotService = Depends(get_screenshot_service)
):
    """
    Capture multiple screenshots for batch of frontend events.
    
    Processes multiple screenshot requests in sequence.
    """
    try:
        output_dir = Path("/tmp/sssp_screenshots")
        results = []
        
        for event_request in request.events:
            screenshot_request = ScreenshotRequest(
                url=event_request.url,
                event_type=event_request.event_type,
                event_data=event_request.event_data,
                selector=event_request.selector,
                wait_time=event_request.wait_time,
                viewport_width=event_request.viewport_width,
                viewport_height=event_request.viewport_height,
                full_page=event_request.full_page
            )
            
            result = await service.capture(
                screenshot_request,
                output_dir=output_dir,
                return_base64=True
            )
            
            screenshot_id = f"screenshot_{datetime.utcnow().strftime('%Y%m%d_%H%M%S_%f')}"
            
            _screenshot_storage[screenshot_id] = {
                "result": result,
                "request": event_request.dict(),
                "timestamp": datetime.utcnow()
            }
            
            results.append(ScreenshotEventResponse(
                success=result.success,
                screenshot_id=screenshot_id if result.success else None,
                screenshot_path=result.screenshot_path,
                screenshot_base64=result.screenshot_base64,
                error=result.error,
                timestamp=result.timestamp
            ))
        
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{screenshot_id}")
async def get_screenshot(screenshot_id: str):
    """
    Retrieve screenshot by ID.
    
    Returns screenshot metadata and base64-encoded image.
    """
    if screenshot_id not in _screenshot_storage:
        raise HTTPException(status_code=404, detail="Screenshot not found")
    
    stored = _screenshot_storage[screenshot_id]
    result = stored["result"]
    
    return {
        "screenshot_id": screenshot_id,
        "success": result.success,
        "screenshot_path": result.screenshot_path,
        "screenshot_base64": result.screenshot_base64,
        "metadata": result.metadata,
        "timestamp": stored["timestamp"]
    }


@router.get("/")
async def list_screenshots(limit: int = 50, offset: int = 0):
    """
    List all captured screenshots.
    
    Returns paginated list of screenshot metadata.
    """
    items = list(_screenshot_storage.items())
    total = len(items)
    paginated = items[offset:offset + limit]
    
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "screenshots": [
            {
                "screenshot_id": sid,
                "event_type": stored["request"].get("event_type"),
                "url": stored["request"].get("url"),
                "timestamp": stored["timestamp"].isoformat(),
                "success": stored["result"].success
            }
            for sid, stored in paginated
        ]
    }

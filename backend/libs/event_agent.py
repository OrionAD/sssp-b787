"""
Background agent for processing screenshot events from a queue.

This agent monitors frontend events and automatically captures screenshots.
"""

import asyncio
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any
from queue import Queue, Empty
import logging

from libs.screenshot_service import (
    ScreenshotService,
    ScreenshotRequest,
    ScreenshotResult
)


logger = logging.getLogger(__name__)


class EventAgent:
    """
    Background agent for processing frontend events and capturing screenshots.
    
    Monitors an event queue and automatically captures screenshots for
    various frontend events (clicks, navigation, form submissions, etc.).
    """
    
    def __init__(
        self,
        screenshot_service: ScreenshotService,
        output_dir: Optional[Path] = None,
        max_queue_size: int = 1000
    ):
        """
        Initialize event agent.
        
        Args:
            screenshot_service: ScreenshotService instance.
            output_dir: Directory to save screenshots.
            max_queue_size: Maximum queue size before dropping events.
        """
        self.screenshot_service = screenshot_service
        self.output_dir = output_dir or Path("/tmp/sssp_screenshots")
        self.max_queue_size = max_queue_size
        self.event_queue: Queue = Queue(maxsize=max_queue_size)
        self.running = False
        self.process_task: Optional[asyncio.Task] = None
        self.stats = {
            "processed": 0,
            "failed": 0,
            "dropped": 0
        }
    
    def enqueue_event(
        self,
        url: str,
        event_type: str,
        event_data: Optional[Dict[str, Any]] = None,
        selector: Optional[str] = None,
        wait_time: int = 1000
    ) -> bool:
        """
        Enqueue a frontend event for screenshot capture.
        
        Args:
            url: URL where event occurred.
            event_type: Type of event (click, navigation, etc.).
            event_data: Additional event metadata.
            selector: CSS selector to wait for.
            wait_time: Wait time in milliseconds.
            
        Returns:
            True if event was enqueued, False if queue is full.
        """
        try:
            event = {
                "url": url,
                "event_type": event_type,
                "event_data": event_data or {},
                "selector": selector,
                "wait_time": wait_time,
                "timestamp": datetime.utcnow().isoformat()
            }
            self.event_queue.put_nowait(event)
            return True
        except Exception as e:
            logger.warning(f"Failed to enqueue event: {e}")
            self.stats["dropped"] += 1
            return False
    
    async def process_event(self, event: Dict[str, Any]) -> ScreenshotResult:
        """
        Process a single event and capture screenshot.
        
        Args:
            event: Event dictionary with url, event_type, etc.
            
        Returns:
            ScreenshotResult from capture.
        """
        try:
            request = ScreenshotRequest(
                url=event["url"],
                event_type=event["event_type"],
                event_data=event.get("event_data"),
                selector=event.get("selector"),
                wait_time=event.get("wait_time", 1000),
                viewport_width=1920,
                viewport_height=1080,
                full_page=False
            )
            
            result = await self.screenshot_service.capture(
                request,
                output_dir=self.output_dir,
                return_base64=True
            )
            
            if result.success:
                self.stats["processed"] += 1
                logger.info(
                    f"Screenshot captured for {event['event_type']} "
                    f"on {event['url']}"
                )
            else:
                self.stats["failed"] += 1
                logger.error(
                    f"Screenshot failed for {event['event_type']}: {result.error}"
                )
            
            return result
            
        except Exception as e:
            self.stats["failed"] += 1
            logger.error(f"Error processing event: {e}")
            return ScreenshotResult(
                success=False,
                error=str(e),
                metadata=event
            )
    
    async def process_queue(self):
        """Process events from queue continuously."""
        logger.info("Event agent started processing queue")
        
        while self.running:
            try:
                # Get event from queue with timeout
                try:
                    event = self.event_queue.get(timeout=1.0)
                except Empty:
                    continue
                
                # Process event
                await self.process_event(event)
                
                # Mark task as done
                self.event_queue.task_done()
                
                # Small delay to prevent overwhelming
                await asyncio.sleep(0.1)
                
            except Exception as e:
                logger.error(f"Error in process_queue: {e}")
                await asyncio.sleep(1.0)
    
    async def start(self):
        """Start the event agent."""
        if self.running:
            logger.warning("Event agent already running")
            return
        
        self.running = True
        self.process_task = asyncio.create_task(self.process_queue())
        logger.info("Event agent started")
    
    async def stop(self):
        """Stop the event agent."""
        if not self.running:
            return
        
        self.running = False
        
        if self.process_task:
            self.process_task.cancel()
            try:
                await self.process_task
            except asyncio.CancelledError:
                pass
        
        # Wait for queue to empty
        await asyncio.sleep(2.0)
        logger.info("Event agent stopped")
    
    def get_stats(self) -> Dict[str, Any]:
        """Get agent statistics."""
        return {
            **self.stats,
            "queue_size": self.event_queue.qsize(),
            "running": self.running
        }


# Global agent instance
_event_agent: Optional[EventAgent] = None


async def get_event_agent(
    screenshot_service: ScreenshotService
) -> EventAgent:
    """
    Get or create global event agent instance.
    
    Args:
        screenshot_service: ScreenshotService instance.
        
    Returns:
        EventAgent instance.
    """
    global _event_agent
    if _event_agent is None:
        _event_agent = EventAgent(screenshot_service)
        await _event_agent.start()
    return _event_agent


async def close_event_agent():
    """Close global event agent."""
    global _event_agent
    if _event_agent:
        await _event_agent.stop()
        _event_agent = None

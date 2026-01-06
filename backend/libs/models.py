"""
Pydantic domain models for SSSP.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field
from uuid import UUID


# Base models with common fields
class BaseModelWithTimestamps(BaseModel):
    """Base model with created_at and updated_at timestamps."""
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


# Organization models
class Organization(BaseModelWithTimestamps):
    """Organization model."""
    id: UUID
    name: str
    slug: str
    subscription_plan: str = "free"
    subscription_status: str = "trialing"
    max_users: int = 5
    current_period_start: Optional[datetime] = None
    current_period_end: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


# User models
class User(BaseModelWithTimestamps):
    """User model."""
    id: str  # Stack Auth ID
    organization_id: UUID
    email: str
    role: str = "viewer"
    is_active: bool = True
    metadata: Dict[str, Any] = Field(default_factory=dict)


# Aircraft models
class Aircraft(BaseModelWithTimestamps):
    """Aircraft model."""
    id: str  # 'B787'
    name: str
    manufacturer: str
    description: Optional[str] = None
    active: bool = True
    metadata: Dict[str, Any] = Field(default_factory=dict)


# ATA Chapter models
class ATAChapter(BaseModelWithTimestamps):
    """ATA Chapter model."""
    id: str  # '21', '27', etc.
    title: str
    description: Optional[str] = None
    sort_order: Optional[int] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


# System models
class System(BaseModelWithTimestamps):
    """System model."""
    id: UUID
    aircraft_id: str
    ata_chapter_id: str
    system_id: str  # '27-51'
    name: str
    description: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


# Synoptic models
class Synoptic(BaseModelWithTimestamps):
    """Synoptic model."""
    id: UUID
    system_id: UUID
    dm_code: str
    synoptic_id: Optional[str] = None
    title: str
    description: Optional[str] = None
    svg_storage_key: str
    svg_size_bytes: Optional[int] = None
    sheet_number: Optional[str] = None
    version: str = "1"
    version_history: List[Dict[str, Any]] = Field(default_factory=list)
    metadata: Dict[str, Any] = Field(default_factory=dict)


class SynopticWithSystem(Synoptic):
    """Synoptic with system information."""
    system: System


class SynopticWithSVG(SynopticWithSystem):
    """Synoptic with SVG content."""
    svg_content: str


# Component models
class Component(BaseModelWithTimestamps):
    """Component model."""
    id: str  # SVG element ID
    synoptic_id: UUID
    type: Optional[str] = None
    name: Optional[str] = None
    part_number: Optional[str] = None
    description: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


# Content Block models
class ContentBlock(BaseModelWithTimestamps):
    """Content block model."""
    id: UUID
    content_block_id: str
    system_id: UUID
    mode: str  # understand, operate, maintain, explore
    content_type: str
    raw_text: str
    source_dme: Optional[str] = None
    task_code: Optional[str] = None
    status: str = "draft"
    engineering_review: bool = False
    ui_review: bool = False
    metadata: Dict[str, Any] = Field(default_factory=dict)


# Photo models
class Photo(BaseModelWithTimestamps):
    """Photo model."""
    id: UUID
    system_id: UUID
    storage_key: str
    filename: str
    ata_chapter: str
    sub_ata: Optional[str] = None
    component_id: Optional[str] = None
    description: Optional[str] = None
    file_size_bytes: Optional[int] = None
    mime_type: Optional[str] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


# Subscription models
class SubscriptionPlan(BaseModelWithTimestamps):
    """Subscription plan model."""
    id: str  # 'free', 'basic', 'pro', 'enterprise'
    name: str
    description: Optional[str] = None
    price_monthly: float
    max_users: Optional[int] = None  # NULL = unlimited
    features: List[str] = Field(default_factory=list)


class PlanEntitlement(BaseModel):
    """Plan entitlement model."""
    id: UUID
    plan_id: str
    aircraft_id: str
    ata_chapter_id: str
    created_at: Optional[datetime] = None


# API Request/Response models
class SynopticListResponse(BaseModel):
    """Response model for synoptic list endpoint."""
    synoptics: List[SynopticWithSystem]
    total: int


class IngestionStats(BaseModel):
    """Ingestion statistics model."""
    synoptics: int = 0
    photos: int = 0
    content_blocks: int = 0
    components: int = 0
    systems: int = 0


class IngestionStatusResponse(BaseModel):
    """Response model for ingestion status endpoint."""
    counts: IngestionStats


# Request models for ingestion
class AssetIngestionRequest(BaseModel):
    """Request model for asset ingestion."""
    ata_chapter_filter: Optional[str] = None
    limit_svgs: Optional[int] = None
    limit_photos: Optional[int] = None


class ContentIngestionRequest(BaseModel):
    """Request model for content ingestion."""
    ata_chapter_filter: Optional[str] = None
    limit: Optional[int] = None

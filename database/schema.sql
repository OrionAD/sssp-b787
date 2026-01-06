-- SSSP Database Schema
-- Smart Synoptic Systems Platform - Boeing 787
-- PostgreSQL with Row-Level Security (RLS)

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Enable RLS context variable (set per connection)
-- Note: This will be set via connection string or session variable

-- Organizations table
CREATE TABLE IF NOT EXISTS organizations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    subscription_plan TEXT NOT NULL DEFAULT 'free',
    subscription_status TEXT NOT NULL DEFAULT 'trialing',
    max_users INTEGER NOT NULL DEFAULT 5,
    current_period_start TIMESTAMPTZ,
    current_period_end TIMESTAMPTZ,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Users table with RLS
CREATE TABLE IF NOT EXISTS users (
    id TEXT PRIMARY KEY, -- Stack Auth ID
    organization_id UUID NOT NULL REFERENCES organizations(id),
    email TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'viewer',
    is_active BOOLEAN DEFAULT true,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

ALTER TABLE users ENABLE ROW LEVEL SECURITY;

-- RLS Policy for users (will be set dynamically via session variable)
-- Note: app.current_organization_id must be set per connection
CREATE POLICY users_isolation ON users
    USING (
        organization_id = current_setting('app.current_organization_id', true)::UUID
    );

-- Aircraft table
CREATE TABLE IF NOT EXISTS aircraft (
    id TEXT PRIMARY KEY, -- 'B787'
    name TEXT NOT NULL,
    manufacturer TEXT NOT NULL,
    description TEXT,
    active BOOLEAN DEFAULT true,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- ATA Chapters
CREATE TABLE IF NOT EXISTS ata_chapters (
    id TEXT PRIMARY KEY, -- '21', '27', etc.
    title TEXT NOT NULL,
    description TEXT,
    sort_order INTEGER,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Systems
CREATE TABLE IF NOT EXISTS systems (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    aircraft_id TEXT NOT NULL REFERENCES aircraft(id),
    ata_chapter_id TEXT NOT NULL REFERENCES ata_chapters(id),
    system_id TEXT NOT NULL, -- '27-51'
    name TEXT NOT NULL,
    description TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(aircraft_id, system_id)
);

-- Synoptics
CREATE TABLE IF NOT EXISTS synoptics (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    system_id UUID NOT NULL REFERENCES systems(id),
    dm_code TEXT NOT NULL UNIQUE,
    synoptic_id TEXT,
    title TEXT NOT NULL,
    description TEXT,
    svg_storage_key TEXT NOT NULL,
    svg_size_bytes INTEGER,
    sheet_number TEXT,
    version TEXT DEFAULT '1',
    version_history JSONB DEFAULT '[]',
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Components
CREATE TABLE IF NOT EXISTS components (
    id TEXT PRIMARY KEY, -- SVG element ID
    synoptic_id UUID NOT NULL REFERENCES synoptics(id) ON DELETE CASCADE,
    type TEXT,
    name TEXT,
    part_number TEXT,
    description TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Content Blocks
CREATE TABLE IF NOT EXISTS content_blocks (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    content_block_id TEXT NOT NULL UNIQUE,
    system_id UUID NOT NULL REFERENCES systems(id),
    mode TEXT NOT NULL CHECK (mode IN ('understand', 'operate', 'maintain', 'explore')),
    content_type TEXT NOT NULL,
    raw_text TEXT NOT NULL,
    source_dme TEXT,
    task_code TEXT,
    status TEXT DEFAULT 'draft',
    engineering_review BOOLEAN DEFAULT false,
    ui_review BOOLEAN DEFAULT false,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Photos
CREATE TABLE IF NOT EXISTS photos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    system_id UUID NOT NULL REFERENCES systems(id),
    storage_key TEXT NOT NULL,
    filename TEXT NOT NULL,
    ata_chapter TEXT NOT NULL,
    sub_ata TEXT,
    component_id TEXT REFERENCES components(id),
    description TEXT,
    file_size_bytes INTEGER,
    mime_type TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Subscription Plans
CREATE TABLE IF NOT EXISTS subscription_plans (
    id TEXT PRIMARY KEY, -- 'free', 'basic', 'pro', 'enterprise'
    name TEXT NOT NULL,
    description TEXT,
    price_monthly DECIMAL(10,2) NOT NULL,
    max_users INTEGER, -- NULL = unlimited
    features JSONB DEFAULT '[]',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Plan Entitlements
CREATE TABLE IF NOT EXISTS plan_entitlements (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    plan_id TEXT NOT NULL REFERENCES subscription_plans(id),
    aircraft_id TEXT NOT NULL REFERENCES aircraft(id),
    ata_chapter_id TEXT NOT NULL REFERENCES ata_chapters(id),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(plan_id, aircraft_id, ata_chapter_id)
);

-- Audit Logs with RLS
CREATE TABLE IF NOT EXISTS audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    organization_id UUID NOT NULL REFERENCES organizations(id),
    user_id TEXT REFERENCES users(id),
    action TEXT NOT NULL,
    resource_type TEXT,
    resource_id TEXT,
    metadata JSONB DEFAULT '{}',
    ip_address TEXT,
    user_agent TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

ALTER TABLE audit_logs ENABLE ROW LEVEL SECURITY;

CREATE POLICY audit_logs_isolation ON audit_logs
    USING (
        organization_id = current_setting('app.current_organization_id', true)::UUID
    );

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_synoptics_system ON synoptics(system_id);
CREATE INDEX IF NOT EXISTS idx_synoptics_dm_code ON synoptics(dm_code);
CREATE INDEX IF NOT EXISTS idx_components_synoptic ON components(synoptic_id);
CREATE INDEX IF NOT EXISTS idx_components_search ON components USING GIN(
    to_tsvector('english', COALESCE(name, '') || ' ' || COALESCE(part_number, ''))
);
CREATE INDEX IF NOT EXISTS idx_content_system_mode ON content_blocks(system_id, mode, status);
CREATE INDEX IF NOT EXISTS idx_photos_system ON photos(system_id, ata_chapter);
CREATE INDEX IF NOT EXISTS idx_audit_logs_org_action ON audit_logs(
    organization_id, action, created_at
);
CREATE INDEX IF NOT EXISTS idx_systems_ata_chapter ON systems(ata_chapter_id);
CREATE INDEX IF NOT EXISTS idx_systems_aircraft ON systems(aircraft_id);

-- Screenshot storage schema
-- This schema extends the main SSSP schema with tables for screenshot storage

-- Screenshots table
CREATE TABLE IF NOT EXISTS screenshots (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    screenshot_id VARCHAR(255) UNIQUE NOT NULL,
    url TEXT NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    event_data JSONB,
    screenshot_path TEXT,
    screenshot_base64 TEXT,  -- Base64 encoded image (for small screenshots)
    storage_key TEXT,  -- S3/storage key for large screenshots
    metadata JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for screenshots
CREATE INDEX IF NOT EXISTS idx_screenshots_screenshot_id ON screenshots(screenshot_id);
CREATE INDEX IF NOT EXISTS idx_screenshots_event_type ON screenshots(event_type);
CREATE INDEX IF NOT EXISTS idx_screenshots_created_at ON screenshots(created_at);
CREATE INDEX IF NOT EXISTS idx_screenshots_url ON screenshots(url);

-- Screenshot events log
CREATE TABLE IF NOT EXISTS screenshot_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    screenshot_id UUID REFERENCES screenshots(id) ON DELETE CASCADE,
    event_type VARCHAR(100) NOT NULL,
    event_data JSONB,
    url TEXT NOT NULL,
    status VARCHAR(50) NOT NULL,  -- 'pending', 'processing', 'completed', 'failed'
    error_message TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    processed_at TIMESTAMP WITH TIME ZONE
);

-- Indexes for screenshot events
CREATE INDEX IF NOT EXISTS idx_screenshot_events_screenshot_id ON screenshot_events(screenshot_id);
CREATE INDEX IF NOT EXISTS idx_screenshot_events_status ON screenshot_events(status);
CREATE INDEX IF NOT EXISTS idx_screenshot_events_created_at ON screenshot_events(created_at);

-- Agent statistics table
CREATE TABLE IF NOT EXISTS screenshot_agent_stats (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    processed_count INTEGER DEFAULT 0,
    failed_count INTEGER DEFAULT 0,
    dropped_count INTEGER DEFAULT 0,
    queue_size INTEGER DEFAULT 0,
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Index for agent stats
CREATE INDEX IF NOT EXISTS idx_screenshot_agent_stats_recorded_at ON screenshot_agent_stats(recorded_at);

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_screenshots_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to auto-update updated_at
CREATE TRIGGER update_screenshots_updated_at
    BEFORE UPDATE ON screenshots
    FOR EACH ROW
    EXECUTE FUNCTION update_screenshots_updated_at();

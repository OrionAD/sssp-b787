-- SSSP Seed Data
-- Initial data for Smart Synoptic Systems Platform

-- Insert B787 aircraft
INSERT INTO aircraft (id, name, manufacturer, description)
VALUES ('B787', 'Boeing 787 Dreamliner', 'Boeing', 'Wide-body airliner')
ON CONFLICT (id) DO NOTHING;

-- Insert ATA chapters
INSERT INTO ata_chapters (id, title, sort_order) VALUES
('21', 'Air Conditioning', 21),
('27', 'Flight Controls', 27),
('29', 'Hydraulic Power', 29),
('32', 'Landing Gear', 32),
('36', 'Pneumatic', 36)
ON CONFLICT (id) DO NOTHING;

-- Insert subscription plans
INSERT INTO subscription_plans (id, name, description, price_monthly, max_users, features) 
VALUES
('free', 'Free', 'Basic access for evaluation', 0, 3, 
 '["ATA 21 Only", "3 Users", "Basic Support"]'::jsonb),
('basic', 'Basic', 'Standard access for small teams', 99, 10, 
 '["ATA 21-29", "10 Users", "Email Support"]'::jsonb),
('pro', 'Professional', 'Full access for organizations', 299, 50, 
 '["All ATA Chapters", "50 Users", "Priority Support", "API Access"]'::jsonb),
('enterprise', 'Enterprise', 'Unlimited access with SLA', 999, NULL, 
 '["All Content", "Unlimited Users", "24/7 Support", "Custom Integration"]'::jsonb)
ON CONFLICT (id) DO NOTHING;

-- Create plan entitlements
INSERT INTO plan_entitlements (plan_id, aircraft_id, ata_chapter_id) 
VALUES ('free', 'B787', '21')
ON CONFLICT (plan_id, aircraft_id, ata_chapter_id) DO NOTHING;

INSERT INTO plan_entitlements (plan_id, aircraft_id, ata_chapter_id) 
SELECT 'basic', 'B787', id FROM ata_chapters WHERE id IN ('21', '27', '29')
ON CONFLICT (plan_id, aircraft_id, ata_chapter_id) DO NOTHING;

INSERT INTO plan_entitlements (plan_id, aircraft_id, ata_chapter_id) 
SELECT 'pro', 'B787', id FROM ata_chapters
ON CONFLICT (plan_id, aircraft_id, ata_chapter_id) DO NOTHING;

INSERT INTO plan_entitlements (plan_id, aircraft_id, ata_chapter_id) 
SELECT 'enterprise', 'B787', id FROM ata_chapters
ON CONFLICT (plan_id, aircraft_id, ata_chapter_id) DO NOTHING;

-- Create demo organization
INSERT INTO organizations (id, name, slug, subscription_plan, subscription_status, max_users)
VALUES (
    '00000000-0000-0000-0000-000000000001',
    'Demo Organization',
    'demo',
    'pro',
    'active',
    50
)
ON CONFLICT (id) DO NOTHING;

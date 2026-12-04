-- ==============================================================================
-- Hla Hla Lay (လှလှလေး) — Phase 2 Database Evolution Script
-- PostgreSQL 16+ / PostGIS 3.4+ / Supabase Compatible
-- ==============================================================================

-- 1. Standardized 10 Portfolio Categories
CREATE TABLE IF NOT EXISTS portfolio_categories (
    id VARCHAR(50) PRIMARY KEY,
    name_my VARCHAR(100) NOT NULL,
    name_en VARCHAR(100) NOT NULL,
    description_my TEXT NOT NULL,
    description_en TEXT,
    sort_order INT DEFAULT 0
);

-- Seed the 10 Standardized Categories
INSERT INTO portfolio_categories (id, name_my, name_en, description_my, description_en, sort_order)
VALUES
    ('bridal', 'သတို့သမီး မိတ်ကပ်', 'Bridal Makeup', 'မင်္ဂလာအခမ်းအနားကြီးများအတွက် သတို့သမီး မိတ်ကပ်', 'Luxury bridal hair and makeup artistry for wedding ceremonies', 1),
    ('pre_wedding', 'မင်္ဂလာဦးဓာတ်ပုံရိုက် မိတ်ကပ်', 'Pre-Wedding Makeup', 'မင်္ဂလာမတိုင်မီ စတူဒီယိုနှင့် အပြင်ထွက် ဓာတ်ပုံရိုက် မိတ်ကပ်', 'Pre-wedding studio and outdoor photoshoot beauty', 2),
    ('engagement', 'စေ့စပ်ပွဲ မိတ်ကပ်', 'Engagement Makeup', 'စေ့စပ်မင်္ဂလာ အခမ်းအနားများအတွက် သေသပ်လှပသော မိတ်ကပ်', 'Classic engagement and betrothal styling', 3),
    ('party', 'ပွဲတက် မိတ်ကပ်', 'Party Makeup', 'ညစာစားပွဲနှင့် ပါတီပွဲတက် အလှမိတ်ကပ်', 'Glamorous party and evening makeup', 4),
    ('natural', 'သဘာဝ မိတ်ကပ်', 'Natural Makeup', 'သဘာဝဆန်ဆန် နေ့စဉ်နှင့် ပေါ့ပေါ့ပါးပါး အလှ', 'Fresh, natural and everyday glow', 5),
    ('soft_glam', 'ဆော့ဖ်ဂလမ် မိတ်ကပ်', 'Soft Glam', 'နူးညံ့ညင်သာပြီး ဆွဲဆောင်မှုရှိသော ဆော့ဖ်ဂလမ် မိတ်ကပ်', 'Refined soft glam for modern elegance', 6),
    ('traditional', 'မြန်မာ့ရိုးရာ မိတ်ကပ်', 'Traditional Makeup', 'မြန်မာ့ရိုးရာ မင်္ဂလာဝတ်စုံနှင့် လိုက်ဖက်သော မိတ်ကပ်နှင့် ဆံထုံး', 'Authentic Myanmar traditional hair and makeup', 7),
    ('editorial', 'ဖက်ရှင် မဂ္ဂဇင်း မိတ်ကပ်', 'Editorial Makeup', 'မဂ္ဂဇင်းနှင့် ဖက်ရှင်ရှိုး ကင်မရာမိတ်ကပ်', 'High-fashion editorial and runway makeup', 8),
    ('graduation', 'ဘွဲ့နှင်းသဘင် မိတ်ကပ်', 'Graduation Makeup', 'ဘွဲ့ယူအခမ်းအနားနှင့် အမှတ်တရ ဓာတ်ပုံရိုက် မိတ်ကပ်', 'Polished graduation ceremony look', 9),
    ('other', 'အခြား မိတ်ကပ်', 'Other', 'အထူးပြုပြင်ဆင်မှု အခြားမိတ်ကပ်များ', 'Other custom makeup styles', 10)
ON CONFLICT (id) DO NOTHING;

-- 2. Alter Artist Profiles to add status and cover photo
ALTER TABLE artist_profiles 
    ADD COLUMN IF NOT EXISTS status VARCHAR(25) DEFAULT 'PENDING_REVIEW'
        CHECK (status IN ('DRAFT', 'PENDING_REVIEW', 'NEEDS_MORE_INFORMATION', 'APPROVED', 'REJECTED', 'SUSPENDED')),
    ADD COLUMN IF NOT EXISTS cover_photo_url TEXT;

-- 3. Artist Applications Table (Administrative Review & Identity Verification)
CREATE TABLE IF NOT EXISTS artist_applications (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    artist_id UUID NOT NULL REFERENCES artist_profiles(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    status VARCHAR(25) NOT NULL DEFAULT 'PENDING_REVIEW'
        CHECK (status IN ('DRAFT', 'PENDING_REVIEW', 'NEEDS_MORE_INFORMATION', 'APPROVED', 'REJECTED', 'SUSPENDED')),
    nrc_or_id_document_url TEXT NOT NULL,
    submitted_experience_years INT NOT NULL,
    portfolio_sample_urls TEXT,
    admin_reviewer_id UUID REFERENCES users(id),
    admin_decision_notes TEXT,
    submitted_at TIMESTAMPTZ DEFAULT NOW(),
    reviewed_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_applications_status ON artist_applications (status, submitted_at DESC);
CREATE INDEX IF NOT EXISTS idx_applications_artist ON artist_applications (artist_id);

-- 4. Artist Social Media Links Table
CREATE TABLE IF NOT EXISTS artist_social_links (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    artist_id UUID NOT NULL REFERENCES artist_profiles(id) ON DELETE CASCADE,
    platform VARCHAR(20) NOT NULL 
        CHECK (platform IN ('INSTAGRAM', 'FACEBOOK', 'TIKTOK', 'YOUTUBE', 'WEBSITE', 'OTHER')),
    url TEXT NOT NULL,
    display_name VARCHAR(100),
    is_verified BOOLEAN DEFAULT FALSE, -- Must default to FALSE until verified by admin
    sort_order INT DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_social_links_artist ON artist_social_links (artist_id, sort_order);

-- 5. Artist Portfolio Photos (Single Unified Portfolio System)
CREATE TABLE IF NOT EXISTS artist_portfolio_photos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    artist_id UUID NOT NULL REFERENCES artist_profiles(id) ON DELETE CASCADE,
    category_id VARCHAR(50) NOT NULL REFERENCES portfolio_categories(id),
    media_url TEXT NOT NULL,
    thumbnail_url TEXT,
    caption_my VARCHAR(255),
    caption_en VARCHAR(255),
    service_tags TEXT,
    is_client_photo BOOLEAN DEFAULT TRUE,
    client_id UUID REFERENCES users(id),
    booking_id UUID REFERENCES booking_requests(id),
    is_public BOOLEAN DEFAULT FALSE, -- Must default to FALSE for client photos until consent approved
    is_featured BOOLEAN DEFAULT FALSE,
    sort_order INT DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_portfolio_public ON artist_portfolio_photos (artist_id, category_id) WHERE is_public = TRUE;
CREATE INDEX IF NOT EXISTS idx_portfolio_artist ON artist_portfolio_photos (artist_id);

-- 6. Client Photo Privacy Consents (Mandatory Privacy Audit Record)
CREATE TABLE IF NOT EXISTS portfolio_photo_consents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    photo_id UUID NOT NULL REFERENCES artist_portfolio_photos(id) ON DELETE CASCADE,
    artist_id UUID NOT NULL REFERENCES artist_profiles(id),
    client_id UUID NOT NULL REFERENCES users(id),
    booking_id UUID REFERENCES booking_requests(id),
    consent_status VARCHAR(25) NOT NULL DEFAULT 'PENDING'
        CHECK (consent_status IN ('PENDING', 'APPROVED', 'REJECTED', 'REVOKED')),
    consent_version VARCHAR(20) DEFAULT 'v1.0-2026',
    policy_reference TEXT DEFAULT 'Myanmar Beauty & Client Image Privacy Policy 2026',
    secure_token VARCHAR(64) UNIQUE,
    requested_at TIMESTAMPTZ DEFAULT NOW(),
    responded_at TIMESTAMPTZ,
    revoked_at TIMESTAMPTZ,
    revocation_reason TEXT
);

CREATE INDEX IF NOT EXISTS idx_consents_client ON portfolio_photo_consents (client_id, consent_status);
CREATE INDEX IF NOT EXISTS idx_consents_photo ON portfolio_photo_consents (photo_id);
CREATE INDEX IF NOT EXISTS idx_consents_token ON portfolio_photo_consents (secure_token);

-- 7. Audit Logs Table (Administrative Decisions & Consent Revocations)
CREATE TABLE IF NOT EXISTS audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_user_id UUID NOT NULL REFERENCES users(id),
    action VARCHAR(50) NOT NULL,
    target_type VARCHAR(50) NOT NULL,
    target_id VARCHAR(100) NOT NULL,
    details TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_target ON audit_logs (target_type, target_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_actor ON audit_logs (actor_user_id, created_at DESC);

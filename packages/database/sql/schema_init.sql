-- ==============================================================================
-- Hla Hla Lay (လှလှလေး) — PostgreSQL with PostGIS Initial Schema DDL
-- Compatible with PostgreSQL 16+ / PostGIS 3.4+ / Supabase SQL Editor
-- ==============================================================================

-- 1. Enable Required Extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "postgis";

-- 2. Official Myanmar Administrative Locations (MIMU Standard Hierarchy)
CREATE TABLE IF NOT EXISTS locations_myanmar (
    pcode VARCHAR(15) PRIMARY KEY,
    name_my VARCHAR(100) NOT NULL,
    name_en VARCHAR(100) NOT NULL,
    region_pcode VARCHAR(10) NOT NULL,
    region_my VARCHAR(100) NOT NULL,
    region_en VARCHAR(100) NOT NULL,
    latitude NUMERIC(10, 7) NOT NULL,
    longitude NUMERIC(10, 7) NOT NULL,
    geom_center GEOGRAPHY(Point, 4326) NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_locations_geom ON locations_myanmar USING GIST (geom_center);
CREATE INDEX IF NOT EXISTS idx_locations_region ON locations_myanmar (region_pcode);

-- 3. Core Users Table (Authoritative Application Identity)
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    supabase_auth_id UUID UNIQUE NOT NULL,
    phone_number VARCHAR(25) UNIQUE,
    email VARCHAR(255) UNIQUE,
    full_name VARCHAR(150) NOT NULL,
    avatar_url TEXT,
    preferred_locale VARCHAR(5) DEFAULT 'my',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- 4. User Roles (Multi-Role Support: One account can be Client, Artist, Admin)
CREATE TABLE IF NOT EXISTS user_roles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role VARCHAR(20) NOT NULL CHECK (role IN ('CLIENT', 'ARTIST', 'ADMIN')),
    is_active BOOLEAN DEFAULT TRUE,
    granted_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT uq_user_role UNIQUE (user_id, role)
);

CREATE INDEX IF NOT EXISTS idx_user_roles_user ON user_roles(user_id);

-- 5. Artist Profiles (Private Business Workspace)
CREATE TABLE IF NOT EXISTS artist_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID UNIQUE NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    business_name VARCHAR(150) NOT NULL,
    slug VARCHAR(150) UNIQUE NOT NULL,
    bio_my TEXT NOT NULL,
    bio_en TEXT,
    experience_years INT DEFAULT 1 CHECK (experience_years >= 0),
    township_pcode VARCHAR(15) NOT NULL REFERENCES locations_myanmar(pcode),
    studio_address TEXT,
    geom_location GEOGRAPHY(Point, 4326) NOT NULL,
    travels_to_client BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    is_sample BOOLEAN DEFAULT FALSE, -- Explicit flag for demonstration profiles
    rating_average NUMERIC(3, 2) DEFAULT 0.00,
    total_reviews INT DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_artists_geom ON artist_profiles USING GIST (geom_location);
CREATE INDEX IF NOT EXISTS idx_artists_pcode ON artist_profiles(township_pcode);
CREATE INDEX IF NOT EXISTS idx_artists_rating ON artist_profiles(rating_average DESC);

-- 6. Service Categories
CREATE TABLE IF NOT EXISTS service_categories (
    id VARCHAR(50) PRIMARY KEY,
    name_my VARCHAR(100) NOT NULL,
    name_en VARCHAR(100) NOT NULL,
    description_my TEXT NOT NULL,
    description_en TEXT,
    icon_name VARCHAR(50) DEFAULT 'sparkles',
    sort_order INT DEFAULT 0
);

-- 7. Artist Services Catalog (Strict Artist Isolation)
CREATE TABLE IF NOT EXISTS services (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    artist_id UUID NOT NULL REFERENCES artist_profiles(id) ON DELETE CASCADE,
    category_id VARCHAR(50) NOT NULL REFERENCES service_categories(id),
    title_my VARCHAR(150) NOT NULL,
    title_en VARCHAR(150),
    description_my TEXT NOT NULL,
    description_en TEXT,
    price_mmk NUMERIC(12, 2) NOT NULL CHECK (price_mmk >= 0),
    duration_minutes INT NOT NULL CHECK (duration_minutes > 0),
    includes_hair BOOLEAN DEFAULT TRUE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_services_artist ON services(artist_id);
CREATE INDEX IF NOT EXISTS idx_services_category ON services(category_id, is_active);

-- 8. Portfolio Media
CREATE TABLE IF NOT EXISTS portfolio_media (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    artist_id UUID NOT NULL REFERENCES artist_profiles(id) ON DELETE CASCADE,
    category_id VARCHAR(50) REFERENCES service_categories(id),
    media_url TEXT NOT NULL,
    thumbnail_url TEXT,
    caption_my VARCHAR(255),
    caption_en VARCHAR(255),
    is_featured BOOLEAN DEFAULT FALSE,
    sort_order INT DEFAULT 0,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_portfolio_artist ON portfolio_media(artist_id);

-- 9. Booking Requests (Appointment Lifecycle)
CREATE TABLE IF NOT EXISTS booking_requests (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    client_id UUID NOT NULL REFERENCES users(id),
    artist_id UUID NOT NULL REFERENCES artist_profiles(id),
    service_id UUID NOT NULL REFERENCES services(id),
    appointment_date DATE NOT NULL,
    start_time TIME NOT NULL,
    status VARCHAR(25) NOT NULL DEFAULT 'REQUESTED' 
        CHECK (status IN ('REQUESTED', 'ACCEPTED', 'REJECTED', 'CONFIRMED', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED')),
    total_amount_mmk NUMERIC(12, 2) NOT NULL,
    venue_type VARCHAR(20) NOT NULL CHECK (venue_type IN ('STUDIO', 'CLIENT_VENUE')),
    venue_address TEXT NOT NULL,
    client_notes TEXT,
    artist_response TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_bookings_artist_date ON booking_requests(artist_id, appointment_date);
CREATE INDEX IF NOT EXISTS idx_bookings_client ON booking_requests(client_id);
CREATE INDEX IF NOT EXISTS idx_bookings_status ON booking_requests(status);

-- 10. Manual Payment Records (Phase 1 Payment-Ready Architecture)
CREATE TABLE IF NOT EXISTS manual_payment_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    booking_id UUID NOT NULL REFERENCES booking_requests(id) ON DELETE CASCADE,
    amount_mmk NUMERIC(12, 2) NOT NULL,
    payment_type VARCHAR(20) NOT NULL CHECK (payment_type IN ('DEPOSIT', 'FULL_PAYMENT')),
    payment_status VARCHAR(25) NOT NULL DEFAULT 'PENDING'
        CHECK (payment_status IN ('PENDING', 'MANUALLY_RECORDED', 'CONFIRMED', 'WAIVED', 'REFUNDED')),
    payment_method VARCHAR(30) NOT NULL 
        CHECK (payment_method IN ('MANUAL_CASH_ON_DAY', 'MANUAL_KBZPAY_TRANSFER', 'MANUAL_WAVEPAY_TRANSFER', 'MANUAL_AYAPAY_TRANSFER', 'MANUAL_CBPAY_TRANSFER')),
    transaction_ref VARCHAR(100),
    notes TEXT,
    recorded_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_payments_booking ON manual_payment_records(booking_id);

-- 11. Client Reviews (Verified post-completion only)
CREATE TABLE IF NOT EXISTS reviews (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    booking_id UUID UNIQUE NOT NULL REFERENCES booking_requests(id) ON DELETE CASCADE,
    client_id UUID NOT NULL REFERENCES users(id),
    artist_id UUID NOT NULL REFERENCES artist_profiles(id),
    rating INT NOT NULL CHECK (rating >= 1 AND rating <= 5),
    comment_my TEXT NOT NULL,
    comment_en TEXT,
    is_published BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_reviews_artist ON reviews(artist_id, rating);

-- ==============================================================================
-- VERIFIABLE SEED DATA (MIMU Administrative Hierarchy & Standard Categories)
-- ==============================================================================

-- Insert Official Myanmar Administrative Locations
INSERT INTO locations_myanmar (pcode, name_my, name_en, region_pcode, region_my, region_en, latitude, longitude, geom_center)
VALUES 
    -- Yangon Region Townships (MIMU MMR013)
    ('MMR013006', 'ဗဟန်း', 'Bahan', 'MMR013', 'ရန်ကုန်တိုင်းဒေသကြီး', 'Yangon Region', 16.8152, 96.1558, ST_SetSRID(ST_MakePoint(96.1558, 16.8152), 4326)::geography),
    ('MMR013007', 'ဒဂုံ', 'Dagon', 'MMR013', 'ရန်ကုန်တိုင်းဒေသကြီး', 'Yangon Region', 16.7972, 96.1465, ST_SetSRID(ST_MakePoint(96.1465, 16.7972), 4326)::geography),
    ('MMR013009', 'ကမာရွတ်', 'Kamayut', 'MMR013', 'ရန်ကုန်တိုင်းဒေသကြီး', 'Yangon Region', 16.8286, 96.1294, ST_SetSRID(ST_MakePoint(96.1294, 16.8286), 4326)::geography),
    ('MMR013014', 'စမ်းချောင်း', 'Sanchaung', 'MMR013', 'ရန်ကုန်တိုင်းဒေသကြီး', 'Yangon Region', 16.8042, 96.1328, ST_SetSRID(ST_MakePoint(96.1328, 16.8042), 4326)::geography),
    ('MMR013010', 'ကျောက်တံတား', 'Kyauktada', 'MMR013', 'ရန်ကုန်တိုင်းဒေသကြီး', 'Yangon Region', 16.7731, 96.1594, ST_SetSRID(ST_MakePoint(96.1594, 16.7731), 4326)::geography),
    ('MMR013025', 'ရန်းကင်း', 'Yankin', 'MMR013', 'ရန်ကုန်တိုင်းဒေသကြီး', 'Yangon Region', 16.8361, 96.1667, ST_SetSRID(ST_MakePoint(96.1667, 16.8361), 4326)::geography),
    ('MMR013012', 'မရမ်းကုန်း', 'Mayangone', 'MMR013', 'ရန်ကုန်တိုင်းဒေသကြီး', 'Yangon Region', 16.8732, 96.1458, ST_SetSRID(ST_MakePoint(96.1458, 16.8732), 4326)::geography),
    ('MMR013008', 'လှိုင်', 'Hlaing', 'MMR013', 'ရန်ကုန်တိုင်းဒေသကြီး', 'Yangon Region', 16.8486, 96.1264, ST_SetSRID(ST_MakePoint(96.1264, 16.8486), 4326)::geography),

    -- Mandalay Region Townships (MIMU MMR004)
    ('MMR004001', 'ချမ်းအေးသာစံ', 'Chanayethazan', 'MMR004', 'မန္တလေးတိုင်းဒေသကြီး', 'Mandalay Region', 21.9750, 96.0833, ST_SetSRID(ST_MakePoint(96.0833, 21.9750), 4326)::geography),
    ('MMR004002', 'မဟာအောင်မြေ', 'Mahaaungmye', 'MMR004', 'မန္တလေးတိုင်းဒေသကြီး', 'Mandalay Region', 21.9542, 96.0825, ST_SetSRID(ST_MakePoint(96.0825, 21.9542), 4326)::geography),
    ('MMR004003', 'ချမ်းမြသာစည်', 'Chanmyathazi', 'MMR004', 'မန္တလေးတိုင်းဒေသကြီး', 'Mandalay Region', 21.9286, 96.0911, ST_SetSRID(ST_MakePoint(96.0911, 21.9286), 4326)::geography),

    -- Naypyidaw Union Territory (MIMU MMR018)
    ('MMR018001', 'ဇမ္ဗူသီရိ', 'Zabuthiri', 'MMR018', 'နေပြည်တော် ပြည်ထောင်စုနယ်မြေ', 'Naypyidaw Union Territory', 19.7450, 96.1297, ST_SetSRID(ST_MakePoint(96.1297, 19.7450), 4326)::geography),
    ('MMR018002', 'ဥတ္တရသီရိ', 'Ottarathiri', 'MMR018', 'နေပြည်တော် ပြည်ထောင်စုနယ်မြေ', 'Naypyidaw Union Territory', 19.8211, 96.1412, ST_SetSRID(ST_MakePoint(96.1412, 19.8211), 4326)::geography),

    -- Shan State (MIMU MMR014)
    ('MMR014001', 'တောင်ကြီး', 'Taunggyi', 'MMR014', 'ရှမ်းပြည်နယ်', 'Shan State', 20.7833, 97.0333, ST_SetSRID(ST_MakePoint(97.0333, 20.7833), 4326)::geography)
ON CONFLICT (pcode) DO NOTHING;

-- Insert Standard Service Categories
INSERT INTO service_categories (id, name_my, name_en, description_my, description_en, icon_name, sort_order)
VALUES
    ('bridal', 'သတို့သမီး မိတ်ကပ်', 'Bridal Makeup', 'မင်္ဂလာအခမ်းအနားကြီးများအတွက် ပြည့်စုံသေသပ်လှပသော သတို့သမီး အလှပြင်ဆင်မှု', 'Complete luxury bridal makeup and styling for wedding celebrations', 'heart', 1),
    ('traditional_wedding', 'ရိုးရာ မင်္ဂလာဆောင်', 'Traditional Myanmar Wedding', 'မြန်မာ့ရိုးရာ မင်္ဂလာဝတ်စုံနှင့် အထူးလိုက်ဖက်ညီသော မိတ်ကပ်နှင့် ဆံထုံးဒီဇိုင်း', 'Authentic Myanmar traditional wedding makeup and classic floral hair arrangement', 'crown', 2),
    ('event_party', 'ပွဲတက် မိတ်ကပ်', 'Event & Evening Glam', 'ညစာစားပွဲ၊ မွေးနေ့ပွဲနှင့် အခမ်းအနားပွဲများအတွက် ထင်ပေါ်လှပသော မိတ်ကပ်', 'Sophisticated evening glam for galas, dinners, and special occasions', 'sparkles', 3),
    ('photoshoot', 'ဓာတ်ပုံရိုက် / ဖက်ရှင်', 'Photoshoot & Editorial', 'ကင်မရာနှင့် အလင်းအမှောင်တွင် အပြစ်အနာအဆာကင်းစင်သော စတူဒီယို မိတ်ကပ်', 'High-definition flawless finish optimized for professional camera lenses and studio lighting', 'camera', 4),
    ('daily_glam', 'နေ့စဉ်လှပ သဘာဝမိတ်ကပ်', 'Natural & Daily Glow', 'ပေါ့ပါးလန်းဆန်းပြီး သဘာဝအတိုင်းလှပစေသော အလှမိတ်ကပ်', 'Lightweight, radiant natural glow for day engagements and casual events', 'sun', 5),
    ('masterclass', 'မိတ်ကပ်သင်တန်း', 'Masterclass & Training', 'မိတ်ကပ်အခြေခံမှ ပရော်ဖက်ရှင်နယ်အဆင့်အထိ သီးသန့်လေ့ကျင့်သင်ကြားပေးခြင်း', 'One-on-one professional beauty mentorship and technique masterclasses', 'book-open', 6)
ON CONFLICT (id) DO NOTHING;

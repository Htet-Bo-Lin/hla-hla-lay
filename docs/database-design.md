# Hla Hla Lay (လှလှလေး) — Database Design Specification

**Database Engine:** PostgreSQL 16+ with PostGIS 3.4+ Extension  
**ORM:** SQLAlchemy 2.0 (Declarative Base with Mapped Types)  
**Migration Tool:** Alembic  
**Coordinate Reference System:** WGS 84 (EPSG:4326) / Geography Spherical  

---

## 1. Entity-Relationship Overview

```
 [locations_myanmar]
       ▲
       │ (township_pcode)
       │
 ┌─────────────┐ 1       N ┌─────────────┐
 │    users    ├───────────┤ user_roles  │
 └──────┬──────┘           └─────────────┘
        │ 1
        │
        │ 1
 ┌──────▼──────────────┐ 1       N ┌─────────────────────┐
 │   artist_profiles   ├───────────┤   services          │
 └──────┬──────────────┘           └──────────┬──────────┘
        │ 1                                   │ 1
        │                                     │
        ├──────────────────────────┐          │
        │ 1                        │ 1        │
        ▼ N                        ▼ N        │
 ┌─────────────────────┐    ┌─────────────────▼───┐
 │   portfolio_media   │    │  booking_requests   │
 └─────────────────────┘    └──────┬──────────────┘
                                   │ 1
                                   ├──────────────────────────┐
                                   │ 1                        │ 1
                                   ▼ N                        ▼ 1
                            ┌─────────────────────┐    ┌──────────────┐
                            │manual_payment_record│    │   reviews    │
                            └─────────────────────┘    └──────────────┘
```

---

## 2. Table Specifications & Data Dictionaries

### 2.1 `locations_myanmar` (Verifiable Administrative Seed Data)
Stores MIMU-aligned administrative data for Myanmar states, regions, and townships.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `pcode` | VARCHAR(15) | PRIMARY KEY | MIMU official township code (e.g., `MMR013006`) |
| `name_my` | VARCHAR(100) | NOT NULL | Township name in Burmese Unicode (e.g., `ဗဟန်း`) |
| `name_en` | VARCHAR(100) | NOT NULL | Township name in English (e.g., `Bahan`) |
| `region_pcode`| VARCHAR(10) | NOT NULL | State/Region code (e.g., `MMR013`) |
| `region_my` | VARCHAR(100) | NOT NULL | State/Region in Burmese (e.g., `ရန်ကုန်တိုင်းဒေသကြီး`) |
| `region_en` | VARCHAR(100) | NOT NULL | State/Region in English (e.g., `Yangon Region`) |
| `latitude` | NUMERIC(10, 7) | NOT NULL | Township center latitude |
| `longitude` | NUMERIC(10, 7) | NOT NULL | Township center longitude |
| `geom_center` | GEOGRAPHY(Point, 4326) | NOT NULL | PostGIS spatial point for distance calculations |

### 2.2 `users` (Core Identity & Profile)
Authoritative user identity mapping to Supabase Auth.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Internal primary key |
| `supabase_auth_id` | UUID | UNIQUE, NOT NULL | Foreign key reference to Supabase Auth `auth.users.id` |
| `phone_number` | VARCHAR(25) | UNIQUE, NULLABLE | Myanmar mobile number (e.g., `+959...`) |
| `email` | VARCHAR(255) | UNIQUE, NULLABLE | Contact email address |
| `full_name` | VARCHAR(150) | NOT NULL | Display name |
| `avatar_url` | TEXT | NULLABLE | Supabase Storage public asset URL |
| `preferred_locale`| VARCHAR(5) | DEFAULT 'my' | User language preference ('my' or 'en') |
| `created_at` | TIMESTAMPTZ | DEFAULT NOW() | Record creation timestamp |
| `updated_at` | TIMESTAMPTZ | DEFAULT NOW() | Record update timestamp |

### 2.3 `user_roles` (Multi-Role Support)
Enables one account to hold client, artist, and admin capabilities.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Unique role assignment ID |
| `user_id` | UUID | NOT NULL, FK(`users.id` ON DELETE CASCADE) | User reference |
| `role` | VARCHAR(20) | NOT NULL | Enum: `CLIENT`, `ARTIST`, `ADMIN` |
| `is_active` | BOOLEAN | DEFAULT TRUE | Role status flag |
| `granted_at` | TIMESTAMPTZ | DEFAULT NOW() | Role grant timestamp |

### 2.4 `artist_profiles` (Business Workspace)
Private workspace profile containing business settings and PostGIS coordinates.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Artist business ID |
| `user_id` | UUID | UNIQUE, NOT NULL, FK(`users.id` ON DELETE CASCADE) | Owner user account |
| `business_name` | VARCHAR(150) | NOT NULL | Brand or studio name (Burmese/English) |
| `slug` | VARCHAR(150) | UNIQUE, NOT NULL | SEO-friendly URL slug |
| `bio_my` | TEXT | NOT NULL | Professional biography in Burmese |
| `bio_en` | TEXT | NULLABLE | Professional biography in English |
| `experience_years`| INT | DEFAULT 1 | Years of professional experience |
| `township_pcode` | VARCHAR(15) | NOT NULL, FK(`locations_myanmar.pcode`) | Primary base township |
| `studio_address` | TEXT | NULLABLE | Physical studio address in Myanmar |
| `geom_location` | GEOGRAPHY(Point, 4326) | NOT NULL | Spatial location of studio/base |
| `travels_to_client`| BOOLEAN | DEFAULT TRUE | Can travel to client venue/bridal suite |
| `is_verified` | BOOLEAN | DEFAULT FALSE | Official verification badge status |
| `is_sample` | BOOLEAN | DEFAULT FALSE | Explicit demonstration data flag |
| `rating_average` | NUMERIC(3, 2) | DEFAULT 0.00 | Computed average rating |
| `total_reviews` | INT | DEFAULT 0 | Count of verified reviews |

### 2.5 `service_categories`
Master categories for beauty and makeup services.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | VARCHAR(50) | PRIMARY KEY | Category code (e.g., `bridal`, `traditional_wedding`) |
| `name_my` | VARCHAR(100) | NOT NULL | Burmese name (e.g., `သတို့သမီး မိတ်ကပ်`) |
| `name_en` | VARCHAR(100) | NOT NULL | English name (e.g., `Bridal Makeup`) |
| `description_my` | TEXT | NOT NULL | Burmese category description |
| `sort_order` | INT | DEFAULT 0 | Display priority |

### 2.6 `services` (Artist Service Catalog)
Services offered by each individual makeup artist.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Unique service ID |
| `artist_id` | UUID | NOT NULL, FK(`artist_profiles.id` ON DELETE CASCADE) | Artist owner |
| `category_id` | VARCHAR(50) | NOT NULL, FK(`service_categories.id`) | Service category |
| `title_my` | VARCHAR(150) | NOT NULL | Service title in Burmese |
| `title_en` | VARCHAR(150) | NULLABLE | Service title in English |
| `price_mmk` | NUMERIC(12, 2)| NOT NULL | Service fee in Myanmar Kyat |
| `duration_minutes`| INT | NOT NULL | Estimated time in minutes |
| `includes_hair` | BOOLEAN | DEFAULT TRUE | Includes hairstyling package |
| `is_active` | BOOLEAN | DEFAULT TRUE | Currently bookable |

### 2.7 `portfolio_media` (Artist Lookbook)
High-resolution images and videos showcasing artist craftsmanship.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Media item ID |
| `artist_id` | UUID | NOT NULL, FK(`artist_profiles.id` ON DELETE CASCADE) | Owning artist |
| `category_id` | VARCHAR(50) | NOT NULL, FK(`service_categories.id`) | Tagged makeup style |
| `media_url` | TEXT | NOT NULL | High-resolution Supabase Storage URL |
| `thumbnail_url` | TEXT | NULLABLE | Optimized thumbnail URL |
| `caption_my` | VARCHAR(255) | NULLABLE | Image description in Burmese |
| `is_featured` | BOOLEAN | DEFAULT FALSE | Highlighted on artist profile header |
| `sort_order` | INT | DEFAULT 0 | Gallery display order |

### 2.8 `booking_requests` (Appointment Lifecycle)
Core appointment transaction entity.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Booking tracking reference |
| `client_id` | UUID | NOT NULL, FK(`users.id`) | Requesting client |
| `artist_id` | UUID | NOT NULL, FK(`artist_profiles.id`) | Target artist |
| `service_id` | UUID | NOT NULL, FK(`services.id`) | Selected service package |
| `appointment_date`| DATE | NOT NULL | Booking date (Asia/Yangon) |
| `start_time` | TIME | NOT NULL | Scheduled start time |
| `status` | VARCHAR(25) | DEFAULT 'REQUESTED' | Enum: `REQUESTED`, `ACCEPTED`, `REJECTED`, `CONFIRMED`, `IN_PROGRESS`, `COMPLETED`, `CANCELLED` |
| `total_amount_mmk`| NUMERIC(12, 2)| NOT NULL | Total amount agreed in MMK |
| `venue_type` | VARCHAR(20) | NOT NULL | `STUDIO` or `CLIENT_VENUE` |
| `venue_address` | TEXT | NOT NULL | Detailed location in Myanmar |
| `client_notes` | TEXT | NULLABLE | Special requests / skin tone details |
| `artist_response` | TEXT | NULLABLE | Reason or notes provided by artist |

### 2.9 `manual_payment_records` (Phase 1 Payment-Ready Architecture)
Manual payment tracking supporting Phase 1 operational needs.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Payment log ID |
| `booking_id` | UUID | NOT NULL, FK(`booking_requests.id` ON DELETE CASCADE) | Associated booking |
| `amount_mmk` | NUMERIC(12, 2)| NOT NULL | Amount in MMK |
| `payment_type` | VARCHAR(20) | NOT NULL | `DEPOSIT` or `FULL_PAYMENT` |
| `payment_status` | VARCHAR(25) | DEFAULT 'PENDING' | `PENDING`, `MANUALLY_RECORDED`, `CONFIRMED`, `WAIVED`, `REFUNDED` |
| `payment_method` | VARCHAR(30) | NOT NULL | `MANUAL_CASH_ON_DAY`, `MANUAL_KBZPAY_TRANSFER`, `MANUAL_WAVEPAY_TRANSFER`, `MANUAL_AYAPAY_TRANSFER` |
| `transaction_ref`| VARCHAR(100) | NULLABLE | User-submitted screenshot or mobile transaction ID |
| `notes` | TEXT | NULLABLE | Verification memo by artist or admin |
| `recorded_at` | TIMESTAMPTZ | DEFAULT NOW() | Timestamp |

---

## 3. Spatial & Relational Indexing Strategy

```sql
-- 1. PostGIS Spatial Index on locations and artist coordinates
CREATE INDEX idx_locations_geom ON locations_myanmar USING GIST (geom_center);
CREATE INDEX idx_artists_geom ON artist_profiles USING GIST (geom_location);

-- 2. Tenant isolation indexing
CREATE INDEX idx_services_artist ON services (artist_id);
CREATE INDEX idx_portfolio_artist ON portfolio_media (artist_id);
CREATE INDEX idx_bookings_artist_date ON booking_requests (artist_id, appointment_date);
CREATE INDEX idx_bookings_client ON booking_requests (client_id);

-- 3. Search and filtering optimization
CREATE INDEX idx_artists_pcode ON artist_profiles (township_pcode);
CREATE INDEX idx_artists_rating ON artist_profiles (rating_average DESC);
CREATE INDEX idx_services_category ON services (category_id, is_active);
```

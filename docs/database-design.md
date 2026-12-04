# Hla Hla Lay (လှလှလေး) — Database Design Specification

**Database Engine:** PostgreSQL 16+ with PostGIS 3.4+ Extension  
**ORM:** SQLAlchemy 2.0 (Declarative Base with Mapped Types)  
**Migration Tool:** Alembic  
**Coordinate Reference System:** WGS 84 (EPSG:4326) / Geography Spherical  
**Architecture Version:** 2.0.0 (Unified Portfolio & Consent Engine)  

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
 │ artist_applications │    │  booking_requests   │
 └─────────────────────┘    └──────┬──────────────┘
        │ 1                        │ 1
        ▼ N                        ├──────────────────────────┐
 ┌─────────────────────┐           │ 1                        │ 1
 │ artist_social_links │           ▼ N                        ▼ 1
 └─────────────────────┘    ┌─────────────────────┐    ┌──────────────┐
        │ 1                 │manual_payment_record│    │   reviews    │
        ▼ N                 └─────────────────────┘    └──────────────┘
 ┌─────────────────────────┐
 │ artist_portfolio_photos ├──────────────┐
 └─────────────┬───────────┘              │
               │ 1                        │ N
               ▼ 1..N                     ▼ 1
 ┌─────────────────────────┐    ┌──────────────────────┐
 │portfolio_photo_consents │    │ portfolio_categories │
 └─────────────────────────┘    └──────────────────────┘
               │ 1
               ▼ N
 ┌─────────────────────────┐
 │       audit_logs        │
 └─────────────────────────┘
```

---

## 2. Table Specifications & Data Dictionaries

### 2.1 `artist_profiles` (Extended for Phase 2 Status)
Contains business details, verified administrative location, and publication status.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Artist business ID |
| `user_id` | UUID | UNIQUE, NOT NULL, FK(`users.id` ON DELETE CASCADE) | Owner user account |
| `business_name` | VARCHAR(150) | NOT NULL | Brand or studio name |
| `slug` | VARCHAR(150) | UNIQUE, NOT NULL | SEO-friendly URL slug |
| `status` | VARCHAR(25) | DEFAULT 'PENDING_REVIEW' | `DRAFT`, `PENDING_REVIEW`, `NEEDS_MORE_INFORMATION`, `APPROVED`, `REJECTED`, `SUSPENDED` |
| `bio_my` | TEXT | NOT NULL | Professional biography in Burmese |
| `bio_en` | TEXT | NULLABLE | Professional biography in English |
| `experience_years`| INT | DEFAULT 1 | Years of professional experience |
| `township_pcode` | VARCHAR(15) | NOT NULL, FK(`locations_myanmar.pcode`) | Primary base township |
| `studio_address` | TEXT | NULLABLE | Physical studio address in Myanmar |
| `cover_photo_url`| TEXT | NULLABLE | Header banner image |
| `geom_location` | GEOGRAPHY(Point, 4326) | NOT NULL | Spatial location of studio/base |
| `travels_to_client`| BOOLEAN | DEFAULT TRUE | Can travel to client venue |
| `is_verified` | BOOLEAN | DEFAULT FALSE | Verified badge flag (set by admin) |
| `is_sample` | BOOLEAN | DEFAULT FALSE | Explicit demonstration data flag |
| `rating_average` | NUMERIC(3, 2) | DEFAULT 0.00 | Computed average rating |
| `total_reviews` | INT | DEFAULT 0 | Count of verified reviews |

### 2.2 `artist_applications` (Review Pipeline & Decision Audit)
Tracks the administrative onboarding and review workflow for artist studios.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Application ID |
| `artist_id` | UUID | NOT NULL, FK(`artist_profiles.id` ON DELETE CASCADE) | Target artist profile |
| `user_id` | UUID | NOT NULL, FK(`users.id` ON DELETE CASCADE) | Applicant user |
| `status` | VARCHAR(25) | DEFAULT 'PENDING_REVIEW' | `DRAFT`, `PENDING_REVIEW`, `NEEDS_MORE_INFORMATION`, `APPROVED`, `REJECTED`, `SUSPENDED` |
| `nrc_or_id_document_url`| TEXT | NOT NULL | Private document stored in secure bucket |
| `submitted_experience_years`| INT | NOT NULL | Claimed professional experience |
| `portfolio_sample_urls`| TEXT | NULLABLE | Links to external or submitted sample work |
| `admin_reviewer_id`| UUID | NULLABLE, FK(`users.id`) | Reviewing administrator |
| `admin_decision_notes`| TEXT | NULLABLE | Memo explaining approval, rejection, or info requested |
| `submitted_at` | TIMESTAMPTZ | DEFAULT NOW() | Timestamp of submission |
| `reviewed_at` | TIMESTAMPTZ | NULLABLE | Timestamp of admin decision |

### 2.3 `artist_social_links` (Social Profile Governance)
Stores verified and external social media links for makeup artists.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Social link ID |
| `artist_id` | UUID | NOT NULL, FK(`artist_profiles.id` ON DELETE CASCADE) | Owning artist |
| `platform` | VARCHAR(20) | NOT NULL | `INSTAGRAM`, `FACEBOOK`, `TIKTOK`, `YOUTUBE`, `WEBSITE`, `OTHER` |
| `url` | TEXT | NOT NULL | Validated profile URL |
| `display_name` | VARCHAR(100)| NULLABLE | Display handle (e.g. `@maythu_bridal`) |
| `is_verified` | BOOLEAN | DEFAULT FALSE | Default FALSE; set to TRUE only via admin check |
| `sort_order` | INT | DEFAULT 0 | Display priority order |

### 2.4 `portfolio_categories` (Canonical 10 Categories)
The 10 standardized portfolio categories for makeup styles.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | VARCHAR(50) | PRIMARY KEY | Taxonomy ID (e.g. `bridal`, `traditional`, `soft_glam`) |
| `name_my` | VARCHAR(100) | NOT NULL | Burmese name (e.g. `သတို့သမီး မိတ်ကပ်`) |
| `name_en` | VARCHAR(100) | NOT NULL | English name (e.g. `Bridal Makeup`) |
| `description_my` | TEXT | NOT NULL | Burmese description |
| `description_en` | TEXT | NULLABLE | English description |
| `sort_order` | INT | DEFAULT 0 | Display priority |

### 2.5 `artist_portfolio_photos` (Single Unified Portfolio System)
Replaces `portfolio_media` with a single, unified portfolio model managing privacy and client consent.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Photo ID |
| `artist_id` | UUID | NOT NULL, FK(`artist_profiles.id` ON DELETE CASCADE) | Owning artist |
| `category_id` | VARCHAR(50) | NOT NULL, FK(`portfolio_categories.id`) | Portfolio category |
| `media_url` | TEXT | NOT NULL | Supabase Storage URL (private by default for client photos) |
| `thumbnail_url` | TEXT | NULLABLE | Thumbnail URL |
| `caption_my` | VARCHAR(255)| NULLABLE | Burmese caption |
| `caption_en` | VARCHAR(255)| NULLABLE | English caption |
| `service_tags` | TEXT | NULLABLE | Tagged techniques or products |
| `is_client_photo`| BOOLEAN | DEFAULT TRUE | Indicates if photograph depicts an identifiable client |
| `client_id` | UUID | NULLABLE, FK(`users.id`) | Depicted client (if registered user) |
| `booking_id` | UUID | NULLABLE, FK(`booking_requests.id`) | Associated booking reference |
| `is_public` | BOOLEAN | DEFAULT FALSE | **Strict Privacy Rule:** Defaults to FALSE for client photos. Set to TRUE only upon explicit client approval. |
| `is_featured` | BOOLEAN | DEFAULT FALSE | Displayed on profile header |
| `sort_order` | INT | DEFAULT 0 | Gallery sort order |
| `created_at` | TIMESTAMPTZ | DEFAULT NOW() | Creation timestamp |

### 2.6 `portfolio_photo_consents` (Auditable Privacy Consent Record)
Mandatory privacy record enforcing that no identifiable client photograph is published without explicit client consent.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Consent transaction ID |
| `photo_id` | UUID | NOT NULL, FK(`artist_portfolio_photos.id` ON DELETE CASCADE) | Associated photo |
| `artist_id` | UUID | NOT NULL, FK(`artist_profiles.id`) | Requesting artist |
| `client_id` | UUID | NOT NULL, FK(`users.id`) | Depicted client (must match authenticated user) |
| `booking_id` | UUID | NULLABLE, FK(`booking_requests.id`) | Related booking |
| `consent_status` | VARCHAR(25) | DEFAULT 'PENDING' | `PENDING`, `APPROVED`, `REJECTED`, `REVOKED` |
| `consent_version`| VARCHAR(20) | DEFAULT 'v1.0-2026' | Consent policy version |
| `policy_reference`| TEXT | DEFAULT 'Myanmar Beauty Privacy Guidelines 2026' | Policy reference text |
| `secure_token` | VARCHAR(64) | UNIQUE, NULLABLE | Secure token for external consent without account |
| `requested_at` | TIMESTAMPTZ | DEFAULT NOW() | When artist requested consent |
| `responded_at` | TIMESTAMPTZ | NULLABLE | When client approved or rejected |
| `revoked_at` | TIMESTAMPTZ | NULLABLE | When client withdrew consent |
| `revocation_reason`| TEXT | NULLABLE | Client-provided withdrawal note |

### 2.7 `audit_logs` (Administrative & Security Audit Trail)
Immutable log of administrative reviews, approvals, rejections, and consent revocations.

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | UUID | PRIMARY KEY, DEFAULT gen_random_uuid() | Log ID |
| `actor_user_id`| UUID | NOT NULL, FK(`users.id`) | User performing action |
| `action` | VARCHAR(50) | NOT NULL | `ARTIST_APPROVED`, `ARTIST_REJECTED`, `ARTIST_INFO_REQUESTED`, `CONSENT_REVOKED`, etc. |
| `target_type` | VARCHAR(50) | NOT NULL | Entity type (`artist_application`, `portfolio_photo`, `consent`) |
| `target_id` | VARCHAR(100)| NOT NULL | ID of target entity |
| `details` | TEXT | NULLABLE | Action memo / state changes |
| `created_at` | TIMESTAMPTZ | DEFAULT NOW() | Timestamp |

---

## 3. Spatial & Tenant Security Indexes

```sql
-- 1. Public search optimization (APPROVED artists only)
CREATE INDEX idx_artists_public_search ON artist_profiles (status, is_active) WHERE status = 'APPROVED';
CREATE INDEX idx_artists_geom ON artist_profiles USING GIST (geom_location);
CREATE INDEX idx_artists_pcode ON artist_profiles (township_pcode);

-- 2. Single unified portfolio privacy index
CREATE INDEX idx_portfolio_public ON artist_portfolio_photos (artist_id, category_id) WHERE is_public = TRUE;
CREATE INDEX idx_portfolio_artist ON artist_portfolio_photos (artist_id);

-- 3. Consent lookup & client identity indexing
CREATE INDEX idx_consents_client ON portfolio_photo_consents (client_id, consent_status);
CREATE INDEX idx_consents_photo ON portfolio_photo_consents (photo_id);
CREATE INDEX idx_consents_token ON portfolio_photo_consents (secure_token);

-- 4. Social links index
CREATE INDEX idx_social_links_artist ON artist_social_links (artist_id, sort_order);

-- 5. Applications review index
CREATE INDEX idx_applications_status ON artist_applications (status, submitted_at DESC);
CREATE INDEX idx_audit_logs_target ON audit_logs (target_type, target_id);
```

# Hla Hla Lay (လှလှလေး) — Myanmar Multi-Artist Makeup Marketplace & Business Management Platform

[![FastAPI Tests](https://img.shields.io/badge/FastAPI-6%20Passed-success?style=flat-square&logo=fastapi)](backend/api/tests)
[![Next.js Build](https://img.shields.io/badge/Next.js%2015-Production%20Compiled-success?style=flat-square&logo=nextdotjs)](apps/web)
[![Flutter Tests](https://img.shields.io/badge/Flutter%203.44.9-Passed-success?style=flat-square&logo=flutter)](apps/mobile)
[![PostgreSQL](https://img.shields.io/badge/Database-PostgreSQL%20%2B%20PostGIS-blue?style=flat-square&logo=postgresql)](packages/database)
[![Primary Language](https://img.shields.io/badge/Language-Burmese%20(ဗမာစာ)-gold?style=flat-square)](apps/web)

**Hla Hla Lay (လှလှလေး)** connects clients with professional makeup artists (မိတ်ကပ်ပညာရှင်များ) across Myanmar. The platform provides a public discovery marketplace, private artist operating workspaces, and platform administration, built with a Burmese-first design, MMK currency, and Asia/Yangon scheduling.

---

## 1. Monorepo Architecture

```text
d:\Projects\hla-hla-lay\
├── apps/
│   ├── web/                     # Next.js 15 (App Router), React 19, TypeScript, Tailwind CSS
│   │   ├── src/app/             # Burmese-first public marketplace & role portal views
│   │   ├── src/lib/i18n/        # Bilingual translation system (Burmese primary, English secondary)
│   │   ├── src/lib/sample-data. # MIMU locations & clearly labeled demonstration sample profiles
│   │   └── src/styles/          # Luxury Warm Ivory, Champagne Gold, Muted Rose palette
│   └── mobile/                  # Flutter 3.44.9 / Dart 3.12.2 cross-platform mobile application
│       ├── lib/main.dart        # Burmese-first Material 3 UI with MIMU filter chips & booking flow
│       ├── lib/core/theme/      # Design system typography & color tokens
│       └── test/widget_test.dart# Automated widget & branding verification tests
├── backend/
│   └── api/                     # Python 3.13 FastAPI asynchronous backend service
│       ├── app/api/v1/          # Versioned REST endpoints (health, locations, services, artists, bookings)
│       ├── app/core/config.py   # Settings (Pydantic v2, Asia/Yangon, MMK, CORS, Supabase)
│       ├── app/models/          # SQLAlchemy 2.0 ORM models with PostGIS spatial geography
│       ├── app/schemas/         # Pydantic request/response validation schemas
│       ├── app/data/            # Official MIMU administrative seed data & demonstration samples
│       └── tests/test_api.py    # Automated test suite (6 passing tests)
├── packages/
│   └── database/                # Database migration infrastructure
│       ├── sql/schema_init.sql  # Complete PostGIS DDL, spatial indexes, and MIMU seed data
│       └── alembic/             # Alembic migration configuration and environment scripts
├── docs/                        # Architectural & engineering specifications
│   ├── requirements.md          # Functional & non-functional requirements
│   ├── architecture.md          # Clean architecture & decoupled Supabase integration design
│   └── database-design.md       # Entity-relationship data dictionaries & spatial indexes
├── .env.example                 # Environment configuration template
├── .gitignore                   # Monorepo ignore rules (Node, Python, Flutter, secrets)
└── package.json                 # Monorepo workspace orchestration
```

---

## 2. Core Architectural Decisions

### 2.1 Single Relational Database: PostgreSQL with PostGIS
* **Engine:** PostgreSQL 16+ with PostGIS 3.4+ extension.
* **ORM:** SQLAlchemy 2.0 declarative models with GeoAlchemy2 spatial points (`GEOGRAPHY(Point, 4326)`).
* **Migrations:** Managed via Alembic (`packages/database/alembic.ini`). Direct DDL script provided in `packages/database/sql/schema_init.sql`.

### 2.2 Decoupled Supabase Integration
* **Supabase Auth:** Used for user authentication (Phone OTP / Email Password) and JWT issuance. Authoritative user profile and role management (`CLIENT`, `ARTIST`, `ADMIN`) reside in our PostgreSQL database mapped via `users.supabase_auth_id`.
* **Supabase Storage:** S3-compatible object storage for high-resolution portfolio photographs (`artist-portfolios`) and avatars (`user-avatars`). Metadata and ownership are tracked in our `portfolio_media` table.

### 2.3 Strict Artist-Level Data Isolation
* All artist resources (`services`, `portfolios`, `availability_slots`, `booking_requests`, `manual_payment_records`) are partitioned by `artist_id`.
* Backend dependencies verify multi-role claims and enforce tenant boundaries so artists can only access their own private workspace data.

### 2.4 Verifiable Myanmar Geographic Data (MIMU Standard)
* No administrative boundaries are invented. Seed data adheres to **Myanmar Information Management Unit (MIMU)** standard PCode identifiers:
  * **Yangon Region (`MMR013`):** Bahan (`MMR013006`), Dagon (`MMR013007`), Kamayut (`MMR013009`), Sanchaung (`MMR013014`), Yankin (`MMR013025`).
  * **Mandalay Region (`MMR004`):** Chanayethazan (`MMR004001`), Mahaaungmye (`MMR004002`).
  * **Naypyidaw Union Territory (`MMR018`):** Zabuthiri (`MMR018001`).
  * **Shan State (`MMR014`):** Taunggyi (`MMR014001`).

### 2.5 Payment-Ready Architecture (Phase 1)
* Real payment gateway APIs (KBZPay PWA, WavePay API) are deferred.
* Phase 1 implements a manual payment recording pipeline supporting `PENDING`, `MANUALLY_RECORDED`, `CONFIRMED`, `WAIVED`, and `REFUNDED` statuses with transaction reference tracking for Cash, KBZPay, and WavePay mobile transfers.

### 2.6 Demonstration Sample Data Transparency
* All sample artist profiles are strictly flagged with `is_sample: true` and labeled in Burmese and English: `[နမူနာ သရုပ်ပြ ပရိုဖိုင် / Demonstration Sample Only]`.

---

## 3. Quick Start & Execution Instructions

### Prerequisites
* **Node.js:** v20+ (Installed: `v24.19.0`, npm `11.17.0`)
* **Python:** 3.11+ (Installed: `3.13.5`)
* **Flutter:** 3.44.9 / Dart 3.12.2 (`D:\flutter\flutter\bin`)

---

### 3.1 Running the Next.js Web Application

```powershell
# Navigate to web application directory
cd d:\Projects\hla-hla-lay\apps\web

# Start Next.js development server
npm run dev

# Or build and launch production server
npm run build
npm run start
```
* **URL:** `http://localhost:3000`
* **Features:** Burmese-first public landing page, MIMU township filters, makeup category search, MMK budget slider, interactive booking modal, artist workspace portal switcher, and platform admin dashboard preview.

---

### 3.2 Running the FastAPI Backend Service

```powershell
# From repository root
cd d:\Projects\hla-hla-lay

# Start FastAPI ASGI server with auto-reload
python backend/api/main.py
```
* **Base URL:** `http://localhost:8000`
* **Interactive Swagger Documentation:** `http://localhost:8000/api/v1/docs`
* **ReDoc Documentation:** `http://localhost:8000/api/v1/redoc`
* **Health Endpoint:** `http://localhost:8000/api/v1/health`

---

### 3.3 Running Automated Backend Tests

```powershell
cd d:\Projects\hla-hla-lay
python -m pytest backend/api/tests/test_api.py -v
```
**Test Results:**
* `test_health_check_endpoint`: PASSED (Verifies Asia/Yangon timezone, MMK currency, Burmese locale)
* `test_official_myanmar_locations_mimu`: PASSED (Verifies MIMU Pcode identifiers and coordinates)
* `test_service_categories`: PASSED (Verifies bridal, traditional wedding, and gala categories)
* `test_sample_artist_profiles_strict_labeling`: PASSED (Verifies `is_sample=True` flags)
* `test_artist_detail_lookup`: PASSED (Verifies slug lookup)
* `test_booking_lifecycle_request_accept_and_manual_payment`: PASSED (Verifies `REQUESTED` $\rightarrow$ `ACCEPTED` $\rightarrow$ `CONFIRMED` state transition)

---

### 3.4 Running the Flutter Mobile Application & Tests

```powershell
# Navigate to mobile application
cd d:\Projects\hla-hla-lay\apps\mobile

# Run automated widget & branding test
flutter test

# Run mobile app on connected device, emulator, or Chrome web
flutter run --target lib/main.dart
```
**Test Results:**
* `Hla Hla Lay app smoke test and Burmese branding verification`: PASSED

---

## 4. Phase 1 Deliverables Summary

| Component | Status | Verification Summary |
| :--- | :--- | :--- |
| **Monorepo Foundation** | Complete | `.gitignore`, `.env.example`, root `package.json`, Git repository initialized. |
| **Documentation** | Complete | `requirements.md`, `architecture.md`, `database-design.md` authored. |
| **Database Architecture** | Complete | SQLAlchemy 2.0 models, Alembic config, and `schema_init.sql` with PostGIS DDL and MIMU seed data. |
| **FastAPI Backend** | Complete | Health, Locations, Services, Artists, Bookings, and Manual Payment endpoints operational; 6/6 tests passing. |
| **Next.js Web Portal** | Complete | Burmese-first UI, Warm Ivory/Gold palette, interactive booking modal, multi-role switcher; production build compiled cleanly. |
| **Flutter Mobile App** | Complete | Flutter 3.44.9 / Dart 3.12.2 Material 3 architecture, MIMU chips, sample artist cards; widget test passing. |

# Hla Hla Lay (လှလှလေး) — Technical Architecture Specification

**System Classification:** Distributed Enterprise Web & Mobile Platform  
**Target Region:** Myanmar  
**Architecture Style:** Clean Architecture Monorepo with Domain-Driven Modularity  

---

## 1. System Topology & Architectural Overview

The **Hla Hla Lay** platform unites high-performance web, native mobile apps, an asynchronous Python backend, and an enterprise spatial relational database:

```
┌────────────────────────────────┐         ┌────────────────────────────────┐
│   Web Portal (Next.js 15)      │         │   Mobile App (Flutter 3.44.9)  │
│   • App Router + TypeScript    │         │   • Dart 3.12.2 Clean Arch     │
│   • Tailwind CSS + Lucide      │         │   • Burmese-first Material 3   │
│   • Noto Sans Myanmar Font     │         │   • Android & iOS Native       │
└───────────────┬────────────────┘         └───────────────┬────────────────┘
                │                                          │
                │ HTTPS / JSON REST API                    │
                ▼                                          ▼
┌───────────────────────────────────────────────────────────────────────────┐
│                       FastAPI Backend Service (Python 3.13)               │
│                                                                           │
│   • API Routers (v1): Auth, Artists, Services, Bookings, Locations        │
│   • Multi-Role Security & Tenant Isolation Middleware                     │
│   • Pydantic v2 Serialization & Schema Validation                         │
│   • SQLAlchemy 2.0 Async Session Management                              │
│   • GeoAlchemy2 Spatial Calculations (PostGIS)                           │
└─────────────────────┬───────────────────────────────┬─────────────────────┘
                      │                               │
                      │ SQL over TCP                  │ HTTPS / Admin SDK
                      ▼                               ▼
┌───────────────────────────────────────┐   ┌───────────────────────────────┐
│   PostgreSQL 16 + PostGIS 3.4         │   │   Supabase Cloud Platform     │
│   • Single Primary Relational DB      │   │   • Supabase Auth (Identity)  │
│   • SQLAlchemy 2.0 & Alembic Control  │   │   • Supabase Storage (Assets) │
│   • PostGIS Spatial Index (GIST)      │   │                               │
│   • MIMU Official Myanmar Geo Data    │   │   (Strictly decoupled from    │
│   • Strict Foreign Key Constraints    │   │    core DB schema ownership)  │
└───────────────────────────────────────┘   └───────────────────────────────┘
```

---

## 2. Decoupled Supabase Integration Architecture

To ensure data integrity, maintainability, and zero vendor lock-in, **PostgreSQL with PostGIS** serves as the single source of truth, managed via SQLAlchemy 2.0 and Alembic. Supabase services integrate without conflicting database ownership:

### 2.1 Identity & Authentication (Supabase Auth)
1. **Client / Mobile App:** Authenticates directly against Supabase Auth (Phone OTP / Email Password) and receives an encrypted JWT.
2. **FastAPI Backend:** Intercepts requests with the `Authorization: Bearer <JWT>` header.
   - The backend validates the JWT signature using the configured `SUPABASE_JWT_SECRET`.
   - The `sub` claim (Supabase Auth UUID) maps directly to the `users.supabase_auth_id` column in our primary database.
   - User roles and artist workspace affiliations are evaluated authoritatively against our `users` and `user_roles` tables, ensuring the backend controls authorization logic.

### 2.2 Asset & Media Storage (Supabase Storage)
1. **Asset Upload:** Images (artist headshots, bridal portfolio photographs) are uploaded to private/public S3-compatible Supabase Storage buckets (`artist-portfolios`, `user-avatars`).
2. **Authoritative Record:** Metadata (image dimensions, aspect ratio, caption, categorization, artist ownership, display sort order) is authoritatively inserted into our `portfolio_media` table with explicit foreign key checks to `artist_profiles.id`.

---

## 3. Data Isolation & Multi-Role Authorization

The platform enforces a layered security architecture:

```
                  ┌────────────────────────┐
                  │      User Account      │
                  │   (auth_id: UUID)      │
                  └───────────┬────────────┘
                              │
             ┌────────────────┼────────────────┐
             │                │                │
             ▼                ▼                ▼
     ┌──────────────┐ ┌──────────────┐ ┌──────────────┐
     │  Role: CLIENT│ │ Role: ARTIST │ │  Role: ADMIN │
     └───────┬──────┘ └───────┬──────┘ └───────┬──────┘
             │                │                │
             │                ▼                │
             │     ┌──────────────────────┐    │
             │     │ Artist Profile       │    │
             │     │ (id: UUID)           │    │
             │     └──────────┬───────────┘    │
             │                │                │
             ▼                ▼                ▼
     [Client Bookings] [Private Studio] [Admin Review]
                       ├── Services     ├── Audit Logs
                       ├── Portfolio    └── Verifications
                       ├── Schedule
                       └── Finances
```

* **Tenant Isolation Guarantee:** Every service, portfolio album, availability slot, and incoming booking has a non-nullable `artist_id` foreign key.
* **Security Middleware:** FastAPI dependency `get_current_artist_profile` checks that the authenticated user owns the requested `artist_id`. Any attempt to modify another artist's data triggers an immediate `403 Forbidden` response.

---

## 4. PostGIS Spatial Search Engine

* Location search is powered by PostGIS spatial queries on `GEOGRAPHY(Point, 4326)`.
* Artists specify their studio location or service radius (in kilometers).
* Query execution uses spatial indexing:
  ```sql
  SELECT a.id, a.business_name, a.rating,
         ST_Distance(a.geom_location, ST_MakePoint(:client_lng, :client_lat)::geography) AS distance_meters
  FROM artist_profiles a
  WHERE a.is_active = TRUE
    AND ST_DWithin(a.geom_location, ST_MakePoint(:client_lng, :client_lat)::geography, :radius_meters)
  ORDER BY distance_meters ASC;
  ```

---

## 5. Future AI Assistant Architecture (Roadmap)

In Phase 2+, each artist gains a dedicated AI Business Assistant:
* **Multilingual Capability:** Understands colloquial Burmese (ဗမာစကား) and English.
* **Architecture:** Retrieval-Augmented Generation (RAG) over the artist's services, portfolio styles, and open schedule slots.
* **Function Calling:** Safely drafts responses, proposes reschedule options, and summarizes client requirements before presenting them to the artist for one-click confirmation.

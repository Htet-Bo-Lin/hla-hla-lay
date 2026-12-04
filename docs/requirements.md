# Hla Hla Lay (လှလှလေး) — Functional & Technical Requirements Specification

**Document Version:** 2.0.0 (Phase 2 Master Evolution)  
**Status:** Approved for Implementation (Phase 2)  
**Primary Region:** Myanmar (မြန်မာနိုင်ငံ)  
**Primary Language:** Burmese (မြန်မာစာ / Unicode)  
**Secondary Language:** English  
**Default Currency:** Myanmar Kyat (MMK / ကျပ်)  
**Standard Timezone:** Asia/Yangon (UTC+06:30)  

---

## 1. Product Vision & Mission

**Hla Hla Lay (လှလှလေး)** connects clients with professional makeup artists (မိတ်ကပ်ပညာရှင်များ) across Myanmar. The platform serves three distinct user roles:

1. **CLIENT:** Discovers verified makeup artists, books appointments, tracks status, securely manages photo publication consent, and leaves verified reviews.
2. **MAKEUP ARTIST:** Operates a private business workspace, registers their application, manages service packages with MMK pricing, curates portfolios with mandatory client privacy consent, and links social media profiles.
3. **PLATFORM ADMIN:** Reviews artist registration applications, verifies identity and portfolios, audits consent revocation, governs categories, and manages platform safety.

---

## 2. Artist Registration & Verification Pipeline

Artist registration is open to everyone, but **an artist must not appear in public search results until manually approved by an administrator.**

### 2.1 Application State Machine
```
[Artist Submits Application]
              │
              ▼
    STATUS: PENDING_REVIEW
     /         │          \
    /          │           \
   ▼           ▼            ▼
APPROVED   NEEDS_MORE_INFO  REJECTED
   │           │
   │           ▼ (Artist updates info)
   │     PENDING_REVIEW
   │
   ▼ (Admin action if violation occurs)
SUSPENDED
```

* **Application Information Required:**
  * Full name & contact details (phone, optional email)
  * Profile and cover photographs
  * Verified Region and Township (MIMU standard)
  * Years of professional experience and biography (Burmese & English)
  * Makeup service menu and MMK pricing
  * Social media links (Instagram, Facebook, TikTok, YouTube, Website)
  * Portfolio photographs
  * Identity verification documents (NRC / studio registration, stored in private storage)
* **Administrative Review:**
  * Admin reviews identity, portfolio authenticity, and business address.
  * Admin can approve, reject, or request additional information with detailed decision memos.
  * Every decision is immutable and logged in `audit_logs`.

---

## 3. Artist Social Media Profile Links

* Artists can add, edit, and delete external profile links:
  * **Instagram**, **Facebook**, **TikTok**, **YouTube**, **Personal Website**, **Other**
* **Validation & Security:**
  * Regex validation enforces genuine profile URL formats.
  * Social links default to `is_verified = FALSE`.
  * Displayed on public artist profiles once approved.
  * Simple URL navigation for MVP; social OAuth is deferred.

---

## 4. Unified Artist Portfolio Management

Portfolio management uses a single unified model (`artist_portfolio_photos`):
* **Standardized 10 Portfolio Categories:**
  1. Bridal Makeup (သတို့သမီး မိတ်ကပ်)
  2. Pre-Wedding Makeup (မင်္ဂလာဦးဓာတ်ပုံရိုက် မိတ်ကပ်)
  3. Engagement Makeup (စေ့စပ်ပွဲ မိတ်ကပ်)
  4. Party Makeup (ပွဲတက် မိတ်ကပ်)
  5. Natural Makeup (သဘာဝ မိတ်ကပ်)
  6. Soft Glam (ဆော့ဖ်ဂလမ် မိတ်ကပ်)
  7. Traditional Makeup (မြန်မာ့ရိုးရာ မိတ်ကပ်)
  8. Editorial Makeup (ဖက်ရှင်မဂ္ဂဇင်း မိတ်ကပ်)
  9. Graduation Makeup (ဘွဲ့နှင်းသဘင် မိတ်ကပ်)
  10. Other (အခြား မိတ်ကပ်)
* **Features:** Multiple photo uploads, captions (Burmese & English), service tags, categorization, and before-and-after support readiness.

---

## 5. Mandatory Client Photo Privacy & Consent System

**Core Legal & Privacy Directive:** No identifiable client photograph may be published publicly without explicit client consent.

### 5.1 Privacy Workflow
1. **Upload & Private Staging:**
   * When an artist uploads a photograph tagged with a client or booking, it is uploaded to **private storage** with `is_public = FALSE`.
   * A consent record is generated in `portfolio_photo_consents` with `consent_status = PENDING`.
2. **Client Identity Guard:**
   * Only the authenticated depicted client can approve or reject consent. Artists cannot approve consent on behalf of clients.
3. **Approval:**
   * When the client grants approval (`APPROVED`), `is_public` is set to `TRUE` and the photo becomes visible on the artist's public profile.
4. **Rejection:**
   * If rejected (`REJECTED`), the photograph remains private and invisible to the public.
5. **Real-Time Revocation / Withdrawal:**
   * Clients can withdraw consent at any time.
   * Revocation immediately sets `is_public = FALSE`, removes public CDN access, and records an auditable log entry.
6. **Auditable Consent Record:**
   * Tracks `photo_id`, `artist_id`, `client_id`, `consent_status`, `consent_version`, `policy_reference`, `requested_at`, `approved_at`, `revoked_at`, and `revocation_reason`.
   * Never exposes private booking notes or client phone numbers on public endpoints.
   * Architected with tokenized magic link readiness (`secure_token`) for external clients without mobile accounts.

---

## 6. Public Artist Profile & Discovery Rules

* **Public Search Visibility Guarantee:**
  * Only artists with `status == APPROVED` and `is_active == TRUE` are returned in public searches and location filters.
  * Artists with status `DRAFT`, `PENDING_REVIEW`, `NEEDS_MORE_INFORMATION`, `REJECTED`, or `SUSPENDED` are strictly excluded from public directory queries.
* **Public Portfolio Guarantee:**
  * Only photographs with `is_client_photo == FALSE` OR `is_public == TRUE` (consent approved) are rendered on public artist profiles.

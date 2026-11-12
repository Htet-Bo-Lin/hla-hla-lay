# Hla Hla Lay (လှလှလေး) — Functional & Technical Requirements Specification

**Document Version:** 1.0.0  
**Status:** Approved for Implementation (Phase 1)  
**Primary Region:** Myanmar (မြန်မာနိုင်ငံ)  
**Primary Language:** Burmese (မြန်မာစာ / Unicode)  
**Secondary Language:** English  
**Default Currency:** Myanmar Kyat (MMK / ကျပ်)  
**Standard Timezone:** Asia/Yangon (UTC+06:30)  

---

## 1. Product Vision & Mission

**Hla Hla Lay (လှလှလေး)** is Myanmar's first premier multi-artist beauty marketplace and AI-powered business management platform. It transforms how clients discover, evaluate, and book professional makeup artists (သတို့သမီးနှင့် မိတ်ကပ်ပညာရှင်များ), while equipping beauty professionals with an all-in-one digital operating workspace to manage appointments, portfolios, service pricing, and customer inquiries.

---

## 2. Core User Personas & Experiences

### 2.1 The Client (ဧည့်သည် / သုံးစွဲသူ)
* **Discovery:** Search and filter makeup artists across Myanmar by verified administrative location (Township, Region), service category, budget in MMK, availability, and authentic portfolio galleries.
* **Appointment Requests:** Submit booking requests with preferred date, time slot, service package, location (studio vs. on-site bridal suite), and special notes.
* **Status Tracking:** Receive real-time updates when the artist accepts, rejects, or completes the booking.
* **Reviews & Ratings:** Submit verified reviews and star ratings only after an appointment is marked as completed.

### 2.2 The Makeup Artist (မိတ်ကပ်ပညာရှင်)
* **Business Workspace:** Private, isolated business portal where each artist manages their professional presence.
* **Service Menu Management:** Create customizable service packages (e.g., Traditional Myanmar Wedding, Evening Gala Glam, Pre-wedding Photoshoot) with tiered MMK pricing and estimated durations.
* **Portfolio Showcase:** Upload high-resolution lookbooks tagged by category, skin tone, style, and event type.
* **Booking State Control:** Strict **"Client requests; artist accepts or rejects"** lifecycle. Artists retain full autonomy over their calendars.
* **Payment-Ready Record Keeping (Phase 1):** Record manual deposit and payment status (Cash on Day, KBZPay Transfer, WavePay Transfer) with notes, timestamps, and receipt references.
* **AI Business Assistant (Future Roadmap):** Intelligent Burmese & English conversational assistant to handle client FAQs, booking inquiries, and schedule optimization.

### 2.3 The Platform Admin (ပလက်ဖောင်း စီမံခန့်ခွဲသူ)
* **Artist Verification:** Review credentials, national verification, portfolio originality, and studio presence before granting verified badges.
* **Category & Location Governance:** Maintain canonical service categories and official Myanmar administrative boundaries (MIMU standard).
* **Dispute & Operations Management:** Oversee booking inquiries, audit trails, and system health.

---

## 3. Account & Authorization Architecture

### 3.1 Multi-Role Accounts
* A single user identity (authenticated via phone or email/password) can hold multiple roles simultaneously:
  * Example: A user can book an artist for a party as a **Client**, while also operating a registered **Artist** studio workspace, and holding **Admin** privileges.
* Role switching occurs smoothly in the navigation bar without requiring log out or separate credentials.

### 3.2 Strict Artist Data Isolation
* All artist operational data (`services`, `portfolios`, `availability_slots`, `booking_requests`, `manual_payment_records`, `client_notes`) is strictly partitioned by `artist_id`.
* The API enforces tenant-level authorization checks:
  * An artist token can only query and mutate records where `artist_id == current_user.artist_profile.id`.
  * Clients can only view public profiles and their own booking requests.

---

## 4. Booking State Machine

The platform implements a transparent, deterministic state machine:

```
[Client Submits Request]
           │
           ▼
     STATUS: REQUESTED
      /             \
     /               \ (Artist Rejects or Client Cancels)
    ▼                 ▼
STATUS: ACCEPTED   STATUS: REJECTED / CANCELLED
    │
    ▼
STATUS: CONFIRMED (Deposit/Payment Recorded Manually)
    │
    ▼
STATUS: IN_PROGRESS
    │
    ▼
STATUS: COMPLETED
    │
    ▼
[Client Can Leave Verified Review]
```

---

## 5. Phase 1 Payment-Ready Architecture

* **Strict Constraint:** Real third-party payment gateway APIs (KBZPay PWA, WavePay API, CBPay) are **deferred** to subsequent phases to ensure compliance, testing, and business merchant account setup.
* **Phase 1 Implementation:**
  * Every booking has a dedicated `manual_payment_records` table.
  * Payment Statuses: `PENDING`, `MANUALLY_RECORDED`, `CONFIRMED`, `WAIVED`, `REFUNDED`.
  * Manual Payment Methods: `MANUAL_CASH_ON_DAY`, `MANUAL_KBZPAY_TRANSFER`, `MANUAL_WAVEPAY_TRANSFER`, `MANUAL_AYAPAY_TRANSFER`, `MANUAL_CBPAY_TRANSFER`.
  * Artists or Admins can record transaction reference numbers, screenshots, and payment verification notes.

---

## 6. Myanmar Geographic Data Standards

* Locations are strictly aligned with the **Myanmar Information Management Unit (MIMU)** administrative hierarchy:
  * Country: Myanmar (MMR)
  * States & Regions (တိုင်းဒေသကြီးနှင့် ပြည်နယ်များ): e.g., Yangon Region (MMR013), Mandalay Region (MMR004), Naypyidaw Union Territory (MMR018), Shan State (MMR014).
  * Townships (မြို့နယ်များ): e.g., Bahan (MMR013006), Kamayut (MMR013009), Sanchaung (MMR013014), Dagon (MMR013007).
* Coordinates (latitude/longitude) use WGS 84 (SRID 4326) stored as PostGIS `GEOGRAPHY(Point, 4326)` for precise spatial queries.

---

## 7. Language & Localization Standards

* **Burmese First:**
  * All public, client, artist, and admin interfaces render Burmese by default.
  * Typography utilizes **Noto Sans Myanmar** with proper vertical metrics and diacritic spacing.
  * English is available as an instantaneous toggle.
* **Currency Formatting:**
  * Display format: `X,XXX,XXX ကျပ်` (Burmese) or `X,XXX,XXX MMK` (English).
* **Date & Time Standards:**
  * Timezone: Fixed to `Asia/Yangon` (UTC+06:30) for appointment slot allocation and notifications.

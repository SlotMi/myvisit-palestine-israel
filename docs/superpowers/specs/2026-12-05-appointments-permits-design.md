# Appointments & Crossing Permits Platform — Design Spec

## 1. Overview
A full-stack management dashboard and automated slot-monitoring / auto-booking platform for administrative appointments and crossing permits, separated into two independent booking providers based on **Origin Country** and **Service Type**:

1. **MyVisit (`myvisit`)**: Population & Immigration Authority (PIA) appointments (ID renewal, population registry, passport) for East Jerusalem & Israel residents.
   - Portal URL: `https://myvisit.com/#!/home/signin`
2. **COGAT / Almunasseq (`almunasseq`)**: Crossing permits and DCO liaison offices for West Bank, Gaza, and Israel residents, powered by the **Almunasseq (المنسق) Android app** session/cookies.
   - Reference URL: `https://www.gov.il/en/departments/coordination-of-government-activities-in-the-territories/govil-landing-page`

---

## 2. Origin Countries, Providers, Centers, Categories & Notes

### A) East Jerusalem (`📍`)
- **Origin Country Key:** `east_jerusalem`
- **Booking Provider:** `myvisit`
- **Destination Country:** `Israel`
- **URL:** `https://myvisit.com/#!/home/signin`
- **Visa Centers:**
  - `East Jerusalem (PIA)`
  - `Jerusalem (PIA)`
  - `Tel Aviv (PIA)`
  - `Haifa (PIA)`
  - `Beer Sheva (PIA)`
- **Visa Categories:**
  - `ID Renewal (For Checkpoint Crossing)`
  - `Population Registry Services`
  - `Passport / Travel Document`

### B) Palestine (`🇵🇸`)
- **Origin Country Key:** `palestine`
- **Booking Provider:** `almunasseq`
- **Destination Country:** `Israel`
- **URL:** `https://www.gov.il/en/departments/coordination-of-government-activities-in-the-territories/govil-landing-page`
- **Visa Centers:**
  - `Ramallah / Qalandia DCO`
  - `Bethlehem (300) DCO`
  - `Hebron DCO`
  - `Nablus DCO`
  - `Jenin DCO`
  - `Gaza / Erez Crossing`
- **Visa Categories:**
  - `Checkpoint Crossing Permit`
  - `Work Permit`
  - `Medical Permit`
  - `Family Visit Permit`

### C) Israel (`🇮🇱`)
- **Origin Country Key:** `israel`
- **Booking Providers:** Both `myvisit` AND `almunasseq`
- **Destination Country:** `Israel`
- **Centers & Categories:** Identical per-provider centers and categories as above.
- **Guidance Notes (`notes`):** Automatically displayed in the Add/Edit Account UI when selecting Origin Country / Provider (e.g., guidance for PIA vs COGAT/Almunasseq requirements and Android cookie upload instructions).

---

## 3. Key Features

### 3.1 Tech Stack
- **Frontend:** Next.js 15 (App Router, TypeScript), Tailwind CSS, Lucide Icons, RTL/LTR bilingual support (Arabic + English).
- **Backend:** Python 3.12, FastAPI, SQLAlchemy (async), Alembic, Pydantic v2.
- **Database & Cache/Queue:** PostgreSQL (SQLite fallback for local dev), Redis + Celery/APScheduler for background slot monitoring & auto-booking workers.
- **Automation & HTTP:** `httpx` (HTTP/2 mobile API client for Almunasseq Android sessions) & `Playwright` (headless browser automation for MyVisit).
- **Security:** `cryptography.fernet` (AES-256) encryption at rest for stored cookies, tokens, and proxy credentials.

### 3.2 Almunasseq (المنسق) Android App Cookie & Session Uploader
- Supports uploading cookies/sessions captured from the Almunasseq Android app in multiple formats:
  - `JSON` cookie array (e.g., EditThisCookie / mitmproxy / HTTP Toolkit export)
  - `Netscape` (`cookies.txt`)
  - `Raw Cookie` header string (`key1=val1; key2=val2`)
  - `HAR` archive extraction (extracts request cookies & Android headers like `User-Agent`, `Authorization`, `Device-ID`)
- Automatically parses, normalizes, validates required fields, encrypts, and stores them per account.
- Provides a **Test Session** endpoint/button to verify session validity (`valid`, `expiring`, `expired`).

### 3.3 Israeli (`🇮🇱`) Unique & Rotating IP / Proxy Manager
- Every account in the dashboard displays its own **unique Israeli IP (`🇮🇱 <IP>`)** distinct from all other active accounts, along with account name, national/passport ID, origin country, provider, center, category, session status, and monitor state.
- **Unique IP Assignment:** When adding an account, the IP/Proxy allocator assigns an unused Israeli (`IL`) proxy/sticky-session IP from the Israeli Proxy Pool so each account (e.g., 5 accounts) has a distinct IP address.
- **Auto-Rotation:** Configurable rotation interval (e.g., every 10–30 minutes or per monitoring cycle) + manual **"Rotate IP"** button per account, updating the displayed `🇮🇱 <IP>` in real time via WebSocket/SSE.
- **Geo-Verification:** Verifies proxy exit IP & country (`IL 🇮🇱`) before assigning or after rotation.

### 3.4 Auto-Monitoring & Auto-Booking Engine
- Independent provider adapters (`MyVisitProvider`, `AlmunasseqProvider`) behind `BaseBookingProvider`.
- Per-account **Start / Pause / Stop** toggle, configurable polling interval, target date range, and preferred centers.
- Real-time worker logs streamed to the dashboard (`Live Logs`).
- Instant notifications via **Telegram Bot** and in-app alerts when a slot is detected or booked.

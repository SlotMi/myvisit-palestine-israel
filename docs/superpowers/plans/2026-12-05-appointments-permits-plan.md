# Appointments & Crossing Permits Platform — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a full-stack dashboard and automated appointment/permit monitoring & booking platform supporting `MyVisit` and `COGAT / Almunasseq` (Android app cookies) with unique rotating Israeli (`🇮🇱`) IPs per account.

**Architecture:** Next.js (TypeScript) frontend + Python (FastAPI) backend with a modular `ProviderAdapter` layer (`myvisit`, `almunasseq`), encrypted credential/cookie vault, Israeli IP/Proxy rotation manager, and background monitoring/auto-booking workers with live WebSocket/SSE logs and Telegram alerts.

**Tech Stack:** Next.js 15 (TypeScript, Tailwind CSS), Python 3.12 (FastAPI, SQLAlchemy, Pydantic v2, httpx, Playwright, cryptography), SQLite/PostgreSQL, APScheduler/Celery, Pytest.

**Spec:** `docs/superpowers/specs/2026-12-05-appointments-permits-design.md`

## Global Constraints
- Origin countries must strictly be `east_jerusalem` (`📍`), `palestine` (`🇵🇸`), and `israel` (`🇮🇱`), all targeting destination `Israel`.
- `east_jerusalem` maps only to `myvisit`; `palestine` maps only to `almunasseq`; `israel` maps to both `myvisit` and `almunasseq` and displays guidance `notes` automatically in the Add Account UI.
- All Almunasseq cookies/tokens and proxy credentials must be encrypted at rest using Fernet (`AES-256`).
- Every account listed in the dashboard must display a distinct Israeli IP (`🇮🇱 <IP>`) with automatic and manual rotation support.
- Never hardcode real secrets or bypass CAPTCHAs; surface session/challenge states cleanly to the user.

## Review Focus
- Invalid or malformed Almunasseq cookie uploads (`JSON`, `Netscape`, `Raw`, `HAR`) must return clear validation errors without crashing or overwriting existing valid cookies.
- Selecting `israel` vs `palestine` vs `east_jerusalem` must dynamically reset invalid center/category selections so mismatched provider/center combinations cannot be submitted.
- Assigning IPs to 5+ accounts must guarantee no two active accounts receive the same IP when pool size >= account count, and handle pool exhaustion gracefully.
- Stopping or deleting an account must cleanly cancel its active background monitor task without leaving orphaned workers.
- Changing an account's cookies or rotating its IP must not leak plaintext secrets in API responses or live logs.

---

### Task 1: Project Scaffolding & Core Configuration
**Files:**
- Create: `backend/pyproject.toml`, `backend/app/__init__.py`, `backend/app/core/config.py`, `backend/app/core/security.py`
- Create: `backend/tests/test_security.py`
- Create: `frontend/package.json` (Next.js + TypeScript + Tailwind)

- [ ] Set up `backend/` Python virtual environment (`uv` or `venv`) with FastAPI, SQLAlchemy, Pydantic, cryptography, httpx, pytest.
- [ ] Implement `Fernet` encryption/decryption helpers for cookies and proxy credentials.
- [ ] Write and run `test_security.py` to verify round-trip encryption and secret masking.
- [ ] Initialize `frontend/` Next.js TypeScript + Tailwind CSS project.

---

### Task 2: Origin Country, Provider, Centers, Categories & Notes Registry
**Files:**
- Create: `backend/app/registry/portals.py`
- Create: `backend/app/api/routes/catalog.py`
- Create: `backend/tests/test_catalog.py`

- [ ] Define the exact `ORIGIN_COUNTRIES` and `PROVIDERS` registry (`myvisit`, `almunasseq`) with all centers, categories, URLs, flags, and guidance `notes`.
- [ ] Expose `GET /api/v1/catalog` returning the structured matrix for the frontend Add Account form.
- [ ] Write and run `test_catalog.py` verifying all 3 countries (`east_jerusalem`, `palestine`, `israel`), their providers, centers, categories, and `notes`.

---

### Task 3: Database Models & Account Management CRUD
**Files:**
- Create: `backend/app/db/session.py`, `backend/app/db/models.py`
- Create: `backend/app/schemas/account.py`
- Create: `backend/app/api/routes/accounts.py`
- Create: `backend/tests/test_accounts.py`

- [ ] Create `Account`, `ProxyIP`, `MonitorJob`, `BookingLog`, and `AppSettings` SQLAlchemy models.
- [ ] Implement CRUD endpoints (`GET`, `POST`, `PATCH`, `DELETE /api/v1/accounts`) validating that `provider`, `center`, and `category` match the selected `origin_country`.
- [ ] Ensure every newly created account automatically receives a unique Israeli (`IL 🇮🇱`) IP assignment.
- [ ] Write and run `test_accounts.py` verifying 5 accounts get 5 distinct Israeli IPs and invalid country/provider combinations are rejected.

---

### Task 4: Almunasseq Android Cookie Parser & Encrypted Session Vault
**Files:**
- Create: `backend/app/services/cookie_parser.py`
- Create: `backend/app/api/routes/cookies.py`
- Create: `backend/tests/test_cookie_parser.py`

- [ ] Implement parsers for `JSON`, `Netscape .txt`, `Raw Cookie Header`, and `HAR` (extracting Android app cookies + headers like `User-Agent`, `Authorization`, `Device-ID`).
- [ ] Add `POST /api/v1/accounts/{id}/cookies` (file upload or pasted text) and `POST /api/v1/accounts/{id}/test-session`.
- [ ] Write and run `test_cookie_parser.py` covering all 4 formats + malformed input handling.

---

### Task 5: Israeli (`🇮🇱`) Rotating IP & Proxy Pool Manager
**Files:**
- Create: `backend/app/services/ip_manager.py`
- Create: `backend/app/api/routes/proxies.py`
- Create: `backend/tests/test_ip_manager.py`

- [ ] Implement Israeli proxy pool management (`HTTP` / `SOCKS5` + rotating gateway templates) with unique IP allocation per account.
- [ ] Implement periodic auto-rotation scheduler (`rotate_interval_minutes`) and manual `POST /api/v1/accounts/{id}/rotate-ip`.
- [ ] Add Geo-IP check helper (`country_code == "IL"`) and fallback/status reporting.
- [ ] Write and run `test_ip_manager.py` testing uniqueness across 5+ accounts and IP rotation.

---

### Task 6: Independent Provider Adapters (`MyVisit` & `Almunasseq`) & Auto-Booking Workers
**Files:**
- Create: `backend/app/providers/base.py`
- Create: `backend/app/providers/myvisit.py`
- Create: `backend/app/providers/almunasseq.py`
- Create: `backend/app/workers/monitor_engine.py`
- Create: `backend/app/services/notifier.py`
- Create: `backend/app/api/routes/monitors.py`
- Create: `backend/tests/test_monitor_engine.py`

- [ ] Define `BaseBookingProvider` interface (`check_availability`, `book_slot`, `verify_session`).
- [ ] Implement `MyVisitProvider` (Playwright/API adapter) and `AlmunasseqProvider` (httpx HTTP/2 Android cookie/header adapter) using each account's assigned Israeli proxy.
- [ ] Build `MonitorEngine` with start/pause/stop per account, configurable polling interval, live log broadcasting (SSE/WebSocket), and Telegram Bot notifications.
- [ ] Write and run `test_monitor_engine.py` using mocked provider responses to verify slot detection, auto-booking state transitions, and clean worker cancellation.

---

### Task 7: Frontend Dashboard, Dynamic Add Account UI, Cookie Uploader & Live Logs
**Files:**
- Create: `frontend/src/app/page.tsx` (Overview & Accounts Dashboard)
- Create: `frontend/src/components/AccountsTable.tsx` (displays Name, Identity, Origin, Provider, Center, Category, **🇮🇱 Unique IP + Rotate button**, Cookie status, Auto-Monitor toggle)
- Create: `frontend/src/components/AddAccountModal.tsx` (dynamic Origin -> Provider -> Center -> Category, auto `notes` banner, Almunasseq Cookie/HAR/JSON uploader)
- Create: `frontend/src/components/ProxiesPanel.tsx` & `frontend/src/components/LiveLogsPanel.tsx`

- [ ] Build responsive RTL/LTR Arabic-first dashboard UI with dark/clean theme.
- [ ] Connect all components to FastAPI endpoints and live SSE/WebSocket log stream.
- [ ] Verify end-to-end flow: add 5 accounts across `East Jerusalem 📍`, `Palestine 🇵🇸`, and `Israel 🇮🇱`, verify `notes` auto-display, upload Almunasseq cookies, confirm 5 distinct `🇮🇱` IPs appear in the dashboard, and test IP rotation + monitor start/stop.

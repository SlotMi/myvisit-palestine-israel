<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:4F46E5,50:6366F1,100:10B981&height=200&section=header&text=PermitFlow%20%E2%80%94%20MyVisit%20%26%20Almunasseq&fontSize=36&fontColor=FFFFFF&animation=fadeIn&fontAlignY=38&desc=Administrative%20Appointments%20%26%20Crossing%20Permits%20Platform&descAlignY=58&descSize=17&descColor=E0E7FF"/>

<br/>

<img src="https://readme-typing-svg.demolab.com/?font=JetBrains+Mono&size=20&pause=1000&color=4F46E5&center=true&vCenter=true&width=760&lines=PermitFlow+%E2%80%94+MyVisit+%26+COGAT+Almunasseq+Platform;East+Jerusalem+%F0%9F%93%8D+%7C+Palestine+%F0%9F%87%B5%F0%9F%87%B8+%7C+Israel+%F0%9F%87%AE%F0%9F%87%B1;Android+Almunasseq+Cookie+Vault+%28JSON+%2F+HAR+%2F+Netscape%29;Unique+Rotating+Israeli+IPs+%F0%9F%87%AE%F0%9F%87%B1+Per+Account;Next.js+TypeScript+%2B+FastAPI+Python+Automation+Core" alt="Typing SVG"/>

<br/><br/>

<img src="https://img.shields.io/badge/STATUS-ACTIVE-10B981?style=for-the-badge&labelColor=1E1B4B"/>
<img src="https://img.shields.io/badge/PORTALS-MyVisit%20%26%20Almunasseq-4F46E5?style=for-the-badge&labelColor=1E1B4B"/>
<img src="https://img.shields.io/badge/PLATFORM-WINDOWS%20%7C%20LINUX%20%7C%20MAC-0EA5E9?style=for-the-badge&logo=windows&logoColor=white&labelColor=1E1B4B"/>
<img src="https://img.shields.io/badge/STACK-Next.js%20%2B%20FastAPI-6366F1?style=for-the-badge&logo=typescript&logoColor=white&labelColor=1E1B4B"/>

<br/><br/>

<img src="https://img.shields.io/badge/FRONTEND-Next.js%2015%20(TS)-000000?style=for-the-badge&logo=nextdotjs&logoColor=white&labelColor=1E1B4B"/>
<img src="https://img.shields.io/badge/BACKEND-Python%20FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white&labelColor=1E1B4B"/>
<img src="https://img.shields.io/badge/ALERTS-Telegram%20Bot%20API-2AABEE?style=for-the-badge&logo=telegram&logoColor=white&labelColor=1E1B4B"/>
<img src="https://img.shields.io/badge/SECURITY-AES--256%20Fernet-10B981?style=for-the-badge&labelColor=1E1B4B"/>

</div>

---

<div align="center">

## 🧭 What is PermitFlow?

</div>

**PermitFlow** is a full-stack management dashboard and automated slot-monitoring & booking platform built to separate and manage **administrative appointments** and **crossing permits** across two independent portals based on **Origin Country** and **Service Type**:

1. **MyVisit (`myvisit`)** — Population & Immigration Authority (PIA) appointments (ID renewal, population registry, passport) for **East Jerusalem** & **Israel** residents.
2. **COGAT / Almunasseq (`almunasseq`)** — Crossing permits and DCO liaison offices for **Palestine (West Bank & Gaza)** & **Israel** residents, featuring an **Almunasseq Android App Cookie & Session Uploader** (`JSON`, `Netscape`, `HAR`, `Raw Cookie`).

Every account added to the dashboard is automatically assigned a **distinct Israeli (`🇮🇱`) IP** from the Israeli Proxy Pool with periodic auto-rotation and one-click manual rotation.

> 📡 Instant alerts via **Telegram** and live **Server-Sent Events (SSE)** logs inside the light-themed dashboard whenever a slot opens or a booking is secured.

---

<br/>

## ⚡ Core Features

<div align="center">

| | Feature | Description |
|:---:|---|---|
| 🔀 | **Dual Independent Portals** | Cleanly separates `MyVisit` (`myvisit`) and `COGAT / Almunasseq` (`almunasseq`) adapters under a unified interface. |
| 🌍 | **Origin Country Routing** | Dynamic rules for `East Jerusalem 📍`, `Palestine 🇵🇸`, and `Israel 🇮🇱` with automatic guidance `notes` in the UI. |
| 📱 | **Almunasseq Cookie Vault** | Upload or paste cookies from the **Almunasseq Android App** (`JSON`, `Netscape .txt`, `HAR`, or `Raw Cookie`) + Session Tester. |
| 🇮🇱 | **Unique Rotating IL IPs** | Every account displays its own distinct Israeli IP (`🇮🇱`) in the dashboard with auto-rotation & manual Rotate IP button. |
| ⚡ | **Auto-Monitor & Booking** | Per-account Start / Pause / Stop controls, configurable polling intervals, and instant slot locking. |
| 🔐 | **AES-256 Encryption** | All uploaded cookies, Android headers, passwords, and proxy URLs are encrypted at rest with Fernet (`AES-256`). |
| 📡 | **Live SSE Logs** | Real-time worker logs streamed directly to the dashboard with IP and status indicators. |
| 🔔 | **Telegram Notifications** | Instant Telegram alerts when a slot is detected or an appointment/permit is booked. |
| 🎨 | **Light SlotMi-Style UI** | Clean light-mode dashboard (`#F8FAFC` / `#4F46E5` / `#10B981`) with RTL Arabic support and crisp SVG flags. |

</div>

<br/>

---

## 🗺️ How It Works

```mermaid
flowchart LR
    A([🚀 Add Account]) --> B{Origin Country}
    B -->|East Jerusalem 📍| C[MyVisit Provider]
    B -->|Palestine 🇵🇸| D[COGAT / Almunasseq Provider]
    B -->|Israel 🇮🇱| E[Both Providers + Auto Notes]
    C --> F[Assign Unique 🇮🇱 IL IP]
    D --> G[Upload Android Cookies] --> F
    E --> F
    F --> H[🔄 Auto-Monitor Polling Loop]
    H -->|Interval Elapsed| I[Rotate 🇮🇱 IL IP] --> H
    H -->|Slot Found!| J[Auto-Book Slot / Permit]
    J --> K([✅ Confirmed])
    K --> L((📨 Telegram Alert))
    K --> M((📡 Live SSE Log))
```

<br/>

```mermaid
stateDiagram-v2
    [*] --> IDLE : Account Created + Unique 🇮🇱 IP Assigned
    IDLE --> RUNNING : Start Auto-Monitor
    RUNNING --> RUNNING : Poll Portal & Auto-Rotate 🇮🇱 IP
    RUNNING --> PAUSED : User Stops Monitor
    PAUSED --> RUNNING : Resume Monitor
    RUNNING --> BOOKED : Slot Detected & Booked
    BOOKED --> [*]
```

<br/>

---

## 📍 Supported Origin Countries, Centers & Categories

### A) East Jerusalem (`📍`)
- **Booking Provider:** `MyVisit (myvisit)`
- **Destination Country:** `Israel`
- **Portal URL:** `https://myvisit.com/#!/home/signin`
- **Visa Centers:** `East Jerusalem (PIA)` · `Jerusalem (PIA)` · `Tel Aviv (PIA)` · `Haifa (PIA)` · `Beer Sheva (PIA)`
- **Visa Categories:** `ID Renewal (For Checkpoint Crossing)` · `Population Registry Services` · `Passport / Travel Document`

### B) Palestine (`🇵🇸`)
- **Booking Provider:** `COGAT / Almunasseq (almunasseq)`
- **Destination Country:** `Israel`
- **Portal URL:** `https://www.gov.il/en/departments/coordination-of-government-activities-in-the-territories/govil-landing-page`
- **Visa Centers:** `Ramallah / Qalandia DCO` · `Bethlehem (300) DCO` · `Hebron DCO` · `Nablus DCO` · `Jenin DCO` · `Gaza / Erez Crossing`
- **Visa Categories:** `Checkpoint Crossing Permit` · `Work Permit` · `Medical Permit` · `Family Visit Permit`

### C) Israel (`🇮🇱`)
- Supports **both** `MyVisit` and `COGAT / Almunasseq` together with the same centers and categories per provider, and automatically displays guidance **`notes`** in the Add Account UI.

---

## 🏗️ Project Architecture

```
israel/
│
├── 📄 package.json                 ← Root concurrent runner (`npm run dev`)
├── 📄 README.md                    ← Project documentation
├── 📁 backend/                     ← Python 3.11+ / FastAPI Automation Core
│   ├── pyproject.toml              ← Python dependencies & pytest config
│   ├── app/
│   │   ├── main.py                 ← FastAPI entry point & lifespan
│   │   ├── core/                   ← Config & Fernet AES-256 encryption
│   │   ├── registry/portals.py     ← Origin Country, Provider, Centers & Notes registry
│   │   ├── db/                     ← SQLAlchemy async models & session
│   │   ├── services/               ← Almunasseq cookie parser, IL IP manager, Telegram
│   │   ├── providers/              ← Independent MyVisit & Almunasseq adapters
│   │   ├── workers/                ← Auto-monitor & booking engine + SSE logs
│   │   └── api/routes/             ← REST + SSE endpoints
│   └── tests/                      ← Pytest unit & integration suite (14 tests)
└── 📁 frontend/                    ← Next.js 15 (TypeScript + Tailwind CSS)
    ├── public/logo.png             ← Transparent-background app logo
    └── src/
        ├── app/page.tsx            ← Light-mode dashboard & tabs
        ├── components/             ← AccountsTable, AddAccountModal, CookieUploadModal, FlagBadge
        └── lib/api.ts              ← Typed backend API client
```

<br/>

---

## 🖥️ Tech Stack

<div align="center">

<img src="https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white"/>
<img src="https://img.shields.io/badge/Next.js-000000?style=for-the-badge&logo=nextdotjs&logoColor=white"/>
<img src="https://img.shields.io/badge/Tailwind%20CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white"/>
<img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white"/>
<img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white"/>
<img src="https://img.shields.io/badge/SQLite%20%2F%20PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white"/>
<img src="https://img.shields.io/badge/Telegram%20Bot%20API-2AABEE?style=for-the-badge&logo=telegram&logoColor=white"/>

</div>

<br/>

---

## 🚀 Getting Started

### 1. Prerequisites
- **Node.js** v18+ & **npm**
- **Python** 3.11+ & **uv**

### 2. Installation

```bash
# Install root & frontend dependencies
npm install
npm --prefix frontend install

# Sync backend Python environment
cd backend
uv sync --extra dev
cd ..
```

### 3. Run Everything with One Command

```bash
npm run dev
```
- **Dashboard UI:** `http://localhost:3000`
- **Backend API & Docs:** `http://127.0.0.1:8000/docs`

### 4. Run Backend Tests

```bash
cd backend
uv run pytest -v
```

<br/>

---

## 🛡️ Safety & Security

> [!IMPORTANT]
> All Almunasseq Android cookies, passwords, and proxy URLs are encrypted locally using **Fernet (AES-256)** in `backend/data/`. Sensitive files (`*.db`, `*.key`, `.env`) are excluded via `.gitignore`.

| Policy | Implementation |
|---|---|
| **Encrypted Cookie Vault** | Android cookies (`JSON` / `Netscape` / `HAR` / `Raw`) encrypted at rest |
| **Unique Israeli IPs** | Isolated `🇮🇱` IP assignment per account with automatic & manual rotation |
| **No CAPTCHA Bypass** | Surfaces challenge/session-expired states cleanly for user action |

<br/>

---

## 📬 Contact & Support

<div align="center">

**Questions, custom setups, or priority integrations? Connect directly:**

<br/>

<a href="https://wa.me/201200655872" target="_blank">
  <img src="https://img.shields.io/badge/WhatsApp-Chat%20Now-25D366?style=for-the-badge&logo=whatsapp&logoColor=white&labelColor=075E54"/>
</a>
&nbsp;&nbsp;
<a href="https://t.me/iqrouter" target="_blank">
  <img src="https://img.shields.io/badge/Telegram-@iqrouter-2AABEE?style=for-the-badge&logo=telegram&logoColor=white&labelColor=1A1F36"/>
</a>

<br/><br/>

<sub>Response time: typically within a few hours · 24/7 dedicated support</sub>

</div>

<br/>

---

<div align="center">

<img src="https://capsule-render.vercel.app/api?type=waving&color=0:10B981,50:6366F1,100:4F46E5&height=130&section=footer"/>

<sub>Built with ⚙️ precision automation and clean architecture.</sub>

</div>

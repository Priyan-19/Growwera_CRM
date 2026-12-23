<div align="center">

# 📊 GROWWERA CRM
### Unified Agency Management & Revenue Operations Platform 🚀

<picture>
  <img alt="Growwera CRM logo" src="mobile/assets/logos/app_icon.png" width="100px" height="100px">
</picture>
<br><br>

[![Django](https://img.shields.io/badge/Django_5.1-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![React](https://img.shields.io/badge/React_18-20232A?style=for-the-badge&logo=react&logoColor=61DAFB)](https://react.dev/)
[![Flutter](https://img.shields.io/badge/Flutter-02569B?style=for-the-badge&logo=flutter&logoColor=white)](https://flutter.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL_16-316192?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis_7-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/)
[![Celery](https://img.shields.io/badge/Celery-37814A?style=for-the-badge&logo=celery&logoColor=white)](https://docs.celeryq.dev/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

**Growwera CRM** is a full-stack agency management platform engineered for end-to-end client acquisition, delivery, HR, and financial operations. It combines a **Django REST & GraphQL** backend, a **React + TypeScript** web dashboard, and a **Flutter** mobile application with real-time push notifications.

</div>

---

## 📖 Project Overview

Growwera CRM unifies every agency workflow—from first lead capture to final invoice settlement—into a single source of truth across web and mobile.

### Core Value Proposition
- **🎯 End-to-End Revenue Pipeline**: Manage leads, duplicate checks, conversions, deals, quotations, proposals, and contracts seamlessly.
- **📁 Project & Task Delivery**: Track projects, milestones, deliverables, templates, task assignments, comments, and billable time.
- **💰 Agency Finance & Billing**: Issue GST-ready invoices, record payments & allocations, track expenses, credit notes, and refunds.
- **🔔 Real-Time & Scheduled Push Alerts**: Event-driven notifications and daily Celery reminders delivered straight to Android & iOS.
- **🔐 Enterprise-Grade Security**: JWT + HTTP-only refresh cookies, CSRF protection, TOTP 2FA, session timeout, and granular RBAC.

---

## 🏗️ System Architecture

Growwera CRM follows a **modular multi-client architecture** powered by a single Django API and PostgreSQL database.

### 🐍 Backend (`backend/`)
- **Django 5.1 + DRF + Strawberry GraphQL** for REST & GraphQL APIs
- **Celery + Redis** for asynchronous & scheduled daily reminders
- **PostgreSQL 16** as the primary relational database

### 🌐 Web App (`frontend/`)
- **React + TypeScript + Vite** with responsive mobile-first layouts
- **Tailwind CSS + Recharts** for interactive KPI cards and financial/pipeline charts
- Automatic inactivity session timeout and TOTP 2FA onboarding

### 📱 Mobile App (`mobile/`)
- **Flutter + Dart** (Android & iOS) using **Riverpod + GoRouter + Dio**
- **Flutter Secure Storage** with in-memory caching for JWT/CSRF tokens
- **Flutter Local Notifications** for native system push notifications with deep-link routing

---

## 📂 Project Structure

```text
Growwera-/
├── backend/
│   ├── apps/
│   │   ├── accounts/          # Auth, JWT refresh, TOTP 2FA, password reset
│   │   ├── leads/             # Leads, sources, duplicate check, conversion
│   │   ├── customers/         # Customers, addresses
│   │   ├── contacts/          # Client contacts
│   │   ├── sales/             # Deals, quotations, proposals, contracts
│   │   ├── services/          # Service catalog, subscriptions, renewals
│   │   ├── projects/          # Projects, templates, milestones, deliverables
│   │   ├── tasks/             # Tasks, assignments, comments, time entries
│   │   ├── finance/           # Invoices, payments, expenses, credit notes, refunds
│   │   ├── employees/         # Departments, employees, attendance, leave, salary
│   │   ├── communication/     # Activities, notes, support tickets & messages
│   │   ├── notifications/     # Event-driven & scheduled notification engine
│   │   ├── dashboard/         # Real-time KPI & chart aggregations
│   │   ├── reports/           # Revenue, pipeline, and operational reports
│   │   ├── users/             # Users, roles, and RBAC permissions
│   │   ├── company/           # Company settings & tax rates
│   │   └── audit/             # Activity audit logs
│   ├── config/                # Django settings, URLs, Celery config
│   └── pyproject.toml
├── frontend/                  # React + TypeScript + Vite web app
├── mobile/                    # Flutter Android & iOS application
│   └── lib/
│       ├── app/               # App root & GoRouter configuration
│       ├── core/              # Env config, Dio client, push notifications, theme
│       ├── features/          # Feature-first modules (Splash, Auth, CRM, Finance, HR)
│       └── shared/            # AppShell, navigation drawer, reusable widgets
├── documentation/             # Architecture, API mapping & design docs
└── docker-compose.yml         # Full containerized stack
```

---

## 🚀 Key Features

### 📈 CRM, Sales & Client Portal
- **Lead Management**: Source tracking, priority/stage pipeline, follow-up scheduling, duplicate detection, and one-click conversion to customer.
- **Sales Lifecycle**: Deals pipeline, itemized quotations, client-ready proposals (accept/reject), and contracts.
- **Service Subscriptions**: Recurring & one-time services with automated renewal reminders.

### 🛠️ Delivery, Tasks & HR
- **Project Execution**: Project templates, milestone tracking, deliverable approvals, and team member assignments.
- **Task & Time Tracking**: Task statuses, multi-user assignments, threaded comments, and billable time entries.
- **HR Operations**: Employee directory, departments, attendance tracking, leave approval workflows, and restricted salary records.

### 🔔 Push Notification Triggers
- **Instant Event Alerts**: Lead assigned/converted, deal stage changed, proposal accepted/rejected, project/task assigned, task status/comments, invoice issued, payment received, support ticket created/replied, and leave submitted/reviewed.
- **Scheduled Daily Reminders (Celery)**: Due lead follow-ups, overdue/due invoices, upcoming service renewals (7 days), and due/overdue tasks.
- **Deep-Link Navigation**: Tapping any mobile notification opens the exact target module (`/leads`, `/tasks`, `/projects`, `/finance`, `/sales`, `/communication`, `/employees`, `/services`).

---

## 🎨 Design Philosophy: Growwera Identity

Growwera CRM maintains a unified visual identity across both Web and Mobile.

- **Brand Palette**
  - Midnight Navy: `#0F172A`
  - Growwera Amber: `#F7B500`
  - Clean Surface: `#F8FAFC`
  - Card Surface: `#FFFFFF`

- **Typography**
  - Headings: **Plus Jakarta Sans**
  - Body & UI: **Instrument Sans**

---

## 🛠️ Technical Stack

| Layer | Technology | Purpose |
|------|------------|---------|
| Backend API | Django 5.1, DRF, Strawberry | REST & GraphQL endpoints |
| Auth & 2FA | SimpleJWT, PyOTP, QRCode | JWT cookies + TOTP 2FA |
| Async Jobs | Celery 5.7, Redis 7 | Scheduled reminders & background tasks |
| Database | PostgreSQL 16 | Primary relational persistence |
| Web UI | React 18, TypeScript, Vite | Responsive agency web portal |
| Mobile UI | Flutter, Riverpod, GoRouter | Cross-platform Android & iOS app |
| Push Alerts | Flutter Local Notifications | Native system alerts & deep-linking |
| DevOps | Docker Compose, `uv`, npm | Reproducible local & server builds |

---

## ⚙️ Configuration & Manual Running Steps

### 1. Start Web & Backend (Docker)
1. Ensure **Docker Desktop** is running, then launch all services:
   ```powershell
   cd d:\Growwera-
   docker compose up -d --build
   ```
2. Run database migrations:
   ```powershell
   docker compose exec backend python manage.py migrate
   ```
3. Create an Owner / Admin account:
   ```powershell
   docker compose exec backend python manage.py createsuperuser
   ```
4. Access the platform:
   - **Web App:** `http://localhost:5173`
   - **Backend API:** `http://localhost:8000/api/v1/`
   - **Swagger Docs:** `http://localhost:8000/api/docs/`

---

### 2. Run Mobile App (Flutter)

#### Physical Android Phone (USB / Wireless ADB)
1. Forward port `8000` from your phone to your PC:
   ```powershell
   adb reverse tcp:8000 tcp:8000
   ```
2. Run from terminal or click **Run (▶)** in Android Studio:
   ```powershell
   cd d:\Growwera-\mobile
   flutter pub get
   flutter run
   ```

#### Android Emulator
```powershell
cd d:\Growwera-\mobile
flutter run --dart-define=API_BASE_URL=http://10.0.2.2:8000/api/v1 --dart-define=GRAPHQL_URL=http://10.0.2.2:8000/graphql/
```

#### Release APK Build
```powershell
cd d:\Growwera-\mobile
flutter build apk --release --dart-define=API_BASE_URL=https://api.yourdomain.com/api/v1 --dart-define=GRAPHQL_URL=https://api.yourdomain.com/graphql/
```

---

## 🧪 Testing & Verification

```powershell
# Mobile static analysis & widget/unit tests
cd d:\Growwera-\mobile
flutter analyze
flutter test

# Backend test suite
cd d:\Growwera-
docker compose exec backend pytest
```

---

## 🔒 Security & Permissions

- **Android Permissions**: `INTERNET` (API communication) and `POST_NOTIFICATIONS` (Android 13+ push alerts).
- **Token Security**: Mobile stores JWT access, refresh, and CSRF tokens in `FlutterSecureStorage` (`EncryptedSharedPreferences` on Android).
- **Access Control**: Module-level RBAC enforced server-side across all REST & GraphQL endpoints, with Owner-only salary and user-management protections.

---

<div align="center">
  <p>Built for Modern Digital Agencies</p>
  <p>Developed by <strong>Priyan</strong></p>
  <p>© 2026 Growwera CRM. All Rights Reserved.</p>
</div>

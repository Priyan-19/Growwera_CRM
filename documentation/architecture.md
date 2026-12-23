# Growwera Mobile — Architecture

## Pattern
Feature-first modular architecture with Riverpod state management, Dio networking, and GoRouter declarative navigation.

```
mobile/lib/
├── main.dart                     # App bootstrap, ProviderScope, error boundary
├── app/
│   ├── app.dart                  # MaterialApp.router + theme
│   └── router.dart               # GoRouter with splash -> auth/dashboard redirects
├── core/
│   ├── config/env.dart           # Dev / Staging / Prod environment config (--dart-define)
│   ├── theme/app_theme.dart      # Exact Growwera color palette & typography
│   ├── network/api_client.dart   # Dio client, cookie/CSRF + JWT + single-flight 401 refresh
│   ├── storage/token_storage.dart# Secure storage for access token & cookies
│   └── utils/formatters.dart     # formatLabel (no underscores), INR currency, date helpers
├── shared/
│   └── widgets/                  # AppShell (drawer + bottom nav), KPI cards, badges, skeletons
└── features/
    ├── splash/                   # Animated launch screen (logo + Agency CRM reveal -> auth check)
    ├── auth/                     # Login, TOTP setup (QR + copy key), TOTP login verification
    ├── dashboard/                # KPIs, fl_chart visualizations, recent activities
    ├── leads/                    # Search, filter, create, status update, convert lead
    ├── customers/                # List, create, Customer 360 (GraphQL) bottom sheet/tabs
    ├── sales/                    # Deals & Proposals + accept proposal
    ├── services/                 # Services catalog & customer subscriptions
    ├── projects/                 # Projects & milestones
    ├── tasks/                    # List & Kanban board + priority/status updates
    ├── employees/                # Directory + create employee
    ├── finance/                  # Invoices, issue draft invoice, payments
    ├── communication/            # Activity log & documents upload/download
    ├── reports/                  # 8 report types + charts + CSV export
    ├── users/                    # Users & Access (create, activate/deactivate, delete inactive)
    ├── settings/                 # Company settings + TOTP 2FA enable/disable
    └── notifications/            # Notifications sheet & mark-as-read
```
